import os
import time
import re
from threading import Thread
from bson.objectid import ObjectId
import boto3
import blurhash
from util import database, util
from api.groups import has_group_permission

s3_client = None


def sanitise_filename(s):
    bad_chars = re.compile("[^a-zA-Z0-9_.]")
    s = bad_chars.sub("_", s)
    return s


def get_s3():
    global s3_client
    if s3_client:
        return s3_client
    session = boto3.session.Session()

    s3_client = session.client(
        service_name="s3",
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
        endpoint_url=os.environ["AWS_S3_ENDPOINT"],
    )
    return s3_client


def get_presigned_url(path):
    s3 = get_s3()
    return s3.generate_presigned_url(
        "get_object", Params={"Bucket": os.environ["AWS_S3_BUCKET"], "Key": path}
    )


def upload_file(path, data):
    s3 = get_s3()
    s3.upload_fileobj(
        data,
        os.environ["AWS_S3_BUCKET"],
        path,
    )


def get_file(key):
    if not key:
        return None
    s3 = get_s3()
    return s3.get_object(Bucket=os.environ["AWS_S3_BUCKET"], Key=key)


def delete_file(key):
    if not key:
        return
    s3 = get_s3()
    s3.delete_object(Bucket=os.environ["AWS_S3_BUCKET"], Key=key)


def delete_folder(path):
    bucket_name = os.environ["AWS_S3_BUCKET"]
    if not path:
        return
    s3 = get_s3()

    response = s3.list_objects_v2(Bucket=bucket_name, Prefix=path)
    if "Contents" in response:
        files_in_folder = response["Contents"]
        files_to_delete = []

        for f in files_in_folder:
            files_to_delete.append({"Key": f["Key"]})

        response = s3.delete_objects(
            Bucket=bucket_name, Delete={"Objects": files_to_delete}
        )


def generate_file_upload_request(
    user, file_name, file_size, file_type, for_type, for_id
):
    if int(file_size) > (1024 * 1024 * 30):  # 30MB
        raise util.errors.BadRequest("File size is too big")
    db = database.get_db()
    allowed = False
    path = ""
    if for_type == "project":
        project = db.projects.find_one(ObjectId(for_id))
        allowed = project and util.can_edit_project(user, project)
        path = "projects/" + for_id + "/"
    if for_type == "user":
        allowed = for_id == str(user["_id"])
        path = "users/" + for_id + "/"
    if for_type == "group":
        allowed = ObjectId(for_id) in user.get("groups", [])
        path = "groups/" + for_id + "/"
    if for_type == "groupForum":
        topic = db.groupForumTopics.find_one(ObjectId(for_id))
        if not topic:
            raise util.errors.NotFound("Topic not found")
        group = db.groups.find_one(topic["group"])
        if not group:
            raise util.errors.NotFound("Group not found")
        allowed = has_group_permission(user, group, "postForumTopicReplies")
        path = "groups/" + str(group["_id"]) + "/topics/" + for_id + "/"
    if not allowed:
        raise util.errors.Forbidden("You're not allowed to upload this file")

    file_body, file_extension = os.path.splitext(file_name)
    new_name = sanitise_filename(
        "{0}_{1}{2}".format(
            file_body or file_name, int(time.time()), file_extension or ""
        )
    )
    s3 = get_s3()
    signed_url = s3.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": os.environ["AWS_S3_BUCKET"],
            "Key": path + new_name,
            "ContentType": file_type,
        },
    )
    return {"signedRequest": signed_url, "fileName": new_name}


def handle_blur_image(key, func):
    f = get_file(key)["Body"]
    bhash = blurhash.encode(f, x_components=4, y_components=3)
    func(bhash)


def blur_image(key, func):
    thr = Thread(target=handle_blur_image, args=[key, func])
    thr.start()
