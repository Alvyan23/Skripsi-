import os, io, re, pandas as pd

KANONIK_DEST = [
    "Makam Syaikhona Kholil",
    "Kolla Langgundi",
    "Makam Sunan Cendana",
    "Makam Air Mata Ibu",
    "Gunung Geger"
]

DEST_MATCH_RULES = {
    "Makam Syaikhona Kholil": ["syaikhona", "syeichona", "kholil", "cholil", "sayaicona"],
    "Kolla Langgundi": ["langgundi", "langgundih", "labgudih", "kolla"],
    "Makam Sunan Cendana": ["cendana"],
    "Makam Air Mata Ibu": ["air mata", "airmata"],
    "Gunung Geger": ["geger"]
}

def cocokkan_nama_destinasi(teks):
    if not teks or not isinstance(teks, str):
        return None
    t = re.sub(r"[^a-z0-9]", " ", teks.lower()).strip()
    for k in KANONIK_DEST:
        k_clean = re.sub(r"[^a-z0-9]", " ", k.lower()).strip()
        if k_clean in t or t in k_clean:
            return k
    for k, keywords in DEST_MATCH_RULES.items():
        for kw in keywords:
            if kw in t:
                return k
    return None

def deteksi_destinasi_dari_file(file_bytes, filename):
    bio = io.BytesIO(file_bytes)
    name = (filename or "").lower()
    
    # 1. Cek isi dataframe (kolom Destinasi / Wisata / Lokasi)
    try:
        if name.endswith(".csv"):
            try:
                df = pd.read_csv(bio, sep=None, engine="python")
            except Exception:
                bio.seek(0)
                df = pd.read_csv(bio)
            sheets = []
        else:
            xl = pd.ExcelFile(bio)
            sheets = xl.sheet_names
            df = pd.read_excel(xl, sheet_name=0)
            
        # Cek kolom bertema destinasi
        low_cols = {c.lower(): c for c in df.columns}
        dest_col = next((low_cols[k] for k in ["destinasi", "wisata", "nama destinasi", "lokasi", "tempat wisata", "objek wisata"] if k in low_cols), None)
        if dest_col is not None:
            vals = df[dest_col].dropna().astype(str).tolist()
            for v in vals:
                d = cocokkan_nama_destinasi(v)
                if d:
                    return d, df, 0
                    
        # Cek nama kolom apakah ada nama destinasi
        for c in df.columns:
            d = cocokkan_nama_destinasi(c)
            if d:
                return d, df, 0
                
        # Cek sheet names jika ada banyak sheet
        for idx, s in enumerate(sheets):
            d = cocokkan_nama_destinasi(s)
            if d:
                bio.seek(0)
                df_s = pd.read_excel(bio, sheet_name=idx)
                return d, df_s, idx
    except Exception as e:
        print(f"Error checking file content: {e}")
        
    # 2. Cek nama file
    d = cocokkan_nama_destinasi(filename)
    if d:
        try:
            bio.seek(0)
            if name.endswith(".csv"):
                df = pd.read_csv(bio)
            else:
                df = pd.read_excel(bio, sheet_name=0)
            return d, df, 0
        except Exception:
            return d, None, 0
            
    return None, None, 0

# Test pada folder dataset
p = r"C:\Users\TOSHIBA\Documents\SIstem Informasi\Skripsi\Draft Skripsi\FORECASTING\dataset"
for f in os.listdir(p):
    if f.endswith(".xlsx") and not f.startswith("~$"):
        full_p = os.path.join(p, f)
        with open(full_p, "rb") as fp:
            b = fp.read()
        dest_found, df_found, s_idx = deteksi_destinasi_dari_file(b, f)
        print(f"File: {f} -> Destinasi: {dest_found} (df shape: {df_found.shape if df_found is not None else None})")
