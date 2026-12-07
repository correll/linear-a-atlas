"""Add or replace findings by id (idempotent). Usage: python3 analysis/findings_add.py file.json"""
import json, sys
F = json.load(open("data/findings.json"))
new = json.load(open(sys.argv[1]))
ids = {f["id"] for f in new}
F = [f for f in F if f["id"] not in ids] + new
json.dump(F, open("data/findings.json", "w"), ensure_ascii=False, indent=1)
print(len(F), "findings")
