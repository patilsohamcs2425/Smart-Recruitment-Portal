from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
import os
import datetime
from db_manager import DatabaseManager

app = Flask(__name__)
app.secret_key = "secret_key_for_session"
app.config['UPLOAD_FOLDER'] = 'uploads'

# --- EMAIL CONFIGURATION (GMAIL) ---
# ⚠️ IMPORTANT: You MUST generate a Google App Password for this to work.
# 1. Go to myaccount.google.com/security
# 2. Search "App Passwords" -> Create new "Flask App"
# 3. Paste the 16-digit code below.
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'patilsohamcs242503@gmail.com' 
app.config['MAIL_PASSWORD'] = 'byqw arux mmds evqg'  
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True

mail = Mail(app)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = DatabaseManager()

# --- ROUTES ---

@app.route('/')
def home():
    jobs = db.get_all_jobs()
    return render_template('apply.html', jobs=jobs)

@app.route('/upload', methods=['POST'])
def upload_resume():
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
        
        # --- 1. PROFESSIONAL CONFIRMATION EMAIL (CANDIDATE) ---
        try:
            msg = Message(f'Application Received: {job_title}', 
                          sender=app.config['MAIL_USERNAME'], 
                          recipients=[email])
            
            msg.body = f"""Dear {name},

Thank you for your interest in the {job_title} position at Smart Recruitment Corp.

We have successfully received your application. Our AI-powered system is currently reviewing your profile against our job requirements.

YOUR APPLICATION DETAILS:
--------------------------------------------------
Job Role: {job_title}
Tracking ID: {tracking_id}
Date Submitted: {datetime.datetime.now().strftime('%Y-%m-%d')}
--------------------------------------------------

You can track your status here: http://127.0.0.1:5000/track

Best Regards,
Talent Acquisition Team
Smart Recruitment Corp.
"""
            mail.send(msg)
            print(f"✅ Confirmation email sent to {email}")
        except Exception as e:
            print(f"❌ Email Failed: {e}")

        return render_template('success.html', name=name, tracking_id=tracking_id)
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
        message_body = request.form.get('message')

        # --- 2. SUPPORT EMAIL (TO ADMIN) ---
        try:
            msg = Message(f'📢 New Support Ticket: {user_name}', 
                          sender=app.config['MAIL_USERNAME'], 
                          recipients=[app.config['MAIL_USERNAME']]) # Sends to yourself
            
            msg.body = f"""SYSTEM NOTIFICATION: USER QUERY
--------------------------------------------------
User: {user_name} ({user_email})
Time: {datetime.datetime.now()}
--------------------------------------------------
MESSAGE:
"{message_body}"
--------------------------------------------------
"""
            mail.send(msg)
            flash("Message Sent Successfully! We will reply soon.")
        except Exception as e:
            flash(f"Error sending message: {e}")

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
    
    # Get candidate info to send email
    candidate = db.get_application_by_id(app_id)
    
    if candidate:
        new_status = "Shortlisted" if action == 'accept' else "Rejected"
        db.update_status(app_id, new_status)
        
        # --- 3. STATUS UPDATE EMAIL (REALISTIC) ---
        try:
            if new_status == "Shortlisted":
                subject = f"Interview Invitation: {candidate['job_title']}"
                body = f"""Dear {candidate['name']},

Great news! Your application for {candidate['job_title']} has been SHORTLISTED.

Our HR team will send a calendar invite shortly for the technical round.
Tracking ID: {candidate['tracking_code']}

Congratulations!
HR Team, Smart Recruitment Corp."""
            else:
                subject = f"Update on your application: {candidate['job_title']}"
                body = f"""Dear {candidate['name']},

Thank you for applying for {candidate['job_title']}.
After careful review, we have decided to move forward with other candidates who better match our current needs.

We will keep your resume on file for future openings.

Sincerely,
Talent Acquisition Team"""

            msg = Message(subject, sender=app.config['MAIL_USERNAME'], recipients=[candidate['email']])
            msg.body = body
            mail.send(msg)
            print(f"✅ Status email sent to {candidate['email']}")
        except Exception as e:
            print(f"❌ Status email failed: {e}")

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

if __name__ == '__main__':
    app.run(debug=True)