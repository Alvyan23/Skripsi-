import sys

with open("forecasting_engine.py", "r", encoding="utf-8") as f:
    content = f.read()

# Replace block starting from def baca_dataset to end of siapkan_data
target_block = '''def baca_dataset(file_bytes, filename, destinasi=None):
    """Baca file Excel/CSV -> DataFrame mentah (semua kolom).
    Jika file Excel memiliki banyak sheet, otomatis mencocokkan sheet sesuai destinasi."""
    name = (filename or "").lower()
    bio = io.BytesIO(file_bytes)
    if name.endswith(".csv"):
        try:
            return pd.read_csv(bio, sep=None, engine="python")
        except Exception:
            bio.seek(0)
            return pd.read_csv(bio)
    xls = pd.ExcelFile(bio)
    if destinasi and len(xls.sheet_names) > 1:
        d_clean = destinasi.lower().replace(" ", "").replace("_", "")
        for s in xls.sheet_names:
            s_clean = s.lower().replace(" ", "").replace("_", "")
            if s_clean in d_clean or d_clean in s_clean or ("syeichona" in s_clean and "syaikhona" in d_clean):
                return pd.read_excel(xls, sheet_name=s)
    return pd.read_excel(xls, sheet_name=0)


def siapkan_data(df_raw):
    """
    Ubah dataset mentah -> DataFrame [date, visitors] bulanan yang sudah bersih.
    Format utama (sama dengan notebook): kolom Destinasi, Bulan, Tahun, Pengunjung.
    Nilai 0 dianggap data hilang dan diisi interpolasi linear.
    Return (data_clean, info_dict)
    """
    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]
    low = {c.lower(): c for c in df.columns}

    vis_col = next((low[k] for k in ("pengunjung", "visitors", "jumlah pengunjung",
                                     "kunjungan", "jumlah") if k in low), None)
    if vis_col is None:
        raise ValueError("Kolom jumlah pengunjung tidak ditemukan. Gunakan kolom bernama "
                         "'Pengunjung'.")

    if "bulan" in low and "tahun" in low:
        df["_tahun"] = pd.to_numeric(df[low["tahun"]], errors="coerce").ffill()
        df["_bulan"] = df[low["bulan"]].map(_bulan_ke_angka)
        if df["_bulan"].isna().any() or df["_tahun"].isna().any():
            raise ValueError("Nama bulan/tahun pada dataset tidak dapat dibaca. "
                             "Gunakan nama bulan seperti Januari, Februari, dst.")
        date = pd.to_datetime(dict(year=df["_tahun"].astype(int),
                                   month=df["_bulan"].astype(int), day=1))
    else:
        dcol = next((low[k] for k in ("date", "tanggal", "periode", "bulan") if k in low), None)
        if dcol is None:
            raise ValueError("Kolom periode tidak ditemukan. Gunakan kolom 'Bulan' dan "
                             "'Tahun', atau satu kolom 'Tanggal'.")
        date = pd.to_datetime(df[dcol], errors="coerce")
        if date.isna().any():
            raise ValueError("Kolom tanggal berisi nilai yang tidak dapat dibaca.")
        date = date.dt.to_period("M").dt.to_timestamp()

    vis = pd.to_numeric(df[vis_col], errors="coerce")
    data = pd.DataFrame({"date": date, "visitors": vis}).dropna(subset=["date"])
    data = data.sort_values("date").drop_duplicates("date", keep="last").set_index("date")
    data = data.asfreq("MS")                       # pastikan deret bulanan utuh

    n_nol = int((data["visitors"] == 0).sum())
    n_kosong = int(data["visitors"].isna().sum())
    data.loc[data["visitors"] == 0, "visitors"] = np.nan
    data["visitors"] = data["visitors"].interpolate(method="linear", limit_direction="both")
    data = data.reset_index()
    data["visitors"] = data["visitors"].astype(float)

    if len(data) < MIN_ROWS:
        raise ValueError(f"Data terlalu sedikit ({len(data)} bulan). Minimal {MIN_ROWS} bulan "
                         "data bulanan diperlukan.")
    if data["visitors"].isna().any():
        raise ValueError("Dataset tidak memiliki cukup nilai pengunjung yang valid.")

    info = {"n": len(data), "awal": data["date"].iloc[0], "akhir": data["date"].iloc[-1],
            "n_diisi": n_nol + n_kosong}
    return data, info'''

