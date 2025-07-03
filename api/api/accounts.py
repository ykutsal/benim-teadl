import datetime
import jwt
import bcrypt
import re
import os
from bson.objectid import ObjectId
from util import database, mail, util
from api import projects, uploads

jwt_secret = os.environ["JWT_SECRET"]
MIN_PASSWORD_LENGTH = 8


def register(username, email, password, how_find_us):
    if not username or len(username) < 4 or not email or len(email) < 6:
        raise util.errors.BadRequest("Your username or email is too short or invalid.")
    username = username.lower()
    email = email.lower()
    if not re.match("^[a-z0-9_]+$", username):
        raise util.errors.BadRequest(
            "Usernames can only contain letters, numbers, and underscores"
        )
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        raise util.errors.BadRequest(
            "Your password should be at least {0} characters.".format(
                MIN_PASSWORD_LENGTH
            )
        )
    db = database.get_db()
    existingUser = db.users.find_one(
        {"$or": [{"username": username}, {"email": email}]}
    )
    if existingUser:
        raise util.errors.BadRequest(
            "An account with this username or email already exists."
        )

    try:
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        result = db.users.insert_one(
            {
                "username": username,
                "email": email,
                "emailVerified": False,
                "password": hashed_password,
                "createdAt": datetime.datetime.now(),
                "subscriptions": {
                    "email": [
                        "groups.invited",
                        "groups.joinRequested",
                        "groups.joined",
                        "messages.replied",
                        "projects.commented",
                    ]
                },
            }
        )
        send_verification_email(db.users.find_one({"_id": result.inserted_id}))
        mail.send(
            {
                "to": os.environ.get("ADMIN_EMAIL"),
                "subject": "{} signup".format(os.environ.get("APP_NAME")),
                "text": "A new user signed up with username {0} and email {1}, discovered from {2}".format(
                    username, email, how_find_us
                ),
            }
        )

        return {"token": generate_access_token(result.inserted_id)}
    except Exception as e:
        print(e)
        raise util.errors.BadRequest(
            "Unable to register your account. Please try again later"
        )


def login(email, password):
    db = database.get_db()
    user = db.users.find_one(
        {"$or": [{"username": email.lower()}, {"email": email.lower()}]}
    )
    try:
        if user and bcrypt.checkpw(password.encode("utf-8"), user["password"]):
            return {"token": generate_access_token(user["_id"])}
        else:
            raise util.errors.BadRequest("Your username or password is incorrect.")
    except Exception:
        raise util.errors.BadRequest("Your username or password is incorrect.")


def logout(user):
    db = database.get_db()
    db.users.update_one(
        {"_id": user["_id"]}, {"$pull": {"tokens.login": user["currentToken"]}}
    )
    return {"loggedOut": True}


def update_email(user, data):
    if not data:
        raise util.errors.BadRequest("Invalid request")
    if "email" not in data:
        raise util.errors.BadRequest("Invalid request")
    if len(data["email"]) < 4:
        raise util.errors.BadRequest("New email is too short")
    db = database.get_db()
    db.users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "email": data["email"],
                "emailVerified": False,
                "emailVerifiedAt": None,
            },
            "$unset": {"tokens.emailVerification": ""},
        },
    )
    send_verification_email(db.users.find_one({"_id": user["_id"]}))
    return {"email": data["email"]}


def update_password(user, data):
    if not data:
        raise util.errors.BadRequest("Invalid request")
    if "newPassword" not in data:
        raise util.errors.BadRequest("Invalid request")
    if len(data["newPassword"]) < MIN_PASSWORD_LENGTH:
        raise util.errors.BadRequest(
            "New password should be at least {0} characters long".format(
                MIN_PASSWORD_LENGTH
            )
        )

    db = database.get_db()
    if "currentPassword" in data:
        if not user:
            raise util.errors.BadRequest("User context is required")
        if not bcrypt.checkpw(
            data["currentPassword"].encode("utf-8"), user["password"]
        ):
            raise util.errors.BadRequest("Incorrect password")
    elif "token" in data:
        try:
            id = jwt.decode(data["token"], jwt_secret, algorithms="HS256")["sub"]
            user = db.users.find_one(
                {"_id": ObjectId(id), "tokens.passwordReset": data["token"]}
            )
            if not user:
                raise Exception
        except Exception:
            raise util.errors.BadRequest(
                "There was a problem updating your password. Your token may be invalid or out of date"
            )
    else:
        raise util.errors.BadRequest("Current password or reset token is required")
    if not user:
        raise util.errors.BadRequest("Unable to change your password")

    hashed_password = bcrypt.hashpw(
        data["newPassword"].encode("utf-8"), bcrypt.gensalt()
    )
    db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"password": hashed_password}, "$unset": {"tokens.passwordReset": ""}},
    )

    mail.send(
        {
            "force": True,
            "to_user": user,
            "subject": "Your {} password has changed".format(
                os.environ.get("APP_NAME")
            ),
            "text": "Dear {0},\n\nThis email is to let you know that we recently received a request to change your account password on {1}. We have now made this change.\n\nIf you think this is a mistake then please login to change your password as soon as possible.".format(
                user["username"],
                os.environ.get("APP_NAME"),
            ),
        }
    )
    return {"passwordUpdated": True}


