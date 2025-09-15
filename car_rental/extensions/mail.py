try:
    from flask_mail import Mail
except ImportError:
    raise ImportError("Flask-Mail is not installed. Please install it with 'pip install flask-mail' in your active virtual environment.")

mail = Mail()
