from flask import Blueprint, jsonify, request
from models import Record, db
from sqlalchemy import func
from middleware.role_middleware import role_required
from datetime import datetime, timedelta
from schemas import records_schema

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/summary', methods=['GET'])
@dashboard_bp.route('/dashboard/summary', methods=['GET'])
@role_required(['VIEWER', 'ANALYST', 'ADMIN'])
def summary():
    """
    Get Financial Summary
    ---
    tags:
      - Dashboard
    responses:
      200:
        description: Returns total income, expense, and net balance
    """
    income = db.session.query(func.sum(Record.amount)).filter_by(type="INCOME").scalar() or 0
    expense = db.session.query(func.sum(Record.amount)).filter_by(type="EXPENSE").scalar() or 0

    return jsonify({
        "total_income": income,
        "total_expense": expense,
        "net_balance": income - expense
    })


@dashboard_bp.route('/summary/monthly', methods=['GET'])
@dashboard_bp.route('/dashboard/trends', methods=['GET'])
@role_required(['ANALYST', 'ADMIN'])
def monthly_trends():
    """
    Get Monthly Trends
    ---
    tags:
      - Dashboard
    responses:
      200:
        description: Returns last 6 months income, expense, and net
    """
    trends = []
    for i in range(6):
        month_start = (datetime.now() - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

        income = db.session.query(func.sum(Record.amount)).filter(
            Record.type=="INCOME",
            Record.date >= month_start.date(),
            Record.date <= month_end.date()
        ).scalar() or 0

        expense = db.session.query(func.sum(Record.amount)).filter(
            Record.type=="EXPENSE",
            Record.date >= month_start.date(),
            Record.date <= month_end.date()
        ).scalar() or 0

        trends.append({
            "month": month_start.strftime("%Y-%m"),
            "income": income,
            "expense": expense,
            "net": income - expense
        })

    return jsonify(trends)


@dashboard_bp.route('/summary/category', methods=['GET'])
@dashboard_bp.route('/dashboard/category-breakdown', methods=['GET'])
@role_required(['ANALYST', 'ADMIN'])
def category_breakdown():
    """
    Get Category Breakdown
    ---
    tags:
      - Dashboard
    responses:
      200:
        description: Returns category-wise income and expense
    """
    income_breakdown = db.session.query(
        Record.category, func.sum(Record.amount)
    ).filter_by(type="INCOME").group_by(Record.category).all()

    expense_breakdown = db.session.query(
        Record.category, func.sum(Record.amount)
    ).filter_by(type="EXPENSE").group_by(Record.category).all()
    
    return jsonify({
        "income": {cat: amt for cat, amt in income_breakdown},
        "expense": {cat: amt for cat, amt in expense_breakdown}
    })


@dashboard_bp.route('/dashboard/recent-transactions', methods=['GET'])
@role_required(['VIEWER', 'ANALYST', 'ADMIN'])
def recent_transactions():
    """
    Get Recent Transactions
    ---
    tags:
      - Dashboard
    parameters:
      - name: limit
        in: query
        type: integer
        required: false
        example: 10
    responses:
      200:
        description: Returns latest transactions
    """
    limit = int(request.args.get('limit', 10))
    records = Record.query.order_by(Record.created_at.desc()).limit(limit).all()
    return jsonify(records_schema.dump(records))