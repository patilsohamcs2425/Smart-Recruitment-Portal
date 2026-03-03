from db_manager import DatabaseManager

db = DatabaseManager()

# A complete list of roles for a new IT Company
company_jobs = [
    # --- ENGINEERING ---
    {
        "title": "Junior Python Developer",
        "skills": "Python, Basic Flask, SQL, Git",
        "description": "Great opportunity for freshers! We are looking for a Junior Python Developer to assist our backend team. You will write clean code, fix bugs, and learn from senior developers. Training provided."
    },
    {
        "title": "Senior Full Stack Engineer",
        "skills": "Python, React.js, MongoDB, AWS, Docker",
        "description": "We need a lead developer to architect our core product. You must have 5+ years of experience in building scalable web applications and managing cloud infrastructure."
    },
    {
        "title": "Frontend Developer (React)",
        "skills": "JavaScript, React.js, Tailwind CSS, Redux",
        "description": "Join our frontend team to build beautiful, responsive user interfaces. You will work closely with designers to turn Figma mockups into reality using modern React practices."
    },
    {
        "title": "Mobile App Developer",
        "skills": "Flutter, Dart, Firebase, iOS/Android APIs",
        "description": "We are expanding to mobile! We need a Flutter developer to build our cross-platform Android and iOS application from scratch."
    },
    {
        "title": "QA Automation Engineer",
        "skills": "Selenium, Python, PyTest, Jira",
        "description": "Ensure our product is bug-free. You will write automated test scripts and perform manual testing before every release."
    },

    # --- DATA & AI ---
    {
        "title": "Machine Learning Intern",
        "skills": "Python, Scikit-Learn, Pandas, NLP",
        "description": "Internship for AI enthusiasts. You will help clean datasets and train simple machine learning models for our recruitment algorithm."
    },
    {
        "title": "Data Analyst",
        "skills": "SQL, Excel, Tableau, PowerBI",
        "description": "Help us make data-driven decisions. You will analyze user trends, create dashboards, and report key metrics to the stakeholders."
    },

    # --- DESIGN & PRODUCT ---
    {
        "title": "UI/UX Designer",
        "skills": "Figma, Adobe XD, Prototyping, User Research",
        "description": "Design the look and feel of our platform. You should have a strong portfolio showcasing user-friendly web and mobile designs."
    },
    {
        "title": "Product Manager",
        "skills": "Agile, Scrum, Roadmapping, Jira",
        "description": "Lead the vision of our product. You will prioritize features, manage the backlog, and coordinate between the engineering and marketing teams."
    },

    # --- INFRASTRUCTURE & SECURITY ---
    {
        "title": "DevOps Engineer",
        "skills": "AWS, CI/CD, Linux, Kubernetes, Terraform",
        "description": "Manage our cloud servers and deployment pipelines. You ensure our website stays online 24/7 with zero downtime."
    },
    {
        "title": "Cybersecurity Analyst",
        "skills": "Network Security, Ethical Hacking, Firewalls",
        "description": "Protect our user data. You will monitor for security breaches, conduct vulnerability assessments, and secure our database."
    },

    # --- BUSINESS ---
    {
        "title": "Digital Marketing Executive",
        "skills": "SEO, Social Media Marketing, Content Writing, Google Analytics",
        "description": "Grow our brand presence! You will manage our social media channels, run ad campaigns, and improve our website's SEO ranking."
    }
]

print("🚀 Starting Job Population...")
for job in company_jobs:
    db.add_job(job['title'], job['description'], job['skills'])
    print(f"✅ Added: {job['title']}")

print("\n🎉 Success! All 12 jobs posted to MongoDB.")