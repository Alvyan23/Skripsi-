import io, os, re, pandas as pd

KANONIK_DEST = [
    "Makam Syaikhona Kholil",
    "Kolla Langgundi",
    "Makam Sunan Cendana",
    "Makam Air Mata Ibu",
    "Gunung Geger"
]

DEST_MATCH_RULES = {
    "Makam Syaikhona Kholil": ["syaikhona", "syeichona", "syeikhona", "kholil", "cholil", "sayaicona", "syaikona"],
    "Kolla Langgundi": ["langgundi", "langgundih", "labgudih", "kolla"],
    "Makam Sunan Cendana": ["cendana"],
    "Makam Air Mata Ibu": ["air mata", "airmata"],
    "Gunung Geger": ["geger"]
}

def cocokkan_nama_destinasi(teks):
    if not teks or not isinstance(teks, str):
        return None
    t = re.sub(r"[^a-z0-9]", " ", teks.lower()).strip()
    if not t:
        return None
    # 1. Cek langsung kecocokan persis kanonik
    for k in KANONIK_DEST:
        k_clean = re.sub(r"[^a-z0-9]", " ", k.lower()).strip()
        if k_clean == t or k_clean in t:
            return k
    # 2. Cek kata kunci spesifik
    for k, keywords in DEST_MATCH_RULES.items():
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', t) or kw in t:
                return k
    return None

def deteksi_dan_baca_dataset(file_bytes, filename):
    name = (filename or "").lower()
    bio = io.BytesIO(file_bytes)
    
    # Skenario 1: Cek nama file terlebih dahulu jika sangat jelas
    dest_from_file = cocokkan_nama_destinasi(filename)

    # Baca file
    if name.endswith(".csv"):
        try:
            df = pd.read_csv(bio, sep=None, engine="python")
        except Exception:
            bio.seek(0)
            df = pd.read_csv(bio)
        sheets = []
    else:
        xls = pd.ExcelFile(bio)
        sheets = xls.sheet_names
        
        # Cek apakah ada nama sheet yang cocok dengan destinasi
        matched_sheet = None
        dest_from_sheet = None
        for s in sheets:
            d = cocokkan_nama_destinasi(s)
            if d:
                matched_sheet = s
                dest_from_sheet = d
                break
                
        if matched_sheet:
            df = pd.read_excel(xls, sheet_name=matched_sheet)
            return dest_from_sheet, df
        else:
            df = pd.read_excel(xls, sheet_name=0)

    # Cek kolom 'destinasi', 'wisata', dll di dataframe
    low_cols = {str(c).strip().lower(): c for c in df.columns}
    dest_col = next((low_cols[k] for k in ["destinasi", "wisata", "nama destinasi", "lokasi", "tempat wisata", "objek wisata"] if k in low_cols), None)
    
    if dest_col is not None:
        vals = df[dest_col].dropna().astype(str).tolist()
        for v in vals:
            d = cocokkan_nama_destinasi(v)
            if d:
                return d, df

    # Cek nama kolom dataframe apakah ada yang cocok nama destinasi
    for c in df.columns:
        d = cocokkan_nama_destinasi(str(c))
        if d:
            return d, df

    # Jika isi dataframe tidak menyebutkan destinasi, gunakan deteksi dari nama file
    if dest_from_file:
        return dest_from_file, df

    return None, df

# Test DataTes.xlsx
p_dt = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\DataTes.xlsx"
if os.path.exists(p_dt):
    with open(p_dt, "rb") as f:
        b = f.read()
    d, df = deteksi_dan_baca_dataset(b, "DataTes.xlsx")
    print(f"DataTes.xlsx -> Destinasi: {d}, shape: {df.shape}")

# Test individual files
p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset"
for f in os.listdir(p):
    if f.endswith(".xlsx") and not f.startswith("~$"):
        with open(os.path.join(p, f), "rb") as fp:
            b = fp.read()
        d, df = deteksi_dan_baca_dataset(b, f)
        print(f"{f} -> Destinasi: {d}, shape: {df.shape}")
