from app.extensions import db
from flask import jsonify
from app.models import RoleEnum, User

# service that returns a list of the users in the database.
# TODO when the database connects each user to their role, this query must be updated. It must join the users table and the user_roles table and 
# get the user role as a part of the query

def get_users():
   
    try:
        users_data = User.query.with_entities(User.id, User.firstname, User.lastname, User.email, User.role).all()

        user_list = []
        for user in users_data:
            user_data = {
                'id' : user.id,
                'firstname': user.firstname,
                'lastname': user.lastname,
                'email': user.email,
                # TODO User role goes here
                'role' :  user.role,
            }
            user_list.append(user_data)

    except Exception as e:
        print(f"Error querying database: {e}")
        user_list = []

    return user_list