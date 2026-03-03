import spacy
from pdfminer.high_level import extract_text

class ResumeAnalyzer:
    def __init__(self, job_skills_text):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = spacy.blank("en")
            
        # Process job skills: "python, sql" -> {"python", "sql"}
        self.target_skills = set([
            token.text.lower() for token in self.nlp(job_skills_text) 
            if not token.is_stop and not token.is_punct
        ])

    def extract_text(self, pdf_path):
        return extract_text(pdf_path)

    def analyze(self, resume_text):
        doc = self.nlp(resume_text.lower())
        resume_tokens = set([token.text for token in doc])
        
        # Find intersection (Matching skills)
        matched_skills = self.target_skills.intersection(resume_tokens)
        
        if not self.target_skills:
            return 0, [] # Avoid division by zero
            
        score = (len(matched_skills) / len(self.target_skills)) * 100
        
        # Return score AND the list of found skills
        return round(score, 2), list(matched_skills)