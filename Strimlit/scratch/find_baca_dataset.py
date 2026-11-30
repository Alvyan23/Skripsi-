import sys, re
sys.stdout.reconfigure(encoding='utf-8')

for fname in ['user_methods.py', 'admin_methods.py', 'app.py']:
    print(f"=== {fname} ===")
    with open(fname, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if any(k in line for k in ['def baca_dataset', 'baca_dataset(', 'def siapkan_data', 'DESTINASI =', 'CONFIG =']):
                print(f"{i+1}: {line.strip()}")
