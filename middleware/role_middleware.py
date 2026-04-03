from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask import jsonify

def role_required(allowed_roles):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                user = get_jwt_identity()
                if user['role'] not in allowed_roles:
                    return jsonify({"message": "Access denied"}), 403
                return fn(*args, **kwargs)
            except Exception as e:
                return jsonify({"message": "Authentication required"}), 401
        return decorator
    return wrapper