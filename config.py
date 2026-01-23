DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "" #your database password,
    "database": "automation_certificates"
}

MAIL_CONFIG = {
    "EMAIL": "test@gmail.com"#your email to send the gmail ,
    "PASSWORD": ""  # Use Gmail app password
}




# App settings
APP_CONFIG = {
    "MAX_FILE_SIZE": 16 * 1024 * 1024,  # 16MB
    "ALLOWED_EXTENSIONS": {'pdf', 'png', 'jpg', 'jpeg'},
    "UPLOAD_FOLDER": "uploads",
    "CERTIFICATE_FOLDER": "static/certificates"
}
