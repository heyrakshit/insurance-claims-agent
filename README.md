# Autonomous Insurance Claims Processing Agent

Lightweight Python agent that ingests FNOL (First Notice of Loss) documents, extracts key fields, detects missing data, and routes each claim using a rules engine — outputting structured JSON per claim.

## Approach

**Ingestion** — `pdfplumber` extracts raw text from each PDF; `.txt` files are read directly.

**Field Extraction** — Regex patterns are tuned to the ACORD Automobile Loss Notice form labels such as `POLICY NUMBER`, `DATE OF LOSS`, `V.I.N.`, `ESTIMATE AMOUNT`, and `DESCRIPTION OF ACCIDENT`.

**Validation** — A mandatory fields list is checked, and any missing field is reported.

**Classification** — A simple rules engine applies:
- `estimated_damage >= 25000` → `Fast-track`
- Missing mandatory field → `Manual Review`
- Description contains `fraud`, `inconsistent`, or `staged` → `Investigation Flag`
- `claim_type == injury` → `Specialist Queue`

**Output** — Generates one structured `.json` file per claim and a combined `all_claims.json`.

## Output Format

```json
{
  "extractedFields": {},
  "missingFields": [],
  "recommendedRoute": "",
  "reasoning": ""
}
```

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Place input claim documents inside the `input/` folder.

3. Run the project:
   ```bash
   python main.py
   ```

4. Check generated JSON files in the `output/` folder.

## Tech Stack

- Python
- pdfplumber
- Regular Expressions
- JSON

## Notes

This solution is designed to be simple, modular, and easy to extend for additional document formats or more advanced extraction logic.