import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
import random
import string
from datetime import datetime, timedelta

def generate_otp():
    """Generate a 6-digit OTP"""
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(to_email, otp):
    """Send OTP via email"""
    try:
        config = current_app.config
        
        # Skip email sending in development if SMTP not configured
        if not config['SMTP_USERNAME']:
            print(f"[DEV MODE] OTP for {to_email}: {otp}")
            return True
        
        msg = MIMEMultipart()
        msg['From'] = config['SMTP_FROM_EMAIL']
        msg['To'] = to_email
        msg['Subject'] = f"{config['CLINIC_NAME']} - Password Reset OTP"
        
        body = f"""
        <html>
        <body>
            <h2>{config['CLINIC_NAME']}</h2>
            <p>Your password reset OTP is: <strong>{otp}</strong></p>
            <p>This OTP will expire in 10 minutes.</p>
            <p>If you did not request this, please ignore this email.</p>
            <br>
            <p>Best regards,<br>{config['CLINIC_NAME']}</p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP(config['SMTP_SERVER'], config['SMTP_PORT'])
        server.starttls()
        server.login(config['SMTP_USERNAME'], config['SMTP_PASSWORD'])
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def get_otp_expiry():
    """Get OTP expiry time (10 minutes from now)"""
    return datetime.utcnow() + timedelta(minutes=10)

def is_otp_valid(otp_expiry):
    """Check if OTP is still valid"""
    if not otp_expiry:
        return False
    return datetime.utcnow() < otp_expiry
