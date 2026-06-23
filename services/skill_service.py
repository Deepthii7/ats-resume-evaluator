"""
skill_service.py
================
Extracts matched and missing skills by comparing resume against job description.

Approach:
1. Use a comprehensive predefined skill dictionary
2. Search for skills in both resume and job description
3. Compare to find matched and missing skills
4. Calculate coverage percentage

The skill list covers: Programming, Frameworks, Databases, Cloud,
Tools, Soft Skills, Data Science, DevOps, Design, and more.
"""

import re

# ─────────────────────────────────────────────
# Comprehensive Skill Dictionary
# ─────────────────────────────────────────────
SKILL_LIST = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "c", "ruby",
    "php", "swift", "kotlin", "go", "rust", "scala", "r", "matlab", "perl",
    "bash", "shell", "powershell", "dart", "lua", "haskell", "elixir",
    "clojure", "groovy", "objective-c", "assembly", "cobol", "fortran",

    # Web Frontend
    "html", "css", "html5", "css3", "react", "react.js", "reactjs", "angular",
    "vue", "vue.js", "vuejs", "svelte", "next.js", "nextjs", "nuxt", "gatsby",
    "jquery", "bootstrap", "tailwind", "sass", "scss", "less", "webpack",
    "vite", "rollup", "babel", "redux", "mobx", "graphql", "rest api",

    # Web Backend
    "node.js", "nodejs", "express", "express.js", "django", "flask", "fastapi",
    "spring", "spring boot", "laravel", "rails", "ruby on rails", "asp.net",
    ".net", "dotnet", "fastify", "hapi", "koa", "nestjs", "nest.js",
    "strapi", "symfony", "codeigniter",

    # Databases
    "sql", "mysql", "postgresql", "sqlite", "mongodb", "redis", "cassandra",
    "elasticsearch", "dynamodb", "oracle", "ms sql", "mssql", "mariadb",
    "neo4j", "couchdb", "firestore", "firebase", "supabase", "prisma",
    "sequelize", "sqlalchemy", "mongoose", "nosql",

    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "jenkins", "github actions", "gitlab ci", "circleci", "terraform",
    "ansible", "chef", "puppet", "vagrant", "helm", "argocd", "prometheus",
    "grafana", "elk stack", "datadog", "cloudwatch", "lambda", "ec2", "s3",
    "rds", "vpc", "iam", "cloudformation", "azure devops", "heroku",
    "digitalocean", "nginx", "apache", "linux", "ubuntu", "centos",

    # Machine Learning & AI
    "machine learning", "deep learning", "neural network", "nlp",
    "natural language processing", "computer vision", "tensorflow",
    "pytorch", "keras", "scikit-learn", "sklearn", "pandas", "numpy",
    "matplotlib", "seaborn", "plotly", "opencv", "hugging face", "transformers",
    "bert", "gpt", "llm", "langchain", "stable diffusion", "yolo",
    "xgboost", "lightgbm", "catboost", "random forest", "svm", "regression",
    "classification", "clustering", "recommendation system", "a/b testing",

    # Data Engineering
    "apache spark", "spark", "hadoop", "kafka", "airflow", "dbt", "etl",
    "data pipeline", "data warehouse", "snowflake", "redshift", "bigquery",
    "databricks", "hive", "pig", "flink", "storm", "tableau", "power bi",
    "looker", "metabase", "data lake", "data modeling",

    # Mobile Development
    "android", "ios", "react native", "flutter", "xamarin", "ionic",
    "swift", "kotlin", "objective-c", "xcode", "android studio",

    # Version Control & Collaboration
    "git", "github", "gitlab", "bitbucket", "svn", "jira", "confluence",
    "trello", "asana", "notion", "slack", "teams",

    # Testing
    "unit testing", "integration testing", "test driven development", "tdd",
    "bdd", "selenium", "cypress", "jest", "pytest", "junit", "mocha",
    "chai", "postman", "swagger", "api testing", "load testing", "qa",

    # Security
    "cybersecurity", "penetration testing", "ethical hacking", "owasp",
    "ssl", "tls", "encryption", "oauth", "jwt", "authentication",
    "authorization", "firewalls", "vpn", "siem", "soc",

    # Design & UX
    "ui/ux", "figma", "sketch", "adobe xd", "photoshop", "illustrator",
    "indesign", "user research", "wireframing", "prototyping", "design systems",
    "accessibility", "responsive design",

    # Soft Skills
    "leadership", "communication", "teamwork", "problem solving",
    "critical thinking", "time management", "project management",
    "agile", "scrum", "kanban", "waterfall", "mentoring", "collaboration",
    "analytical", "presentation", "negotiation", "adaptability",

    # Other Technical
    "microservices", "api", "rest", "soap", "grpc", "websocket",
    "message queue", "rabbitmq", "celery", "redis queue", "caching",
    "load balancing", "cdn", "serverless", "event-driven", "ci/cd",
    "devops", "sre", "monitoring", "logging", "observability",
    "blockchain", "web3", "solidity", "smart contracts",
    "excel", "vba", "power automate", "erp", "sap", "salesforce",
]


def extract_skills(resume_text: str, jd_text: str) -> dict:
    """
    Extract matched and missing skills from resume vs job description.

    Args:
        resume_text: Raw text of the resume
        jd_text:     Raw text of the job description

    Returns:
        dict with:
            matched_skills:   skills found in both resume and JD
            missing_skills:   skills in JD but not in resume
            coverage_percent: percentage of JD skills found in resume
    """
    # Normalize text (lowercase for matching)
    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    # Find skills present in job description
    jd_skills = set()
    for skill in SKILL_LIST:
        # Use word boundary for accurate matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, jd_lower):
            jd_skills.add(skill)

    # Find skills present in resume
    resume_skills = set()
    for skill in SKILL_LIST:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, resume_lower):
            resume_skills.add(skill)

    # Matched = skills in both JD and resume
    matched = sorted(list(jd_skills & resume_skills))

    # Missing = skills in JD but not in resume
    missing = sorted(list(jd_skills - resume_skills))

    # Coverage = what % of JD skills does the resume have
    if jd_skills:
        coverage = round((len(matched) / len(jd_skills)) * 100, 1)
    else:
        coverage = 0.0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "jd_skills": sorted(list(jd_skills)),
        "resume_skills": sorted(list(resume_skills)),
        "coverage_percent": coverage
    }
