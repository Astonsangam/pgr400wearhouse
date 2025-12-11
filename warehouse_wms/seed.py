from warehouse_wms.models import User, Supplier, WarehouseLocation, Product
from warehouse_wms.extensions import db, bcrypt
from datetime import datetime, timedelta

def seed_data(app):
    with app.app_context():
        # Clear existing data (optional, for fresh seeding)
        # db.drop_all()
        # db.create_all() # This should be handled by migrations normally

        if User.query.count() == 0:
            print("Seeding Users...")
            hashed_password = bcrypt.generate_password_hash("password").decode('utf-8')
            admin_user = User(username="admin", email="admin@example.com", password=hashed_password, role="Admin")
            staff_user = User(username="staff", email="staff@example.com", password=hashed_password, role="Staff")
            db.session.add_all([admin_user, staff_user])
            db.session.commit()
            print("Users seeded.")

        if Supplier.query.count() == 0:
            print("Seeding Suppliers...")
            suppliers = [
                Supplier(name="Supplier A", contact_person="John Doe", email="john@example.com", phone="111-222-3333", address="123 Main St"),
                Supplier(name="Supplier B", contact_person="Jane Smith", email="jane@example.com", phone="444-555-6666", address="456 Oak Ave")
            ]
            db.session.add_all(suppliers)
            db.session.commit()
            print("Suppliers seeded.")

        if WarehouseLocation.query.count() == 0:
            print("Seeding Warehouse Locations...")
            locations = [
                WarehouseLocation(name="A1-R1-B1", description="Row A, Rack 1, Bin 1"),
                WarehouseLocation(name="A1-R1-B2", description="Row A, Rack 1, Bin 2"),
                WarehouseLocation(name="B2-R3-B5", description="Row B, Rack 3, Bin 5")
            ]
            db.session.add_all(locations)
            db.session.commit()
            print("Locations seeded.")

        if Product.query.count() == 0:
            print("Seeding Products...")
            supplier_a = Supplier.query.filter_by(name="Supplier A").first()
            supplier_b = Supplier.query.filter_by(name="Supplier B").first()
            location1 = WarehouseLocation.query.filter_by(name="A1-R1-B1").first()
            location2 = WarehouseLocation.query.filter_by(name="B2-R3-B5").first()

            products = [
                Product(name="Product X", category="Electronics", sku="PX-001", quantity=50, price=10.99,
                        reorder_threshold=10, expiry_date=datetime.utcnow() + timedelta(days=180),
                        barcode_data="PX001BAR", supplier=supplier_a, location=location1),
                Product(name="Product Y", category="Home Goods", sku="PY-002", quantity=5, price=25.00,
                        reorder_threshold=10, expiry_date=datetime.utcnow() + timedelta(days=90),
                        barcode_data="PY002BAR", supplier=supplier_b, location=location1),
                Product(name="Product Z", category="Electronics", sku="PZ-003", quantity=150, price=5.50,
                        reorder_threshold=50, expiry_date=datetime.utcnow() + timedelta(days=365),
                        barcode_data="PZ003BAR", supplier=supplier_a, location=location2)
            ]
            db.session.add_all(products)
            db.session.commit()
            print("Products seeded.")
        
        print("Database seeding complete.")
