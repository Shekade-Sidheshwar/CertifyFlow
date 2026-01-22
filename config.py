import os

# Database configuration - uses environment variables with sensible defaults
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", 3306)),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "automation_certificates")
}

# Mail configuration - uses environment variables
MAIL_CONFIG = {
    "EMAIL": os.environ.get("MAIL_EMAIL", ""),
    "PASSWORD": os.environ.get("MAIL_PASSWORD", "")
}

# Gmail configuration for email_service.py compatibility
GMAIL_CONFIG = {
    "SENDER_EMAIL": os.environ.get("MAIL_EMAIL", ""),
    "SENDER_PASSWORD": os.environ.get("MAIL_PASSWORD", "")
}

# App settings
APP_CONFIG = {
    "MAX_FILE_SIZE": 16 * 1024 * 1024,  # 16MB
    "ALLOWED_EXTENSIONS": {'pdf', 'png', 'jpg', 'jpeg'},
    "UPLOAD_FOLDER": "uploads",
    "CERTIFICATE_FOLDER": "static/certificates"
}