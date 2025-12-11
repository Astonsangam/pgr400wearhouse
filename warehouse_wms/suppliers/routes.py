from flask import Blueprint

suppliers_bp = Blueprint('suppliers', __name__, template_folder='templates')

@suppliers_bp.route('/')
def index():
    return "Suppliers List"
