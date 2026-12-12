# Research Gap AI Assistant — Case Study 31

A prompt-driven Streamlit prototype that accepts a research topic and multiple PDF papers, extracts their text, runs a four-stage Gemini prompt chain, saves results in SQLite, and exports DOCX/PDF reports.

## 1. Requirements

- Python 3.10 or newer
- Internet connection for Gemini API calls
- Gemini API key from Google AI Studio
- Text-based research paper PDFs (scanned PDFs need OCR, which is not included in this first version)

## 2. Open the project in VS Code

Open the folder `research_gap_ai_prototype` in VS Code.

## 3. Create a virtual environment (Mac)

Open Terminal in VS Code and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

If activation succeeds, your terminal should show `(.venv)`.

## 4. Install libraries

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Add Gemini API key

1. Open Google AI Studio: https://aistudio.google.com/app/apikey
2. Create an API key.
3. In the project root, duplicate `.env.example` and rename the copy to `.env`.
4. Open `.env` and replace the placeholder with your key:

```env
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.8-flash
```

Never upload `.env` to GitHub or share your API key in screenshots.

If the selected model is not available to your account, change `GEMINI_MODEL` to a model currently listed in your Google AI Studio account.

## 6. Run the application

```bash
streamlit run app.py
```

The browser should open the Streamlit application. If it does not, copy the local URL printed in the terminal (usually http://localhost:8501).

## 7. First test

1. Select **New Analysis**.
2. Enter: `Black Holes and Their Effects on Space-Time`.
3. Upload at least two of your selected research paper PDFs.
4. Click **Start AI Analysis**.
5. Wait for all four Gemini stages.
6. Review each tab.
7. Download DOCX or PDF.
8. Open **Report History** to view saved reports.

For your first test, use the three papers already selected for the case study:
- https://arxiv.org/pdf/astro-ph/9904193
- https://arxiv.org/pdf/1906.11242
- https://arxiv.org/pdf/2009.05376

## 8. Project structure

```text
research_gap_ai_prototype/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── utils/
    ├── __init__.py
    ├── pdf_reader.py
    ├── prompts.py
    ├── gemini_service.py
    ├── database.py
    └── exporter.py
```

## 9. What each file does

- `app.py`: Streamlit interface, navigation, upload flow and report display.
- `utils/pdf_reader.py`: extracts text from uploaded PDF files and adds PDF page markers.
- `utils/prompts.py`: stores the four research-analysis prompts.
- `utils/gemini_service.py`: connects to Gemini and runs the four prompts sequentially.
- `utils/database.py`: creates SQLite database and stores report history.
- `utils/exporter.py`: creates downloadable DOCX and PDF reports.
- `.env`: stores the secret Gemini API key (create this yourself; do not commit it).

## 10. Known limitations

- The first version extracts selectable PDF text. Scanned/image-only PDFs require OCR and are not supported yet.
- Extracted text is capped per paper to control API cost and context length. Long papers may be truncated.
- The current independent-evidence audit compares claims with the supplied papers. It does not automatically search Crossref, Google Scholar, Semantic Scholar or other scholarly databases.
- Gemini output is not guaranteed to be correct. Verify every DOI, quote, page number, scientific statement and claimed research gap against the original sources.
- API availability, model names, quotas and pricing depend on the Google account and can change. Check current Google documentation.

## 11. Official documentation

- Google Gen AI Python SDK: https://googleapis.github.io/python-genai/
- Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Streamlit file uploader: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- Streamlit session state: https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
