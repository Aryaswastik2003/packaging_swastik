from flask import Blueprint, render_template
from src.configs.config import LOCATIONS

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html', locations=LOCATIONS)
