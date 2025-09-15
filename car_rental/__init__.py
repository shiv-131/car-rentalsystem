from flask import Flask
from .routes import main
from .extensions.mail import mail
import os

def create_app():
    app = Flask(__name__)
    app.secret_key = "your_secret_key"
    # Load mail config
    app.config.from_pyfile(os.path.join(os.path.dirname(__file__), 'mail_config.py'))
    mail.init_app(app)
    app.register_blueprint(main)
    return app
