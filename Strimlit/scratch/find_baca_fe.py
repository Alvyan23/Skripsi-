import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("forecasting_engine.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if any(k in line for k in ['def baca_dataset', 'baca_dataset', 'def siapkan_data', 'DESTINASI =', 'CONFIG =']):
        print(f"forecasting_engine.py:{i+1}: {line.strip()}")
