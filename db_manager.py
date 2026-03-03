import pymongo
from bson.objectid import ObjectId
import datetime
import random
import os
# --- IMPORT THE REAL AI PARSER ---
from resume_parser import extract_skills_from_resume 

class DatabaseManager:
    def __init__(self):
        # Your specific connection string
        self.client = pymongo.MongoClient("mongodb+srv://admin:admin123@cluster0.nkis609.mongodb.net/?appName=Cluster0")
        self.db = self.client['smart_recruitment']

    # --- ADMIN CHECK ---
    def check_admin(self, username, password):
        if username == "admin" and password == "admin123":
            return {"username": "admin", "role": "admin"}
        return None

    # --- JOB FUNCTIONS ---
    def add_job(self, title, description, skills):
        jobs = self.db.jobs
        job_data = {
            "title": title,
            "description": description,
            "skills": skills,
            "posted_at": datetime.datetime.now()
        }
        jobs.insert_one(job_data)

    def get_all_jobs(self):
        jobs = list(self.db.jobs.find())
        for job in jobs:
            job['job_id'] = str(job['_id'])
        return jobs

    def get_job_by_id(self, job_id):
        try:
            job = self.db.jobs.find_one({"_id": ObjectId(job_id)})
            if job:
                job['job_id'] = str(job['_id'])
            return job
        except:
            return None

    # --- APPLICATION FUNCTIONS (UPDATED WITH AI) ---
    def add_application(self, name, email, job_id, resume_filename, job_title):
        apps = self.db.applications
        tracking_code = "APP" + str(random.randint(1000, 9999))
        
        # 1. Get the Job's required skills from DB to compare against
        job = self.get_job_by_id(job_id)
        job_skills = job['skills'] if job else ""
        
        # 2. Define path to the uploaded resume
        # This assumes your 'uploads' folder is in the same directory
        resume_path = os.path.join("uploads", resume_filename)
        
        # 3. CALL THE REAL AI PARSER
        if os.path.exists(resume_path):
            skills_found, match_score = extract_skills_from_resume(resume_path, job_skills)
        else:
            # Fallback if file save failed for some reason
            skills_found = []
            match_score = 0

        # 4. Save Real Data to Database
        app_data = {
            "name": name,
            "email": email,
            "job_id": ObjectId(job_id),
            "job_title": job_title,
            "resume": resume_filename,
            "tracking_code": tracking_code,
            "match_score": match_score,              # REAL Score from PDF
            "skills_found": ", ".join(skills_found), # REAL Skills from PDF
            "status": "Pending",
            "applied_at": datetime.datetime.now()
        }
        apps.insert_one(app_data)
        return tracking_code

    def get_all_applications(self):
        apps = list(self.db.applications.find())
        for app in apps:
            app['application_id'] = str(app['_id'])
        return apps

    # --- EMAIL SUPPORT FUNCTIONS ---
    def get_application_by_id(self, app_id):
        try:
            return self.db.applications.find_one({"_id": ObjectId(app_id)})
        except:
            return None

    def get_application_status(self, tracking_code):
        app = self.db.applications.find_one({"tracking_code": tracking_code})
        return app['status'] if app else None

    def update_status(self, app_id, new_status):
        try:
            self.db.applications.update_one(
                {"_id": ObjectId(app_id)},
                {"$set": {"status": new_status}}
            )
            return True
        except:
            return False

    def delete_application(self, app_id):
        try:
            self.db.applications.delete_one({"_id": ObjectId(app_id)})
            return True
        except:
            return False