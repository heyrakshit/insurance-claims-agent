"""Main entry point. Usage: python claims_agent.py input_docs/ output/"""
import os, sys, json
from extractor import extract_text_from_pdf, read_text_file, extract_fields, find_missing_fields
from classifier import classify_claim


def process_file(path: str) -> dict:
    text = extract_text_from_pdf(path) if path.lower().endswith(".pdf") else read_text_file(path)
    fields = extract_fields(text)
    missing = find_missing_fields(fields)
    routing = classify_claim(fields, missing)
    return {
        "sourceFile": os.path.basename(path),
        "extractedFields": fields,
        "missingFields": missing,
        "recommendedRoute": routing["recommendedRoute"],
        "reasoning": routing["reasoning"],
    }


def main(in_dir="input_docs", out_dir="output"):
    print(f"[START] Looking in folder: {os.path.abspath(in_dir)}")
    
    if not os.path.exists(in_dir):
        print(f"[ERROR] Folder '{in_dir}' does not exist!")
        return
    
    files = os.listdir(in_dir)
    print(f"[INFO] Found {len(files)} item(s) in {in_dir}: {files}")
    
    os.makedirs(out_dir, exist_ok=True)
    results = []
    
    for fn in sorted(files):
        if not fn.lower().endswith((".pdf", ".txt")):
            print(f"[SKIP] {fn} (not a .pdf or .txt)")
            continue
        print(f"[INFO] Processing {fn}")
        try:
            r = process_file(os.path.join(in_dir, fn))
            results.append(r)
            with open(os.path.join(out_dir, os.path.splitext(fn)[0] + ".json"), "w") as f:
                json.dump(r, f, indent=2)
            print(f"[OK] Saved JSON for {fn}")
        except Exception as e:
            print(f"[ERROR] Failed processing {fn}: {e}")
    
    with open(os.path.join(out_dir, "all_claims.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(f"[DONE] {len(results)} claim(s) processed -> {out_dir}/")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "input_docs",
         sys.argv[2] if len(sys.argv) > 2 else "output")