import datetime
import re
import os
import math
import pymongo
from bson.objectid import ObjectId
from util import database, util, mail, push
from api import uploads

APP_NAME = os.environ.get("APP_NAME")
APP_URL = os.environ.get("APP_URL")


def has_group_permission(user, group, permission=None):
    if not user or not group:
        return False
    if user["_id"] in group.get("admins", []):
        return True
    if group["_id"] not in user.get("groups", []):
        return False
    if permission:
        return permission in group.get("memberPermissions", [])
    return False


def create(user, data):
    if not data:
        raise util.errors.BadRequest("Invalid request")
    if len(data.get("name")) < 3:
        raise util.errors.BadRequest("A longer name is required")
    db = database.get_db()

    group = {
        "createdAt": datetime.datetime.now(),
        "user": user["_id"],
        "admins": [user["_id"]],
        "name": data["name"],
        "description": data.get("description", ""),
        "closed": data.get("closed", False),
        "advertised": data.get("advertised", False),
        "memberPermissions": [
            "viewMembers",
            "viewNoticeboard",
            "postNoticeboard",
            "viewProjects",
            "postProjects",
            "viewForumTopics",
            "postForumTopics",
            "postForumTopicReplies",
        ],
    }
    result = db.groups.insert_one(group)
    group["_id"] = result.inserted_id
    create_member(user, group["_id"], user["_id"])
    return group


def get(user):
    db = database.get_db()
    groups = list(db.groups.find({"_id": {"$in": user.get("groups", [])}}))
    return {"groups": groups}


