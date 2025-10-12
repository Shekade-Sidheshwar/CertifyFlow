# ---------------- IMPORTS ----------------
import os
import uuid
import pandas as pd
import mysql.connector
import re
import threading
import smtplib
import time
import dns.resolver  # ADDED FOR EMAIL VALIDATION
import socket  # ADDED FOR EMAIL VALIDATION
from datetime import datetime
from io import BytesIO
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from concurrent.futures import ThreadPoolExecutor, as_completed

# Flask framework imports
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
from werkzeug.utils import secure_filename

# PDF libraries
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor

# Custom config file
from config import DB_CONFIG, MAIL_CONFIG

# ---------------- FLASK APP SETUP ----------------
app = Flask(__name__)
app.secret_key = "supersecretkey"

# Folder setup
UPLOAD_FOLDER = "uploads"
CERT_FOLDER = "static/certificates"
TEMPLATE_FOLDER = "static/templates"

# Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CERT_FOLDER, exist_ok=True)
os.makedirs(TEMPLATE_FOLDER, exist_ok=True)

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$")

# Global variable to track processing status
processing_status = {
    'is_processing': False,
    'total_students': 0,
    'processed': 0,
    'successful': 0,
    'failed': 0
}

# ---------------- DATABASE ----------------
def get_db():
    """Create and return a new MySQL database connection."""
    return mysql.connector.connect(**DB_CONFIG)

# ---------------- EMAIL VALIDATION FUNCTIONS ----------------
def is_valid_email(email: str) -> bool:
    """
    Comprehensive email validation including:
    - Format validation
    - Domain existence check
    - MX record check
    """
    try:
        email = email.strip().lower()
        
        # Basic format validation
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return False
        
        # Extract domain
        domain = email.split('@')[1]
        
        # Check if domain has MX records
        try:
            mx_records = dns.resolver.resolve(domain, 'MX')
            if not mx_records:
                return False
        except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
            return False
        except Exception:
            # If DNS check fails, proceed with basic validation
            pass
        
        # Additional common email validation
        invalid_domains = ['example.com', 'test.com', 'invalid.com', 'jmail.com']  # Add more as needed
        if domain in invalid_domains:
            return False
            
        return True
        
    except Exception as e:
        print(f"Email validation error for {email}: {e}")
        return False

def validate_email_with_reason(email: str) -> tuple:
    """
    Validate email and return (is_valid: bool, reason: str)
    """
    try:
        email = email.strip().lower()
        
        # Check if empty
        if not email:
            return False, "Email is empty"
        
        # Check format
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            return False, "Invalid email format"
        
        # Extract domain
        domain = email.split('@')[1]
        
        # Check for common fake domains
        fake_domains = ['jmail.com', 'example.com', 'test.com', 'invalid.com', 'fake.com']
        if domain in fake_domains:
            return False, f"Invalid domain: {domain}"
        
        # Check for disposable email domains (you can expand this list)
        disposable_domains = ['tempmail.com', 'throwaway.com', 'guerrillamail.com']
        if domain in disposable_domains:
            return False, f"Disposable email domain: {domain}"
        
        # Check MX records
        try:
            mx_records = dns.resolver.resolve(domain, 'MX', lifetime=5)
            if not mx_records:
                return False, f"Domain {domain} has no mail servers"
        except dns.resolver.NXDOMAIN:
            return False, f"Domain {domain} does not exist"
        except dns.resolver.NoAnswer:
            return False, f"Domain {domain} has no MX records"
        except dns.resolver.NoNameservers:
            return False, f"No nameservers found for domain {domain}"
        except Exception as e:
            # If DNS check fails, we'll still try to send but note it
            print(f"DNS check warning for {email}: {e}")
        
        return True, "Valid email"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"
    
    import re
import dns.resolver
from typing import Tuple

