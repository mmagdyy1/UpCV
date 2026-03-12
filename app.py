import streamlit as st
from groq import Groq
from PyPDF2 import PdfReader
import os

# --- 1. إعدادات التصميم (UI/UX) ---
st.set_page_config(page_title="AI Resume Optimizer Pro", page_icon="🎯", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stButton>button {
        border-radius: 12px;
        height: 3.5em;
        width: 100%;
        font-weight: bold;
        background: linear-gradient(45deg, #1e3a8a, #3b82f6);
        color: white;
        border: none;
    }
    .card {
        background-color: #1e293b;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #334155;
        text-align: center;
    }
    h1, h2, h3 { color: #60a5fa !important; }
    </style>
""", unsafe_allow_html=True)

# --- 2. إعداد Groq API ---
client = None

if "GROQ_API_KEY" in st.secrets:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
else:
    api_key = os.getenv("GROQ_API_KEY")
    if api_key:
        client = Groq(api_key=api_key)
    else:
        st.error("⚠️ Groq API Key not found.")

# --- 3. استخراج النص من PDF ---
def extract_text(file):
    pdf_reader = PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text() or ""
        text += page_text
    return text

# --- 4. تحليل الـ CV ---
def analyze_cv(resume_text, job_desc, mode="analyze"):

    if mode == "roast":
        prompt = f"""
Roast this resume in a hilarious, brutally honest, and sarcastic way based on this job description.

Point out clichés, weak achievements, and gaps.

Be funny but end with helpful advice.

Resume:
{resume_text}

Job Description:
{job_desc}
"""
    else:
        prompt = f"""
Act as a Senior Tech Recruiter and ATS Expert.

Directly analyze the Resume against the Job Description.

Strictly respond using this Markdown structure:

#  ATS Match Score: [Score]%

(Calculation Logic: 30% Keywords, 40% Experience, 30% Skills)

## 📊 Match Breakdown

- Technical Skills: [X/10]
- Experience Level: [X/10]
- Formatting & Readability: [X/10]

##  Missing Critical Keywords

List keywords found in the job description but missing in the resume.

## 🛠 Bullet Point Optimization (Google XYZ Formula)

- Weak: [Pick a weak bullet from the resume]
- Improved: Accomplished [X] as measured by [Y], by doing [Z]

##  Recruiter's Honest Verdict

Strengths:
- [Strength 1]
- [Strength 2]

Weaknesses:
- [Weakness 1]
- [Weakness 2]

##  Final Recommendation

Interview Chance: [Current]%

Top 3 Quick Fixes:
1.
2.
3.

Resume Content:
{resume_text}

Job Description:
{job_desc}
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Error: {e}"

# --- 5. واجهة المستخدم ---
st.title(" AI Resume Optimizer")
st.markdown("#### Find out why your resume gets rejected in 10 seconds.")

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown("<div class='card'><h3> ATS Score</h3>Real-time check</div>", unsafe_allow_html=True)

with col_b:
    st.markdown("<div class='card'><h3> Smart Fixes</h3>XYZ Formula applied</div>", unsafe_allow_html=True)

with col_c:
    st.markdown("<div class='card'><h3> Roast Mode</h3>Honest feedback</div>", unsafe_allow_html=True)

st.divider()

col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader(" 1. Your Resume")
    file = st.file_uploader("Upload CV (PDF)", type="pdf")
    manual_resume = st.text_area("Or paste text manually", height=150)

with col2:
    st.subheader(" 2. Job Description")
    job_input = st.text_area("Paste the job requirements here", height=235)

st.divider()

c1, c2 = st.columns(2)

with c1:
    analyze_btn = st.button(" Run Full Analysis")

with c2:
    roast_btn = st.button(" Roast My Resume")

# --- 6. المعالجة ---
if analyze_btn or roast_btn:

    resume_content = ""

    if file:
        resume_content = extract_text(file)

    elif manual_resume:
        resume_content = manual_resume

    if resume_content and job_input:

        with st.spinner(" AI is analyzing your resume..."):

            mode = "analyze" if analyze_btn else "roast"

            result = analyze_cv(resume_content, job_input, mode)

            st.divider()

            if mode == "roast":
                st.error("###  Roast Result")
            else:
                st.success("###  ATS Analysis Report")

            st.markdown(result)

    else:
        st.warning("⚠️ Please provide both a Resume and a Job Description.")