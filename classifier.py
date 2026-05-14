"""Routing rules engine for FNOL claims."""

FRAUD_KEYWORDS = ["fraud", "inconsistent", "staged", "suspicious", "fabricated"]


def classify_claim(data: dict, missing: list) -> dict:
    routes, reasons = [], []

    # Rule 1: Missing mandatory fields -> Manual Review
    if missing:
        routes.append("Manual Review")
        reasons.append(f"Missing mandatory fields: {', '.join(missing)}")

    # Rule 2: Fraud indicators -> Investigation Flag
    desc = (data.get("incident_description") or "").lower()
    hits = [k for k in FRAUD_KEYWORDS if k in desc]
    if hits:
        routes.append("Investigation Flag")
        reasons.append(f"Suspicious keywords in description: {hits}")

    # Rule 3: Injury claim -> Specialist Queue
    if (data.get("claim_type") or "").lower() == "injury":
        routes.append("Specialist Queue")
        reasons.append("Claim type is 'injury' -> specialist required.")

    # Rule 4: High damage -> Fast-track
    dmg = data.get("estimated_damage")
    if dmg is not None and dmg >= 25000:
        routes.append("Fast-track")
        reasons.append(f"Estimated damage ${dmg:,.2f} >= $25,000.")

    # Default
    if not routes:
        routes.append("Standard Processing")
        reasons.append("No special rules triggered.")

    return {"recommendedRoute": routes, "reasoning": " | ".join(reasons)}