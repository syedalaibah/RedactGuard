import json
import streamlit as st
from core.analyzer import analyze_pdf
from core.report import build_report

st.set_page_config(page_title="RedactGuard | PDF Privacy Lab", page_icon="🛡️", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--line:rgba(155,170,210,.16);--muted:#929bb2;--cyan:#73e3dc}
html,body,[class*="css"]{font-family:Manrope,sans-serif}
.stApp{background:radial-gradient(ellipse at 15% 5%,#18233c 0,transparent 36%),radial-gradient(ellipse at 88% 18%,#24183b 0,transparent 30%),#090b12;color:#edf1fa}
.stApp:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.14;background-image:linear-gradient(rgba(130,160,220,.08) 1px,transparent 1px),linear-gradient(90deg,rgba(130,160,220,.08) 1px,transparent 1px);background-size:42px 42px;mask-image:linear-gradient(to bottom,black,transparent 85%)}
.block-container{padding-top:2rem;max-width:1450px}
.hero{padding:30px 34px;border:1px solid var(--line);border-radius:24px;background:linear-gradient(120deg,rgba(24,34,55,.92),rgba(18,20,36,.8));box-shadow:0 18px 80px #0005;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;width:320px;height:320px;right:-110px;top:-190px;border:1px solid #73e3dc55;border-radius:50%;box-shadow:0 0 0 24px #73e3dc0b,0 0 0 52px #73e3dc08}
.eyebrow{font:500 11px 'DM Mono';letter-spacing:2px;color:var(--cyan);text-transform:uppercase}
h1{font-size:clamp(34px,4vw,54px);letter-spacing:-2px;margin:8px 0;color:#f4f6ff}
.sub{color:#aab4c9;max-width:750px;font-size:15px;line-height:1.7}
.panel{background:linear-gradient(145deg,#151b2a,#101522);border:1px solid var(--line);border-radius:18px;padding:20px}
.metric{font:700 30px 'DM Mono';color:#f4f6ff}.metric-label{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted)}
.section{font-size:19px;font-weight:800;margin:22px 0 12px}.small{font-size:12px;color:var(--muted)}
div[data-testid="stFileUploader"]{background:#111827;border:1px dashed #64748b66;border-radius:16px;padding:12px}
.stButton>button{border-radius:11px;border:1px solid #73e3dc55;background:linear-gradient(100deg,#285d68,#51417b);color:white;font-weight:700}
.stDownloadButton>button{border-radius:10px;background:#182334;color:#dce7f5;border:1px solid #73e3dc55}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

st.markdown("""<div class="hero"><div class="eyebrow">Document assurance · digital forensics · DLP</div>
<h1>Redact<span style="color:#73e3dc">Guard</span></h1>
<div class="sub">A PDF privacy inspection workbench that checks extracted text, detects sensitive-data patterns, inspects document metadata, and looks for evidence that visual redactions may be incomplete.</div>
<div style="margin-top:20px;color:#8f9bb4;font:11px 'DM Mono'">LOCAL-FIRST ANALYSIS / PRIVACY EXPOSURE AUDIT / REPORT-READY</div></div>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🛡️ RedactGuard")
    st.caption("PDF Privacy & Redaction Verification")
    st.markdown("---")
    st.markdown("**Analysis modules**")
    for item in ["Text-layer inspection","Sensitive pattern detection","Redaction overlay checks","Metadata review","Risk scoring","JSON report"]:
        st.markdown("✓ " + item)
    st.markdown("---")
    st.caption("Upload only documents you are authorized to inspect.")
    st.caption("Build 1.0.0 · Educational security tool")

st.markdown('<div class="section">01 / Upload document</div>', unsafe_allow_html=True)
left, right = st.columns([1.35, 1])
with left:
    uploaded = st.file_uploader("Choose a PDF to inspect", type=["pdf"], help="Checks the PDF's existing text and drawing objects.")
with right:
    st.markdown('<div class="panel"><div class="eyebrow">What gets checked</div><p><b>Hidden text</b><br><span class="small">Text remains extractable beneath a visual cover.</span></p><p><b>Sensitive patterns</b><br><span class="small">CNIC-like values, email, phone and IP addresses.</span></p><p><b>Metadata</b><br><span class="small">Author, creator, producer and document properties.</span></p></div>', unsafe_allow_html=True)

if uploaded:
    if uploaded.size > 25 * 1024 * 1024:
        st.error("File exceeds the 25 MB limit.")
        st.stop()
    data = uploaded.getvalue()
    if not data.startswith(b"%PDF"):
        st.error("The uploaded file does not appear to be a valid PDF.")
        st.stop()
    with st.spinner("Inspecting PDF structure and text layer..."):
        result = analyze_pdf(data, uploaded.name)
    st.markdown('<div class="section">02 / Inspection overview</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    metrics = [("RISK SCORE", f"{result['risk_score']}/100"), ("FINDINGS", str(len(result["findings"]))),
               ("PAGES", str(result["page_count"])), ("REDACTION FLAGS", str(result["redaction_flags"]))]
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.markdown(f'<div class="panel"><div class="metric">{value}</div><div class="metric-label">{label}</div></div>', unsafe_allow_html=True)
    if result["risk_score"] >= 70:
        st.error("High privacy exposure indicated. Review findings before sharing.")
    elif result["risk_score"] >= 35:
        st.warning("Moderate privacy exposure indicated. Review flagged content and metadata.")
    else:
        st.success("No high-risk pattern detected by configured checks. This is not proof of complete sanitization.")
    t1, t2, t3 = st.tabs(["Findings", "Metadata", "Redaction verification"])
    with t1:
        if result["findings"]:
            st.dataframe(result["findings"], use_container_width=True, hide_index=True)
        else:
            st.info("No configured sensitive-data patterns detected in extractable text.")
    with t2:
        st.json(result["metadata"])
        st.caption("Metadata can disclose document history or authoring details.")
    with t3:
        st.markdown("**Important:** a black rectangle is only a visual overlay unless underlying content is removed.")
        if result["redaction_checks"]:
            st.dataframe(result["redaction_checks"], use_container_width=True, hide_index=True)
        else:
            st.info("No likely text-under-overlay cases detected by this geometric heuristic.")
        st.caption("This heuristic can produce false positives and false negatives.")
    report = build_report(uploaded.name, result)
    st.download_button("↓ Download JSON privacy report", json.dumps(report, indent=2, ensure_ascii=False),
                       file_name="redactguard_report.json", mime="application/json")
    st.download_button("↓ Download extracted text", result["extracted_text"],
                       file_name="pdf_extracted_text.txt", mime="text/plain")
    st.caption("RedactGuard does not modify the original PDF. Verify final redactions independently.")
else:
    st.markdown('<div class="panel" style="text-align:center;padding:38px;margin-top:12px"><div style="font-size:32px">⌁</div><h3>Awaiting document input</h3><p class="small">Upload a PDF to run the privacy exposure inspection.</p></div>', unsafe_allow_html=True)
st.markdown('<div style="margin-top:42px;border-top:1px solid #ffffff18;padding-top:16px;color:#69758c;font:10px DM Mono">REDACTGUARD / PRIVACY AWARENESS / NOT A CERTIFICATION OF PDF SANITIZATION</div>', unsafe_allow_html=True)