def verify_email(token):
    if not token:
        raise util.errors.BadRequest("Invalid request")
    db = database.get_db()
    user = None
    try:
        id = jwt.decode(token, jwt_secret, algorithms="HS256")["sub"]
        user = db.users.find_one(
            {"_id": ObjectId(id), "tokens.emailVerification": token}
        )
        if not user:
            raise Exception
    except Exception:
        raise util.errors.BadRequest(
            "There was a problem verifying your email. Your token may be invalid or out of date"
        )
    db.users.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "emailVerified": True,
                "emailVerifiedAt": datetime.datetime.utcnow(),
            },
            "$addToSet": {
                "emailVerifications": {
                    "email": user["email"],
                    "verifiedAt": datetime.datetime.utcnow(),
                }
            },
            "$unset": {"tokens.emailVerification": ""},
        },
    )
    mail.send(
        {
            "to": user["email"],
            "subject": "Welcome to {}!".format(os.environ.get("APP_NAME")),
            "text": """Dear {0},

Welcome to {3}! We won't send you many emails but we just want to introduce ourselves and to give you some tips to help you get started.

LOGGING-IN

To login to your account please visit {1} and click Login. Use your username ({0}) and password to get back into your account.

INTRODUCTION

{3} has been designed as a resource for weavers – not only for those working alone as individuals, but also for groups who wish to share ideas, design inspirations and weaving patterns. It is ideal for those looking for a depository to store their individual work, and also for groups such as guilds, teaching groups, or any other collaborative working partnerships.
Projects can be created within {3} using the integral WIF-compatible draft editor, or alternatively files can be imported from other design software along with supporting images and other information you may wish to be saved within the project file. Once complete, projects may be stored privately, shared within a closed group, or made public for other {3} users to see. The choice is yours!

{3} is free to use. For more information please visit our website at {1}.

GETTING STARTED

Creating a profile: You can add a picture, links to a personal website, and other social media accounts to tell others more about yourself.

Creating a group: You have the option to do things alone, or create a group. By clicking on the ‘Create a group’ button, you can name your group, and then invite members via email or directly through {3} if they are existing {3} users.

Creating a new project: When you are ready to create/store a project on the system, you are invited to give the project a name, and a brief description. You will then be taken to a ‘Welcome to your project’ screen, where if you click on ‘add something’, you have the option of creating a new weaving pattern directly inside {3} or you can simply import a WIF file from your preferred weaving software. Once imported, you can perform further editing within {3}, or you can add supporting picture files and any other additional information you wish to keep (eg weaving notes, yarn details etc).

Once complete you then have the option of saving the file privately, shared within a group, or made public for other {3} users to see.

We hope you enjoy using {3} and if you have any comments or feedback please tell us by emailing {2}!

Best wishes,

The {3} Team
""".format(
                user["username"],
                os.environ.get("APP_URL"),
                os.environ.get("CONTACT_EMAIL"),
                os.environ.get("APP_NAME"),
            ),
        }
    )
    return {"emailVerified": True}


def delete(user, password):
    if not password or not bcrypt.checkpw(password.encode("utf-8"), user["password"]):
        raise util.errors.BadRequest("Incorrect password")
    db = database.get_db()
    for project in db.projects.find({"user": user["_id"]}):
        projects.delete(user, user["username"], project.get("path"))
    db.comments.delete_many({"user": user["_id"]})
    db.users.update_many(
        {"following.user": user["_id"]}, {"$pull": {"following": {"user": user["_id"]}}}
    )
    db.users.delete_one({"_id": user["_id"]})
    uploads.delete_folder("users/" + str(user["_id"]))
    return {"deletedUser": user["_id"]}


