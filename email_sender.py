import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

def send_email(subject, recipient, body, html_body=None, attachment_data=None, attachment_name=None):
    """
    Send email with optional HTML and attachment
    
    Args:
        subject (str): Email subject
        recipient (str): Recipient email address
        body (str): Plain text body
        html_body (str, optional): HTML body
        attachment_data (bytes, optional): File data as bytes
        attachment_name (str, optional): Attachment filename
    
    Returns:
        bool: True if sent successfully, False otherwise
    """
    try:
        # Email configuration - UPDATE THESE VALUES
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        sender_email = "24034211086@gnu.ac.in"  # CHANGE THIS
        sender_password = "wntn picx fqwx brzm"   # CHANGE THIS (use App Password for Gmail)
        
        if not sender_email or sender_email == "your_email@gmail.com":
            print("❌ Email not configured. Please update sender_email and sender_password in email_sender.py")
            return False
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = sender_email
        msg['To'] = recipient
        msg['Subject'] = subject
        
        # Add text body
        msg.attach(MIMEText(body, 'plain'))
        
        # Add HTML body if provided
        if html_body:
            msg.attach(MIMEText(html_body, 'html'))
        
        # Add attachment if provided
        if attachment_data and attachment_name:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment_data)
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {attachment_name}'
            )
            msg.attach(part)
        
        # Send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient, msg.as_string())
        server.quit()
        
        print(f"✅ Email sent successfully to {recipient}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email to {recipient}: {e}")
        return False

# Test function (optional)
def test_email_config():
    """Test email configuration"""
    try:
        result = send_email(
            subject="Test Email from CertManager",
            recipient="test@example.com",
            body="This is a test email to verify configuration."
        )
        return result
    except Exception as e:
        print(f"Email test failed: {e}")
        return False

# Run test when script is executed directly
if __name__ == "__main__":
    print("Testing email configuration...")
    test_result = test_email_config()
    print(f"Test result: {'✅ Success' if test_result else '❌ Failed'}")
