# backend/blueprints/blank/blank.py
from flask import Blueprint, render_template
from datetime import datetime

blank_bp = Blueprint('blank', __name__, url_prefix='')


@blank_bp.route('/blank')
def blank():
    # Renders templates/blank.html
    return render_template('blank.html',
                           current_year=datetime.utcnow().year)
