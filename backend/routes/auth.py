import re
import os
import smtplib
from email.message import EmailMessage
from urllib.parse import quote
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from io import BytesIO
from PIL import Image, UnidentifiedImageError
import cloudinary
import cloudinary.uploader
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from sqlalchemy import func
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)

def valid_email(value):
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value or ""))

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if len(name) < 2 or not valid_email(email) or len(password) < 10:
        return jsonify(error="Provide a name, valid email, and password of at least 10 characters."), 400
    if User.query.filter(func.lower(User.email) == email).first():
        return jsonify(error="An account with this email already exists."), 409
    user = User(full_name=name, email=email, country=(data.get("country") or "").strip() or None, role="student")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify(message="Registration successful.", access_token=token, user=user.public_dict()), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    user = User.query.filter(func.lower(User.email) == email).first()
    if not user or not user.check_password(data.get("password") or ""):
        return jsonify(error="Invalid email or password."), 401
    return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.public_dict())

@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404
    return jsonify(user=user.public_dict())

@auth_bp.patch("/me")
@jwt_required()
def update_me():
    user = db.session.get(User, int(get_jwt_identity()))
    data = request.get_json(silent=True) or {}
    for field in ("full_name", "country", "university", "course", "bio"):
        if field in data:
            value = data[field]
            if field == "full_name" and len((value or "").strip()) < 2:
                return jsonify(error="Name must contain at least 2 characters."), 400
            setattr(user, field, value.strip() if isinstance(value, str) else value)
    db.session.commit()
    return jsonify(user=user.public_dict())


@auth_bp.post("/change-password")
@jwt_required()
def change_password():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404
    data = request.get_json(silent=True) or {}
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""
    if not user.check_password(current_password):
        return jsonify(error="Your current password is incorrect."), 400
    if len(new_password) < 10:
        return jsonify(error="Your new password must contain at least 10 characters."), 400
    user.set_password(new_password)
    db.session.commit()
    return jsonify(message="Password updated successfully. Please sign in again.")


@auth_bp.post("/me/profile-picture")
@jwt_required()
def upload_profile_picture():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404

    uploaded = request.files.get("photo")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose an image to upload."), 400

    if not (os.getenv("CLOUDINARY_CLOUD_NAME") and os.getenv("CLOUDINARY_API_KEY") and os.getenv("CLOUDINARY_API_SECRET")):
        return jsonify(error="Profile photo storage is not configured yet. Please contact the SSSC team."), 503

    raw = uploaded.read()
    if not raw or len(raw) > 5 * 1024 * 1024:
        return jsonify(error="Choose an image smaller than 5 MB."), 400

    try:
        image = Image.open(BytesIO(raw))
        if image.format not in ("JPEG", "PNG", "WEBP"):
            return jsonify(error="Use a JPG, PNG or WEBP image."), 400
        image.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        return jsonify(error="The selected file is not a valid image."), 400

    cloudinary.config(
        cloud_name=os.environ["CLOUDINARY_CLOUD_NAME"],
        api_key=os.environ["CLOUDINARY_API_KEY"],
        api_secret=os.environ["CLOUDINARY_API_SECRET"],
        secure=True,
    )
    try:
        result = cloudinary.uploader.upload(
            BytesIO(raw),
            folder="sssc/student-profiles",
            resource_type="image",
            allowed_formats=["jpg", "jpeg", "png", "webp"],
            transformation=[
                {"width": 600, "height": 600, "crop": "fill", "gravity": "face"},
                {"quality": "auto", "fetch_format": "auto"},
            ],
        )
    except Exception:
        current_app.logger.exception("Student profile photo upload failed")
        return jsonify(error="We could not upload your photo right now. Please try again."), 502

    old_public_id = user.profile_picture_public_id
    user.profile_picture_url = result.get("secure_url")
    user.profile_picture_public_id = result.get("public_id")
    db.session.commit()

    if old_public_id:
        try:
            cloudinary.uploader.destroy(old_public_id, resource_type="image")
        except Exception:
            current_app.logger.warning("Could not remove replaced profile photo %s", old_public_id)

    return jsonify(message="Profile picture updated.", user=user.public_dict())