def validate_email_with_reason(email: str) -> Tuple[bool, str]:
    """
    Validate email and return (is_valid: bool, reason: str)
    Enhanced with Gmail-specific validations
    """
    try:
        email = email.strip().lower()
        
        # Check if empty
        if not email:
            return False, "Email is empty"
        
        # Check format with more strict regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return False, "Invalid email format"
        
        # Extract domain and username
        username, domain = email.split('@')
        
        # Gmail-specific validations
        if domain in ['gmail.com', 'googlemail.com']:
            # Check for invalid Gmail formats
            if '..' in username:
                return False, "Invalid Gmail format: consecutive dots not allowed"
            
            # Remove dots for Gmail validation (Gmail ignores dots)
            gmail_user = username.replace('.', '')
            
            # Check username length
            if len(gmail_user) < 6:
                return False, "Gmail username too short (minimum 6 characters)"
            
            if len(gmail_user) > 30:
                return False, "Gmail username too long (maximum 30 characters)"
            
            # Check for invalid characters in Gmail username
            if not re.match(r'^[a-zA-Z0-9]+$', gmail_user):
                return False, "Gmail username contains invalid characters"
            
            # Check for common fake Gmail patterns
            fake_patterns = [
                r'^test', r'^demo', r'^fake', r'^temp', r'^dummy',
                r'admin$', r'root$', r'support$', r'info$'
            ]
            for pattern in fake_patterns:
                if re.match(pattern, gmail_user, re.IGNORECASE):
                    return False, "Suspicious Gmail username pattern"
        
        # Check for common fake domains
        fake_domains = [
            'jmail.com', 'example.com', 'test.com', 'invalid.com', 'fake.com',
            'mailinator.com', '10minutemail.com', 'guerrillamail.com',
            'tempmail.com', 'throwaway.com', 'trashmail.com', 'yopmail.com',
            'disposable.com', 'fakeinbox.com', 'tmpmail.com'
        ]
        if domain in fake_domains:
            return False, f"Invalid/disposable email domain: {domain}"
        
        # Check for educational domains (you can customize this)
        educational_domains = [
            'edu.in', 'ac.in', 'edu', 'ac.uk', 'edu.au', 
            'edu.cn', 'edu.sg', 'edu.my', 'edu.ph'
        ]
        is_educational = any(domain.endswith(edu_domain) for edu_domain in educational_domains)
        
        # Common business domains that should work
        common_domains = [
            'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 
            'icloud.com', 'aol.com', 'protonmail.com', 'zoho.com'
        ]
        
        # If it's not a common domain and not educational, do MX check
        if domain not in common_domains and not is_educational:
            try:
                mx_records = dns.resolver.resolve(domain, 'MX', lifetime=5)
                if not mx_records:
                    return False, f"Domain {domain} has no mail servers"
                
                # Check if we can connect to the mail server
                mx_record = str(mx_records[0].exchange)
                if mx_record.endswith('.google.com'):
                    # It's a Google Workspace domain
                    pass
                    
            except dns.resolver.NXDOMAIN:
                return False, f"Domain {domain} does not exist"
            except dns.resolver.NoAnswer:
                return False, f"Domain {domain} has no MX records"
            except dns.resolver.NoNameservers:
                return False, f"No nameservers found for domain {domain}"
            except dns.resolver.Timeout:
                return False, f"DNS lookup timeout for domain {domain}"
            except Exception as e:
                print(f"DNS check warning for {email}: {e}")
                # We'll still try to send but note the DNS issue
        
        return True, "Valid email"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"


def validate_email_for_sending(email: str) -> Tuple[bool, str]:
    """
    Special validation for email sending with stricter rules
    Returns False for Gmail if it doesn't meet specific criteria
    """
    is_valid, reason = validate_email_with_reason(email)
    
    if not is_valid:
        return False, reason
    
    domain = email.split('@')[1].lower()
    
    # Additional Gmail restrictions for sending
    if domain in ['gmail.com', 'googlemail.com']:
        username = email.split('@')[0]
        
        # Strict Gmail validation for sending
        gmail_user = username.replace('.', '')
        
        # Block very short Gmail addresses (often fake)
        if len(gmail_user) < 8:
            return False, "Gmail address too short for reliable delivery"
        
        # Block sequential patterns (123, abc, etc.)
        sequential_patterns = [
            r'^123456', r'^abcdef', r'^qwerty', r'^password',
            r'^admin', r'^test', r'^demo', r'^temp'
        ]
        for pattern in sequential_patterns:
            if re.match(pattern, gmail_user, re.IGNORECASE):
                return False, "Suspicious Gmail pattern detected"
        
        # Block numeric-only Gmail usernames (often fake)
        if gmail_user.isdigit():
            return False, "Numeric-only Gmail usernames are often invalid"
    
    return True, "Valid email for sending"


