from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user
import qrcode
import base64
from io import BytesIO

def role_required(role="Admin"):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('You must be logged in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role != role:
                flash(f'You do not have the required "{role}" role to access this page.', 'danger')
                abort(403)  # Forbidden
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return role_required("Admin")(f)

def staff_required(f):
    return role_required("Staff")(f)

def generate_qrcode_base64(data_string):
    """
    Generates a QR code for the given data_string and returns it as a base64 encoded PNG string.
    This can be stored in the database and later rendered in HTML with <img src="data:image/png;base64,..." />
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data_string)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return img_str

