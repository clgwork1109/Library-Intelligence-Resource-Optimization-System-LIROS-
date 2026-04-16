import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# Gmail SMTP configuration
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
GMAIL_USERNAME = 'clgwork2712@gmail.com'  # Replace with your Gmail
GMAIL_APP_PASSWORD = 'kzkl avbt vlqs kgtx'  # Replace with your Gmail App Password

def send_notification_email(recipient_email, book_title, book_author):
    """Send email notification when book becomes available"""
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = GMAIL_USERNAME
    msg['To'] = recipient_email
    msg['Subject'] = '📚 Your Requested Book is Now Available'
    
    # Email body
    body = f"""
Hello,

Good news! The book you requested:

📖 {book_title} by {book_author}

is now available at the library. It has been reserved under your email ID 
and will be held for the next 2 hours.

👉 Please visit the library counter to collect it.

If you do not collect it within 2 hours, the reservation will be released 
to the next student on the waitlist.

Regards,  
Library Management System
    """
    
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        # Create SMTP session
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()  # Enable security
        server.login(GMAIL_USERNAME, GMAIL_APP_PASSWORD)
        
        # Send email
        text = msg.as_string()
        server.sendmail(GMAIL_USERNAME, recipient_email, text)
        server.quit()
        
        print(f"Email sent successfully to {recipient_email}")
        return True
        
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        raise e