from flask_sqlalchemy import SQLAlchemy # type: ignore
from flask_security import Security
from flask_login import LoginManager

db = SQLAlchemy()
security = Security()
login_manager = LoginManager()