# Integration with your existing email sending function
def send_certificate_email(student_email: str, certificate_data: dict) -> Tuple[bool, str]:
    """
    Send certificate email with enhanced validation
    """
    # Validate email before sending
    is_valid, reason = validate_email_for_sending(student_email)
    
    if not is_valid:
        return False, f"Email validation failed: {reason}"
    
    try:
        # Your existing email sending logic here
        # This is where you'd integrate with your current email sending code
        
        # Example:
        # msg = MIMEMultipart()
        # msg['From'] = your_email
        # msg['To'] = student_email
        # msg['Subject'] = "Your Certificate"
        # 
        # server = smtplib.SMTP('smtp.gmail.com', 587)
        # server.starttls()
        # server.login(your_email, your_password)
        # text = msg.as_string()
        # server.sendmail(your_email, student_email, text)
        # server.quit()
        
        # For now, return success
        return True, "Certificate email sent successfully"
        
    except Exception as e:
        return False, f"Failed to send email: {str(e)}"


# Batch validation function
def validate_student_emails(students_data: list) -> dict:
    """
    Validate multiple student emails and return results
    """
    results = {
        'valid': [],
        'invalid': [],
        'total': len(students_data)
    }
    
    for student in students_data:
        email = student.get('email', '')
        is_valid, reason = validate_email_for_sending(email)
        
        student_data = {
            'name': student.get('name', ''),
            'email': email,
            'is_valid': is_valid,
            'reason': reason
        }
        
        if is_valid:
            results['valid'].append(student_data)
        else:
            results['invalid'].append(student_data)
    
    return results


# Usage examples in your Flask routes
@app.route("/validate-email", methods=["POST"])
def validate_email_route():
    """API endpoint to validate email"""
    data = request.get_json()
    email = data.get('email', '')
    
    is_valid, reason = validate_email_for_sending(email)
    
    return jsonify({
        'email': email,
        'is_valid': is_valid,
        'reason': reason
    })


@app.route("/bulk-validate", methods=["POST"])
def bulk_validate_route():
    """API endpoint for bulk email validation"""
    students_data = request.get_json()
    
    if not students_data or not isinstance(students_data, list):
        return jsonify({'error': 'Invalid data format'}), 400
    
    results = validate_student_emails(students_data)
    
    return jsonify(results)


# Integration with your existing student processing
def process_student_certificate(student_data: dict) -> dict:
    """
    Process student certificate with email validation
    """
    email = student_data.get('email', '')
    
    # Validate email
    is_valid, reason = validate_email_for_sending(email)
    
    if not is_valid:
        return {
            'success': False,
            'error': f'Invalid email: {reason}',
            'student': student_data
        }
    
    try:
        # Your existing certificate generation logic
        certificate_id = generate_certificate(student_data)
        
        # Send email
        email_sent, email_message = send_certificate_email(email, {
            'certificate_id': certificate_id,
            'student_name': student_data.get('name', '')
        })
        
        return {
            'success': True,
            'certificate_id': certificate_id,
            'email_sent': email_sent,
            'email_message': email_message,
            'student': student_data
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'student': student_data
        }

# ---------------- HELPERS ----------------
def update_student_status(cursor, db, student_id=None, certificate_id=None, status=None, reason=None):
    """
    Update a student's status in the database with detailed reason.
    """
    try:
        if student_id:
            cursor.execute("""
                UPDATE students
                SET status=%s, reason=%s, sent_at=CASE WHEN %s='Sent' THEN NOW() ELSE sent_at END
                WHERE id=%s
            """, (status, reason, status, student_id))
        elif certificate_id:
            cursor.execute("""
                UPDATE students
                SET status=%s, reason=%s, sent_at=CASE WHEN %s='Sent' THEN NOW() ELSE sent_at END
                WHERE certificate_id=%s
            """, (status, reason, status, certificate_id))
        db.commit()
        return True
    except Exception as e:
        print("Warning: Failed to update student status:", e)
        db.rollback()
        return False

# ---------------- EMAIL FUNCTIONALITY ----------------
def send_gmail_api(to_email, subject, body, pdf_path=None):
    """
    Send email using SMTP with Gmail.
    Returns (success: bool, error_message: str)
    """
    try:
        # Email configuration
        smtp_server = "smtp.gmail.com"
        port = 587
        sender_email = MAIL_CONFIG["EMAIL"]
        password = MAIL_CONFIG["PASSWORD"]
        
        if not password:
            return False, "Email password not configured in config.py"
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add body to email
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach PDF if provided
        if pdf_path and os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                attach = MIMEApplication(f.read(), _subtype="pdf")
                attach.add_header('Content-Disposition', 'attachment', 
                                filename=os.path.basename(pdf_path))
                msg.attach(attach)
        
        # Send email
        server = smtplib.SMTP(smtp_server, port)
        server.starttls()
        server.login(sender_email, password)
        text = msg.as_string()
        server.sendmail(sender_email, to_email, text)
        server.quit()
        
        return True, None
        
    except Exception as e:
        return False, str(e)

