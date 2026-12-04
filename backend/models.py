from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

def utcnow():
    return datetime.now(timezone.utc)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    country = db.Column(db.String(100))
    university = db.Column(db.String(180))
    course = db.Column(db.String(180))
    bio = db.Column(db.Text)
    profile_picture_url = db.Column(db.String(1000))
    profile_picture_public_id = db.Column(db.String(255))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    posts = db.relationship("Post", backref="author", lazy=True)
    comments = db.relationship("Comment", backref="author", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def profile_dict(self):
        """Safe public profile for community posts and comments."""
        return {
            "id": self.id, "full_name": self.full_name, "country": self.country,
            "university": self.university, "course": self.course, "bio": self.bio,
            "profile_picture_url": self.profile_picture_url,
        }

    def public_dict(self):
        """Authenticated self/admin representation; includes account email and role."""
        return {
            **self.profile_dict(), "email": self.email, "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    comments = db.relationship("Comment", backref="post", cascade="all, delete-orphan", lazy=True)

    def to_dict(self):
        return {"id": self.id, "author": self.author.profile_dict(), "title": self.title,
                "body": self.body, "created_at": self.created_at.isoformat(),
                "comment_count": len(self.comments)}

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self):
        return {"id": self.id, "post_id": self.post_id, "author": self.author.profile_dict(),
                "body": self.body, "created_at": self.created_at.isoformat()}

class Listing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(30), nullable=False, index=True)  # scholarship or opportunity
    title = db.Column(db.String(200), nullable=False)
    organization = db.Column(db.String(180))
    description = db.Column(db.Text, nullable=False)
    country = db.Column(db.String(100))
    application_url = db.Column(db.String(1000))
    deadline = db.Column(db.Date)
    status = db.Column(db.String(20), nullable=False, default="published")
    source_url = db.Column(db.String(1000))
    eligibility_summary = db.Column(db.Text)
    funding_type = db.Column(db.String(40))
    funding_details = db.Column(db.Text)
    application_status = db.Column(db.String(20), nullable=False, default="unknown")
    verification_status = db.Column(db.String(20), nullable=False, default="pending")
    official_source_checked = db.Column(db.Boolean, nullable=False, default=False)
    eligibility_checked = db.Column(db.Boolean, nullable=False, default=False)
    funding_checked = db.Column(db.Boolean, nullable=False, default=False)
    deadline_checked = db.Column(db.Boolean, nullable=False, default=False)
    application_link_checked = db.Column(db.Boolean, nullable=False, default=False)
    verification_notes = db.Column(db.Text)
    verified_by = db.Column(db.Integer, db.ForeignKey("user.id"))
    verified_at = db.Column(db.DateTime(timezone=True))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self):
        return {"id": self.id, "kind": self.kind, "title": self.title,
                "organization": self.organization, "description": self.description,
                "country": self.country, "application_url": self.application_url,
                "deadline": self.deadline.isoformat() if self.deadline else None,
                "status": self.status, "source_url": self.source_url,
                "eligibility_summary": self.eligibility_summary,
                "funding_type": self.funding_type, "funding_details": self.funding_details,
                "application_status": self.application_status,
                "verification_status": self.verification_status,
                "official_source_checked": self.official_source_checked,
                "eligibility_checked": self.eligibility_checked,
                "funding_checked": self.funding_checked,
                "deadline_checked": self.deadline_checked,
                "application_link_checked": self.application_link_checked,
                "verification_notes": self.verification_notes,
                "verified_by": self.verified_by,
                "verified_at": self.verified_at.isoformat() if self.verified_at else None,
                "created_at": self.created_at.isoformat()}

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(180))
    event_date = db.Column(db.DateTime(timezone=True), nullable=False)
    registration_url = db.Column(db.String(1000))
    status = db.Column(db.String(20), nullable=False, default="published")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "description": self.description,
                "location": self.location, "event_date": self.event_date.isoformat(),
                "registration_url": self.registration_url, "status": self.status}

class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    subject = db.Column(db.String(180))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)


class SavedListing(db.Model):
    __tablename__ = "saved_listing"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    listing_id = db.Column(db.Integer, db.ForeignKey("listing.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "listing_id", name="uq_saved_listing_user_listing"),)
    listing = db.relationship("Listing", lazy="joined")

    def to_dict(self):
        return {"id": self.id, "listing": self.listing.to_dict(),
                "created_at": self.created_at.isoformat()}


class EventRegistration(db.Model):
    __tablename__ = "event_registration"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="registered")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "event_id", name="uq_event_registration_user_event"),)
    event = db.relationship("Event", lazy="joined")

    def to_dict(self):
        return {"id": self.id, "event": self.event.to_dict(), "status": self.status,
                "created_at": self.created_at.isoformat()}


class DirectMessage(db.Model):
    __tablename__ = "direct_message"
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    read_at = db.Column(db.DateTime(timezone=True))

    sender = db.relationship("User", foreign_keys=[sender_id], lazy="joined")
    recipient = db.relationship("User", foreign_keys=[recipient_id], lazy="joined")

    def to_dict(self):
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "recipient_id": self.recipient_id,
            "body": self.body,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
            "read_at": self.read_at.isoformat() if self.read_at else None,
        }
