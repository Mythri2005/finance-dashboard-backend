from flask import Blueprint, request, jsonify
from models import db, User
from schemas import user_schema, users_schema
from flask_jwt_extended import create_access_token, verify_jwt_in_request, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from middleware.role_middleware import role_required

user_bp = Blueprint('users', __name__)

@user_bp.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.json
        if not data or not all(k in data for k in ['name', 'email', 'password', 'role']):
            return jsonify({"message": "Missing required fields"}), 400
        if data['role'] not in ['VIEWER', 'ANALYST', 'ADMIN']:
            return jsonify({"message": "Invalid role"}), 400

        if User.query.filter_by(email=data['email']).first():
            return jsonify({"message": "Email already exists"}), 409

        if User.query.count() > 0:
            verify_jwt_in_request()
            requester = get_jwt_identity()
            if requester['role'] != 'ADMIN':
                return jsonify({"message": "Only admins can create users"}), 403

        hashed_password = generate_password_hash(data['password'])
        user = User(name=data['name'], email=data['email'], password=hashed_password, role=data['role'])
        db.session.add(user)
        db.session.commit()
        return jsonify({"id": user.id, "name": user.name, "email": user.email, "role": user.role}), 201
    except Exception as e:
        return jsonify({"message": "Internal error", "error": str(e)}), 500

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    if not data or not all(k in data for k in ['email', 'password']):
        return jsonify({"message": "Email and password required"}), 400
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"message": "Invalid credentials"}), 401

    token = create_access_token(identity={"id": user.id, "role": user.role})
    return jsonify({"token": token})

@user_bp.route('/users', methods=['GET'])
@role_required(['ANALYST', 'ADMIN'])
def get_users():
    users = User.query.all()
    return jsonify(users_schema.dump(users))

@user_bp.route('/users/<int:user_id>', methods=['PATCH'])
@role_required(['ADMIN'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.json
    if not data:
        return jsonify({"message": "No data provided"}), 400

    if 'name' in data:
        user.name = data['name']
    if 'role' in data and data['role'] in ['VIEWER', 'ANALYST', 'ADMIN']:
        user.role = data['role']
    if 'status' in data:
        user.status = data['status']

    db.session.commit()
    return jsonify({"id": user.id, "name": user.name, "email": user.email, "role": user.role})

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@role_required(['ADMIN'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted"}), 200