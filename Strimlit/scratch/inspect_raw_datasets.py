import os, pandas as pd

p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset"
for f in os.listdir(p):
    if f.endswith(".xlsx"):
        full_p = os.path.join(p, f)
        print(f"\n=== File: {f} ===")
        xl = pd.ExcelFile(full_p)
        print("Sheet names:", xl.sheet_names)
        df = pd.read_excel(full_p, sheet_name=0)
        print("Columns:", list(df.columns))
        print("Head(3):")
        print(df.head(3))
