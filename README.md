# Warehouse Management System (WMS)

A Flask-based web application for managing warehouse inventory and logistics.

## Features

*   Dashboard summarizing total products, stock alerts, recent activity.
*   Product management (CRUD): name, category, quantity, SKU, storage location, supplier, expiry date.
*   Stock in / stock out operations with timestamps and responsible user.
*   Low-stock alert system (threshold-based).
*   Search and filtering of inventory items.
*   Supplier management.
*   Basic warehouse location mapping (rows, racks, bins).
*   Full REST API with JSON responses.
*   User authentication (Flask-Login, password hashing, role-based access).
*   SQLAlchemy with Flask-Migrate for database management.
*   Integration with an external Barcode/QR code generator API.
*   Session management for user activity tracking.
*   Bootstrap for UI, AJAX-based search, pagination, and form validation.
*   Modular codebase using Flask Blueprints.
*   Logging for user activities.
*   Seed script for sample data.

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository_url>
cd Warehouse_Management
```

### 2. Create and activate a virtual environment

```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory of the project based on `.env.sample`:

```bash
cp .env.sample .env
```

Edit the `.env` file and replace the placeholder values:

*   `SECRET_KEY`: A strong, random string for Flask session security.
*   `DATABASE_URL`: Your database connection string (e.g., `sqlite:///site.db` for SQLite, or PostgreSQL/MySQL connection string).
*   `BARCODE_API_KEY`: Your API key for the external barcode/QR code generation service.
*   `FLASK_APP`: `main.py`
*   `FLASK_ENV`: `development` (use `production` for deployment)

### 5. Initialize and migrate the database

```bash
flask db init
flask db migrate -m "Initial migration."
flask db upgrade
```

### 6. Seed the database (optional)

To populate your database with sample data:

```bash
flask seed
```

## Running the Application

### Development Server

```bash
flask run
```

The application will be accessible at `http://127.0.0.1:5000`.

### Production Server (using Gunicorn)

For production deployment, you can use Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
```

## Project Structure

```
warehouse_management/
├── instance/                 # Instance folder for local data (e.g., SQLite database)
├── migrations/               # Database migration scripts
├── venv/                     # Python virtual environment
├── static/
│   ├── css/                  # CSS files (e.g., custom styles)
│   ├── js/                   # JavaScript files (e.g., AJAX scripts)
│   └── img/                  # Image assets
├── templates/
│   ├── auth/                 # Authentication related templates (login, register)
│   ├── dashboard/            # Dashboard templates
│   ├── products/             # Product management templates
│   ├── suppliers/            # Supplier management templates
│   ├── stock/                # Stock operation templates
│   ├── errors/               # Error pages (e.g., 404, 500)
│   └── base.html             # Base template for layout
├── warehouse_wms/
│   ├── __init__.py           # Flask application factory, blueprint registration
│   ├── config.py             # Configuration settings
│   ├── extensions.py         # Flask extensions initialization
│   ├── models.py             # SQLAlchemy database models
│   ├── seed.py               # Script to seed database with sample data
│   ├── utils.py              # Utility functions (e.g., barcode generation, helpers)
│   ├── auth/
│   │   ├── __init__.py       # Auth blueprint
│   │   └── routes.py         # Auth routes (login, register, logout)
│   ├── dashboard/
│   │   ├── __init__.py       # Dashboard blueprint
│   │   └── routes.py         # Dashboard routes
│   ├── products/
│   │   ├── __init__.py       # Products blueprint
│   │   └── routes.py         # Product management routes
│   ├── suppliers/
│   │   ├── __init__.py       # Suppliers blueprint
│   │   └── routes.py         # Supplier management routes
│   ├── stock/
│   │   ├── __init__.py       # Stock blueprint
│   │   └── routes.py         # Stock in/out routes, transactions
│   └── api/
│       ├── __init__.py       # API blueprint
│       ├── auth_routes.py    # API authentication routes
│       ├── product_routes.py # API product routes
│       ├── stock_routes.py   # API stock routes
│       └── supplier_routes.py# API supplier routes
├── .env.sample               # Example environment variables
├── .env                      # Environment variables (local)
├── .gitignore                # Git ignore file
├── requirements.txt          # Python dependencies
├── wsgi.py                   # WSGI entry point for production servers
└── main.py                   # Development entry point to run the app
```

## Licensing

[License Information - e.g., MIT, Apache 2.0]
