import sys, os
sys.path.insert(0, ".")

import forecasting_engine as fe

# Uji apakah fungsi bisa ditambahkan dan dijalankan
from scratch.test_full_detect import deteksi_dan_baca_dataset

p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset\sayaicona cholil dataset.xlsx"
with open(p, "rb") as fp:
    b = fp.read()

dest, df = deteksi_dan_baca_dataset(b, "sayaicona cholil dataset.xlsx")
print(f"Detected: {dest}")
data_clean, info = fe.siapkan_data(df)
print("info keys:", list(info.keys()))
print(f"n: {info['n']}, awal: {info['awal']}, akhir: {info['akhir']}")
