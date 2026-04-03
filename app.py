from flask import Flask
from config import Config
from models import db, User
from flask_jwt_extended import JWTManager
from flasgger import Swagger


from routes.user_routes import user_bp
from routes.record_routes import record_bp
from routes.dashboard_routes import dashboard_bp

app = Flask(__name__)
app.config.from_object(Config)

swagger = Swagger(app)

db.init_app(app)
jwt = JWTManager(app)

app.register_blueprint(user_bp)
app.register_blueprint(record_bp)
app.register_blueprint(dashboard_bp)

@app.route('/')
def index():
    return {
        "message": "Finance Dashboard API",
        "endpoints": {
            "users": {
                "POST /users": "Create user (Admin only, first user is admin if DB empty)",
                "GET /users": "Get all users (Analyst+)",
                "PATCH /users/<id>": "Update user role/status (Admin only)",
                "DELETE /users/<id>": "Delete user (Admin only)",
                "POST /login": "Login"
            },
            "records": {
                "POST /records": "Create record (Admin only)",
                "GET /records": "Get records with filters + search/pagination (Viewer+)",
                "PUT /records/<id>": "Update record (Admin only)",
                "DELETE /records/<id>": "Delete record (Admin only)"
            },
            "dashboard": {
                "GET /summary": "Financial summary (Viewer+)",
                "GET /summary/monthly": "Monthly trend (Analyst+)",
                "GET /summary/category": "Category breakdown (Analyst+)",
                "GET /dashboard/recent-transactions": "Recent transactions (Viewer+)",
                "GET /dashboard/trends": "Monthly trend (Analyst+)"
            }
        },
        "auth": "Include JWT token in Authorization header as 'Bearer <token>' for protected routes"
    }

@app.route('/docs')
def docs():
    return {
        "notes": "Use / route for quick endpoint guide; /docs route for minimal schema",
        "records_filters": {
            "type": "INCOME or EXPENSE",
            "category": "string (partial search)",
            "q": "search in notes/category",
            "start_date": "YYYY-MM-DD",
            "end_date": "YYYY-MM-DD",
            "page": "1",
            "per_page": "20 max 100"
        }
    }

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)