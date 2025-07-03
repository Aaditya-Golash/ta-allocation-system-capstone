from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_jwt_extended import JWTManager
from flask_security import Security

jwt = JWTManager()
db = SQLAlchemy()
security = Security()
