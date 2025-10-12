
import os
import uuid
from datetime import datetime
from io import BytesIO
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor

class CertificateGenerator:
    def __init__(self, template_path):
        self.template_path = template_path
    
    def generate(self, student_name, student_grade, cert_id, output_path):
        """Generate certificate with student details"""
        if student_grade.upper() == "F":
            return False
            
        try:
            packet = BytesIO()
            c = canvas.Canvas(packet, pagesize=landscape(A4))
            
            # Student Name - Centered below "THIS IS TO CERTIFY THAT"
            c.setFont("Helvetica-Bold", 24)
            c.setFillColor(HexColor("#2C3E50"))
            c.drawCentredString(420, 380, student_name)
            
            # Grade - In the blank space where "______" is located
            c.setFont("Helvetica-Bold", 14)
            c.setFillColor(HexColor("#000000"))
            c.drawString(180, 290, student_grade)  # Position in the blank space for grade
            
            # Certificate ID - Bottom right corner
            c.setFont("Helvetica-Bold", 12)
            c.setFillColor(HexColor("#2C3E50"))
            c.drawString(600, 50, cert_id)
            
            c.save()
            packet.seek(0)
            new_pdf = PdfReader(packet)
            
            existing_pdf = PdfReader(self.template_path)
            output = PdfWriter()
            page = existing_pdf.pages[0]
            page.merge_page(new_pdf.pages[0])
            output.add_page(page)
            
            with open(output_path, "wb") as f:
                output.write(f)
            
            return True
            
        except Exception as e:
            print(f"Error generating certificate: {e}")
            return False
    
    def generate_preview(self, output_path):
        """Generate preview certificate with sample data"""
        return self.generate("John Doe", "A+", "CERT2025001", output_path)

# Usage example:
if __name__ == "__main__":
    # Initialize certificate generator
    generator = CertificateGenerator("certificate_template.pdf")
    
    # Generate preview certificate
    generator.generate_preview("preview_certificate.pdf")
    
    # Generate actual certificate
    # generator.generate("Student Name", "A", "CERT2025001", "output_certificate.pdf")