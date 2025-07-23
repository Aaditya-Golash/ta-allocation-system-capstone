from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from flask_mail import Message
from app.extensions import mail

support_bp = Blueprint('support', __name__, url_prefix='/support', template_folder='../../../templates/support')

@support_bp.route('/contact', methods=['GET', 'POST'])
@login_required
def contact():
    if request.method == 'POST':
        try:
            subject = request.form.get('subject')
            message = request.form.get('message')
            recipient_type = request.form.get('recipient')
            name = request.form.get('name')
            email = request.form.get('email')

            if recipient_type == 'admin':
                recipient = 'adm.tas31@gmail.com'
            elif recipient_type == 'coordinator':
                recipient = 'coordinatortas@gmail.com'
            else:
                return redirect(url_for('support.contact'))

            msg = Message(
                subject=f"[Support] {subject}",
                sender=email,
                recipients=[recipient],
                body=f"From: {name} <{email}>\n\n{message}"
            )
            mail.send(msg)

        except Exception as e:
            current_app.logger.error(f"❌ Failed to send email: {e}")

        return redirect(url_for('support.contact'))

    return render_template('support/contact_us.html')


@support_bp.route('/faq')
def faq():
    return render_template('support/faq.html')


@support_bp.route('/about')
@login_required
def about():
    return render_template('support/about.html')
