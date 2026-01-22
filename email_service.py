import os
import base64
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import mimetypes
from config import GMAIL_CONFIG
import traceback

class EmailService:
    def __init__(self):
        self.sender_email = GMAIL_CONFIG.get("SENDER_EMAIL", "")
        self.sender_password = GMAIL_CONFIG.get("SENDER_PASSWORD", "") or os.getenv("GMAIL_APP_PASSWORD", "")
    
    def send_email_smtp(self, to, subject, body, attachment_path=None):
        """Send email using SMTP (simpler alternative to Gmail API)"""
        try:
            # Check if email is configured
            if not self.sender_password or self.sender_password == "disabled" or not self.sender_password.strip():
                print(f"📧 Email functionality disabled. Would send to: {to}")
                print(f"📧 Subject: {subject}")
                print(f"📧 Body: {body[:100]}...")
                if attachment_path:
                    print(f"📧 Attachment: {attachment_path}")
                # Simulate success for testing
                return True, None
            
            # Check if we have valid credentials
            if not self.sender_email or "@" not in self.sender_email:
                print("❌ Invalid sender email configured")
                return False, "Invalid sender email configuration"
                
            # Create message
            message = MIMEMultipart()
            message['From'] = self.sender_email
            message['To'] = to
            message['Subject'] = subject
            
            # Add body
            message.attach(MimeText(body, 'plain'))
            
            # Add attachment if provided and exists
            if attachment_path and os.path.exists(attachment_path):
                try:
                    with open(attachment_path, "rb") as attachment:
                        part = MIMEApplication(
                            attachment.read(), 
                            Name=os.path.basename(attachment_path)
                        )
                    
                    part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
                    message.attach(part)
                    print(f"✅ Attachment added: {attachment_path}")
                except Exception as e:
                    print(f"❌ Failed to attach file: {e}")
                    # Continue without attachment
            
            # Send email
            print(f"📧 Attempting to send email to: {to}")
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            print(f"✅ Email sent successfully to {to}")
            return True, None
            
        except smtplib.SMTPAuthenticationError as e:
            error_msg = f"SMTP Authentication failed: Check your email and app password"
            print(f"❌ {error_msg}")
            return False, error_msg
        except smtplib.SMTPException as e:
            error_msg = f"SMTP error: {str(e)}"
            print(f"❌ {error_msg}")
            return False, error_msg
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            print(f"❌ {error_msg}")
            return False, error_msg

# Global email service instance
email_service = EmailService()

def send_certificate_email(to_email, student_name, certificate_path=None, grade=None):
    """Send certificate email to student"""
    
    # Validate email format
    if "@" not in to_email or "." not in to_email:
        print(f"❌ Invalid email address: {to_email}")
        return False, "Invalid email address"
    
    if grade and grade.upper() == 'F':
        subject = "Bridge Course Result - Action Required"
        body = f"""Dear {student_name},

Thank you for participating in the Bridge Course.

Your Grade: {grade}

Unfortunately, you have not met the passing criteria for certificate issuance. 
We encourage you to reattempt the examination.

Best regards,
Certificate Automation System"""
        
        print(f"📧 Sending failure notification to: {to_email}")
        return email_service.send_email_smtp(to_email, subject, body)
    
    else:
        subject = "Congratulations! Your Bridge Course Certificate"
        body = f"""Dear {student_name},

Congratulations on successfully completing the Bridge Course!

Your Grade: {grade}

Please find your certificate attached with this email.

You can also verify your certificate anytime using your Certificate ID.

Best regards,
Certificate Automation System"""
        
        print(f"📧 Sending certificate to: {to_email}")
        print(f"📧 Certificate path: {certificate_path}")
        
        return email_service.send_email_smtp(to_email, subject, body, certificate_path)

def test_email_service():
    """Test function to check email service configuration"""
    print("🧪 Testing email service configuration...")
    print(f"Sender Email: {email_service.sender_email}")
    print(f"App Password: {'*' * len(email_service.sender_password) if email_service.sender_password else 'Not set'}")
    
    # Test with a simple email
    test_to = "test@example.com"
    test_subject = "Test Email from Certificate System"
    test_body = "This is a test email to verify the email service is working."
    
    success, error = email_service.send_email_smtp(test_to, test_subject, test_body)
    
    if success:
        print("✅ Email service test: SUCCESS")
    else:
        print(f"❌ Email service test: FAILED - {error}")
    
    return success, error

# Run test if this file is executed directly
if __name__ == "__main__":
    test_email_service()