replacement_block = '''KANONIK_DEST = [
    "Makam Syaikhona Kholil",
    "Kolla Langgundi",
    "Makam Sunan Cendana",
    "Makam Air Mata Ibu",
    "Gunung Geger",
]

DEST_MATCH_RULES = {
    "Makam Syaikhona Kholil": ["syaikhona", "syeichona", "syeikhona", "kholil", "cholil", "sayaicona", "syaikona"],
    "Kolla Langgundi": ["langgundi", "langgundih", "labgudih", "kolla"],
    "Makam Sunan Cendana": ["cendana"],
    "Makam Air Mata Ibu": ["air mata", "airmata"],
    "Gunung Geger": ["geger"],
}


def cocokkan_nama_destinasi(teks):
    """Mencocokkan nama teks / string apapun ke salah satu dari 5 destinasi kanonik."""
    if not teks or not isinstance(teks, str):
        return None
    t = re.sub(r"[^a-z0-9]", " ", str(teks).lower()).strip()
    if not t:
        return None
    for k in KANONIK_DEST:
        k_clean = re.sub(r"[^a-z0-9]", " ", k.lower()).strip()
        if k_clean == t or k_clean in t:
            return k
    for k, keywords in DEST_MATCH_RULES.items():
        for kw in keywords:
            if re.search(r'\\b' + re.escape(kw) + r'\\b', t) or kw in t:
                return k
    return None


def deteksi_dan_baca_dataset(file_bytes, filename):
    """
    Otomatis mendeteksi destinasi wisata dan membaca DataFrame mentah dari file Excel / CSV.
    Prioritas deteksi:
    1. Kolom destinasi di dalam file (Destinasi, Wisata, Lokasi, dll.)
    2. Nama Sheet pada file Excel
    3. Nama kolom yang memuat nama destinasi
    4. Nama file dataset (filename)
    Return: (destinasi, df_raw)
    """
    name = (filename or "").lower()
    bio = io.BytesIO(file_bytes)
    dest_from_file = cocokkan_nama_destinasi(filename)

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

        # Cek apakah ada nama sheet yang cocok dengan salah satu destinasi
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
    dest_col = next((low_cols[k] for k in ["destinasi", "wisata", "nama destinasi", "lokasi",
                                           "tempat wisata", "objek wisata", "tempat"] if k in low_cols), None)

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

    # Jika isi data tidak mencantumkan destinasi, gunakan deteksi dari nama file
    if dest_from_file:
        return dest_from_file, df

    return None, df


def baca_dataset(file_bytes, filename, destinasi=None):
    """Baca file Excel/CSV -> DataFrame mentah (semua kolom).
    Jika destinasi tidak diisi, otomatis mendeteksi destinasi terlebih dahulu."""
    if destinasi is None:
        _, df = deteksi_dan_baca_dataset(file_bytes, filename)
        return df
    name = (filename or "").lower()
    bio = io.BytesIO(file_bytes)
    if name.endswith(".csv"):
        try:
            return pd.read_csv(bio, sep=None, engine="python")
        except Exception:
            bio.seek(0)
            return pd.read_csv(bio)
    xls = pd.ExcelFile(bio)
    if destinasi and len(xls.sheet_names) > 1:
        d_clean = destinasi.lower().replace(" ", "").replace("_", "")
        for s in xls.sheet_names:
            s_clean = s.lower().replace(" ", "").replace("_", "")
            if s_clean in d_clean or d_clean in s_clean or ("syeichona" in s_clean and "syaikhona" in d_clean):
                return pd.read_excel(xls, sheet_name=s)
    return pd.read_excel(xls, sheet_name=0)


def siapkan_data(df_raw):
    """
    Ubah dataset mentah -> DataFrame [date, visitors] bulanan yang sudah bersih.
    Format utama (sama dengan notebook): kolom Destinasi, Bulan, Tahun, Pengunjung.
    Nilai 0 dianggap data hilang dan diisi interpolasi linear.
    Return (data_clean, info_dict)
    """
    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]
    low = {c.lower(): c for c in df.columns}

    vis_col = next((low[k] for k in ("pengunjung", "visitors", "jumlah pengunjung",
                                     "kunjungan", "jumlah") if k in low), None)
    if vis_col is None:
        raise ValueError("Kolom jumlah pengunjung tidak ditemukan. Gunakan kolom bernama "
                         "'Pengunjung'.")

    if "bulan" in low and "tahun" in low:
        df["_tahun"] = pd.to_numeric(df[low["tahun"]], errors="coerce").ffill()
        df["_bulan"] = df[low["bulan"]].map(_bulan_ke_angka)
        if df["_bulan"].isna().any() or df["_tahun"].isna().any():
            raise ValueError("Nama bulan/tahun pada dataset tidak dapat dibaca. "
                             "Gunakan nama bulan seperti Januari, Februari, dst.")
        date = pd.to_datetime(dict(year=df["_tahun"].astype(int),
                                   month=df["_bulan"].astype(int), day=1))
    else:
        dcol = next((low[k] for k in ("date", "tanggal", "periode", "bulan") if k in low), None)
        if dcol is None:
            raise ValueError("Kolom periode tidak ditemukan. Gunakan kolom 'Bulan' dan "
                             "'Tahun', atau satu kolom 'Tanggal'.")
        date = pd.to_datetime(df[dcol], errors="coerce")
        if date.isna().any():
            raise ValueError("Kolom tanggal berisi nilai yang tidak dapat dibaca.")
        date = date.dt.to_period("M").dt.to_timestamp()

    vis = pd.to_numeric(df[vis_col], errors="coerce")
    data = pd.DataFrame({"date": date, "visitors": vis}).dropna(subset=["date"])
    data = data.sort_values("date").drop_duplicates("date", keep="last").set_index("date")
    data = data.asfreq("MS")                       # pastikan deret bulanan utuh

    n_nol = int((data["visitors"] == 0).sum())
    n_kosong = int(data["visitors"].isna().sum())

    raw_df = data.copy().reset_index()
    raw_df["visitors"] = pd.to_numeric(raw_df["visitors"], errors="coerce").fillna(0)

    data.loc[data["visitors"] == 0, "visitors"] = np.nan
    data["visitors"] = data["visitors"].interpolate(method="linear", limit_direction="both")
    data = data.reset_index()
    data["visitors"] = data["visitors"].astype(float)

    if len(data) < MIN_ROWS:
        raise ValueError(f"Data terlalu sedikit ({len(data)} bulan). Minimal {MIN_ROWS} bulan "
                         "data bulanan diperlukan.")
    if data["visitors"].isna().any():
        raise ValueError("Dataset tidak memiliki cukup nilai pengunjung yang valid.")

    info = {"n": len(data), "awal": data["date"].iloc[0], "akhir": data["date"].iloc[-1],
            "n_diisi": n_nol + n_kosong, "raw_df": raw_df}
    return data, info'''

norm_content = content.replace("\r\n", "\n")
norm_target = target_block.replace("\r\n", "\n")
norm_rep = replacement_block.replace("\r\n", "\n")

assert norm_target in norm_content, "target block not found in forecasting_engine.py!"
new_content = norm_content.replace(norm_target, norm_rep, 1)

with open("forecasting_engine.py", "w", encoding="utf-8", newline="\r\n") as f:
    f.write(new_content)

print("forecasting_engine.py updated successfully!")
