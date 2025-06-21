from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

jwt = JWTManager()
db = SQLAlchemy()
migrate = Migrate()
