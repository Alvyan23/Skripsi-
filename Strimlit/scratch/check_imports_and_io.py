import sys, re
sys.stdout.reconfigure(encoding='utf-8')

for fname in ["app.py", "forecasting_engine.py", "admin_methods.py"]:
    print(f"\n=== {fname} ===")
    with open(fname, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            s = line.strip()
            if s.startswith("import ") or s.startswith("from ") or "assets" in s or "cache_hasil" in s or "tensorflow" in s or "keras" in s or "torch" in s:
                if not s.startswith("#") and len(s) < 160:
                    print(f"  L{i}: {s}")
