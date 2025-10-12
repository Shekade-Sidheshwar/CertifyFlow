import mysql.connector
from config import DB_CONFIG

class CertificateVerifier:
    def __init__(self):
        self.db_config = DB_CONFIG
    
    def verify_certificate(self, certificate_id):
        """Verify certificate and return student details if valid"""
        try:
            db = mysql.connector.connect(**self.db_config)
            cursor = db.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT s.name, s.email, s.grade, s.sent_at, 
                       t.file_name as template_name
                FROM students s
                LEFT JOIN certificate_template t ON 1=1
                WHERE s.certificate_id = %s
                LIMIT 1
            """, (certificate_id,))
            
            result = cursor.fetchone()
            db.close()
            
            return result
            
        except Exception as e:
            print(f"Verification error: {e}")
            return None
    
    def get_certificate_stats(self):
        """Get certificate statistics for dashboard"""
        try:
            db = mysql.connector.connect(**self.db_config)
            cursor = db.cursor()
            
            # Total certificates
            cursor.execute("SELECT COUNT(*) FROM students WHERE certificate_id IS NOT NULL")
            total_certs = cursor.fetchone()[0]
            
            # Verified certificates (sent)
            cursor.execute("SELECT COUNT(*) FROM students WHERE LOWER(status) LIKE 'sent%'")
            verified_certs = cursor.fetchone()[0]
            
            db.close()
            
            return {
                "total_certificates": total_certs,
                "verified_certificates": verified_certs
            }
            
        except Exception as e:
            print(f"Stats error: {e}")
            return {"total_certificates": 0, "verified_certificates": 0}