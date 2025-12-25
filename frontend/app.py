import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import json

# Configuration
API_URL = "http://localhost:8000"

st.set_page_config(page_title="AI Resume Screening", layout="wide", page_icon="🚀")

# Custom CSS for a colorful UI
st.markdown("""
    <style>
    .main {
        background-color: #0E1117;
    }
    .stButton>button {
        background: linear-gradient(45deg, #FF4B4B, #FF914D);
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(255, 75, 75, 0.4);
    }
    h1 {
        background: -webkit-linear-gradient(45deg, #00C9FF, #92FE9D);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
    }
    h2 {
        color: #FF4B4B !important;
    }
    h3 {
        color: #00C9FF !important;
    }
    .stMetric {
        background-color: #262730;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #FF4B4B;
    }
    .css-1d391kg {
        background-color: #262730;
        border-radius: 10px;
        padding: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 AI Resume Screening & Job Matching Platform")

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Upload Data", "Matching Engine", "Resume Analysis", "Analytics Dashboard"])

st.sidebar.divider()
if st.sidebar.button("Reset System"):
    try:
        requests.post(f"{API_URL}/reset")
        st.session_state.clear()
        st.sidebar.success("System Reset!")
        st.rerun()
    except:
        st.sidebar.error("Failed to reset")

if page == "Upload Data":
    st.header("📂 1. Upload Resumes & Job Description")
    
    # Resume Upload
    st.subheader("📄 Upload Resumes (PDF)")
    uploaded_files = st.file_uploader("Choose PDF files", type="pdf", accept_multiple_files=True)
    
    if st.button("Process Resumes"):
        if uploaded_files:
            files = [("files", (file.name, file, "application/pdf")) for file in uploaded_files]
            with st.spinner("Processing resumes..."):
                try:
                    response = requests.post(f"{API_URL}/upload-resumes", files=files)
                    if response.status_code == 200:
                        st.success(f"Success: {response.json()['message']}")
                    else:
                        st.error("Failed to upload resumes")
                except Exception as e:
                    st.error(f"Connection error: {e}")
        else:
            st.warning("Please upload at least one resume.")

    st.divider()

    # JD Upload
    st.subheader("📝 Upload Job Description")
    jd_option = st.radio("Input Method", ["Text Input", "PDF Upload"])
    
    if jd_option == "Text Input":
        jd_text = st.text_area("Paste Job Description Here", height=200)
        if st.button("Process JD Text"):
            if jd_text:
                with st.spinner("Processing JD..."):
                    try:
                        response = requests.post(f"{API_URL}/input-jd", json={"text": jd_text})
                        if response.status_code == 200:
                            st.success("JD Processed Successfully")
                            skills = response.json().get("skills_found", [])
                            st.write("Skills Extracted:")
                            st.write(", ".join([f"**{s}**" for s in skills]))
                        else:
                            st.error("Failed to process JD")
                    except Exception as e:
                        st.error(f"Connection error: {e}")
            else:
                st.warning("Please enter text.")
                
    else:
        jd_file = st.file_uploader("Choose JD PDF", type="pdf")
        if st.button("Process JD File"):
            if jd_file:
                files = {"file": (jd_file.name, jd_file, "application/pdf")}
                with st.spinner("Processing JD..."):
                    try:
                        response = requests.post(f"{API_URL}/upload-jd", files=files)
                        if response.status_code == 200:
                            st.success("JD Uploaded Successfully")
                            skills = response.json().get("skills_found", [])
                            st.write("Skills Extracted:")
                            st.write(", ".join([f"**{s}**" for s in skills]))
                        else:
                            st.error("Failed to upload JD")
                    except Exception as e:
                        st.error(f"Connection error: {e}")

elif page == "Matching Engine":
    st.header("🧠 2. Candidate Matching")
    
    # Configuration for weights
    with st.expander("⚙️ Configure Matching Weights", expanded=False):
        col1, col2, col3 = st.columns(3)
        w_semantic = col1.slider("Semantic Similarity", 0.0, 1.0, 0.4, 0.1)
        w_skills = col2.slider("Skill Match", 0.0, 1.0, 0.4, 0.1)
        w_exp = col3.slider("Experience Match", 0.0, 1.0, 0.2, 0.1)
        
        # Normalize
        total = w_semantic + w_skills + w_exp
        if total == 0:
            total = 1
        
        st.caption(f"Effective Weights: Semantic {w_semantic/total:.1%}, Skills {w_skills/total:.1%}, Experience {w_exp/total:.1%}")

    if st.button("Run Matching Algorithm"):
        with st.spinner("Calculating scores and generating insights..."):
            try:
                payload = {
                    "weights": {
                        "semantic": w_semantic/total,
                        "skills": w_skills/total,
                        "experience": w_exp/total
                    }
                }
                response = requests.post(f"{API_URL}/match", json=payload)
                if response.status_code == 200:
                    results = response.json()["results"]
                    st.session_state['match_results'] = results # Store for other pages
                    
                    # Display as table
                    df = pd.DataFrame(results)
                    # Clean up for display
                    display_df = df[['rank', 'filename', 'match_score', 'experience_years', 'quality_score', 'skills', 'missing_skills']]
                    display_df['match_score'] = display_df['match_score'].apply(lambda x: f"{x*100:.1f}%")
                    display_df['experience_years'] = display_df['experience_years'].apply(lambda x: f"{x} years")
                    
                    st.dataframe(display_df, use_container_width=True)
                    
                    # Export Button
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Export Results to CSV",
                        data=csv,
                        file_name='match_results.csv',
                        mime='text/csv',
                    )
                    
                else:
                    st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
            except Exception as e:
                st.error(f"Connection error: {e}")

elif page == "Resume Analysis":
    st.header("📊 3. Detailed Analysis")
    
    if 'match_results' in st.session_state:
        results = st.session_state['match_results']
        candidate_names = [r['filename'] for r in results]
        selected_candidate = st.selectbox("Select Candidate", candidate_names)
        
        candidate_data = next(r for r in results if r['filename'] == selected_candidate)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Score Breakdown")
            st.metric("Match Score", f"{candidate_data['match_score']*100:.1f}%")
            st.write("**Rank:**", candidate_data['rank'])
            st.write("**Experience:**", f"{candidate_data.get('experience_years', 0)} years")
            
            # Quality Score
            q_score = candidate_data.get('quality_score', 0)
            st.metric("Resume Quality Score", f"{q_score}/100")
            with st.expander("Quality Feedback"):
                for fb in candidate_data.get('quality_feedback', []):
                    st.write(fb)
            
            st.subheader("Skills Found")
            st.write(", ".join(candidate_data['skills']))
            
            st.subheader("Missing Skills")
            st.write(", ".join(candidate_data['missing_skills']))
            
        with col2:
            st.subheader("AI Summary & Reasoning")
            st.info(candidate_data['summary'])
            
    else:
        st.warning("Please run the matching engine first.")

elif page == "Analytics Dashboard":
    st.header("📈 4. Analytics Dashboard")
    
    try:
        response = requests.get(f"{API_URL}/analytics")
        if response.status_code == 200:
            data = response.json()
            
            # Summary Stats
            stats = data.get("summary_stats", {})
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Candidates", stats.get("total_candidates", 0))
            col2.metric("Average Score", f"{stats.get('average_score', 0)*100:.1f}%")
            col3.metric("Top Score", f"{stats.get('top_score', 0)*100:.1f}%")
            
            st.divider()
            
            # Charts
            c1, c2 = st.columns(2)
            
            with c1:
                st.subheader("Skill Distribution")
                skill_dist = data.get("skill_distribution", {})
                if skill_dist:
                    df_skills = pd.DataFrame(list(skill_dist.items()), columns=['Skill', 'Count'])
                    fig = px.bar(df_skills, x='Skill', y='Count', title="Top Skills")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No skill data available")
            
            with c2:
                st.subheader("Experience Distribution")
                exp_dist = data.get("experience_distribution", {})
                if exp_dist:
                    df_exp = pd.DataFrame(list(exp_dist.items()), columns=['Range', 'Count'])
                    fig = px.pie(df_exp, names='Range', values='Count', title="Experience Levels", hole=0.4)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No experience data available")
            
            st.divider()
            
            # Heatmap of Skills vs Candidates (Top 10)
            if 'match_results' in st.session_state:
                results = st.session_state['match_results']
                if results:
                    st.subheader("🔥 Skill Heatmap (Top Candidates)")
                    
                    # Prepare data for heatmap
                    # Rows: Candidates, Cols: Top Skills
                    top_candidates = results[:10]
                    candidate_names = [c['filename'] for c in top_candidates]
                    
                    # Get all unique skills from these candidates
                    all_skills = set()
                    for c in top_candidates:
                        all_skills.update(c['skills'])
                    
                    # Filter to top N most common skills to avoid clutter
                    skill_counts = {}
                    for s in all_skills:
                        skill_counts[s] = sum(1 for c in top_candidates if s in c['skills'])
                    
                    top_skills = sorted(skill_counts, key=skill_counts.get, reverse=True)[:15]
                    
                    heatmap_data = []
                    for c in top_candidates:
                        row = []
                        for s in top_skills:
                            row.append(1 if s in c['skills'] else 0)
                        heatmap_data.append(row)
                    
                    fig_heatmap = px.imshow(heatmap_data, 
                                          labels=dict(x="Skills", y="Candidates", color="Has Skill"),
                                          x=top_skills, 
                                          y=candidate_names,
                                          color_continuous_scale="Blues")
                    st.plotly_chart(fig_heatmap, use_container_width=True)

            st.subheader("Match Score Distribution")
            score_dist = data.get("score_distribution", [])
            if score_dist:
                fig_hist = px.histogram(x=score_dist, nbins=20, labels={'x': 'Score (%)'}, title="Score Histogram")
                st.plotly_chart(fig_hist, use_container_width=True)
            else:
                st.info("No match scores available yet. Run matching first.")
                
        else:
            st.error("Failed to fetch analytics")
            
    except Exception as e:
        st.error(f"Connection error: {e}")
