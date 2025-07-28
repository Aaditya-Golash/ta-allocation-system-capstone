# settings.py (Flask blueprint)

from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from flask_security.utils import hash_password, verify_password
from app.extensions import db


settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        form_type = request.form.get('form_type')

        if form_type == 'profile_form':
            # Update profile and preferences
            first = request.form.get('firstname', '').strip()
            last = request.form.get('lastname', '').strip()
            email = request.form.get('email', '').strip()
            theme = request.form.get('theme', 'Light')

            profile_photo = request.files.get('profile_photo')
            if profile_photo and profile_photo.filename:
                current_user.profile_picture_data = profile_photo.read()
                current_user.profile_picture_mimetype = profile_photo.mimetype

            current_user.firstname = first
            current_user.lastname = last
            current_user.email = email
            current_user.theme = theme

            db.session.commit()
            flash('Profile updated successfully.', 'success')
            return redirect(url_for('settings.settings'))

        elif form_type == 'password_form':
            # Password update
            old = request.form.get('old_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')

            if not current_user.password:
                flash('Stored password is missing or invalid.', 'danger')
                return redirect(url_for('settings.settings'))

            if not verify_password(old, current_user.password):
                flash('Old password incorrect.', 'danger')
                return redirect(url_for('settings.settings'))

            if new != confirm:
                flash('New passwords do not match.', 'warning')
                return redirect(url_for('settings.settings'))

            current_user.password = hash_password(new)
            db.session.commit()
            flash('Password changed successfully.', 'success')
            return redirect(url_for('settings.settings'))

    return render_template('settings.html', user=current_user)
