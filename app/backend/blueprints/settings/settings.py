# settings.py (Flask blueprint)

from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from app.extensions import db


settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        # Distinguish which form was submitted by the name of the submit button
        if 'update_profile' in request.form:
            first = request.form.get('firstname','').strip()
            last  = request.form.get('lastname','').strip()
            email = request.form.get('email','').strip()

            # (You can add non-empty / valid-email checks here)
            current_user.firstname = first
            current_user.lastname  = last
            current_user.email     = email

            db.session.commit()
            flash('Profile updated successfully.', 'success')
            return redirect(url_for('settings.settings'))


        elif 'change_password' in request.form:
            # --- Password change flow ---
            old = request.form.get('old_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')

        if not check_password_hash(current_user.password, old):
            flash('Old password incorrect.', 'danger')
        elif new != confirm:
            flash('New passwords do not match.', 'warning')
        else:
            current_user.password = generate_password_hash(new)
            db.session.commit()
            flash('Password changed successfully.', 'success')
        return redirect(url_for('settings.settings'))

    # GET or after POST redirect
    return render_template('settings.html', user=current_user)
