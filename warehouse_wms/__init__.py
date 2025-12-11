import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from dotenv import load_dotenv

from warehouse_wms.config import DevelopmentConfig, ProductionConfig
from warehouse_wms.extensions import db, migrate, login_manager, bcrypt, csrf

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)

    # Load configuration
    env = os.environ.get('FLASK_ENV', 'development')
    if env == 'production':
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    # Import models to ensure they are registered with SQLAlchemy for migrations
    from warehouse_wms.models import User, Supplier, WarehouseLocation, Product, StockTransaction

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    from warehouse_wms.auth.routes import auth_bp
    from warehouse_wms.dashboard.routes import dashboard_bp
    from warehouse_wms.products.routes import products_bp
    from warehouse_wms.suppliers.routes import suppliers_bp
    from warehouse_wms.stock.routes import stock_bp
    from warehouse_wms.api.auth_routes import api_auth_bp
    from warehouse_wms.api.product_routes import api_products_bp
    from warehouse_wms.api.stock_routes import api_stock_bp
    from warehouse_wms.api.location_routes import api_locations_bp # New import
    from warehouse_wms.locations.routes import locations_bp # New import
    from warehouse_wms.api.supplier_routes import api_suppliers_bp


    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(suppliers_bp)
    app.register_blueprint(stock_bp)
    app.register_blueprint(locations_bp) # New registration
    
    app.register_blueprint(api_auth_bp, url_prefix='/api/auth')
    app.register_blueprint(api_products_bp, url_prefix='/api/products')
    app.register_blueprint(api_stock_bp, url_prefix='/api/stock')
    app.register_blueprint(api_suppliers_bp, url_prefix='/api/suppliers')
    app.register_blueprint(api_locations_bp, url_prefix='/api/locations') # New registration


    # Add a simple route for the root URL
    @app.route('/')
    def index():
        return '<h1>Warehouse Management System</h1><p>Welcome! Navigate to /auth/login to start.</p>'

    # Error Handlers
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403

    # Add utility functions to Jinja2 globals
    from warehouse_wms.utils import generate_qrcode_base64
    app.jinja_env.globals.update(generate_qrcode_base64=generate_qrcode_base64)

    # Configure logging
    if not app.debug and not app.testing:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler('logs/warehouse_wms.log', maxBytes=10240,
                                           backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('Warehouse Management System startup')

    return app