def generate_access_token(user_id):
    payload = {
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=30),
        "iat": datetime.datetime.utcnow(),
        "sub": str(user_id),
    }
    token = jwt.encode(payload, jwt_secret, algorithm="HS256")
    db = database.get_db()
    db.users.update_one({"_id": user_id}, {"$addToSet": {"tokens.login": token}})
    return token


def get_user_context(token):
    if not token:
        return None
    try:
        payload = jwt.decode(token, jwt_secret, algorithms="HS256")
        id = payload["sub"]
        if id:
            db = database.get_db()
            user = db.users.find_one({"_id": ObjectId(id), "tokens.login": token})
            db.users.update_one(
                {"_id": user["_id"]}, {"$set": {"lastSeenAt": datetime.datetime.now()}}
            )
            user["currentToken"] = token
            return user
    except Exception as e:
        print(e)
        return None


def send_verification_email(user):
    db = database.get_db()
    if user.get("emailVerified"):
        return {"emailVerified": True}
    existing_token = user.get("tokens", {}).get("emailVerification")
    if existing_token:
        ten_mins_ago = datetime.datetime.utcnow() - datetime.timedelta(minutes=10)
        try:
            decoded = jwt.decode(existing_token, jwt_secret, algorithms="HS256")
            if datetime.datetime.fromtimestamp(decoded["iat"]) > ten_mins_ago:
                raise util.errors.BadRequest(
                    "Email verifications can only be sent every 10 minutes. Remember to check your spam folder."
                )
        except jwt.ExpiredSignatureError:
            pass  # Token is expired, we can send a new one

    payload = {
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=30),
        "iat": datetime.datetime.utcnow(),
        "sub": str(user["_id"]),
    }
    token = jwt.encode(payload, jwt_secret, algorithm="HS256")
    mail.send(
        {
            "force": True,
            "to_user": user,
            "subject": "Verify your email address on {}".format(
                os.environ.get("APP_NAME")
            ),
            "text": "Dear {0},\n\nThis email address has been used with an account on {2}. Please verify that you own this email address by following the link below:\n\n{1}\n\nIf you did not sign up for an account, please ignore this email or reach out to us.".format(
                user["username"],
                "{}/email/verify?token={}".format(os.environ.get("APP_URL"), token),
                os.environ.get("APP_NAME"),
            ),
        }
    )
    db.users.update_one(
        {"_id": user["_id"]}, {"$set": {"tokens.emailVerification": token}}
    )
    return {"verificationEmailSent": True}


def reset_password(data):
    if not data or "email" not in data:
        raise util.errors.BadRequest("Invalid request")
    if len(data["email"]) < 5:
        raise util.errors.BadRequest("Your email is too short")
    db = database.get_db()
    user = db.users.find_one({"email": data["email"].lower()})
    if user:
        payload = {
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=1),
            "iat": datetime.datetime.utcnow(),
            "sub": str(user["_id"]),
        }
        token = jwt.encode(payload, jwt_secret, algorithm="HS256")
        mail.send(
            {
                "force": True,
                "to_user": user,
                "subject": "Reset your password",
                "text": "Dear {0},\n\nA password reset email was recently requested for your {2} account. If this was you and you want to continue, please follow the link below:\n\n{1}\n\nThis link will expire after 24 hours.\n\nIf this was not you, then someone may be trying to gain access to your account. We recommend using a strong and unique password for your account.".format(
                    user["username"],
                    "{}/password/reset?token={}".format(
                        os.environ.get("APP_URL"), token
                    ),
                    os.environ.get("APP_NAME"),
                ),
            }
        )
        db.users.update_one(
            {"_id": user["_id"]}, {"$set": {"tokens.passwordReset": token}}
        )
    return {"passwordResetEmailSent": True}


def update_push_token(user, data):
    if not data or "pushToken" not in data:
        raise util.errors.BadRequest("Push token is required")
    db = database.get_db()
    db.users.update_one(
        {"_id": user["_id"]}, {"$set": {"pushToken": data["pushToken"]}}
    )
    return {"addedPushToken": data["pushToken"]}
