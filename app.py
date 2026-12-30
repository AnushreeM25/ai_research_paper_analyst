
import streamlit as st
from pdf_report import generate_pdf
from comparer import (
    load_paper_jsons,
    build_comparison_table,
    generate_comparison_summary
)
from fresh_pdf_processor import process_uploaded_pdfs


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Research Paper Analyst",
    page_icon="📚",
    layout="wide"
)


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background: #F4F7FC;
    color: #25334A;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    color: #233B63 !important;
    font-weight: 700 !important;
}

p, label, li {
    color: #45546B;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #EDF2FA;
}

.stButton > button {
    background: #294875;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 0.65rem 1.2rem;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #1D3457;
    color: white;
}

.stDownloadButton > button {
    background: #E5ECF8;
    color: #294875;
    border: 1px solid #C9D6EC;
    border-radius: 9px;
    font-weight: 600;
    width: 100%;
}

/* Saved Demo Button */
div.st-key-saved_demo button {
    background-color: #E8EEF9 !important;
    color: #243B63 !important;
    border: 1px solid #C9D6EC !important;
    border-radius: 8px;
    font-weight: 600;
}

div.st-key-saved_demo button:hover {
    background-color: #D7E3F7 !important;
    color: #243B63 !important;
}

.stDownloadButton > button:hover {
    background: #D5E1F3;
    color: #233B63;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #A8B9D3;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DCE4F0;
    border-radius: 10px;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

hr {
    border-color: #DCE4F0;
}

.hero {
    background: linear-gradient(115deg, #20395F, #426798);
    padding: 36px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    font-size: 36px;
    margin-bottom: 8px;
}

.hero p {
    color: #E2EAF5 !important;
    font-size: 16px;
    margin-bottom: 0;
}

.section-card {
    background: white;
    border: 1px solid #E0E7F1;
    border-radius: 14px;
    padding: 22px;
    margin-bottom: 15px;
}

.section-caption {
    color: #718096;
    font-size: 14px;
}

.small-heading {
    color: #294875;
    font-weight: 700;
    font-size: 19px;
}

</style>
""", unsafe_allow_html=True)




# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>AI Research Paper Analyst</h1>
    <p>
        Your intelligent research workspace to extract,
        analyse and compare multiple research papers.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- OVERVIEW ----------------

st.markdown("### Your Research Workspace")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="section-card">
        <div class="small-heading">📚 Research Papers</div>
        <div class="section-caption">
            Analyse up to five papers at a time.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="section-card">
        <div class="small-heading">🤖 AI Analysis</div>
        <div class="section-caption">
            Extract methodology, datasets, results and limitations.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="section-card">
        <div class="small-heading">📊 Smart Comparison</div>
        <div class="section-caption">
            Compare findings and download your reports.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ---------------- RESULTS DISPLAY FUNCTION ----------------

def display_results(papers, prefix, summary_text=None):

    comparison_df = build_comparison_table(papers)

    if summary_text is None:
        summary_text = generate_comparison_summary(papers)

    st.success(
        f"Analysis completed successfully for {len(papers)} research papers!"
    )

    metric1, metric2 = st.columns(2)

    with metric1:
        st.metric("Papers Analysed", len(papers))

    with metric2:
        st.metric("Comparison Fields", len(comparison_df))

    st.markdown("### 📊 Side-by-Side Comparison")

    st.dataframe(
        comparison_df,
        use_container_width=True,
        height=420
    )

    st.markdown("### 📝 Research Comparison Summary")

    with st.container(border=True):
        st.markdown(summary_text)

    st.markdown("### 📥 Download Your Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.download_button(
            "📄 Download CSV",
            data=comparison_df.to_csv().encode("utf-8"),
            file_name="paper_comparison.csv",
            mime="text/csv",
            key=f"{prefix}_csv"
        )

    with col2:
        st.download_button(
            "📝 Download Summary",
            data=summary_text,
            file_name="comparison_summary.txt",
            mime="text/plain",
            key=f"{prefix}_txt"
        )

    with col3:
        pdf_data = generate_pdf(comparison_df, summary_text)

        st.download_button(
            "📕 Download PDF Report",
            data=pdf_data,
            file_name="research_paper_comparison.pdf",
            mime="application/pdf",
            key=f"{prefix}_pdf"
        )


# ---------------- SAVED DEMO ----------------

st.divider()

st.markdown("## 1. Saved Research Analysis")

st.markdown("""
<div class="section-caption">
Explore the comparison of five previously analysed research papers.
This saved demonstration works without making new Gemini API calls.
</div>
""", unsafe_allow_html=True)

with st.container(border=True):

    st.markdown("#### 📚 Explore Previous Analysis")

    st.write(
        "Load the existing research paper comparison "
        "and view its results and downloadable reports."
    )

    if st.button("Load Saved Demo", key="saved_demo"):

        try:
            papers = load_paper_jsons("integrated_results")

            if not papers:
                st.warning("No saved paper files found.")

            else:
                with open(
                    "saved_comparison_summary.txt",
                    "r",
                    encoding="utf-8"
                ) as file:
                    summary = file.read()

                st.session_state.saved_papers = papers
                st.session_state.saved_summary = summary

        except Exception as e:
            st.error(f"Saved Demo error: {e}")


if "saved_papers" in st.session_state:

    display_results(
        st.session_state.saved_papers,
        "saved",
        st.session_state.saved_summary
    )


# ---------------- FRESH PDF ANALYSIS ----------------

st.divider()

st.markdown("## 2. Analyse New Research Papers")

st.markdown("""
<div class="section-caption">
Upload new research papers to extract information using Gemini AI
and generate a fresh comparison.
</div>
""", unsafe_allow_html=True)

with st.container(border=True):

    st.markdown("#### 📂 Upload Your Research Papers")

    st.write(
        "Select between 1 and 5 PDF research papers for analysis."
    )

    uploaded_files = st.file_uploader(
        "Choose research paper PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        key="fresh_pdf_uploader"
    )

    if uploaded_files:

        st.info(f"{len(uploaded_files)} PDF(s) selected.")

        if len(uploaded_files) > 5:
            st.error("Maximum limit is 5 PDFs. Please select 5 or fewer.")

        else:

            if st.button(
                "🚀 Analyse Uploaded Papers",
                key="analyse_fresh"
            ):

                try:
                    progress_text = st.empty()

                    with st.spinner(
                        "Extracting and analysing your research papers..."
                    ):

                        def update_progress(message):
                            progress_text.info(message)

                        fresh_papers = process_uploaded_pdfs(
                            uploaded_files,
                            progress_callback=update_progress
                        )

                        st.session_state.fresh_papers = fresh_papers
                        st.session_state.pop("fresh_summary", None)

                    progress_text.success("All papers analysed successfully!")

                except Exception as e:
                    st.error(f"Fresh analysis error: {e}")


if "fresh_papers" in st.session_state:

    display_results(
        st.session_state.fresh_papers,
        "fresh"
    )


# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">
    <p style="color:#8290A5; font-size:13px;">
        AI Research Paper Analyst | Intelligent Research Comparison
    </p>
</div>
""", unsafe_allow_html=True)
