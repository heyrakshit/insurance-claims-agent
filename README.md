# Autonomous Insurance Claims Processing Agent

Lightweight Python agent that ingests FNOL (First Notice of Loss) documents,
extracts key fields, detects missing data, and routes each claim using a
rules engine — outputting structured JSON per claim.

## Approach
1. **Ingestion** — `pdfplumber` extracts raw text from each PDF; `.txt` is read directly.
2. **Field Extraction** — Regex patterns tuned to the ACORD Automobile Loss
   Notice (ACORD 2 2016/10) form labels (POLICY NUMBER, DATE OF LOSS, V.I.N.,
   ESTIMATE AMOUNT, DESCRIPTION OF ACCIDENT, etc.).
3. **Validation** — Mandatory fields list checked; any missing field is reported.
4. **Classification** — Rule engine applies:
   - `estimated_damage >= 25,000` → **Fast-track**
   - missing mandatory field → **Manual Review**
   - description contains `fraud`, `inconsistent`, `staged` → **Investigation Flag**
   - claim_type == `injury` → **Specialist Queue**
5. **Output** — Per-file `*.json` and a combined `all_claims.json`.
Output Format (JSON)
{
"extractedFields": {},
"missingFields": [],
"recommendedRoute": "",
"reasoning": ""
}

