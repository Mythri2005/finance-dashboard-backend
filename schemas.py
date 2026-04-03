from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from models import User, Record

class UserSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True

class RecordSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Record
        load_instance = True

user_schema = UserSchema()
users_schema = UserSchema(many=True)

record_schema = RecordSchema()
records_schema = RecordSchema(many=True)