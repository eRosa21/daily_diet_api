from models.models import User, Diet
from database import db
from flask import Flask, request, jsonify
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
import bcrypt
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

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
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"message": "Usuário ou email já cadastrados"}), 409
        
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
    
    if not isinstance(in_diet, bool):
        return jsonify({"message": "in_diet deve ser true ou false"}), 400 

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

@app.route("/edit_snack/<int:diet_id>", methods = ["PUT"])
@login_required
def edit_snack(diet_id):
    data = request.get_json(silent=True) or {}
    diet = Diet.query.get(diet_id)
    
    if not diet:
        return jsonify({"message": "Refeição não encontrada"}), 404

    if diet.user_id != current_user.id and current_user.role != "admin":
        return jsonify({"message": "Você não pode alterar essa refeição"}), 403

    if "in_diet" in data and not isinstance(data["in_diet"], bool):
        return jsonify({"message": "in_diet deve ser true ou false"}), 400

    if "date" in data:
        try:
            diet.date = datetime.fromisoformat(data["date"].replace("Z", "+00:00"))
        except (AttributeError, ValueError):
            return jsonify({"message": "Data inválida"}), 400

    diet.name = data.get("name", diet.name)
    diet.description = data.get("description", diet.description)
    diet.in_diet = data.get("in_diet", diet.in_diet)
    db.session.commit()

    return jsonify({"message": "Refeição atualizada com sucesso"})

@app.route("/delete_snack/<int:diet_id>", methods = ["DELETE"])
@login_required
def delete_snack(diet_id):
    diet = Diet.query.get(diet_id)
    
    if not diet:
        return({"message": "Refeição não encontrada"}),404
    
    
    if diet.user_id !=  current_user_id and currente_user.role != "admin":
        return jsonify({"message": "Não é possível deletar informações de outro usuário se não for admin"}), 403
    

    db.session.delete(diet)
    db.session.commit()
    
    return(f"Refeição {diet.name} com id {diet_id} não encontrada")


@app.route("/specific_snack/<int:diet_id>", methods= ["GET"])
@login_required
def ler_snack(diet_id):
    diet = Diet.query.get(diet_id)
    
    if diet:
        return jsonify({"Receita":diet.name})
    
    return jsonify({"message": "Refeição não encontrada"}),404

@app.route("/list_snacks", methods=["GET"])
@login_required
def list_snacks():
    diets = Diet.query.filter_by(user_id=current_user.id).order_by(Diet.date.desc()).all()

    return jsonify([
        {
            "id": diet.id,
            "name": diet.name,
            "description": diet.description,
            "date": diet.date.isoformat(),
            "in_diet": diet.in_diet
        }
        for diet in diets
    ])
    
    
    
if __name__ == "__main__":
    app.run(debug=True)     
