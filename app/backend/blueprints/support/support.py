from flask import Blueprint, render_template, request, flash, redirect, url_for

support_bp = Blueprint('support', __name__, template_folder='../templates')

@support_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    return render_template('pages/contact_us.html')


@support_bp.route('/faq')
def faq():
    return render_template('pages/faq.html')


@support_bp.route('/about')
def about():
    return render_template('pages/about.html')
