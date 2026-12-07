# RedactGuard — PDF Privacy & Redaction Verification System

RedactGuard is an educational PDF inspection dashboard for Digital Forensics, Data Privacy and Data Loss Prevention (DLP).

## Features
- PDF upload and text-layer extraction with PyMuPDF
- Pattern detection for Pakistan CNIC-like values, email addresses, Pakistani mobile numbers and IPv4 addresses
- Heuristic inspection for dark filled shapes that intersect extractable text
- PDF metadata inspection (author, creator, producer, dates, etc.)
- Transparent rule-based privacy risk score
- Downloadable JSON report and extracted-text review copy
- Dark dashboard with layered gradients, subtle grid texture and glass-style panels

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, normally http://localhost:8501.

## Deploy on Streamlit Community Cloud
1. Open https://share.streamlit.io/
2. Choose **Create app** and connect this GitHub repository.
3. Select branch `main` and entrypoint `app.py`.
4. Deploy. Streamlit will provide the public live URL.

## Project structure

```text
RedactGuard/
├── app.py
├── core/
│   ├── __init__.py
│   ├── analyzer.py
│   └── report.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Security limitations
- A black rectangle drawn over text is not secure redaction if the underlying text remains in the PDF content stream.
- The geometric overlay check is heuristic, not a formal PDF redaction verifier.
- This version analyzes the PDF text layer and does not OCR scanned image-only pages.
- Pattern matches can be false positives. Review each match manually.
- The risk score is an educational indicator, not a compliance or security certification.
- The original PDF is never altered. Use a trusted PDF redaction tool to remove sensitive content, save a new copy, then re-run this inspection.

## Privacy
Analysis occurs in the Streamlit app process. For sensitive documents, prefer local execution. For public deployment, review the hosting provider's data-handling terms and avoid uploading confidential PDFs.
