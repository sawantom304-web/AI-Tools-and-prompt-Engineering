import os
from dotenv import load_dotenv
import streamlit as st

from utils.pdf_reader import extract_pdf_text
from utils.gemini_service import run_four_stage_pipeline
from utils.database import initialize_database, save_report, list_reports, get_report
from utils.exporter import make_docx, make_pdf, STAGE_TITLES

load_dotenv()
initialize_database()

st.set_page_config(
    page_title="Research Gap AI Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    .hero {
        padding: 1.5rem 1.7rem; border-radius: 18px;
        background: linear-gradient(120deg, #102a43, #176b87);
        color: white; margin-bottom: 1.2rem;
    }
    .hero h1 {color: white; margin-bottom: .3rem;}
    .muted {color: #637381;}
    div[data-testid="stMetric"] {
        background-color: var(--secondary-background-color);
        padding: 14px;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.25);
    }
</style>
""", unsafe_allow_html=True)

if "current_results" not in st.session_state:
    st.session_state.current_results = None
if "current_topic" not in st.session_state:
    st.session_state.current_topic = ""
if "current_papers" not in st.session_state:
    st.session_state.current_papers = []

with st.sidebar:
    st.title("🔬 Research Gap AI")
    page = st.radio(
        "Navigation",
        ["Dashboard", "New Analysis", "Report History", "About"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Case Study 31 · AI Tools and Prompt Engineering")
    api_ready = bool(os.getenv("GEMINI_API_KEY"))
    st.caption("Gemini API: " + ("Connected key detected" if api_ready else "API key not configured"))

def show_results(topic, paper_names, results):
    st.markdown(f"### Analysis results")
    st.caption(f"Research topic: {topic}")
    tabs = st.tabs(list(STAGE_TITLES.values()))
    for tab, key in zip(tabs, STAGE_TITLES.keys()):
        with tab:
            st.markdown(results.get(key, "No output available."))

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Download DOCX Report",
            data=make_docx(topic, paper_names, results),
            file_name="research_gap_analysis.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "⬇️ Download PDF Report",
            data=make_pdf(topic, paper_names, results),
            file_name="research_gap_analysis.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

if page == "Dashboard":
    st.markdown("""
    <div class="hero">
      <h1>Research Gap AI Assistant</h1>
      <p>Analyse research papers, discover themes and identify evidence-based research gaps.</p>
    </div>
    """, unsafe_allow_html=True)
    reports = list_reports()
    m1, m2, m3 = st.columns(3)
    m1.metric("Saved reports", len(reports))
    m2.metric("Workflow stages", 4)
    m3.metric("AI engine", "Gemini API")
    st.subheader("How it works")
    steps = [
        ("01", "Upload papers", "Add at least two research-paper PDFs."),
        ("02", "Extract text", "The application extracts text and page markers."),
        ("03", "Run Gemini prompts", "Four prompt stages analyse and compare the papers."),
        ("04", "Review and export", "Check evidence and download your report."),
    ]
    cols = st.columns(4)
    for col, (number, title, desc) in zip(cols, steps):
        with col:
            st.markdown(f"### {number}")
            st.markdown(f"**{title}**")
            st.caption(desc)
    st.subheader("Recent reports")
    if reports:
        for report in reports[:5]:
            with st.container(border=True):
                st.write(f"**{report['topic']}**")
                st.caption(f"Report #{report['id']} · {report['created_at']}")
    else:
        st.info("No reports yet. Open New Analysis to run your first research analysis.")

elif page == "New Analysis":
    st.markdown("## New Research Analysis")
    st.write("Enter a topic and upload multiple research papers in PDF format.")
    with st.form("analysis_form"):
        topic = st.text_input(
            "Research topic",
            placeholder="e.g. Black Holes and Their Effects on Space-Time",
        )
        uploaded_files = st.file_uploader(
            "Upload research paper PDFs",
            type=["pdf"],
            accept_multiple_files=True,
            help="For the first test, upload 2–3 papers. Text-based PDFs work best.",
        )
        submitted = st.form_submit_button("🚀 Start AI Analysis", use_container_width=True)

    if submitted:
        if not os.getenv("GEMINI_API_KEY"):
            st.error("Gemini API key missing. Add GEMINI_API_KEY to your .env file and restart Streamlit.")
        elif not topic.strip():
            st.warning("Please enter a research topic.")
        elif len(uploaded_files) < 2:
            st.warning("Upload at least two research papers to compare them.")
        else:
            try:
                papers = []
                with st.status("Reading and extracting PDF text...", expanded=True) as status:
                    for file in uploaded_files:
                        st.write(f"Extracting: {file.name}")
                        paper = extract_pdf_text(file)
                        papers.append(paper)
                        if paper["truncated"]:
                            st.warning(f"{file.name}: text was truncated to fit the prototype input limit.")
                    status.update(label="PDF extraction completed.", state="complete")

                progress = st.progress(0)
                status_text = st.empty()

                def update_progress(index, name):
                    status_text.info(f"Gemini is running: {name}")
                    progress.progress(int(index / 4 * 100))

                with st.spinner("Gemini is analysing your papers. This may take a few minutes..."):
                    results = run_four_stage_pipeline(topic.strip(), papers, update_progress)

                progress.progress(100)
                status_text.success("All four analysis stages completed.")

                paper_names = [p["filename"] for p in papers]
                report_id = save_report(topic.strip(), paper_names, results)
                st.session_state.current_results = results
                st.session_state.current_topic = topic.strip()
                st.session_state.current_papers = paper_names
                st.success(f"Analysis saved successfully. Report ID: {report_id}")

            except Exception as error:
                st.error(f"Something went wrong: {error}")
                st.exception(error)

    if st.session_state.current_results:
        show_results(
            st.session_state.current_topic,
            st.session_state.current_papers,
            st.session_state.current_results,
        )

elif page == "Report History":
    st.markdown("## Report History")
    reports = list_reports()
    if not reports:
        st.info("No saved reports yet.")
    else:
        for report in reports:
            with st.expander(f"#{report['id']} · {report['topic']} · {report['created_at']}"):
                st.write("Papers: " + ", ".join(__import__("json").loads(report["paper_names"])))
                if st.button("Open this report", key=f"open_{report['id']}"):
                    selected = get_report(report["id"])
                    st.session_state.current_results = selected["results"]
                    st.session_state.current_topic = selected["topic"]
                    st.session_state.current_papers = selected["paper_names"]
                    st.session_state.opened_report_id = report["id"]
        if st.session_state.current_results:
            show_results(
                st.session_state.current_topic,
                st.session_state.current_papers,
                st.session_state.current_results,
            )

elif page == "About":
    st.markdown("## About this prototype")
    st.write(
        "This is a prompt-driven research assistant prototype for Case Study 31. "
        "It does not train a machine-learning model. It uses Gemini through the API "
        "to analyse user-supplied research-paper text."
    )
    st.warning(
        "The current validation stage checks the claims against the uploaded papers. "
        "It does not perform a live scholarly database search or prove global novelty. "
        "Always verify the DOI, quotations, page references and research-gap claims manually."
    )
    st.markdown("### Student details")
    st.write("**Name:** Om Sawant")
    st.write("**Roll Number:** 150096725194")
    st.write("**Cohort:** Jeff Bezos")
    st.write("**Subject:** AI Tools and Prompt Engineering")
