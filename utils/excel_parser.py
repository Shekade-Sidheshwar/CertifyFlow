import pandas as pd
import re

class ExcelParser:
    def __init__(self):
        self.email_regex = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$")
    
    def parse_file(self, filepath):
        """Parse Excel file and return structured data"""
        try:
            df = pd.read_excel(filepath)
            df.columns = [col.strip().capitalize() for col in df.columns]
            
            # Updated required columns to include Grade and Certificate_id
            required_cols = {"Name", "Email", "Grade", "Certificate_id"}
            if not required_cols.issubset(df.columns):
                return None, "Excel missing required columns: Name, Email, Grade, Certificate_id"
            
            students = []
            for _, row in df.iterrows():
                name = str(row["Name"]).strip()
                email = str(row["Email"]).strip()
                
                # try:
                #     percentage = float(row["Percentage"])
                # except:
                #     percentage = 0
                
                # Get grade from Excel (not calculate it)
                grade = str(row["Grade"]).strip().upper()
                
                # Get certificate ID from Excel (not generate it)
                cert_id = str(row["Certificate_id"]).strip()
                
                # Validate email
                is_valid_email = bool(self.email_regex.match(email))
                
                students.append({
                    "name": name,
                    "email": email,
                    "grade": grade,
                    "certificate_id": cert_id,
                    "is_valid_email": is_valid_email
                })
            
            return students, None
            
        except Exception as e:
            return None, f"Error parsing Excel file: {str(e)}"
    
    # Grade calculation removed since we're using grades from Excel
    # def calculate_grade(self, percentage):
    #     """Calculate grade based on percentage"""
    #     if percentage >= 90: return "A+"
    #     elif percentage >= 80: return "A"
    #     elif percentage >= 70: return "B"
    #     elif percentage >= 60: return "C"
    #     elif percentage >= 50: return "D"
    #     else: return "F"