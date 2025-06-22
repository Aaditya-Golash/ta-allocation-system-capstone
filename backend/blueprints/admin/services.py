from app.extensions import db
from flask import flash, abort
from app.models import RoleEnum, User
from werkzeug.security import generate_password_hash

# service that returns a list of the users in the database.
# TODO when the database connects each user to their role,
# this query must be updated. It must join the users table
# and the user_roles table and get the user role as a part
# of the query


def get_users():
    try:
        users_data = (
            User.query
            .with_entities(
                User.id,
                User.firstname,
                User.lastname,
                User.email,
                User.role,
            )
            .all()
        )
        user_list = []
        for user in users_data:
            user_data = {
                'id': user.id,
                'firstname': user.firstname,
                'lastname': user.lastname,
                'email': user.email,
                # TODO Update user role when full db schema implemented
                'role':  user.role,
            }
            user_list.append(user_data)

    except Exception as e:
        print(f"Error querying database: {e}")
        user_list = []

    return user_list


def remove_user(user_id):

    user_to_delete = db.session.get(User, user_id)

    if user_to_delete is None:
        abort(404)

    try:
        db.session.delete(user_to_delete)
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(f"Error occurred: {e}")


class UserCreationError(Exception):
    pass


def create_new_user(firstname, lastname, email, password, role):

    if User.query.filter_by(email=email).first():
        raise UserCreationError(
            f"A user with the email '{email}' already exists"
        )

    try:
        new_user = User(
            firstname=firstname,
            lastname=lastname,
            email=email,
            password_hash=generate_password_hash(password),
            role=RoleEnum[role]
        )

        db.session.add(new_user)
        db.session.commit()

        return new_user
    except Exception as e:
        db.session.rollback()
        raise UserCreationError(f"Could not create user due to error: {e}")


def edit_user_profile(user_id, form):
    user_to_edit = db.session.get(User, user_id)
    if user_to_edit is None:
        abort(404)

    try:
        new_email = form.get('new_email')
        confirm_email = form.get('confirm_email')
        if new_email != confirm_email:
            flash("Emails do not match", "error")
            return None
        password = form.get('password')
        confirm_password = form.get('confirm_password')
        if password != confirm_password:
            flash("Passwords do not match", "error")
            return None
        user_to_edit.email = new_email
        user_to_edit.password_hash = generate_password_hash(password)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating user: {e}", "error")

    return True
