import streamlit as st
import pandas as pd
import os
import csv
from datetime import datetime
import qrcode
from PIL import Image
from io import BytesIO

# ------------------ Sidebar Branding ------------------
st.sidebar.image("your_logo.png", use_container_width=True)
st.sidebar.title("📁 Resume Upload")
resume = st.sidebar.file_uploader("Upload your resume", type=["pdf", "docx"], key="resume_main")

st.sidebar.markdown("### 🚀 Connect with Me")
st.sidebar.markdown("""
[![Portfolio](https://img.shields.io/badge/View%20Portfolio-🔗-blue)](https://github.com/Vikrantthenge/vikrant-data-analytics-portfolio)  
[![Contact](https://img.shields.io/badge/Contact%20Me-📧-blue)](mailto:vikrantthenge@outlook.com)  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-vthenge-blue?logo=linkedin)](https://www.linkedin.com/in/vthenge)
""", unsafe_allow_html=True)

# ------------------ Application Logger ------------------
def log_application(job_title, company, location, status, resume_name, apply_link, platform="Unknown"):
    try:
        file_exists = os.path.exists('application_log.csv')
        with open('application_log.csv', mode='a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow([
                    "Timestamp", "Job Title", "Company", "Location", "Status", "Resume Name", "Apply Link", "Platform"
                ])
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                job_title,
                company,
                location,
                status,
                resume_name,
                apply_link,
                platform
            ])
    except Exception as e:
        st.error(f"⚠️ Logging failed: {e}")

# ------------------ Load Job Data ------------------
def load_job_data():
    df = None
    try:
        if os.path.exists('jobs.csv'):
            df = pd.read_csv('jobs.csv', engine='python', on_bad_lines='skip')
        elif os.path.exists('sample_jobs.csv'):
            df = pd.read_csv('sample_jobs.csv', engine='python', on_bad_lines='skip')
        else:
            st.error("❌ No job data file found.")
            st.stop()
    except Exception as e:
        st.error(f"❌ Failed to load job data: {e}")
        st.stop()

    if df is None:
        st.error("⚠️ Job data could not be loaded.")
        st.stop()

    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace(':', '')
    if 'job_url' in df.columns and 'apply_link' not in df.columns:
        df['apply_link'] = df['job_url']
    df = df.dropna(subset=['job_title', 'company', 'location', 'apply_link'])
    df[['job_title', 'company', 'location']] = df[['job_title', 'company', 'location']].fillna('Unknown')

    # ✅ Ensure platform column exists and is filled
    if 'platform' not in df.columns:
        df['platform'] = 'CSV'
    else:
        df['platform'] = df['platform'].fillna('CSV')

    return df

# ------------------ Mock API Jobs ------------------
def fetch_jobs_from_mock_api():
    mock_jobs = [
        {"job_title": "Data Scientist", "company": "MockTech", "location": "Remote", "apply_link": "https://mocktech.com/apply/data-scientist", "platform": "Mock API"},
        {"job_title": "ML Engineer", "company": "AlgoWorks", "location": "Mumbai", "apply_link": "https://algoworks.com/careers/ml-engineer", "platform": "Mock API"},
        {"job_title": "BI Analyst", "company": "InsightX", "location": "Pune", "apply_link": "https://insightx.io/jobs/bi-analyst", "platform": "Mock API"}
    ]
    df = pd.DataFrame(mock_jobs)
    df['platform'] = df['platform'].fillna('Mock API')
    return df

# ------------------ QR Code Generator ------------------
def generate_qr(link):
    qr = qrcode.make(link)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer

# ------------------ Job Scoring ------------------
def score_job(row):
    score = 0
    title = row.get('job_title', '').lower()
    location = row.get('location', '').lower()
    link = row.get('apply_link', '')

    if 'data' in title: score += 2
    if 'analyst' in title: score += 1
    if 'remote' in location: score += 2
    if 'ml' in title or 'ai' in title: score += 2
    if pd.notna(link): score += 1
    return score

# ------------------ Recruiter Metrics ------------------
def show_metrics():
    if os.path.exists('application_log.csv'):
        log_df = pd.read_csv('application_log.csv')
        if not log_df.empty:
            st.metric("Total Applications", len(log_df))
            st.write("🏢 Top Companies Applied To:")
            st.table(log_df['Company'].value_counts().head(3))
            st.write("📍 Top Locations:")
            st.table(log_df['Location'].value_counts().head(3))
            st.write("🧠 Platform Breakdown:")
            st.table(log_df['Platform'].value_counts())
            st.write("🕒 Recent Applications")
            st.dataframe(log_df.tail(10))
        else:
            st.info("No applications logged yet.")
    else:
        st.info("No application log found.")

# ------------------ Main App ------------------
st.title("🚀 Job Application Dashboard")

try:
    source = st.sidebar.radio("📡 Job Source", ["CSV", "Mock API"])
    job_df = load_job_data() if source == "CSV" else fetch_jobs_from_mock_api()

    if not job_df.empty:
        location_filter = st.selectbox("📍 Filter by Location", ["All"] + sorted(job_df['location'].unique()))
        filtered_df = job_df if location_filter == "All" else job_df[job_df['location'] == location_filter]

        st.subheader("📋 Available Jobs")
        filtered_df['score'] = filtered_df.apply(score_job, axis=1)
        st.success(f"✅ {len(filtered_df)} jobs available")
        st.dataframe(filtered_df[['job_title', 'company', 'location', 'platform', 'score']])

        st.markdown("### 🔗 QR Codes for Apply Links")
        for _, row in filtered_df.iterrows():
            qr_img = generate_qr(row['apply_link'])
            st.image(qr_img, width=100, caption=f"{row['job_title']} – {row['company']}")

        st.markdown("### 🧠 Smart Apply")
        st.write(f"Ready to apply to {len(filtered_df)} jobs")
        if st.button("📨 Auto-Apply to All"):
            if resume:
                for _, row in filtered_df.iterrows():
                    log_application(
                        job_title=row['job_title'] if 'job_title' in row else 'Unknown',
                        company=row['company'] if 'company' in row else 'Unknown',
                        location=row['location'] if 'location' in row else 'Unknown',
                        status="Applied",
                        resume_name=resume.name,
                        apply_link=row['apply_link'] if 'apply_link' in row else 'N/A',
                        platform=row['platform'] if 'platform' in row else 'Unknown'
                    )
                st.success("✅ Applications submitted and logged successfully.")
            else:
                st.error("📎 Please upload your resume before applying.")
    else:
        st.subheader("📋 Available Jobs")
        st.warning("🚫 No job listings found.")

    st.subheader("📊 Application Tracker")
    show_metrics()

except Exception as e:
    st.error(f"⚠️ Unexpected error: {e}")

