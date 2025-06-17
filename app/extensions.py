from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_jwt_extended import JWTManager

jwt = JWTManager()
db = SQLAlchemy()
