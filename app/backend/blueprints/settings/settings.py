from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from app import db
from app.models import User
import os
import re

settings_bp = Blueprint('settings', __name__)

UPLOAD_FOLDER = 'app/static/uploads/profile_photos'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def user_settings():
    if request.method == 'POST':
        user = current_user  # Use current_user directly

        # --- PROFILE ---
        user.firstname = request.form.get('firstname')
        user.lastname = request.form.get('lastname')
        user.email = request.form.get('email')
        user.dob = request.form.get('dob') or None
        user.theme = request.form.get('theme')
        user.schedule_pref = request.form.get('schedule_pref')
        user.notify_email = 'notify_email' in request.form
        user.notify_sms = 'notify_sms' in request.form

        # --- NAME VALIDATION ---
        if not re.match("^[A-Za-z]+$", user.firstname or ""):
            flash("First name must only contain letters.", "error")
            return redirect(url_for('settings.user_settings'))

        if not re.match("^[A-Za-z]+$", user.lastname or ""):
            flash("Last name must only contain letters.", "error")
            return redirect(url_for('settings.user_settings'))

        # --- PASSWORD CHANGE ---
        old_pw = request.form.get('old_password')
        new_pw = request.form.get('new_password')
        confirm_pw = request.form.get('confirm_password')

        if old_pw or new_pw or confirm_pw:
            if not check_password_hash(user.password_hash, old_pw):
                flash("Old password incorrect.", "error")
                return redirect(url_for('settings.user_settings'))
            elif new_pw != confirm_pw:
                flash("New passwords do not match.", "error")
                return redirect(url_for('settings.user_settings'))
            else:
                user.password_hash = generate_password_hash(new_pw)
                flash("Password updated.", "success")

        # --- PROFILE PHOTO ---
        file = request.files.get('profile_photo')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            user.profile_picture_url = f'/static/uploads/profile_photos/{filename}'
        elif file:
            flash("Invalid file type. Must be an image.", "error")
            return redirect(url_for('settings.user_settings'))

        
        if request.method == 'POST':
            theme = request.form.get('theme')
        if theme in ['Dark', 'Light']:
            user.theme = theme
        # --- SAVE CHANGES ---
        db.session.commit()
        flash("Settings updated successfully!", "success")
        return redirect(url_for('settings.user_settings'))

    return render_template('settings.html', user=current_user)
