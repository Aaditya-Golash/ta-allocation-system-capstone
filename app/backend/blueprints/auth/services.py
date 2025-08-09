import os
from flask import current_app, redirect, url_for
from werkzeug.utils import secure_filename
from app.models import User
from app.extensions import db
from app.models import UserRole

UPLOAD_FOLDER = 'backend/uploads'

UPLOAD_FOLDER = 'app/static/uploads'
# auth_bp.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Ensure the upload folder exists
import os
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

ALLOWED_EXTENSIONS = {
    'student_academic_record': {'pdf'},
    'student_schedule': {'pdf'},
    'student_profile_picture': {'png', 'jpg', 'jpeg'}
}

# helper function to ensure that files are saved and uploaded securely
def save_file(file, user_id, file_type):
    if not file:
        return None
    
    upload_folder = current_app.config['UPLOAD_FOLDER']

    filename = secure_filename(f"{user_id}_{file_type}_{file.filename}")

    user_upload_dir = os.path.join(upload_folder, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)

    file_path = os.path.join(user_upload_dir, filename)
    file.save(file_path)

    return file_path

def post_register_handler(form, user):
    """
    Handles all post-registration tasks as a self-contained transaction.
    """
    try:
        # --- STAGE 1: Get the student role ---
        datastore = current_app.extensions['security'].datastore
        student_role = datastore.find_role("student")

        if not student_role:
            raise RuntimeError("FATAL: The 'student' role was not found in the database.")
        
        # --- STAGE 2: Set custom student attributes ---
        # Do this BEFORE the flush, attaching the data to the pending user object.
        user.student_program = form.student_program.data
        user.student_year = form.student_year.data
        print(f"HANDLER: Set program='{user.student_program}' and year='{user.student_year}'")

        # --- STAGE 3: Handle the profile picture ---
        if form.student_profile_picture.data:
            f = form.student_profile_picture.data
            image_bytes = f.read()
            user.profile_picture_data = image_bytes
            print(f"HANDLER: Read {len(image_bytes)} bytes from profile picture.")
        else:
            user.profile_picture_data = None
            print("HANDLER: No profile picture uploaded.")

        # --- STAGE 4: Flush the session to get the new user's ID ---
        # forces the User object (with all its new data) to be sent to the DB, which assigns it a primary key (user.id).
        print("HANDLER: Flushing session to get user ID...")
        db.session.flush()
        print(f"HANDLER: User ID is now {user.id}")

        # --- STAGE 5: Manually create the link object ---
        new_user_role_link = UserRole(user_id=user.id, role_id=student_role.id)
        db.session.add(new_user_role_link)
        print(f"HANDLER: Manually created UserRole link for user_id={user.id} and role_id={student_role.id}")

        # --- STAGE 6: Commit the entire transaction ---
        # This saves everything that has been added or changed in the session:
        # the user, their custom data, and the UserRole link.
        db.session.commit()
        print("HANDLER: Final commit successful.")

        return user.id

    except Exception as e:
        # If anything goes wrong, log it and roll back THIS transaction.
        print(f"HANDLER: An exception occurred: {e}")
        db.session.rollback()
        # Re-raise the exception so the view knows something went wrong.
        raise e