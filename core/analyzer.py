import re
import fitz

PATTERNS = {
    "Email address": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "Pakistan CNIC-like number": re.compile(r"(?<!\d)\d{5}-\d{7}-\d(?!\d)|(?<!\d)\d{13}(?!\d)"),
    "Pakistan mobile number": re.compile(r"(?<!\w)(?:\+?92|0)3\d{2}[- ]?\d{7}(?!\w)"),
    "IPv4 address": re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
}

def analyze_pdf(pdf_bytes: bytes, filename: str) -> dict:
    """Inspect extractable PDF text, metadata and likely visual redaction overlays."""
    findings, redaction_checks, extracted_pages = [], [], []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        metadata = {key: str(value or "") for key, value in (doc.metadata or {}).items()}
        for page_no, page in enumerate(doc, start=1):
            text = page.get_text("text") or ""
            extracted_pages.append(text)
            for label, pattern in PATTERNS.items():
                for match in pattern.finditer(text):
                    findings.append({
                        "type": label, "page": page_no, "value": match.group(0),
                        "context": text[max(0, match.start()-45):min(len(text), match.end()+45)].replace("\n", " ")
                    })
            spans = []
            for block in page.get_text("dict").get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        if span.get("text", "").strip():
                            spans.append((fitz.Rect(span["bbox"]), span["text"]))
            for drawing in page.get_drawings():
                fill, rect = drawing.get("fill"), drawing.get("rect")
                if fill is None or rect is None or len(fill) < 3:
                    continue
                if max(fill[:3]) > 0.18 or rect.width < 8 or rect.height < 4:
                    continue
                hits = [value for box, value in spans if box.intersects(rect)]
                if hits:
                    redaction_checks.append({
                        "page": page_no, "overlay": "Dark filled shape",
                        "intersecting_text": " ".join(hits)[:180],
                        "status": "Review: text may remain beneath overlay"
                    })
        page_count = len(doc)
    metadata_keys = {"author", "creator", "producer", "creationDate", "modDate"}
    metadata_flags = sum(1 for key, value in metadata.items() if key in metadata_keys and value.strip())
    risk_score = min(100, len(findings) * 14 + len(redaction_checks) * 22 + metadata_flags * 3)
    return {
        "filename": filename, "page_count": page_count, "metadata": metadata,
        "findings": findings, "redaction_checks": redaction_checks,
        "redaction_flags": len(redaction_checks), "risk_score": risk_score,
        "metadata_flags": metadata_flags, "extracted_text": "\n\n".join(extracted_pages)
    }
