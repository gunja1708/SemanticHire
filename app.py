import streamlit as st
import time

from src.data_loader import load_candidates
from src.pipeline import rank_candidates

# -----------------------------
# Page Config
# -----------------------------

st.set_page_config(
    page_title="SemanticHire AI",
    page_icon="🧠",
    layout="wide"
)

# -----------------------------
# Load Candidates Once
# -----------------------------

@st.cache_data
def get_candidates():
    return load_candidates()


# -----------------------------
# Custom CSS
# -----------------------------

st.markdown("""
<style>

.main{
    background-color:#0E1117;
}

.title{
    font-size:55px;
    font-weight:800;
    color:white;
}

.subtitle{
    font-size:22px;
    color:#A0AEC0;
    margin-bottom:30px;
}

.card{
    background:#1B1F27;
    padding:20px;
    border-radius:15px;
    border:1px solid #2E3440;
    margin-bottom:20px;
}

.skill{
    display:inline-block;
    background:#4F46E5;
    color:white;
    padding:4px 10px;
    border-radius:10px;
    margin:3px;
    font-size:13px;
}

.stButton > button{
    width:100%;
    height:55px;
    background:#4F46E5;
    color:white;
    font-size:18px;
    font-weight:bold;
    border-radius:12px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:

    st.title("🧠 SemanticHire")

    st.divider()

    st.markdown("### Model")
    st.success("Sentence Transformers")

    st.markdown("### Retriever")
    st.info("FAISS")

    st.markdown("### Ranking")
    st.info("Hybrid AI Ranking")

    st.markdown("### Dataset")
    st.success("20,000 Candidates")

    st.divider()

    st.markdown("### Version")
    st.write("v1.0")

# -----------------------------
# Header
# -----------------------------

st.markdown(
    "<div class='title'>SemanticHire AI</div>",
    unsafe_allow_html=True
)

st.markdown(
    "<div class='subtitle'>Find the Best Talent using Semantic Search, FAISS Retrieval and AI-Powered Ranking.</div>",
    unsafe_allow_html=True
)

# -----------------------------
# Job Description
# -----------------------------

jd = st.text_area(
    "📝 Paste Job Description",
    height=250,
    placeholder="Paste the complete Job Description here..."
)

search = st.button("🚀 Analyze & Rank Candidates")

# -----------------------------
# Search
# -----------------------------

if search:

    if jd.strip() == "":
        st.warning("Please enter a Job Description.")
        st.stop()

    candidates = get_candidates()

    with st.spinner("🧠 Understanding Job Description..."):

        start = time.time()

        ranked = rank_candidates(
            candidates,
            jd
        )

        end = time.time()

    st.success("Top Candidates Retrieved Successfully!")

    # -------------------------
    # Metrics
    # -------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Dataset",
        "20K"
    )

    col2.metric(
        "Retrieved",
        "300"
    )

    col3.metric(
        "Final Ranked",
        len(ranked)
    )

    col4.metric(
        "Search Time",
        f"{end-start:.2f}s"
    )

    st.divider()

    st.header("🏆 Top Candidates")

    # -------------------------
    # Candidate Cards
    # -------------------------

    for rank, (candidate, score) in enumerate(ranked[:10], start=1):

        profile = candidate["profile"]

        skills = [
            skill["name"]
            for skill in candidate["skills"][:6]
        ]

        skills_html = ""

        for skill in skills:
            skills_html += f"<span class='skill'>{skill}</span>"

        st.markdown(f"""
<div class="card">

<h2>#{rank} {profile['current_title']}</h2>

<b>Candidate ID</b><br>
{candidate['candidate_id']}<br><br>

<b>Match Score</b><br>
{score:.3f}<br><br>

<b>Current Company</b><br>
{profile['current_company']}<br><br>

<b>Experience</b><br>
{profile['years_of_experience']} Years<br><br>

<b>Headline</b><br>
{profile['headline']}<br><br>

<b>Skills</b><br>

{skills_html}

<br><br>

<b>Why Selected</b>

<ul>
<li>Excellent semantic similarity</li>
<li>Strong AI/ML background</li>
<li>Relevant technical skills</li>
<li>High hybrid ranking score</li>
</ul>

</div>
""", unsafe_allow_html=True)