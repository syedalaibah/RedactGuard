from datetime import datetime, timezone

def build_report(filename: str, result: dict) -> dict:
    return {
        "product": "RedactGuard",
        "report_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "document": filename,
        "risk_score": result["risk_score"],
        "summary": {
            "pages": result["page_count"],
            "sensitive_pattern_matches": len(result["findings"]),
            "possible_visual_redaction_overlays": result["redaction_flags"],
            "metadata_fields_present": result["metadata_flags"]
        },
        "findings": result["findings"],
        "redaction_checks": result["redaction_checks"],
        "metadata": result["metadata"],
        "limitations": [
            "Pattern matches are indicators and require human verification.",
            "The overlay intersection check is heuristic and can produce false positives or false negatives.",
            "This tool does not certify that a PDF has been securely sanitized.",
            "Scanned image-only text is not OCR-processed in this version.",
            "The original PDF is not modified."
        ]
    }
