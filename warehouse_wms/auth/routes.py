from flask import render_template, url_for, flash, redirect, request, Blueprint, current_app
from flask_login import login_user, current_user, logout_user, login_required
from warehouse_wms import db
from warehouse_wms.models import User
from warehouse_wms.auth.forms import RegistrationForm, LoginForm
from warehouse_wms.extensions import bcrypt

auth_bp = Blueprint('auth', __name__, template_folder='templates')

@auth_bp.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        current_app.logger.info(f'User {user.username} (ID: {user.id}) registered successfully.')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', title='Register', form=form)

@auth_bp.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash(f'Welcome, {user.username}!', 'success')
            current_app.logger.info(f'User {user.username} (ID: {user.id}) logged in successfully.')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
            current_app.logger.warning(f'Failed login attempt for email: {form.email.data}.')
    return render_template('auth/login.html', title='Login', form=form)

@auth_bp.route("/logout")
@login_required
def logout():
    username = current_user.username
    user_id = current_user.id
    logout_user()
    flash(f'Goodbye, {username}!', 'info')
    current_app.logger.info(f'User {username} (ID: {user_id}) logged out successfully.')
    return redirect(url_for('auth.login'))