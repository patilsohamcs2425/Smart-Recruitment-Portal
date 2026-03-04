from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
from threading import Thread
import os
import datetime
from db_manager import DatabaseManager

app = Flask(__name__)
app.secret_key = "secret_key_for_session"
app.config['UPLOAD_FOLDER'] = 'uploads'

# --- FORCE EMAIL CONFIGURATION ---
# We are HARDCODING the password to ensure Render sees it.
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587             # Port 587 is best for TLS
app.config['MAIL_USE_TLS'] = True         # Must be True
app.config['MAIL_USE_SSL'] = False        # Must be False
app.config['MAIL_USERNAME'] = 'gamingitsx@gmail.com'
app.config['MAIL_PASSWORD'] = 'fjbs qgjk uwpi adsf'  # Your App Password
app.config['MAIL_DEFAULT_SENDER'] = ('Smart Recruit AI', 'patilsohamcs242503@gmail.com')
app.config['MAIL_DEBUG'] = True           # This prints detailed errors to logs

mail = Mail(app)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = DatabaseManager()

# --- BACKGROUND EMAIL WORKER ---
def send_async_email(app, msg):
    with app.app_context():
        try:
            mail.send(msg)
            print(f"✅ EMAIL SUCCESS: Sent to {msg.recipients}")
        except Exception as e:
            # This will print the EXACT reason why it failed in Render Logs
            print(f"❌ EMAIL FAILED: {str(e)}")

def send_email_background(subject, recipient, body):
    msg = Message(subject, recipients=[recipient])
    msg.body = body
    Thread(target=send_async_email, args=(app, msg)).start()

# --- ROUTES ---

@app.route('/')
def home():
    try:
        jobs = db.get_all_jobs()
        return render_template('apply.html', jobs=jobs)
    except Exception as e:
        return f"Database Error: {e}"

@app.route('/upload', methods=['POST'])
def upload_resume():
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        job_id = request.form.get('job_id')
        file = request.files['resume']
        
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            job = db.get_job_by_id(job_id)
            job_title = job['title'] if job else "Unknown Role"

            tracking_id = db.add_application(name, email, job_id, filename, job_title)
            
            # Send Email
            body = f"Dear {name},\n\nWe received your application for {job_title}.\nTracking ID: {tracking_id}\n\nBest,\nSmart Recruit AI"
            send_email_background(f"Application Received: {job_title}", email, body)

            return render_template('success.html', name=name, tracking_id=tracking_id)
    except Exception as e:
        print(f"Error: {e}")
        return f"An error occurred: {e}"
        
    return redirect(url_for('home'))

@app.route('/track', methods=['GET', 'POST'])
def track():
    status = None
    if request.method == 'POST':
        code = request.form.get('tracking_code')
        status = db.get_application_status(code) or "Invalid Code"
    return render_template('track.html', status=status)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        user_name = request.form.get('name')
        user_email = request.form.get('email')
        msg_body = request.form.get('message')
        
        full_msg = f"From: {user_email}\nName: {user_name}\n\nMessage:\n{msg_body}"
        send_email_background(f"Support Ticket: {user_name}", app.config['MAIL_USERNAME'], full_msg)
        
        flash("Message Sent Successfully!")
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/info')
def info():
    return render_template('info.html')

# --- HR ADMIN ROUTES ---

@app.route('/hr/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if db.check_admin(username, password):
            session['admin_user'] = username
            return redirect(url_for('admin_dashboard'))
        flash("Invalid Credentials")
    return render_template('login.html')

@app.route('/admin')
def admin_dashboard():
    if 'admin_user' not in session: return redirect(url_for('login'))
    return render_template('admin.html', candidates=db.get_all_applications())

@app.route('/admin/add_job', methods=['GET'])
def add_job_page():
    if 'admin_user' not in session: return redirect(url_for('login'))
    return render_template('add_job.html')

@app.route('/admin/save_job', methods=['POST'])
def save_job():
    if 'admin_user' not in session: return redirect(url_for('login'))
    db.add_job(request.form.get('title'), request.form.get('description'), request.form.get('skills'))
    return redirect(url_for('admin_dashboard'))

@app.route('/update_status/<app_id>/<action>')
def update_status(app_id, action):
    if 'admin_user' not in session: return redirect(url_for('login'))
    
    new_status = "Shortlisted" if action == 'accept' else "Rejected"
    db.update_status(app_id, new_status)
    
    candidate = db.get_application_by_id(app_id)
    if candidate:
        subject = f"Your Application Status: {new_status}"
        body = f"Dear {candidate['name']},\n\nYour application status has been updated to: {new_status}.\n\nBest,\nSmart Recruit AI"
        send_email_background(subject, candidate['email'], body)

    return redirect(url_for('admin_dashboard'))

@app.route('/delete/<app_id>')
def delete_application(app_id):
    if 'admin_user' not in session: return redirect(url_for('login'))
    db.delete_application(app_id)
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))
@app.route('/debug-email')
def debug_email():
    try:
        # Force a direct, non-background email to see the error
        msg = Message("Debug Test", recipients=['patilsohamcs242503@gmail.com'])
        msg.body = "If you get this, the email system is working!"
        mail.send(msg)
        return "<h1>✅ SUCCESS: Email Sent! Check your inbox.</h1>"
    except Exception as e:
        # Show the EXACT error on the screen
        return f"<h1>❌ EMAIL ERROR:</h1><p>{str(e)}</p>"
if __name__ == '__main__':
    app.run(debug=True)