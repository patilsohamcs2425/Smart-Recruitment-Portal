from pdfminer.high_level import extract_text
import re

def extract_skills_from_resume(pdf_path, job_skills_string):
    try:
        # 1. Extract text from PDF
        text = extract_text(pdf_path).lower()
        
        # 2. Process Job Skills (e.g., "Python, Flask, SQL" -> ['python', 'flask', 'sql'])
        required_skills = [s.strip().lower() for s in job_skills_string.split(',')]
        
        found_skills = []
        match_count = 0
        
        # 3. Check for each skill in the resume text
        for skill in required_skills:
            # We search for the skill as a whole word to avoid partial matches
            # (e.g., avoid matching "Java" inside "Javascript" if only "Java" is asked)
            if re.search(r'\b' + re.escape(skill) + r'\b', text):
                found_skills.append(skill.title())
                match_count += 1
        
        # 4. Calculate Score
        if len(required_skills) > 0:
            score = int((match_count / len(required_skills)) * 100)
        else:
            score = 0
            
        return found_skills, score

    except Exception as e:
        print(f"Error parsing resume: {e}")
        return [], 0