from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_mail import Message
from app.extensions import mail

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

        try:
            msg = Message(
                subject="Contact Form Submission",
                recipients=[recipient],
                body=f"From: {name} <{email}>\n\n{message}",
                reply_to=email
            )
            mail.send(msg)
            flash("Your message has been sent successfully!", "success")
        except Exception as e:
            print("Email send failed:", e)
            flash("Something went wrong. Please try again later.", "error")

        return redirect(url_for('support.contact'))

    return render_template('support/contact_us.html')


@support_bp.route('/faq')
def faq():
    return render_template('support/faq.html')


@support_bp.route('/about')
def about():
    return render_template('support/about.html')
