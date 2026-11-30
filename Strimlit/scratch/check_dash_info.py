with open("app.py", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "def dash_info" in line or "def dash_skeleton" in line:
            print(f"app.py:{i+1}: {line.strip()}")
