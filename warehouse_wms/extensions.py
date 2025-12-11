from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()
csrf = CSRFProtect()

@login_manager.user_loader
def load_user(user_id):
    from warehouse_wms.models import User
    return User.query.get(int(user_id))

login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