# ---------------- ROUTES ----------------

# ---------------- ADMIN LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin WHERE email=%s AND password=%s", (email, password))
        admin = cursor.fetchone()
        db.close()
        if admin:
            session["admin"] = email
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "danger")
    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    """Logout admin and clear session."""
    session.pop("admin", None)
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("login"))

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Total students
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total_result = cursor.fetchone()
    total = total_result['total'] if total_result else 0
    
    # Sent certificates
    cursor.execute("SELECT COUNT(*) as sent FROM students WHERE LOWER(status) LIKE 'sent%'")
    sent_result = cursor.fetchone()
    sent = sent_result['sent'] if sent_result else 0
    
    # Not sent certificates
    cursor.execute("""
        SELECT COUNT(*) as not_sent FROM students
        WHERE status IS NULL
          OR LOWER(status) LIKE '%not sent%'
          OR LOWER(status) LIKE 'failed - mail not sent%'
          OR LOWER(COALESCE(status, '')) = 'not sent'
    """)
    not_sent_result = cursor.fetchone()
    not_sent = not_sent_result['not_sent'] if not_sent_result else 0
    
    # Grade distribution
    cursor.execute("""
        SELECT grade, COUNT(*) as grade_count 
        FROM students 
        WHERE grade IS NOT NULL 
        GROUP BY grade 
        ORDER BY COUNT(*) DESC
    """)
    grade_distribution = cursor.fetchall()
    
    db.close()
    
    return render_template("dashboard.html", 
                         total=total, 
                         sent=sent, 
                         not_sent=not_sent,
                         grade_distribution=grade_distribution)

# ---------------- TEMPLATE MANAGEMENT ----------------
@app.route("/template", methods=["GET", "POST"])
def manage_template():
    if "admin" not in session:
        return redirect(url_for("login"))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM certificate_template LIMIT 1")
    template = cursor.fetchone()
    
    if request.method == "POST":
        if template:
            flash("A template already exists. Delete it first.", "danger")
            return redirect(url_for("manage_template"))
        
        file = request.files["template_file"]
        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(TEMPLATE_FOLDER, filename)
            file.save(filepath)
            
            cursor.execute("INSERT INTO certificate_template (file_name, file_path) VALUES (%s, %s)",
                         (filename, filepath))
            db.commit()
            flash("Template uploaded successfully!", "success")
            return redirect(url_for("manage_template"))
    
    db.close()
    return render_template("template.html", template=template)

@app.route("/template/delete/<int:id>", methods=["POST"])
def delete_template(id):
    if "admin" not in session:
        return redirect(url_for("login"))
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT file_path FROM certificate_template WHERE id=%s", (id,))
    template = cursor.fetchone()
    if template and os.path.exists(template[0]):
        os.remove(template[0])
    cursor.execute("DELETE FROM certificate_template WHERE id=%s", (id,))
    db.commit()
    db.close()
    flash("Template deleted successfully!", "success")
    return redirect(url_for("manage_template"))

@app.route("/preview-certificate")
def preview_certificate():
    """Preview certificate with sample data"""
    if "admin" not in session:
        return redirect(url_for("login"))
        
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT file_path FROM certificate_template LIMIT 1")
    template = cursor.fetchone()
    db.close()
    
    if not template:
        flash("No template found. Please upload a template first.", "danger")
        return redirect(url_for("manage_template"))
    
    # Generate preview certificate
    sample_name = "Shekade Sidheshwar Rajendra"
    sample_grade = "A+" 
    sample_cert_id = "MC202560"
    output_path = os.path.join(CERT_FOLDER, "preview_certificate.pdf")
    
    generate_certificate(template["file_path"], sample_name, sample_grade, sample_cert_id, output_path)
    
    return send_file(output_path, as_attachment=False)

