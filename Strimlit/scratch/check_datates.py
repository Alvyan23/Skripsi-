import os, pandas as pd

p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\DataTes.xlsx"
if os.path.exists(p):
    xl = pd.ExcelFile(p)
    print("DataTes.xlsx sheet names:", xl.sheet_names)
    for s in xl.sheet_names:
        df = pd.read_excel(p, sheet_name=s)
        print(f"Sheet {s} columns:", list(df.columns))
        print(df.head(2))
