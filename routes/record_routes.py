from flask import Blueprint, request, jsonify
from models import db, Record
from schemas import record_schema, records_schema
from middleware.role_middleware import role_required
from datetime import datetime

record_bp = Blueprint('records', __name__)

# 🔹 CREATE RECORD
@record_bp.route('/records', methods=['POST'])
@role_required(['ADMIN'])
def create_record():
    """
    Create Record
    ---
    tags:
      - Records
    parameters:
      - name: body
        in: body
        required: true
        schema:
          properties:
            amount:
              type: number
              example: 5000
            type:
              type: string
              example: INCOME
            category:
              type: string
              example: Salary
            date:
              type: string
              example: 2025-03-01
            notes:
              type: string
              example: Monthly salary
    responses:
      200:
        description: Record created successfully
    """
    data = request.json
    record = Record(**data)
    db.session.add(record)
    db.session.commit()
    return record_schema.jsonify(record)


# 🔹 GET RECORDS (FILTER + PAGINATION)
@record_bp.route('/records', methods=['GET'])
@role_required(['VIEWER', 'ANALYST', 'ADMIN'])
def get_records():
    """
    Get Records with Filters & Pagination
    ---
    tags:
      - Records
    parameters:
      - name: type
        in: query
        type: string
        example: INCOME
      - name: category
        in: query
        type: string
        example: Food
      - name: q
        in: query
        type: string
        example: grocery
      - name: start_date
        in: query
        type: string
        example: 2025-03-01
      - name: end_date
        in: query
        type: string
        example: 2025-03-30
      - name: page
        in: query
        type: integer
        example: 1
      - name: per_page
        in: query
        type: integer
        example: 10
    responses:
      200:
        description: Paginated list of records
    """
    query = Record.query

    # 🔍 Filters
    record_type = request.args.get('type')
    category = request.args.get('category')
    q = request.args.get('q')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if record_type:
        if record_type not in ['INCOME', 'EXPENSE']:
            return jsonify({'message': 'type must be INCOME or EXPENSE'}), 400
        query = query.filter_by(type=record_type)

    if category:
        query = query.filter(Record.category.ilike(f'%{category}%'))

    if q:
        query = query.filter(
            Record.notes.ilike(f'%{q}%') |
            Record.category.ilike(f'%{q}%')
        )

    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Record.date >= start)
        except ValueError:
            return jsonify({'message': 'start_date must be YYYY-MM-DD'}), 400

    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Record.date <= end)
        except ValueError:
            return jsonify({'message': 'end_date must be YYYY-MM-DD'}), 400

    # 📄 Pagination
    page = int(request.args.get('page', 1))
    per_page = min(int(request.args.get('per_page', 20)), 100)

    pagination = query.order_by(Record.date.desc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({
        'records': records_schema.dump(pagination.items),
        'page': pagination.page,
        'per_page': pagination.per_page,
        'total': pagination.total,
        'pages': pagination.pages
    })


# 🔹 UPDATE RECORD
@record_bp.route('/records/<int:id>', methods=['PUT'])
@role_required(['ADMIN'])
def update_record(id):
    """
    Update Record
    ---
    tags:
      - Records
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Record updated successfully
    """
    record = Record.query.get_or_404(id)
    data = request.json

    if 'amount' in data:
        record.amount = data['amount']

    if 'type' in data and data['type'] in ['INCOME', 'EXPENSE']:
        record.type = data['type']

    if 'category' in data:
        record.category = data['category']

    if 'date' in data:
        record.date = datetime.strptime(data['date'], '%Y-%m-%d').date()

    if 'notes' in data:
        record.notes = data['notes']

    db.session.commit()
    return jsonify(record_schema.dump(record))


# 🔹 DELETE RECORD
@record_bp.route('/records/<int:id>', methods=['DELETE'])
@role_required(['ADMIN'])
def delete_record(id):
    """
    Delete Record
    ---
    tags:
      - Records
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Record deleted successfully
    """
    record = Record.query.get_or_404(id)
    db.session.delete(record)
    db.session.commit()
    return jsonify({"message": "Record deleted"})