# ---------------- UPLOAD EXCEL ----------------
@app.route("/upload-excel", methods=["GET", "POST"])
def upload_excel():
    if "admin" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":
        file = request.files["excel_file"]
        if file and file.filename:
            # Validate file type
            if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
                flash("Please upload a valid Excel file (.xlsx, .xls, .csv)", "danger")
                return redirect(url_for("upload_excel"))
            
            filepath = os.path.join(UPLOAD_FOLDER, secure_filename(file.filename))
            file.save(filepath)
            
            db = get_db()
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT file_path FROM certificate_template LIMIT 1")
            template = cursor.fetchone()
            db.close()
            
            if not template:
                flash("Please upload a certificate template first.", "danger")
                return redirect(url_for("upload_excel"))
            
            template_path = template["file_path"]
            
            # Start processing in background
            threading.Thread(target=process_excel_background, args=(filepath, template_path), daemon=True).start()
            
            flash("Excel uploaded successfully! Processing started in background. You can check progress on the Students page.", "success")
            return redirect(url_for("students_all"))  # Redirect to students page
            
        else:
            flash("Please select a file to upload.", "warning")
            return redirect(url_for("upload_excel"))
    
    return render_template("upload_excel.html")

def process_excel_background(filepath, template_path):
    """Process Excel file in background using existing grades and certificate numbers"""
    global processing_status
    
    try:
        df = pd.read_excel(filepath)
        df.columns = [col.strip().capitalize() for col in df.columns]
        
        # Updated required columns - now including Grade and Certificate_id
        required_cols = {"Name", "Email", "Grade", "Certificate_id"}
        
        if not required_cols.issubset(df.columns):
            print("Excel missing required columns. Need: Name, Email, Grade, Certificate_id")
            processing_status['is_processing'] = False
            return
        
        students_data = []
        for _, row in df.iterrows():
            name = str(row["Name"]).strip()
            email = str(row["Email"]).strip().lower()
            
            # try:
            #     percentage = float(row["Percentage"])
            # except:
            #     percentage = 0
            
            # Get grade from Excel (not calculate it)
            grade = str(row["Grade"]).strip().upper()
            
            # Get certificate ID from Excel (not generate it)
            cert_id = str(row["Certificate_id"]).strip()
            
            students_data.append((name, email, grade, cert_id))
        
        # Update processing status
        processing_status.update({
            'is_processing': True,
            'total_students': len(students_data),
            'processed': 0,
            'successful': 0,
            'failed': 0
        })
        
        print(f"🎯 Starting to process {len(students_data)} students...")
        
        # Process students
        for student_data in students_data:
            success, reason = process_single_student_enhanced(student_data, template_path)
            processing_status['processed'] += 1
            if success:
                processing_status['successful'] += 1
                print(f"✅ Success: {student_data[0]} - {student_data[1]}")
            else:
                processing_status['failed'] += 1
                print(f"❌ Failed: {student_data[0]} - {student_data[1]} - Reason: {reason}")
            
            print(f"📊 Progress: {processing_status['processed']}/{processing_status['total_students']} - Successful: {processing_status['successful']}, Failed: {processing_status['failed']}")
            
            # Small delay to avoid overwhelming the system
            time.sleep(1)
        
        print(f"✅ Excel processing completed. Successful: {processing_status['successful']}, Failed: {processing_status['failed']}")
        
    except Exception as e:
        print(f"❌ Error processing Excel: {e}")
        import traceback
        traceback.print_exc()
    finally:
        processing_status['is_processing'] = False
        