def get_one(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if group.get("image"):
        group["imageUrl"] = uploads.get_presigned_url(
            "groups/{0}/{1}".format(id, group["image"])
        )
    group["adminUsers"] = list(
        db.users.find(
            {"_id": {"$in": group.get("admins", [])}}, {"username": 1, "avatar": 1}
        )
    )
    for u in group["adminUsers"]:
        if "avatar" in u:
            u["avatarUrl"] = uploads.get_presigned_url(
                "users/{0}/{1}".format(u["_id"], u["avatar"])
            )
    return group


def update(user, id, update):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden("You're not a group admin")
    allowed_keys = [
        "name",
        "description",
        "closed",
        "advertised",
        "memberPermissions",
        "image",
    ]
    updater = util.build_updater(update, allowed_keys)
    if updater:
        if "$set" in updater and (
            "name" in update or "description" in update or "image" in update
        ):
            updater["$set"]["moderationRequired"] = True
            util.send_moderation_request(user, "groups", group)
        db.groups.update_one({"_id": id}, updater)
    return get_one(user, id)


def delete(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden("You're not a group admin")
    db.groups.delete_one({"_id": id})
    db.groupEntries.delete_many({"group": id})
    db.users.update_many({"groups": id}, {"$pull": {"groups": id}})
    return {"deletedGroup": id}


def create_entry(user, id, data):
    if not data or "content" not in data:
        raise util.errors.BadRequest("Invalid request")
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if group["_id"] not in user.get("groups", []):
        raise util.errors.Forbidden("You must be a member to write in the feed")
    if not has_group_permission(user, group, "postNoticeboard"):
        raise util.errors.Forbidden("You don't have permission to post in the feed")
    entry = {
        "createdAt": datetime.datetime.now(),
        "group": id,
        "user": user["_id"],
        "content": data["content"],
        "moderationRequired": True,
    }
    if "attachments" in data:
        entry["attachments"] = data["attachments"]
        for attachment in entry["attachments"]:
            if re.search(
                r"(.jpg)|(.png)|(.jpeg)|(.gif)$", attachment["storedName"].lower()
            ):
                attachment["isImage"] = True
            if attachment["type"] == "file":
                attachment["url"] = uploads.get_presigned_url(
                    "groups/{0}/{1}".format(id, attachment["storedName"])
                )

    result = db.groupEntries.insert_one(entry)
    entry["_id"] = result.inserted_id
    entry["authorUser"] = {
        "_id": user["_id"],
        "username": user["username"],
        "avatar": user.get("avatar"),
    }
    if "avatar" in user:
        entry["authorUser"]["avatarUrl"] = uploads.get_presigned_url(
            "users/{0}/{1}".format(user["_id"], user["avatar"])
        )
    util.send_moderation_request(user, "groupEntries", entry)
    return entry


def send_entry_notification(id):
    db = database.get_db()
    entry = db.groupEntries.find_one({"_id": ObjectId(id)})
    # If this is a reply, then send the reply email instead
    if entry.get("inReplyTo"):
        return send_entry_reply_notification(id)
    group = db.groups.find_one({"_id": entry["group"]})
    user = db.users.find_one({"_id": entry["user"]})

    for u in db.users.find(
        {
            "_id": {"$ne": user["_id"]},
            "groups": group["_id"],
            "subscriptions.email": "groupFeed-" + str(group["_id"]),
        },
        {"email": 1, "username": 1},
    ):
        mail.send(
            {
                "to_user": u,
                "subject": "New message in " + group["name"],
                "text": "Dear {0},\n\n{1} posted a message in the Notice Board of {2} on {5}:\n\n{3}\n\nFollow the link below to visit the group:\n\n{4}".format(
                    u["username"],
                    user["username"],
                    group["name"],
                    entry["content"],
                    "{}/groups/{}".format(APP_URL, str(group["_id"])),
                    APP_NAME,
                ),
            }
        )
    push.send_multiple(
        list(db.users.find({"_id": {"$ne": user["_id"]}, "groups": group["_id"]})),
        "{} posted in {}".format(user["username"], group["name"]),
        entry["content"][:30] + "...",
    )


def get_entries(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if id not in user.get("groups", []):
        raise util.errors.BadRequest("You're not a member of this group")
    if not has_group_permission(user, group, "viewNoticeboard"):
        raise util.errors.Forbidden("You don't have permission to view the feed")
    # Only return entries that have been moderated or are owned by the user
    entries = list(
        db.groupEntries.find(
            {
                "group": id,
                "$or": [{"user": user["_id"]}, {"moderationRequired": {"$ne": True}}],
            }
        ).sort("createdAt", pymongo.DESCENDING)
    )
    authors = list(
        db.users.find(
            {"_id": {"$in": [e["user"] for e in entries]}}, {"username": 1, "avatar": 1}
        )
    )
    for entry in entries:
        if "attachments" in entry:
            for attachment in entry["attachments"]:
                attachment["url"] = uploads.get_presigned_url(
                    "groups/{0}/{1}".format(id, attachment["storedName"])
                )
        for author in authors:
            if entry["user"] == author["_id"]:
                entry["authorUser"] = author
                if "avatar" in author:
                    entry["authorUser"]["avatarUrl"] = uploads.get_presigned_url(
                        "users/{0}/{1}".format(author["_id"], author["avatar"])
                    )
    return {"entries": entries}


def delete_entry(user, id, entry_id):
    db = database.get_db()
    id = ObjectId(id)
    entry_id = ObjectId(entry_id)
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    entry = db.groupEntries.find_one(entry_id, {"user": 1, "group": 1})
    if not entry or entry["group"] != id:
        raise util.errors.NotFound("Entry not found")
    if entry["user"] != user["_id"] and user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden(
            "You must own the entry or be an admin of the group"
        )
    db.groupEntries.delete_one({"$or": [{"_id": entry_id}, {"inReplyTo": entry_id}]})
    return {"deletedEntry": entry_id}


def create_entry_reply(user, id, entry_id, data):
    if not data or "content" not in data:
        raise util.errors.BadRequest("Invalid request")
    db = database.get_db()
    id = ObjectId(id)
    entry_id = ObjectId(entry_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    entry = db.groupEntries.find_one({"_id": entry_id})
    if not entry or entry.get("group") != group["_id"]:
        raise util.errors.NotFound("Entry to reply to not found")
    if group["_id"] not in user.get("groups", []):
        raise util.errors.Forbidden("You must be a member to write in the feed")
    if not has_group_permission(user, group, "postNoticeboard"):
        raise util.errors.Forbidden("You don't have permission to post in the feed")
    reply = {
        "createdAt": datetime.datetime.now(),
        "group": id,
        "inReplyTo": entry_id,
        "user": user["_id"],
        "content": data["content"],
        "moderationRequired": True,
    }
    if "attachments" in data:
        reply["attachments"] = data["attachments"]
        for attachment in reply["attachments"]:
            if re.search(
                r"(.jpg)|(.png)|(.jpeg)|(.gif)$", attachment["storedName"].lower()
            ):
                attachment["isImage"] = True
            if attachment["type"] == "file":
                attachment["url"] = uploads.get_presigned_url(
                    "groups/{0}/{1}".format(id, attachment["storedName"])
                )

    result = db.groupEntries.insert_one(reply)
    reply["_id"] = result.inserted_id
    reply["authorUser"] = {
        "_id": user["_id"],
        "username": user["username"],
        "avatar": user.get("avatar"),
    }
    if "avatar" in user:
        reply["authorUser"]["avatarUrl"] = uploads.get_presigned_url(
            "users/{0}/{1}".format(user["_id"], user["avatar"])
        )
    util.send_moderation_request(user, "groupEntries", entry)
    return reply


def send_entry_reply_notification(id):
    db = database.get_db()
    reply = db.groupEntries.find_one({"_id": ObjectId(id)})
    user = db.users.find_one({"_id": reply["user"]})
    original_entry = db.groupEntries.find_one({"_id": reply["inReplyTo"]})
    group = db.groups.find_one({"_id": original_entry["group"]})
    op = db.users.find_one(
        {
            "$and": [
                {"_id": original_entry.get("user")},
                {"_id": {"$ne": user["_id"]}},
            ],
            "subscriptions.email": "messages.replied",
        }
    )
    if op:
        mail.send(
            {
                "to_user": op,
                "subject": user["username"] + " replied to your post",
                "text": "Dear {0},\n\n{1} replied to your message in the Notice Board of {2} on {5}:\n\n{3}\n\nFollow the link below to visit the group:\n\n{4}".format(
                    op["username"],
                    user["username"],
                    group["name"],
                    reply["content"],
                    "{}/groups/{}".format(APP_URL, str(group["_id"])),
                    APP_NAME,
                ),
            }
        )


def delete_entry_reply(user, id, entry_id, reply_id):
    db = database.get_db()
    id = ObjectId(id)
    entry_id = ObjectId(entry_id)
    reply_id = ObjectId(reply_id)
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    entry = db.groupEntries.find_one(entry_id, {"user": 1, "group": 1})
    if not entry or entry["group"] != id:
        raise util.errors.NotFound("Entry not found")
    reply = db.groupEntries.find_one(reply_id)
    if not reply or reply.get("inReplyTo") != entry_id:
        raise util.errors.NotFound("Reply not found")
    if (
        entry["user"] != user["_id"]
        and reply["user"] != user["_id"]
        and user["_id"] not in group.get("admins", [])
    ):
        raise util.errors.Forbidden(
            "You must own the reply or entry or be an admin of the group"
        )
    db.groupEntries.delete_one({"_id": entry_id})
    return {"deletedEntry": entry_id}


def create_member(user, id, user_id, invited=False):
    db = database.get_db()
    id = ObjectId(id)
    user_id = ObjectId(user_id)
    group = db.groups.find_one({"_id": id}, {"admins": 1, "name": 1, "closed": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user_id != user["_id"]:
        raise util.errors.Forbidden("Not allowed to add someone else to the group")
    if (
        group.get("closed")
        and not invited
        and user["_id"] not in group.get("admins", [])
    ):
        raise util.errors.Forbidden("Not allowed to join a closed group")
    db.users.update_one(
        {"_id": user_id},
        {"$addToSet": {"groups": id, "subscriptions.email": "groupFeed-" + str(id)}},
    )
    db.invitations.delete_many({"type": "group", "typeId": id, "recipient": user_id})
    for admin in db.users.find(
        {
            "_id": {"$in": group.get("admins", []), "$ne": user_id},
            "subscriptions.email": "groups.joined",
        },
        {"email": 1, "username": 1},
    ):
        mail.send(
            {
                "to_user": admin,
                "subject": "Someone joined your group",
                "text": "Dear {0},\n\n{1} recently joined your group {2} on {4}!\n\nFollow the link below to manage your group:\n\n{3}".format(
                    admin["username"],
                    user["username"],
                    group["name"],
                    "{}/groups/{}".format(APP_URL, str(id)),
                    APP_NAME,
                ),
            }
        )

    return {"newMember": user_id}


def get_members(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if id not in user.get("groups", []) and "root" not in user.get("roles", []):
        raise util.errors.Forbidden("You need to be a member to see the member list")
    if not has_group_permission(user, group, "viewMembers"):
        raise util.errors.Forbidden("You don't have permission to view the member list")
    members = list(
        db.users.find(
            {"groups": id}, {"username": 1, "avatar": 1, "bio": 1, "groups": 1}
        )
    )
    for m in members:
        if "avatar" in m:
            m["avatarUrl"] = uploads.get_presigned_url(
                "users/{0}/{1}".format(m["_id"], m["avatar"])
            )
    return {"members": members}


def delete_member(user, id, user_id):
    id = ObjectId(id)
    user_id = ObjectId(user_id)
    db = database.get_db()
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user_id != user["_id"] and user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden("You can't remove this user")
    if user_id in group.get("admins", []) and len(group["admins"]) == 1:
        raise util.errors.Forbidden(
            "There needs to be at least one admin in this group"
        )
    db.users.update_one(
        {"_id": user_id},
        {"$pull": {"groups": id, "subscriptions.email": "groupFeed-" + str(id)}},
    )
    db.groups.update_one({"_id": id}, {"$pull": {"admins": user_id}})
    return {"deletedMember": user_id}


def create_admin(user, id, user_id):
    id = ObjectId(id)
    user_id = ObjectId(user_id)
    db = database.get_db()
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden("You can't add this admin")
    if user_id in group.get("admins", []):
        raise util.errors.Forbidden("This user is already an admin")
    db.groups.update_one({"_id": id}, {"$addToSet": {"admins": user_id}})
    return {"createdAdmin": user_id}


def delete_admin(user, id, user_id):
    id = ObjectId(id)
    user_id = ObjectId(user_id)
    db = database.get_db()
    group = db.groups.find_one({"_id": id}, {"admins": 1})
    if not group:
        raise util.errors.NotFound("Group not found")
    if user_id != user["_id"] and user["_id"] not in group.get("admins", []):
        raise util.errors.Forbidden("You can't remove this admin")
    if user_id not in group.get("admins", []):
        raise util.errors.Forbidden("This user is not an admin")
    if len(group["admins"]) == 1:
        raise util.errors.Forbidden(
            "There needs to be at least one admin in this group"
        )
    db.groups.update_one({"_id": id}, {"$pull": {"admins": user_id}})
    return {"deletedAdmin": user_id}


def get_projects(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if id not in user.get("groups", []):
        raise util.errors.Forbidden("You need to be a member to see the project list")
    if not has_group_permission(user, group, "viewProjects"):
        raise util.errors.Forbidden(
            "You don't have permission to view the project list"
        )
    projects = list(
        db.projects.find(
            {"groupVisibility": id},
            {"name": 1, "path": 1, "user": 1, "description": 1, "visibility": 1},
        )
    )
    authors = list(
        db.users.find(
            {"groups": id, "_id": {"$in": list(map(lambda p: p["user"], projects))}},
            {"username": 1, "avatar": 1, "bio": 1},
        )
    )
    for a in authors:
        if "avatar" in a:
            a["avatarUrl"] = uploads.get_presigned_url(
                "users/{0}/{1}".format(a["_id"], a["avatar"])
            )
    for project in projects:
        for a in authors:
            if project["user"] == a["_id"]:
                project["owner"] = a
                project["fullName"] = a["username"] + "/" + project["path"]
                break
    return {"projects": projects}


def create_forum_topic(user, id, data):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if not has_group_permission(user, group, "postForumTopics"):
        raise util.errors.Forbidden("You don't have permission to create a topic")
    topic = {
        "createdAt": datetime.datetime.now(),
        "group": id,
        "user": user["_id"],
        "title": data["title"],
        "description": data.get("description", ""),
    }
    result = db.groupForumTopics.insert_one(topic)
    topic["_id"] = result.inserted_id
    return topic


def update_forum_topic(user, id, topic_id, data):
    db = database.get_db()
    id = ObjectId(id)
    topic_id = ObjectId(topic_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    topic = db.groupForumTopics.find_one({"_id": topic_id})
    if not topic or topic.get("group") != id:
        raise util.errors.NotFound("Topic not found")
    if not (user["_id"] in group.get("admins", []) or user["_id"] == topic.get("user")):
        raise util.errors.Forbidden("You don't have permission to edit the topic")
    allowed_keys = ["title", "description"]
    updater = util.build_updater(data, allowed_keys)
    if updater:
        db.groupForumTopics.update_one({"_id": topic_id}, updater)
    return db.groupForumTopics.find_one({"_id": topic_id})


def delete_forum_topic(user, id, topic_id):
    db = database.get_db()
    id = ObjectId(id)
    topic_id = ObjectId(topic_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    topic = db.groupForumTopics.find_one({"_id": topic_id})
    if not topic or topic.get("group") != id:
        raise util.errors.NotFound("Topic not found")
    if not (user["_id"] in group.get("admins", []) or user["_id"] == topic.get("user")):
        raise util.errors.Forbidden("You don't have permission to delete the topic")
    db.groupForumTopics.delete_one({"_id": topic_id})
    db.groupForumTopicReplies.delete_many({"topic": topic_id})
    return {"deletedTopic": topic_id}


def get_forum_topics(user, id):
    db = database.get_db()
    id = ObjectId(id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    if not has_group_permission(user, group, "viewForumTopics"):
        raise util.errors.Forbidden(
            "You don't have permission to view the forum topics"
        )
    return {
        "topics": list(
            db.groupForumTopics.find({"group": id}).sort(
                "createdAt", pymongo.DESCENDING
            )
        )
    }


def create_forum_topic_reply(user, id, topic_id, data):
    db = database.get_db()
    id = ObjectId(id)
    topic_id = ObjectId(topic_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    topic = db.groupForumTopics.find_one({"_id": topic_id})
    if not topic or topic.get("group") != id:
        raise util.errors.NotFound("Topic not found")
    if not has_group_permission(user, group, "postForumTopicReplies"):
        raise util.errors.Forbidden("You don't have permission to create a reply")
    reply = {
        "createdAt": datetime.datetime.now(),
        "group": id,
        "topic": topic_id,
        "user": user["_id"],
        "content": data["content"],
        "attachments": data.get("attachments", []),
        "moderationRequired": True,
    }
    result = db.groupForumTopicReplies.insert_one(reply)
    db.groupForumTopics.update_one(
        {"_id": topic_id},
        {
            "$set": {
                "lastReplyAt": reply["createdAt"],
                "totalReplies": db.groupForumTopicReplies.count_documents(
                    {"topic": topic_id}
                ),
                "lastReply": result.inserted_id,
            }
        },
    )

    reply["_id"] = result.inserted_id
    reply["author"] = {
        "_id": user["_id"],
        "username": user["username"],
        "avatar": user.get("avatar"),
    }
    if "avatar" in user:
        reply["author"]["avatarUrl"] = uploads.get_presigned_url(
            "users/{0}/{1}".format(user["_id"], user["avatar"])
        )
    for attachment in reply["attachments"]:
        if re.search(
            r"(.jpg)|(.png)|(.jpeg)|(.gif)$", attachment["storedName"].lower()
        ):
            attachment["isImage"] = True
        if attachment["type"] == "file":
            attachment["url"] = uploads.get_presigned_url(
                "groups/{0}/topics/{1}/{2}".format(
                    id, topic_id, attachment["storedName"]
                )
            )

    util.send_moderation_request(user, "groupForumTopicReplies", reply)
    return reply


def send_forum_topic_reply_notification(id):
    db = database.get_db()
    reply = db.groupForumTopicReplies.find_one({"_id": ObjectId(id)})
    user = db.users.find_one({"_id": reply["user"]})
    topic = db.groupForumTopics.find_one({"_id": reply["topic"]})
    group = db.groups.find_one({"_id": topic["group"]})
    for u in db.users.find(
        {
            "_id": {"$ne": reply["user"]},
            "groups": topic["group"],
            "subscriptions.email": "groupForumTopic-" + str(topic["_id"]),
        },
        {"email": 1, "username": 1},
    ):
        mail.send(
            {
                "to_user": u,
                "subject": "A new reply was posted to " + topic["title"],
                "text": "Dear {0},\n\n{1} posted a new reply in {2} (in the group {3}) on {6}:\n\n{4}\n\nFollow the link below to visit the group:\n\n{5}".format(
                    u["username"],
                    user["username"],
                    topic["title"],
                    group["name"],
                    reply["content"],
                    "{}/groups/{}/forum/topics/{}".format(
                        APP_URL, str(group["_id"]), str(topic["_id"])
                    ),
                    APP_NAME,
                ),
            }
        )


def get_forum_topic_replies(user, id, topic_id, data):
    REPLIES_PER_PAGE = 20
    page = int(data.get("page", 1))
    db = database.get_db()
    id = ObjectId(id)
    topic_id = ObjectId(topic_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    topic = db.groupForumTopics.find_one({"_id": topic_id})
    if not topic or topic.get("group") != id:
        raise util.errors.NotFound("Topic not found")
    if not has_group_permission(user, group, "viewForumTopics"):
        raise util.errors.Forbidden(
            "You don't have permission to view the forum topics"
        )
    total_replies = db.groupForumTopicReplies.count_documents({"topic": topic_id})
    replies = list(
        db.groupForumTopicReplies.find(
            {
                "topic": topic_id,
                "$or": [{"moderationRequired": {"$ne": True}}, {"user": user["_id"]}],
            }
        )
        .sort("createdAt", pymongo.ASCENDING)
        .skip((page - 1) * REPLIES_PER_PAGE)
        .limit(REPLIES_PER_PAGE)
    )
    authors = list(
        db.users.find(
            {"_id": {"$in": [r["user"] for r in replies]}}, {"username": 1, "avatar": 1}
        )
    )
    for reply in replies:
        author = next((a for a in authors if a["_id"] == reply["user"]), None)
        if author:
            reply["author"] = author
            if "avatar" in author:
                reply["author"]["avatarUrl"] = uploads.get_presigned_url(
                    "users/{0}/{1}".format(author["_id"], author["avatar"])
                )
        if "attachments" in reply:
            for attachment in reply["attachments"]:
                if attachment["type"] == "file":
                    attachment["isImage"] = False
                    if re.search(
                        r"(.jpg)|(.png)|(.jpeg)|(.gif)$",
                        attachment["storedName"].lower(),
                    ):
                        attachment["isImage"] = True
                    attachment["url"] = uploads.get_presigned_url(
                        "groups/{0}/topics/{1}/{2}".format(
                            id, topic_id, attachment["storedName"]
                        )
                    )

    return {
        "topic": topic,
        "replies": replies,
        "totalReplies": total_replies,
        "page": page,
        "totalPages": math.ceil(total_replies / REPLIES_PER_PAGE),
    }


def delete_forum_topic_reply(user, id, topic_id, reply_id):
    db = database.get_db()
    id = ObjectId(id)
    topic_id = ObjectId(topic_id)
    reply_id = ObjectId(reply_id)
    group = db.groups.find_one({"_id": id})
    if not group:
        raise util.errors.NotFound("Group not found")
    topic = db.groupForumTopics.find_one({"_id": topic_id})
    if not topic or topic.get("group") != id:
        raise util.errors.NotFound("Topic not found")
    reply = db.groupForumTopicReplies.find_one({"_id": reply_id})
    if not reply or reply.get("topic") != topic_id:
        raise util.errors.NotFound("Reply not found")
    if not (user["_id"] in group.get("admins", []) or user["_id"] == reply.get("user")):
        raise util.errors.Forbidden("You don't have permission to delete the reply")
    db.groupForumTopicReplies.delete_one({"_id": reply_id})
    last_reply = db.groupForumTopicReplies.find_one(
        {"topic": topic_id}, sort=[("createdAt", pymongo.DESCENDING)]
    )
    db.groupForumTopics.update_one(
        {"_id": topic_id},
        {
            "$set": {
                "totalReplies": db.groupForumTopicReplies.count_documents(
                    {"topic": topic_id}
                ),
                "lastReply": last_reply["_id"] if last_reply else None,
            }
        },
    )
    return {"deletedReply": reply_id}
