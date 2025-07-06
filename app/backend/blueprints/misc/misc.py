import os
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import current_user
from werkzeug.utils import secure_filename
from app.extensions import db  # ensure you have the DB instance here

misc_bp = Blueprint('misc', __name__)

@misc_bp.route('/settings', methods=['GET', 'POST'])
def settings():
    # compute upload folder inside a request/app context
    upload_folder = os.path.join(current_app.root_path, 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    if request.method == 'POST':
        # handle email change
        new_email = request.form.get('email')
        if new_email:
            current_user.email = new_email

        # handle profile photo upload
        photo = request.files.get('profile_photo')
        if photo and photo.filename:
            filename = secure_filename(photo.filename)
            photo.save(os.path.join(upload_folder, filename))
            current_user.profile_photo = filename

        # handle resume upload
        resume = request.files.get('resume')
        if resume and resume.filename:
            fn = secure_filename(resume.filename)
            resume.save(os.path.join(upload_folder, fn))
            current_user.resume = fn

        # handle transcript upload
        transcript = request.files.get('transcript')
        if transcript and transcript.filename:
            fn = secure_filename(transcript.filename)
            transcript.save(os.path.join(upload_folder, fn))
            current_user.transcript = fn

        # handle notifications
        current_user.notify_email = bool(request.form.get('notify_email'))
        current_user.notify_sms   = bool(request.form.get('notify_sms'))

        # commit everything
        db.session.commit()

        flash("Settings updated successfully.", "success")
        return redirect(url_for('misc.settings'))

    return render_template('settings.html', user=current_user)