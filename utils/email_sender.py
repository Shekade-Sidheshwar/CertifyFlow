import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from config import MAIL_CONFIG

class EmailSender:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.port = 587
        self.sender_email = MAIL_CONFIG["EMAIL"]
        self.password = MAIL_CONFIG["PASSWORD"]
    
    def send_email(self, to_email, subject, body, attachment_path=None):
        """
        Send email with optional attachment
        Returns (success: bool, error_message: str)
        """
        try:
            if not self.password:
                return False, "Email password not configured"
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MIMEText(body, 'plain'))
            
            # Add attachment if provided
            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, "rb") as f:
                    attach = MIMEApplication(f.read(), _subtype="pdf")
                    attach.add_header('Content-Disposition', 'attachment', 
                                    filename=os.path.basename(attachment_path))
                    msg.attach(attach)
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.port)
            server.starttls()
            server.login(self.sender_email, self.password)
            text = msg.as_string()
            server.sendmail(self.sender_email, to_email, text)
            server.quit()
            
            return True, None
            
        except Exception as e:
            return False, str(e)
    
    def validate_student_data(self, student_name, grade, cert_id):
        """
        Validate student data before sending email
        Returns (is_valid: bool, error_message: str)
        """
        # Check if certificate ID is missing or invalid
        if not cert_id or str(cert_id).strip().upper() in ['', 'NAN', 'NONE', 'NULL']:
            return False, f"Student {student_name} does not have a valid certificate ID. Email not sent."
        
        # Check if grade is F (failed)
        if grade.upper() == "F":
            return False, f"Student {student_name} has grade F. No certificate to send."
        
        # Check if certificate ID is proper format (8 characters alphanumeric)
        cert_id_clean = str(cert_id).strip().upper()
        if len(cert_id_clean) != 8 or not cert_id_clean.isalnum():
            return False, f"Student {student_name} has invalid certificate ID format: {cert_id}. Must be 8-character alphanumeric."
        
        return True, "Valid student data"
    
    def send_certificate_email(self, to_email, student_name, grade, cert_id, attachment_path=None):
        """Send certificate email with validation"""
        # Validate student data first
        is_valid, validation_error = self.validate_student_data(student_name, grade, cert_id)
        if not is_valid:
            return False, validation_error
        
        # If validation passed, send the success email
        subject = "Bridge Course Certificate - Congratulations!"
        body = f"""Dear {student_name},

Congratulations on successfully completing the Bridge Course!

Your Results:
Grade: {grade}

Your certificate is attached with this email. Please keep it for your records.

Certificate ID: {cert_id}

Best regards,
Certificate Automation System
"""
        
        return self.send_email(to_email, subject, body, attachment_path)
    
    def send_failure_notification(self, to_email, student_name, percentage, grade):
        """Send failure notification email for students without certificates"""
        subject = "Bridge Course Result - Action Required"
        body = f"""Dear {student_name},

Your Bridge Course Result:
Grade: {grade}

Unfortunately, you did not meet the passing criteria. Please reattempt the exam.

Best regards,
Certificate Automation System
"""
        
        return self.send_email(to_email, subject, body)
    
    def send_success_notification(self, to_email, student_name, grade, cert_id, attachment_path=None):
        """Send success notification with certificate after validation"""
        # Validate student data first
        is_valid, validation_error = self.validate_student_data(student_name, grade, cert_id)
        if not is_valid:
            return False, validation_error
        
        subject = "Bridge Course Certificate - Congratulations!"
        body = f"""Dear {student_name},

Congratulations on successfully completing the Bridge Course!

Your Results:
Grade: {grade}

Your certificate is attached with this email. Please keep it for your records.

Certificate ID: {cert_id}

Best regards,
Certificate Automation System
"""
        
        return self.send_email(to_email, subject, body, attachment_path)
    
    def send_individual_email(self, to_email, student_name, grade, cert_id, attachment_path=None):
        """
        Main method to send individual student email with comprehensive validation
        Automatically determines whether to send success or failure email
        Returns (success: bool, error_message: str, email_type: str)
        """
        # Validate if student should receive a certificate
        is_valid, validation_error = self.validate_student_data(student_name, grade, cert_id)
        
        if not is_valid:
            # Send failure notification for invalid certificate cases
            success, error = self.send_failure_notification(to_email, student_name, grade)
            return success, validation_error if not success else "Failure notification sent", "failure"
        else:
            # Send success notification with certificate
            success, error = self.send_success_notification(to_email, student_name, grade, cert_id, attachment_path)
            return success, error, "success"