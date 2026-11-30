import os, sys
sys.path.insert(0, ".")
from scratch.test_auto_detect import deteksi_destinasi_dari_file

p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset\sayaicona cholil dataset.xlsx"
with open(p, "rb") as fp:
    b = fp.read()

dest_found, df_found, s_idx = deteksi_destinasi_dari_file(b, "data_uji_coba_123.xlsx")
print(f"File data_uji_coba_123.xlsx -> Destinasi: {dest_found}")
