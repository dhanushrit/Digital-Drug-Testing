from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("officer", "supervisor", "admin"), nullable=False, default="officer")
    created_at = db.Column(db.DateTime, server_default=db.func.now())

class Kit(db.Model):
    __tablename__ = "test_kits"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    instructions = db.Column(db.Text)
    wait_seconds = db.Column(db.Integer)

class Colour(db.Model):
    __tablename__ = "colour_references"
    id = db.Column(db.Integer, primary_key=True)
    kit_id = db.Column(db.ForeignKey("test_kits.id"))
    label = db.Column(db.String(50))
    result = db.Column(db.String(20))
    r = db.Column(db.Integer)
    g = db.Column(db.Integer)
    b = db.Column(db.Integer)

class Case(db.Model):
    __tablename__ = "cases"
    id = db.Column(db.Integer, primary_key=True)
    case_no = db.Column(db.String(50), unique=True)
    sample_desc = db.Column(db.String(255))
    user_id = db.Column(db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    officer = db.relationship(User)
    results = db.relationship("Result", backref="case")

class Result(db.Model):
    __tablename__ = "test_results"
    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.ForeignKey("cases.id"))
    kit_id = db.Column(db.ForeignKey("test_kits.id"))
    result = db.Column(db.String(20))
    rgb = db.Column(db.String(20))
    latitude = db.Column(db.Float(53))
    longitude = db.Column(db.Float(53))
    photo = db.Column(db.String(100))
    photo_hash = db.Column(db.String(64))
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    kit = db.relationship(Kit)

class Audit(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("users.id"))
    action = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    user = db.relationship(User)
