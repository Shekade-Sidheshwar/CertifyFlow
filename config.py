DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "", #your database password
    "database": "automation_certificates"
}

MAIL_CONFIG = {
    "EMAIL": "jspmrscoemca@gmail.com",
    "PASSWORD": ""  # Use Gmail app password
}

# App settings
APP_CONFIG = {
    "MAX_FILE_SIZE": 16 * 1024 * 1024,  # 16MB
    "ALLOWED_EXTENSIONS": {'pdf', 'png', 'jpg', 'jpeg'},
    "UPLOAD_FOLDER": "uploads",
    "CERTIFICATE_FOLDER": "static/certificates"
}
