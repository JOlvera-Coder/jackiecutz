import os
from datetime import timedelta
from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()


def _bootstrap_admins():
    from sqlalchemy import func
    from werkzeug.security import generate_password_hash
    from app.models import User

    admins = [
        (
            os.getenv('ADMIN_USERNAME'),
            os.getenv('ADMIN_EMAIL'),
            os.getenv('ADMIN_PASSWORD'),
        ),
        (
            os.getenv('ADMIN_USERNAME_2'),
            os.getenv('ADMIN_EMAIL_2'),
            os.getenv('ADMIN_PASSWORD_2') or os.getenv('ADMIN_PASSWORD'),
        ),
    ]

    changed = False
    for username, email, password in admins:
        clean_username = (username or '').strip()
        clean_email = (email or '').strip()
        if not clean_username:
            continue

        user = User.query.filter(
            func.lower(User.username) == clean_username.lower()
        ).first()

        if not user:
            user = User(
                username=clean_username,
                email=clean_email or f'{clean_username.lower()}@jackiecutz.local',
                password_hash=generate_password_hash(password or 'ChangeMe123!'),
                is_admin=True,
                is_stylist=True,
            )
            db.session.add(user)
            changed = True
        else:
            if not getattr(user, 'is_admin', False):
                user.is_admin = True
                changed = True
            if clean_email and not user.email:
                user.email = clean_email
                changed = True

    if changed:
        db.session.commit()


def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    flask_app.config.setdefault('REMEMBER_COOKIE_DURATION', timedelta(days=30))

    # Mail Configuration
    flask_app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    flask_app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    flask_app.config['MAIL_USE_TLS'] = True
    flask_app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    flask_app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    flask_app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_USERNAME')

    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    mail.init_app(flask_app)
    login_manager.login_view = 'main.login'

    # Register Flask-Login user_loader
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.routes import main_bp
    flask_app.register_blueprint(main_bp)

    @flask_app.route('/.well-known/assetlinks.json')
    def asset_links():
        return send_from_directory(
            os.path.join(flask_app.root_path, 'static', '.well-known'),
            'assetlinks.json',
            mimetype='application/json'
        )

    with flask_app.app_context():
        try:
            db.create_all()
            _bootstrap_admins()
        except Exception as exc:
            db.session.rollback()
            print(f"Startup DB bootstrap note: {exc}")

    return flask_app