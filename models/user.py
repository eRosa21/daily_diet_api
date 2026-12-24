from database import db
from datetime import datetime, timezone

class User(db.Model):
    __tablename__ = "usuarios"
    id = db.Column(db.Integer, primary_key = True)
    nome = db.Column(db.String(80), nullable = False, unique = False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    diets = db.relationship("Diet", backref = "user",cascade = "all, delete-orphan")
    
class Diet(db.Model):
    __tablename__ = "dieta"
    
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer,db.ForeignKey("usuarios.id", ondelete ="CASCADE"),nullable = False )
    name = db.Column(db.String(80), nullable = False)
    description = db.Column(db.Text, nullable = False)
    date = db.Column(db.DateTime, nullable = False, default=lambda: datetime.now(timezone.utc))
    in_diet = db.Column(db.Boolean, nullable=False, default=True)
