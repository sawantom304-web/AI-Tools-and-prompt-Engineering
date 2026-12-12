# AI Tools and Prompt Engineering — Case Study 31

**Research Gap AI Assistant**: A prompt-driven Streamlit prototype, case study documentation, sample astrophysics research papers, workflow diagram, and end-to-end demonstration video for identifying evidence-based research gaps across multiple academic PDFs.

- **Student:** Om Sawant
- **Roll Number:** 150096725194
- **Cohort:** Jeff Bezos
- **Subject:** AI Tools and Prompt Engineering

---

## System Architecture

![AI Research Workflow Diagram](./AI%20Research%20Workflow%20Diagram.png)

### How It Works
1. **Input & PDF Parsing ([`pdf_reader.py`](./research_gap_ai_prototype/utils/pdf_reader.py)):** Users provide a research topic and upload multiple text-based research PDFs. `PyMuPDF` (`fitz`) extracts selectable text and retains `[PDF PAGE X]` markers (capped at 18,000 characters per paper).
2. **4-Stage Gemini Prompt Chain ([`prompts.py`](./research_gap_ai_prototype/utils/prompts.py), [`gemini_service.py`](./research_gap_ai_prototype/utils/gemini_service.py)):**
   - **Stage 1 — Individual Paper Analysis:** Summarizes each paper's objectives, methodology, findings, explicit limitations, future directions, and evidence page markers.
   - **Stage 2 — Common Theme Identification:** Compares papers to identify shared themes, distinct contributions, and scope boundaries.
   - **Stage 3 — Research Gap Identification:** Separates *Explicit* (author-stated) gaps from *Inferred* (cross-paper) gaps with Gap IDs, citations, and confidence ratings.
   - **Stage 4 — Independent Evidence Audit:** Cross-checks each candidate gap against the uploaded papers, flags overstatements, and marks claims needing external literature search.
3. **Persistence & Export ([`database.py`](./research_gap_ai_prototype/utils/database.py), [`exporter.py`](./research_gap_ai_prototype/utils/exporter.py)):** Results are stored in local SQLite (`research_gap.db`) for review under **Report History** and exported on demand as formatted `.docx` and `.pdf` reports.

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`research_gap_ai_prototype/`](./research_gap_ai_prototype/) | Full Streamlit prototype source code, prompt chain, SQLite storage, and DOCX/PDF exporters |
| [`research_gap_prototype_demo.mp4`](./research_gap_prototype_demo.mp4) | Narrated 1080p walkthrough video demonstrating the live prototype and pipeline |
| [`research_gap_prototype_demo.mp4.zip`](./research_gap_prototype_demo.mp4.zip) | Compressed archive of the demonstration video |
| [`AI Research Workflow Diagram.png`](./AI%20Research%20Workflow%20Diagram.png) | Visual architecture and pipeline diagram |
| [`AI Research Gap Case Study 31.docx`](./AI%20Research%20Gap%20Case%20Study%2031.docx) | Case study report document |
| [`Gemini prompt and output.pdf`](./Gemini%20prompt%20and%20output.pdf) | Prompt engineering iterations and Gemini sample outputs |
| [`Gemini Crosschecking Error Audit.docx.pdf`](./Gemini%20Crosschecking%20Error%20Audit.docx.pdf) | Crosschecking and error audit documentation |
| [`1906.11242v1.pdf`](./1906.11242v1.pdf) | Sample paper 1 (arXiv:1906.11242v1) |
| [`2009.05376v2.pdf`](./2009.05376v2.pdf) | Sample paper 2 (arXiv:2009.05376v2) |
| [`9904193v2.pdf`](./9904193v2.pdf) | Sample paper 3 (arXiv:astro-ph/9904193v2) |

---

## Quick Start (Prototype)

1. Navigate into the prototype directory and create a virtual environment:
   ```bash
   cd research_gap_ai_prototype
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey):
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY` (and `GEMINI_MODEL` if needed).
4. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```
5. Open the local URL printed by Streamlit (typically `http://localhost:8501`), go to **New Analysis**, enter a topic (e.g., `Black Holes and Their Effects on Space-Time`), and upload at least two sample PDFs from the root directory.

For detailed prototype setup and known limitations, see [`research_gap_ai_prototype/README.md`](./research_gap_ai_prototype/README.md).
