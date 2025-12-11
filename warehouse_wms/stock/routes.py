from flask import Blueprint, render_template, request
from flask_login import login_required
from warehouse_wms.models import StockTransaction
from warehouse_wms.utils import staff_required
from sqlalchemy import desc

stock_bp = Blueprint('stock', __name__, template_folder='templates')

@stock_bp.route("/")
@login_required
@staff_required
def index():
    page = request.args.get('page', 1, type=int)
    transactions = StockTransaction.query.order_by(desc(StockTransaction.timestamp)).paginate(page=page, per_page=10)
    return render_template('stock/transactions.html', title='Stock Transactions History', transactions=transactions)

@stock_bp.route("/in")
@login_required
@staff_required
def stock_in_ui():
    # Placeholder for UI to perform stock-in
    return render_template('stock/stock_in.html', title='Stock In')

@stock_bp.route("/out")
@login_required
@staff_required
def stock_out_ui():
    # Placeholder for UI to perform stock-out
    return render_template('stock/stock_out.html', title='Stock Out')