import smtplib
from email.mime.text import MIMEText

# CONFIGURATION
SENDER_EMAIL = "patilsohamcs242503@gmail.com"
APP_PASSWORD = "byqw arux mmds evqg" # The password you pasted earlier
RECEIVER_EMAIL = "patilsohamcs242503@gmail.com" # Send to yourself

msg = MIMEText("If you see this, your credentials work!")
msg['Subject'] = "Test Email from Python"
msg['From'] = SENDER_EMAIL
msg['To'] = RECEIVER_EMAIL

try:
    # Try Port 587 (Standard for modern apps)
    print("Attempting connection on Port 587...")
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(SENDER_EMAIL, APP_PASSWORD)
    server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
    print("✅ SUCCESS! Email sent via Port 587.")
    server.quit()
except Exception as e:
    print(f"❌ Failed on Port 587: {e}")