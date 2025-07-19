from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_mail import Message
from app.extensions import mail  # make sure this import works with your project

support_bp = Blueprint('support', __name__, url_prefix='/support')

@support_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        reason = request.form.get('reason')
        message = request.form.get('message')

        recipient_map = {
            'system': 'adm.tas31@gmail.com',
            'course': 'coordinatortas@gmail.com'
        }

        recipient = recipient_map.get(reason)
        if not recipient:
            flash("Please select a valid reason.", "error")
            return redirect(url_for('support.contact'))

        flash("Your message has been sent successfully!", "success")
        return redirect(url_for('support.contact'))

    return render_template('support/contact_us.html')


@support_bp.route('/faq')
def faq():
    return render_template('support/faq.html')


@support_bp.route('/about')
def about():
    return render_template('support/about.html')
