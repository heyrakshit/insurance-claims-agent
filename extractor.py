"""PDF text extraction + field parsing for ACORD Automobile Loss Notice (FNOL)."""
import re
import pdfplumber

MANDATORY_FIELDS = [
    "policy_number", "policyholder_name", "incident_date",
    "incident_location", "incident_description", "claim_type",
    "estimated_damage", "claimant_name",
]


def extract_text_from_pdf(path: str) -> str:
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def _s(pattern, text, group=1, flags=re.IGNORECASE | re.MULTILINE):
    m = re.search(pattern, text, flags)
    return m.group(group).strip() if m else None


def _money(v):
    if not v:
        return None
    cleaned = re.sub(r"[^\d.]", "", v)
    try:
        return float(cleaned)
    except ValueError:
        return None


def _claim_type(text: str) -> str:
    t = text.lower()
    if re.search(r"\binjur(?:y|ies|ed)\b|\bbodily\b|\bmedical\b", t):
        return "injury"
    if re.search(r"\btheft\b|\bstolen\b", t):
        return "theft"
    if re.search(r"\bfire\b", t):
        return "fire"
    if re.search(r"\bvandal", t):
        return "vandalism"
    if re.search(r"\bcollision\b|\baccident\b|\bcrash\b|automobile loss", t):
        return "collision"
    if re.search(r"\bproperty\b", t):
        return "property"
    return "unknown"


def _attachments(text: str):
    found = []
    for kw in ["police report", "photo", "photograph", "estimate",
               "invoice", "witness statement", "acord 101", "additional remarks"]:
        if kw in text.lower():
            found.append(kw)
    return found


def extract_fields(text: str) -> dict:
    return {
        "policy_number": _s(r"POLICY\s*NUMBER[:\s]*([A-Z0-9\-]+)", text),
        "policyholder_name": _s(r"(?:NAME\s+OF\s+INSURED|INSURED\s*NAME|NAMED\s+INSURED)[:\s]+([A-Z][A-Za-z .,'\-]+?)(?:\n|MAILING|DOB|DATE)", text),
        "policy_effective_date": _s(r"EFFECTIVE\s*DATE[:\s]*([\d/\-]+)", text),
        "policy_expiration_date": _s(r"(?:EXPIRATION|EXPIRY)\s*DATE[:\s]*([\d/\-]+)", text),
        "incident_date": _s(r"DATE\s*OF\s*LOSS[^\d]{0,15}([\d/\-]+)", text),
        "incident_time": _s(r"TIME[^\d]{0,15}([\d:]+\s*(?:AM|PM)?)", text),
        "incident_location": _s(r"LOCATION\s*OF\s*LOSS[:\s]+([^\n]+)", text),
        "incident_description": _s(r"DESCRIPTION\s*OF\s*ACCIDENT[:\s]+([^\n]+(?:\n(?!ACORD)[^\n]+){0,4})", text),
        "claimant_name": _s(r"DRIVER(?:'S)?\s*NAME[^A-Za-z]{0,5}([A-Z][A-Za-z .,'\-]+)", text)
                          or _s(r"CLAIMANT[:\s]+([A-Z][A-Za-z .,'\-]+)", text),
        "claimant_contact": _s(r"(?:PRIMARY\s*PHONE|PHONE)[^\d\+]{0,10}([\+\d][\d\-\(\)\s]{6,})", text),
        "third_parties": _s(r"(?:OTHER\s*VEH|THIRD\s*PARTY)[:\s]+([^\n]+)", text),
        "asset_type": _s(r"MAKE[:\s]+([A-Za-z]+)", text),
        "asset_id": _s(r"V\.?I\.?N\.?[:\s]*([A-Z0-9]{6,})", text)
                     or _s(r"PLATE\s*NUMBER[:\s]*([A-Z0-9\-]+)", text),
        "estimated_damage": _money(_s(r"ESTIMATE\s*AMOUNT[:\s\$]*([\d,\.]+)", text)
                                    or _s(r"(?:ESTIMATED\s*DAMAGE|DAMAGE\s*AMOUNT)[:\s\$]*([\d,\.]+)", text)),
        "claim_type": _claim_type(text),
        "attachments": _attachments(text),
        "initial_estimate_provided": bool(
            _s(r"ESTIMATE\s*AMOUNT[:\s\$]*[\d,\.]+", text)
            or _s(r"ESTIMATED\s*DAMAGE[:\s\$]*[\d,\.]+", text)
        ),
    }


def find_missing_fields(data: dict):
    return [f for f in MANDATORY_FIELDS if data.get(f) in (None, "", [])]