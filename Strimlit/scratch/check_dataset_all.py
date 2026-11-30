import os, pandas as pd

p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset\tidak terpakai\Dataset.xlsx"
if os.path.exists(p):
    df = pd.read_excel(p)
    print("Dataset.xlsx columns:", list(df.columns))
    print(df.head(2))
    if 'Destinasi' in df.columns:
        print("Unique destinations in Dataset.xlsx:", df['Destinasi'].dropna().unique())