@auth_bp.delete("/me/profile-picture")
@jwt_required()
def delete_profile_picture():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify(error="Account not found."), 404
    old_public_id = user.profile_picture_public_id
    user.profile_picture_url = None
    user.profile_picture_public_id = None
    db.session.commit()
    if old_public_id and os.getenv("CLOUDINARY_CLOUD_NAME") and os.getenv("CLOUDINARY_API_KEY") and os.getenv("CLOUDINARY_API_SECRET"):
        cloudinary.config(
            cloud_name=os.environ["CLOUDINARY_CLOUD_NAME"],
            api_key=os.environ["CLOUDINARY_API_KEY"],
            api_secret=os.environ["CLOUDINARY_API_SECRET"],
            secure=True,
        )
        try:
            cloudinary.uploader.destroy(old_public_id, resource_type="image")
        except Exception:
            current_app.logger.warning("Could not remove deleted profile photo %s", old_public_id)
    return jsonify(message="Profile picture removed.", user=user.public_dict())


def _password_reset_serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="sssc-password-reset-v1")


def _send_password_reset_email(user, reset_url):
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USERNAME", "")
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("MAIL_FROM", username)
    if not username or not password or not sender:
        raise RuntimeError("SMTP_USERNAME, SMTP_PASSWORD and MAIL_FROM must be configured.")

    message = EmailMessage()
    message["Subject"] = "Reset your South Sudan Students Connect password"
    message["From"] = sender
    message["To"] = user.email
    message.set_content(
        f"Hello {user.full_name},\n\n"
        "We received a request to reset your SSSC account password. "
        "Use the secure link below within 30 minutes to choose a new password:\n\n"
        f"{reset_url}\n\n"
        "If you did not request this change, you can ignore this email. "
        "Your current password will remain unchanged.\n\n"
        "South Sudan Students Connect (SSSC)"
    )
    with smtplib.SMTP(host, port, timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(username, password)
        server.send_message(message)


@auth_bp.post("/forgot-password")
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    # Always return the same response so account existence cannot be discovered.
    generic = {"message": "If an account exists for that email, password-reset instructions have been sent."}
    if not valid_email(email):
        return jsonify(generic), 200

    user = User.query.filter(func.lower(User.email) == email).first()
    if user:
        try:
            token = _password_reset_serializer().dumps({
                "user_id": user.id,
                "password_hash": user.password_hash,
            })
            base_url = os.getenv(
                "FRONTEND_BASE_URL",
                "https://mk2023194.github.io/sssc-website"
            ).rstrip("/")
            reset_url = f"{base_url}/reset-password.html?token={quote(token)}"
            _send_password_reset_email(user, reset_url)
        except Exception:
            current_app.logger.exception("Unable to send SSSC password reset email")
    return jsonify(generic), 200


@auth_bp.post("/reset-password")
def reset_password():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    new_password = data.get("new_password") or ""
    if not token:
        return jsonify(error="This password-reset link is invalid or has expired. Request a new one."), 400
    if len(new_password) < 10:
        return jsonify(error="Your new password must contain at least 10 characters."), 400

    try:
        payload = _password_reset_serializer().loads(token, max_age=1800)
    except SignatureExpired:
        return jsonify(error="This password-reset link has expired. Request a new one."), 400
    except BadSignature:
        return jsonify(error="This password-reset link is invalid. Request a new one."), 400

    user = db.session.get(User, payload.get("user_id"))
    if not user or user.password_hash != payload.get("password_hash"):
        return jsonify(error="This password-reset link is invalid or has already been used. Request a new one."), 400

    user.set_password(new_password)
    db.session.commit()
    return jsonify(message="Your password has been reset successfully. You can now sign in.")
