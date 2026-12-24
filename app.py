from models.user import User, Diet
from database import db
from flask import Flask, request, jsonify
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
import bcrypt
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "senha_super_secreta" 
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://admin:admin@127.0.0.1:3307/diet-crud"

login_manager = LoginManager()
db.init_app(app)
login_manager.init_app(app)

login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route("/login", methods = ["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    
    if username and password:
        user = User.query.filter_by(username=username).first()
        
        if user and bcrypt.checkpw(password.encode("utf-8"), user.password):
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
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    
    if username and email and password:
        hashed_password = bcrypt.hashpw(str.encode(password), bcrypt.gensalt())
        user = User(username=username, email=email, password= hashed_password, role="user")
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Usuario cadastrado com sucesso"}), 201
        
    return jsonify({"message": "Dados inválidos"}), 400

@app.route("/insert_snack", methods=["POST"])
@login_required
def insert_snack():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    description = data.get("description")
    date = data.get("date")
    in_diet = data.get("in_diet", True)

    if not name or not description:
        return jsonify({"message": "Nome e descrição são obrigatórios"}), 400

    meal_date = datetime.now()
    if date:
        try:
            meal_date = datetime.fromisoformat(date.replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            return jsonify({"message": "Data inválida"}), 400

    diet = Diet(
        user_id=current_user.id,
        name=name,
        description=description,
        date=meal_date,
        in_diet=in_diet,
    )
    db.session.add(diet)
    db.session.commit()

    return jsonify({"message": "Refeição cadastrada com sucesso", "id": diet.id}), 201

@app.router("/edit_snack", methods = ["GET"])
@login_required
def edit_snack():
    data = request.get_json(silent=True) or {}
    user = User.query.get(user_id)
    diet = Diet.query.gt(diet_id)
    
    if user_id != current_user.id or current_user.role =="user":
        return jsonify("Apenas o paciente ou seu nutricionista podem alterar uma refereição")
    
    if user:
        diet.name = data.get("name", diet.name)
        diet.description = data.get("description", diet.description)
        diet.date = data.get("date", diet.date)
        diet.in_diete = data.get("ind_diet", diet.in_diet)
        db.session.commit()
        
        return jsonify({"message": "Refeição atualizada com sucesso"})
    