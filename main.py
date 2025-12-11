from dotenv import load_dotenv
import os
import click

# Load environment variables from .env file
load_dotenv()

from warehouse_wms import create_app, db
from warehouse_wms.seed import seed_data

app = create_app()

@app.cli.command("seed")
@click.option('--drop-first', is_flag=True, help='Drop existing tables before seeding.')
def seed(drop_first):
    """Seed the database with initial data."""
    if drop_first:
        click.echo("Dropping all tables...")
        db.drop_all()
        click.echo("Creating all tables...")
        db.create_all()
    click.echo("Seeding database...")
    seed_data(app)
    click.echo("Database seeded!")

if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_ENV') == 'development')