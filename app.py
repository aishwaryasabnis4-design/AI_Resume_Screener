import streamlit as st
import PyPDF2
from docx import Document
import nltk
from nltk.corpus import stopwords
import string
import pandas as pd

# ----------------------------
# NLP Setup
# ----------------------------
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

def clean_text(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return words

def extract_text_pdf(file):
    text = ""
    reader = PyPDF2.PdfReader(file)
    for page in reader.pages:
        text += page.extract_text()
    return text

def extract_text_docx(file):
    doc = Document(file)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

# ----------------------------
# Skills & Matching
# ----------------------------
skills_list = ["python", "java", "sql", "excel", "machine learning", "react", "power bi"]

def extract_skills(words):
    return [skill for skill in skills_list if skill in words]

def match_score(resume_skills, jd_skills):
    resume_set = set(resume_skills)
    jd_set = set(jd_skills)
    match = resume_set & jd_set
    if len(jd_set) == 0:
        return 0
    return len(match) / len(jd_set) * 100

# ----------------------------
# Streamlit UI
# ----------------------------
st.title("Advanced AI Resume Screener / Job Matcher")

st.write("Upload multiple resumes (PDF or DOCX) and paste the job description to get ranked match %.")

# Upload multiple resumes
uploaded_resumes = st.file_uploader("Upload Resumes", type=["pdf", "docx"], accept_multiple_files=True)
jd_text = st.text_area("Paste Job Description here:")

if st.button("Check Matches"):
    if not uploaded_resumes:
        st.warning("Please upload at least one resume!")
    elif jd_text.strip() == "":
        st.warning("Please paste a job description!")
    else:
        cleaned_jd_words = clean_text(jd_text)
        jd_sk = extract_skills(cleaned_jd_words)
        
        results = []
        for file in uploaded_resumes:
            if file.type == "application/pdf":
                resume_text = extract_text_pdf(file)
            else:
                resume_text = extract_text_docx(file)

            resume_words = clean_text(resume_text)
            resume_sk = extract_skills(resume_words)
            score = match_score(resume_sk, jd_sk)

            results.append({
                "Resume": file.name,
                "Match %": round(score, 2),
                "Matched Skills": ", ".join(set(resume_sk) & set(jd_sk))
            })

        # Sort by Match %
        results = sorted(results, key=lambda x: x["Match %"], reverse=True)
        df = pd.DataFrame(results)
        
        st.subheader("Ranked Resume Matches")
        st.table(df)

        # Optional: Export CSV
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Results as CSV",
            data=csv,
            file_name="resume_match_results.csv",
            mime="text/csv"
        )
