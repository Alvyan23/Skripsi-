import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("app.py", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "DESTINASI" in line:
            print(f"app.py:{i+1}: {line.strip()}")
