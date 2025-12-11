from datetime import datetime
from warehouse_wms.extensions import db
from flask_login import UserMixin

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    role = db.Column(db.String(20), default='Staff', nullable=False) # Admin, Staff
    last_activity = db.Column(db.DateTime, nullable=True, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    stock_transactions = db.relationship('StockTransaction', backref='user', lazy=True)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}', '{self.role}')"

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    contact_person = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(200), nullable=True)

    products = db.relationship('Product', backref='supplier', lazy=True)

    def __repr__(self):
        return f"Supplier('{self.name}', '{self.contact_person}')"

class WarehouseLocation(db.Model):
    __tablename__ = 'warehouse_locations'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False) # e.g., A1-B3-C4 (Row-Rack-Bin)
    description = db.Column(db.String(200), nullable=True)

    products = db.relationship('Product', backref='location', lazy=True)

    def __repr__(self):
        return f"WarehouseLocation('{self.name}')"

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=True)
    sku = db.Column(db.String(50), unique=True, nullable=False)
    quantity = db.Column(db.Integer, default=0, nullable=False)
    price = db.Column(db.Float, nullable=True) # Optional, can be useful for inventory valuation
    reorder_threshold = db.Column(db.Integer, default=10, nullable=False)
    expiry_date = db.Column(db.DateTime, nullable=True)
    barcode_data = db.Column(db.String(100), unique=True, nullable=True) # Stores the actual barcode/QR data

    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False) # Use explicit tablename
    location_id = db.Column(db.Integer, db.ForeignKey('warehouse_locations.id'), nullable=False) # Use explicit tablename

    stock_transactions = db.relationship('StockTransaction', backref='product', lazy=True)

    __table_args__ = (db.UniqueConstraint('name', 'category', name='_name_category_uc'),)

    def __repr__(self):
        return f"Product('{self.name}', '{self.sku}', Quantity: {self.quantity})"

class StockTransaction(db.Model):
    __tablename__ = 'stock_transactions'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False) # Use explicit tablename
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False) # Use explicit tablename
    transaction_type = db.Column(db.String(10), nullable=False) # 'in' or 'out'
    quantity_changed = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    notes = db.Column(db.String(200), nullable=True)

    def __repr__(self):
        return f"StockTransaction('{self.product.name}', '{self.transaction_type}', Quantity: {self.quantity_changed}, User: {self.user.username}')"