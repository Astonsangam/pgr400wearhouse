from flask import Blueprint, request, jsonify
from warehouse_wms.models import User
from warehouse_wms.extensions import db, bcrypt
from flask_login import login_user, logout_user, login_required, current_user

api_auth_bp = Blueprint('api_auth', __name__)

@api_auth_bp.route("/register", methods=['POST'])
def api_register():
    data = request.get_json()
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not all([username, email, password]):
        return jsonify({"message": "Missing username, email, or password"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(username=username, email=email, password=hashed_password, role='Staff')

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"message": "User registered successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error registering user", "error": str(e)}), 500

@api_auth_bp.route("/login", methods=['POST'])
def api_login():
    data = request.get_json()
    if not data:
        return jsonify({"message": "Invalid JSON"}), 400

    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({"message": "Missing email or password"}), 400

    user = User.query.filter_by(email=email).first()

    if user and bcrypt.check_password_hash(user.password, password):
        login_user(user) # This logs the user in via Flask-Login session
        return jsonify({"message": "Logged in successfully", "user": {"id": user.id, "username": user.username, "email": user.email, "role": user.role}}), 200
    else:
        return jsonify({"message": "Invalid email or password"}), 401

@api_auth_bp.route("/logout", methods=['POST'])
@login_required
def api_logout():
    logout_user()
    return jsonify({"message": "Logged out successfully"}), 200

@api_auth_bp.route("/status", methods=['GET'])
def api_status():
    if current_user.is_authenticated:
        return jsonify({"is_authenticated": True, "user": {"id": current_user.id, "username": current_user.username, "email": current_user.email, "role": current_user.role}}), 200
    else:
        return jsonify({"is_authenticated": False}), 200