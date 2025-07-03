import os
from werkzeug.security import generate_password_hash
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
    Handles post-registration logic by manually creating the UserRole link.
    This version correctly flushes the session to get the user.id first.
    """
    print("\n" + "*"*20 + "  HANDLER CALLED (Final Fix)  " + "*"*20)

    try:
        # --- STAGE 1: Get the necessary objects ---
        datastore = current_app.extensions['security'].datastore
        student_role = datastore.find_role("student")

        if not student_role:
            raise RuntimeError("FATAL: The 'student' role was not found in the database.")

        print(f"HANDLER: Found 'student' role (ID: {student_role.id}) for user {user.email}")

        # --- STAGE 2: Flush the session to get the new user's ID ---
        # The user object is already in the session from create_user.
        # Flushing sends the INSERT to the DB and populates user.id.
        print("HANDLER: Flushing session to get user ID...")
        db.session.flush()
        print(f"HANDLER: User ID is now {user.id}")

        # --- STAGE 3: Manually create the link object ---
        # Now that user.id has a value, we can create the link.
        new_user_role_link = UserRole(user_id=user.id, role_id=student_role.id)
        db.session.add(new_user_role_link)
        print(f"HANDLER: Manually created UserRole link for user_id={user.id} and role_id={student_role.id}")

        # --- STAGE 4: Handle any other data ---
        # (e.g., saving profile pictures, which also needs user.id)
        user.student_profile_picture_path = save_file(form.student_profile_picture.data, user.id, 'profile')


        # --- STAGE 5: Commit the entire transaction ---
        # This saves the user, the UserRole link, and the picture path all at once.
        db.session.commit()
        print("HANDLER: Final commit successful.")

    except Exception as e:
        print(f"HANDLER: An exception occurred: {e}")
        db.session.rollback()
        # might want to flash an error and redirect to the register page here
        
    # --- STAGE 6: Redirect on success ---
    return redirect(url_for('auth.post_login_router'))