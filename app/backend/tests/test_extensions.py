# app/backend/tests/test_extensions.py

import pytest
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_security import Security

from app.extensions import db, mail, security


def test_extension_objects_are_correct_types():
    """Make sure each extension is the right class before init_app."""
    assert isinstance(db, SQLAlchemy)
    assert isinstance(security, Security)
    assert isinstance(mail, Mail)


def test_extensions_initialized(app):
    """
    After create_app, each core extension should have its key in app.extensions.
    """
    # SQLAlchemy
    assert 'sqlalchemy' in app.extensions

    # Flask-Security
    assert 'security' in app.extensions

    # Flask-Mail
    assert 'mail' in app.extensions
