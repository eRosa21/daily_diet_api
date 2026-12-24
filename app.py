from models.user import User, Diet
from database import db
from flask import Flask, request, jsonify
from flask_login import LoginManager, login_user, current_user, logout_user, login_required

app = Flask(__name__)
app.config["SECRET_KEY"] = "senha_super_secreta" 
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://admin:admin@127.0.0.1:3307/flask-crud"

login_manager = LoginManager()
db.init_app(app)
login_manager.init_app(app)

login_manager.login_view = "login"


@app.route("/login", methods = ["POST"])
def login():
    data = request.json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    
    if username and password:
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.checkpw(str.encode(password),str.encode(user.password)):
           login_user(user)
           return jsonify({"message": "Login bem-sucedido"}), 200

    return jsonify({"message": "Credenciais inválidas"}), 401

@app.route("/logout", methods=["GET"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logout bem-sucedido"})

@app.route("/register", methods=["POST"])
def register():
    data = request.json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    
    if username and email and password:
        hashed_password = bcrypt.hashpw(str.encode(password), bcrypt.gensalt())
        user = User(username=username, email=email, password= hashed_password, role="user")
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Usuario cadastrados com sucesso"})
        
    return jsonify({"message": "Dados inválidos"}), 400