def process_single_student_enhanced(student_data, template_path):
    """Process a single student record using existing grades and certificate numbers"""
    # CHANGED: Now expects only 4 parameters (name, email, grade, cert_id) instead of 5
    name, email, grade, cert_id = student_data
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    try:
        # Validate email first with comprehensive check
        is_valid, validation_reason = validate_email_with_reason(email)
        
        if not is_valid:
            # Insert student with invalid email status - REMOVED PERCENTAGE
            cursor.execute("""
                INSERT INTO students (name, email, grade, certificate_id, status, reason)
                VALUES (%s,%s,%s,%s,%s,%s)
            """, (name, email, grade, cert_id, "Not Sent", f"Invalid Email: {validation_reason}"))
            db.commit()
            db.close()
            return False, f"Invalid email: {validation_reason}"
        
        # Use the certificate ID from Excel (no generation needed)
        # If certificate ID is empty in Excel, set to None
        if not cert_id or str(cert_id).lower() in ['', 'nan', 'none']:
            cert_id = None
        
        # Insert student into DB with initial status - REMOVED PERCENTAGE
        cursor.execute("""
            INSERT INTO students (name, email, grade, certificate_id, status, reason)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (name, email, grade, cert_id, "Processing", "Email validated, preparing to send"))
        db.commit()
        student_id = cursor.lastrowid
        
        # If student failed (F) or no certificate ID
        if grade == "F" or not cert_id:
            # Using the formal email template for failed students
            body = f"""Dear {name},

Greetings from JSPM's Rajarshi Shahu College of Engineering.

We are writing to inform you about your result for the Bridge Course Program conducted from 25th August 2025 to 5th September 2025.

Your Result: Grade {grade}

Unfortunately, you did not meet the passing criteria for the Certificate of Achievement. Please contact the department for information about reattempting the exam.

We wish you continued success in your academic journey.

Best Regards,

Dr. Rinku Dulloo
Head, Dept. of Computer Applications
JSPM's Rajarshi Shahu College of Engineering, Pune.
"""
            success, error = send_gmail_api(email, "Certificate of Achievement -- Bridge Course Program (A.Y. 2025-26)", body)
            
            status = "Failed - Mail Sent" if success else "Failed - Mail Not Sent"
            reason = None if success else f"Email sending failed: {error}"
            
            update_student_status(cursor, db, student_id=student_id, status=status, reason=reason)
            db.close()
            return success, reason
        
        # Generate certificate PDF with student name as filename
        # Clean the name to remove any invalid filename characters
        clean_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        clean_name = clean_name.replace(' ', '_')  # Replace spaces with underscores
        output_path = os.path.join(CERT_FOLDER, f"{clean_name}_Certificate.pdf")
        
        generate_certificate(template_path, name, grade, cert_id, output_path)
        
        # Send certificate via email using the formal email template
        body = f"""Dear {name},

Greetings from JSPM's Rajarshi Shahu College of Engineering.

We are pleased to inform you that the Certificate of Achievement for the Bridge Course Program conducted from 25th August 2025 to 5th September 2025 has been issued.

Please find your certificate attached with this email.

We once again congratulate you on successfully completing the program and wish you continued success in your academic journey.

Best Regards,

Dr. Rinku Dulloo
Head, Dept. of Computer Applications
JSPM's Rajarshi Shahu College of Engineering, Pune.
"""
        success, error = send_gmail_api(email, "Certificate of Achievement -- Bridge Course Program (A.Y. 2025-26)", body, pdf_path=output_path)
        
        status = "Sent" if success else "Not Sent"
        reason = None if success else f"Email sending failed: {error}"
        
        update_student_status(cursor, db, certificate_id=cert_id, status=status, reason=reason)
        db.close()
        return success, reason
        
    except Exception as e:
        print(f"❌ Error processing student {name}: {e}")
        # Update status with error
        try:
            update_student_status(cursor, db, student_id=student_id if 'student_id' in locals() else None, 
                                status="Not Sent", reason=f"Processing error: {str(e)}")
        except:
            pass
        db.close()
        return False, f"Processing error: {str(e)}"
    
    

@app.route("/processing-status")
def get_processing_status():
    """API endpoint to get current processing status"""
    return jsonify(processing_status)

# ---------------- STUDENT MANAGEMENT ----------------
@app.route("/students")
def students_all():
    """Show all students"""
    return redirect(url_for("students_filtered", filter='all'))

@app.route("/students/<string:filter>")
def students_filtered(filter):
    """Show students with filter"""
    if "admin" not in session:
        return redirect(url_for("login"))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    filter_lower = filter.lower()
    
    if filter_lower == "sent":
        cursor.execute("SELECT * FROM students WHERE LOWER(status) LIKE 'sent%' ORDER BY sent_at DESC")
        page_title = "Sent Certificates"
    elif filter_lower == "not_sent":
        cursor.execute("""
            SELECT * FROM students 
            WHERE status IS NULL 
               OR LOWER(status) LIKE '%not sent%' 
               OR LOWER(status) LIKE 'failed%'
               OR LOWER(COALESCE(status, '')) = 'not sent'
            ORDER BY name
        """)
        page_title = "Pending Certificates"
    else:
        cursor.execute("SELECT * FROM students ORDER BY name")
        page_title = "All Students"
        filter_lower = 'all'
    
    students = cursor.fetchall()
    db.close()
    
    return render_template("status.html", 
                         students=students, 
                         current_filter=filter_lower,
                         page_title=page_title)



@app.route("/send-certificate/<int:id>")
def send_certificate(id):
    if "admin" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()

    if not student:
        flash("Student not found.", "danger")
        db.close()
        return redirect(url_for("students_all"))

    # Validate email before sending
    is_valid, validation_reason = validate_email_with_reason(student["email"])
    if not is_valid:
        flash(f"Cannot send to {student['email']}: {validation_reason}", "danger")
        update_student_status(cursor, db, student_id=id, status="Not Sent", reason=f"Invalid Email: {validation_reason}")
        db.close()
        return redirect(url_for("students_all"))

    # If grade is F or no certificate ID, send failure email
    if student["grade"].upper() == "F" or not student["certificate_id"]:
        # REMOVED PERCENTAGE FROM EMAIL BODY
        body = f"""Dear {student['name']},

Your Bridge Course Result:
Grade: {student['grade']}

Unfortunately, you did not meet the passing criteria. Please reattempt the exam.

Best regards,
Certificate Automation System
"""
        success, error = send_gmail_api(student["email"], "Bridge Course Result - Action Required", body)
        
        if success:
            update_student_status(cursor, db, student_id=id, status="Failed - Mail Sent", reason=None)
            flash(f"Failure notification sent to {student['email']}", "success")
        else:
            update_student_status(cursor, db, student_id=id, status="Failed - Mail Not Sent", reason=error)
            flash(f"Failed to send notification to {student['email']}: {error}", "danger")
        
        db.close()
        return redirect(url_for("students_all"))

    # Generate certificate if not exists
    cert_id = student["certificate_id"]
    output_path = os.path.join(CERT_FOLDER, f"{cert_id}.pdf")
    cursor.execute("SELECT file_path FROM certificate_template LIMIT 1")
    template = cursor.fetchone()
    template_path = template["file_path"] if template else None

    if not os.path.exists(output_path) and template_path:
        generate_certificate(template_path, student["name"], student["grade"], cert_id, output_path)

    # Send email - REMOVED PERCENTAGE FROM EMAIL BODY
    body = f"""Dear {student['name']},

Congratulations on successfully completing the Bridge Course!

Your Grade: {student['grade']}

Your certificate is attached with this email. Please keep it for your records.

Certificate ID: {cert_id}

Best regards,
Certificate Automation System
"""
    success, error = send_gmail_api(student["email"], "Bridge Course Certificate - Congratulations!", body, pdf_path=output_path)
    
    if success:
        update_student_status(cursor, db, certificate_id=cert_id, status="Sent", reason=None)
        flash(f"Certificate sent successfully to {student['email']}", "success")
    else:
        update_student_status(cursor, db, certificate_id=cert_id, status="Not Sent", reason=error)
        flash(f"Failed to send certificate to {student['email']}: {error}", "danger")
    
    db.close()
    
    # Redirect back to the same filter page
    current_filter = request.args.get('filter', 'all')
    return redirect(url_for("students_filtered", filter=current_filter))


# ---------------- PROCESSING STATUS API ----------------
@app.route("/api/processing-status")
def api_processing_status():
    """API endpoint to get current processing status for AJAX requests"""
    return jsonify(processing_status)

# ---------------- VERIFICATION SYSTEM ----------------
@app.route("/verify")
def verify_certificate():
    """Public certificate verification page"""
    return render_template("verification.html")



@app.route("/verify-certificate", methods=["POST"])
def verify_certificate_api():
    try:
        # Get and clean certificate ID
        certificate_id = request.form.get("certificate_id", "").strip().upper()
        
        # Remove any spaces and non-alphanumeric characters, keep only A-Z and 0-9
        certificate_id = re.sub(r'[^A-Z0-9]', '', certificate_id)
        
        print(f"🔍 Verification attempt for: '{certificate_id}'")
        
        if not certificate_id:
            return render_template("verify_result.html", error="Please enter a certificate ID")
        
        # Validate it's an 8-character alphanumeric code
        if len(certificate_id) != 8:
            return render_template("verify_result.html", 
                                 error="Certificate ID must be exactly 8 characters (letters and numbers)")
        
        if not re.match(r'^[A-Z0-9]{8}$', certificate_id):
            return render_template("verify_result.html", 
                                 error="Invalid certificate ID format. Must be 8 characters (A-Z, 0-9)")
        
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        # Exact match for 8-character certificate IDs - REMOVED PERCENTAGE FROM SELECT
        cursor.execute("""
            SELECT name, email, grade, certificate_id, status, sent_at
            FROM students 
            WHERE certificate_id = %s AND LENGTH(certificate_id) = 8
        """, (certificate_id,))
        
        certificate = cursor.fetchone()
        db.close()
        
        if certificate:
            print(f"✅ Certificate FOUND: {certificate['name']} - {certificate['certificate_id']}")
            return render_template("verify_result.html", 
                                 certificate=certificate, 
                                 certificate_id=certificate_id)
        else:
            print(f"❌ Certificate NOT FOUND: '{certificate_id}'")
            
            # Debug: Show what certificates are available
            db = get_db()
            cursor = db.cursor(dictionary=True)
            cursor.execute("""
                SELECT certificate_id, name 
                FROM students 
                WHERE certificate_id IS NOT NULL AND LENGTH(certificate_id) = 8
                ORDER BY certificate_id
            """)
            available_certs = cursor.fetchall()
            db.close()
            
            available_ids = [cert['certificate_id'] for cert in available_certs]
            print(f"📋 Available certificates: {available_ids}")
            
            error_msg = f"Certificate ID '{certificate_id}' not found."
            if available_ids:
                error_msg += f" Try one of these: {', '.join(available_ids[:5])}"
            
            return render_template("verify_result.html", error=error_msg)
                                 
    except Exception as e:
        print(f"🚨 Verification error: {e}")
        import traceback
        traceback.print_exc()
        return render_template("verify_result.html", 
                             error="System error during verification. Please try again.")

# ---------------- REPORTS & ANALYTICS ----------------
@app.route("/reports")
def reports():
    if "admin" not in session:
        return redirect(url_for("login"))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Get total students count for percentage calculations
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total_result = cursor.fetchone()
    total_students = total_result['total'] if total_result else 0
    
    # Grade distribution
    cursor.execute("""
        SELECT grade, COUNT(*) as grade_count 
        FROM students 
        WHERE grade IS NOT NULL 
        GROUP BY grade 
        ORDER BY 
            CASE grade
                WHEN 'A+' THEN 1
                WHEN 'A' THEN 2
                WHEN 'B' THEN 3
                WHEN 'C' THEN 4
                WHEN 'D' THEN 5
                WHEN 'F' THEN 6
                ELSE 7
            END
    """)
    grade_distribution = cursor.fetchall()
    
    # Status distribution
    cursor.execute("""
        SELECT 
            CASE 
                WHEN LOWER(status) LIKE 'sent%' THEN 'Sent'
                WHEN LOWER(status) LIKE 'failed%' THEN 'Failed'
                ELSE 'Not Sent'
            END as status_group,
            COUNT(*) as status_count
        FROM students
        GROUP BY status_group
    """)
    status_distribution = cursor.fetchall()
    
    # Recent activity
    cursor.execute("""
        SELECT name, grade, status, sent_at
        FROM students
        ORDER BY COALESCE(sent_at, created_at) DESC
        LIMIT 10
    """)
    recent_activity = cursor.fetchall()
    
    db.close()
    
    return render_template("reports.html",
                         grade_distribution=grade_distribution,
                         status_distribution=status_distribution,
                         recent_activity=recent_activity,
                         total_students=total_students)



def generate_certificate(template_path, student_name, student_grade, cert_id, output_path):
    if student_grade.upper() == "F":
        return
        
    packet = BytesIO()
    c = canvas.Canvas(packet, pagesize=landscape(A4))
    
    c.setFont("Helvetica-Bold", 25)
    c.setFillColor(HexColor("#2C3E50"))
    c.drawCentredString(530, 310, student_name)   # (center X, Y just below)

    
    # Grade - In the blank space where "______" is located
    c.setFont("Helvetica", 13)
    c.setFillColor(HexColor("#000000"))
    c.drawString(461, 238, student_grade)   # X where the blank is, Y aligned

    
    # Certificate ID - Bottom right corner
    c.setFont("Helvetica", 10)
    c.setFillColor(HexColor("#2C3E50"))
    c.drawRightString(817, 34, cert_id)   # near bottom-right

    
    c.save()
    packet.seek(0)
    new_pdf = PdfReader(packet)
    
    try:
        existing_pdf = PdfReader(template_path)
        output = PdfWriter()
        page = existing_pdf.pages[0]
        page.merge_page(new_pdf.pages[0])
        output.add_page(page)
        
        with open(output_path, "wb") as f:
            output.write(f)
    except Exception as e:
        print(f"Error generating certificate: {e}")

# ---------------- EMAIL TESTING ROUTE ----------------
@app.route("/test-email/<email>")
def test_email_validation(email):
    """Test email validation for a specific email"""
    if "admin" not in session:
        return redirect(url_for("login"))
        
    is_valid, reason = validate_email_with_reason(email)
    return jsonify({
        'email': email,
        'is_valid': is_valid,
        'reason': reason
    })


# ---------------- RUN FLASK ----------------
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)