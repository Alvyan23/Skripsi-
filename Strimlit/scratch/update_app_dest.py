import sys

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

# Target user_page & admin_page
user_target = '''def user_page():
    if st.session_state.role != "User":
        goto("login")

    html(DASH_CSS)
    names = [d["nama"] for d in DESTINASI if d["nama"] in fe.CONFIG]

    # ---------------- SIDEBAR ----------------
    with st.sidebar:
        html('<div class="sb-title">⚙️ Konfigurasi Prediksi</div>')
        dest = st.radio("Destinasi Wisata", names, key="dash_dest",
                        help="Pilih destinasi wisata yang akan diprediksi.")
        up = st.file_uploader("Dataset (.xlsx / .csv)", type=["xlsx", "csv"], key="dash_up")
        go_btn = st.button("Mulai Prediksi", key="dash_go", disabled=(up is None))
        if st.button("« Kembali ke Beranda", key="dash_back"):
            goto("landing")

    # ---------------- HALAMAN UTAMA ----------------
    dash_header()

    if up is None:
        dash_info("Silakan unggah (upload) file dataset Excel/CSV melalui sidebar di sebelah "
                  "kiri untuk memulai analisis.")
        dash_skeleton()
        dash_footer()
        return

    data_bytes = up.getvalue()
    try:
        data_clean, info = fe.siapkan_data(fe.baca_dataset(data_bytes, up.name, destinasi=dest))
    except Exception as e:
        st.error(f"Dataset tidak dapat dibaca: {e}")
        dash_footer()
        return

    key = fe.kunci_cache(dest, data_bytes)
    clean_key = fe.kunci_cache(
        dest,
        pd.util.hash_pandas_object(
            data_clean[["date", "visitors"]].reset_index(drop=True), index=False
        ).values.tobytes()
    )

    if go_btn:
        hasil = fe.muat_cache(key) or fe.muat_cache(clean_key)
        if hasil is None:
            bar = st.progress(0.0, text="Memulai proses...")
            try:
                hasil = fe.jalankan_prediksi(
                    dest, data_clean, progress=lambda f, t: bar.progress(min(max(f, 0.0), 1.0), text=t))
            except Exception as e:
                bar.empty()
                st.error(f"Proses gagal dijalankan: {e}")
                dash_footer()
                return
            bar.empty()
            fe.simpan_cache(key, hasil)
            fe.simpan_cache(clean_key, hasil)
        st.session_state["dash_result"] = {"key": key, "hasil": hasil}

    res = st.session_state.get("dash_result")
    if res and res["key"] == key:
        render_hasil(res["hasil"])
    else:
        periode = f'{_tgl_id(info["awal"].strftime("%Y-%m-%d"))} – {_tgl_id(info["akhir"].strftime("%Y-%m-%d"))}'
        dash_info(f'Dataset <b>{up.name}</b> diterima ({info["n"]} bulan, {periode}). '
                  'Klik <b>Mulai Prediksi</b> pada sidebar untuk menjalankan analisis.')
        dash_skeleton()
    dash_footer()'''

user_replacement = '''def user_page():
    if st.session_state.role != "User":
        goto("login")

    html(DASH_CSS)

    # ---------------- SIDEBAR ----------------
    with st.sidebar:
        html('<div class="sb-title">⚙️ Konfigurasi Prediksi</div>')
        up = st.file_uploader("Dataset (.xlsx / .csv)", type=["xlsx", "csv"], key="dash_up")
        go_btn = st.button("Mulai Prediksi", key="dash_go", disabled=(up is None))
        if st.button("« Kembali ke Beranda", key="dash_back"):
            goto("landing")

    # ---------------- HALAMAN UTAMA ----------------
    dash_header()

    if up is None:
        dash_info("Silakan unggah (upload) file dataset Excel/CSV melalui sidebar di sebelah "
                  "kiri untuk memulai analisis.")
        dash_skeleton()
        dash_footer()
        return

    data_bytes = up.getvalue()
    try:
        dest, df_raw = fe.deteksi_dan_baca_dataset(data_bytes, up.name)
        if dest is None:
            st.error("Destinasi wisata tidak dapat dideteksi secara otomatis dari file ini. "
                     "Pastikan file mencantumkan nama destinasi pada kolom 'Destinasi', nama sheet, "
                     "atau nama file (misal: Makam Syaikhona Kholil, Kolla Langgundi, Makam Sunan Cendana, "
                     "Makam Air Mata Ibu, atau Gunung Geger).")
            dash_skeleton()
            dash_footer()
            return
        data_clean, info = fe.siapkan_data(df_raw)
    except Exception as e:
        st.error(f"Dataset tidak dapat dibaca: {e}")
        dash_footer()
        return

    key = fe.kunci_cache(dest, data_bytes)
    clean_key = fe.kunci_cache(
        dest,
        pd.util.hash_pandas_object(
            data_clean[["date", "visitors"]].reset_index(drop=True), index=False
        ).values.tobytes()
    )

    if go_btn:
        hasil = fe.muat_cache(key) or fe.muat_cache(clean_key)
        if hasil is None:
            bar = st.progress(0.0, text="Memulai proses...")
            try:
                hasil = fe.jalankan_prediksi(
                    dest, data_clean, progress=lambda f, t: bar.progress(min(max(f, 0.0), 1.0), text=t))
            except Exception as e:
                bar.empty()
                st.error(f"Proses gagal dijalankan: {e}")
                dash_footer()
                return
            bar.empty()
            fe.simpan_cache(key, hasil)
            fe.simpan_cache(clean_key, hasil)
        st.session_state["dash_result"] = {"key": key, "hasil": hasil}

    res = st.session_state.get("dash_result")
    if res and res["key"] == key:
        render_hasil(res["hasil"])
    else:
        periode = f'{_tgl_id(info["awal"].strftime("%Y-%m-%d"))} – {_tgl_id(info["akhir"].strftime("%Y-%m-%d"))}'
        dash_info(f'Dataset <b>{up.name}</b> berhasil terdeteksi sebagai destinasi <b>{dest}</b> '
                  f'({info["n"]} bulan, {periode}). '
                  'Klik <b>Mulai Prediksi</b> pada sidebar untuk menjalankan analisis.')
        dash_skeleton()
    dash_footer()'''

admin_target = '''def admin_page():
    if st.session_state.role != "Admin":
        goto("login")

    html(DASH_CSS)
    names = [d["nama"] for d in DESTINASI if d["nama"] in fe.CONFIG]

    # ---------------- SIDEBAR ----------------
    with st.sidebar:
        html('<div class="sb-title">⚙️ Konfigurasi Prediksi</div>')
        dest = st.radio("Destinasi Wisata", names, key="adm_dest",
                        help="Pilih destinasi wisata yang akan diprediksi.")
        metode = st.radio("Metode Peramalan", am.METODE, key="adm_metode",
                          help="Pilih metode peramalan yang akan dijalankan.")
        up = st.file_uploader("Dataset (.xlsx / .csv)", type=["xlsx", "csv"], key="adm_up")
        go_btn = st.button("Mulai Prediksi", key="adm_go", disabled=(up is None))
        if st.button("« Keluar", key="adm_back"):
            goto("landing")

    # ---------------- HALAMAN UTAMA ----------------
    dash_header()

    if up is None:
        dash_info("Silakan unggah (upload) file dataset Excel/CSV melalui sidebar di sebelah "
                  "kiri untuk memulai analisis.")
        dash_skeleton()
        dash_footer()
        return

    data_bytes = up.getvalue()
    try:
        data_clean, info = fe.siapkan_data(fe.baca_dataset(data_bytes, up.name, destinasi=dest))
    except Exception as e:
        st.error(f"Dataset tidak dapat dibaca: {e}")
        dash_footer()
        return

    key = fe.kunci_cache(f"{dest}|{metode}", data_bytes)
    state_key = f"{dest}|{metode}|{up.name}|{len(data_bytes)}"

    if go_btn:
        try:
            hasil = None
            if am.cari_folder(metode, dest) is None:
                hasil = fe.muat_cache(key)          # cache hasil training lama
            if hasil is None:
                hasil = am.jalankan_metode(dest, data_clean, metode)
                if not hasil.get("loaded_from_folder"):
                    fe.simpan_cache(key, hasil)

            _kp = "adm_" + metode.replace(" ", "_").replace("-", "_")
            st.session_state[f"{_kp}_menu"] = "Interpolasi Linear"
            st.session_state[f"_tahap_{_kp}_menu"] = "Interpolasi Linear"

            st.session_state["adm_result"] = {"key": state_key, "hasil": hasil}
        except Exception as e:
            st.error(f"Gagal memuat hasil metode {metode}: {e}")
            dash_footer()
            return

    res = st.session_state.get("adm_result")
    if res and res.get("key") == state_key:
        n0 = int((info["raw_df"]["visitors"] == 0).sum())
        dash_info(f"Hasil metode <b>{metode}</b> untuk destinasi <b>{dest}</b>. "
                  f"Nilai 0 / kosong pada file: <b>{n0}</b>.")
        am.render_hasil_admin(res["hasil"], raw_df=info["raw_df"])
    else:
        periode = (f'{_tgl_id(info["awal"].strftime("%Y-%m-%d"))} – '
                   f'{_tgl_id(info["akhir"].strftime("%Y-%m-%d"))}')
        dash_info(f'Dataset <b>{up.name}</b> diterima ({info["n"]} bulan, {periode}). '
                  f'Metode terpilih: <b>{metode}</b>. '
                  'Klik <b>Mulai Prediksi</b> pada sidebar untuk menjalankan analisis.')
        dash_skeleton()
    dash_footer()'''

admin_replacement = '''def admin_page():
    if st.session_state.role != "Admin":
        goto("login")

    html(DASH_CSS)

    # ---------------- SIDEBAR ----------------
    with st.sidebar:
        html('<div class="sb-title">⚙️ Konfigurasi Prediksi</div>')
        metode = st.radio("Metode Peramalan", am.METODE, key="adm_metode",
                          help="Pilih metode peramalan yang akan dijalankan.")
        up = st.file_uploader("Dataset (.xlsx / .csv)", type=["xlsx", "csv"], key="adm_up")
        go_btn = st.button("Mulai Prediksi", key="adm_go", disabled=(up is None))
        if st.button("« Keluar", key="adm_back"):
            goto("landing")

    # ---------------- HALAMAN UTAMA ----------------
    dash_header()

    if up is None:
        dash_info("Silakan unggah (upload) file dataset Excel/CSV melalui sidebar di sebelah "
                  "kiri untuk memulai analisis.")
        dash_skeleton()
        dash_footer()
        return

    data_bytes = up.getvalue()
    try:
        dest, df_raw = fe.deteksi_dan_baca_dataset(data_bytes, up.name)
        if dest is None:
            st.error("Destinasi wisata tidak dapat dideteksi secara otomatis dari file ini. "
                     "Pastikan file mencantumkan nama destinasi pada kolom 'Destinasi', nama sheet, "
                     "atau nama file (misal: Makam Syaikhona Kholil, Kolla Langgundi, Makam Sunan Cendana, "
                     "Makam Air Mata Ibu, atau Gunung Geger).")
            dash_skeleton()
            dash_footer()
            return
        data_clean, info = fe.siapkan_data(df_raw)
    except Exception as e:
        st.error(f"Dataset tidak dapat dibaca: {e}")
        dash_footer()
        return

    key = fe.kunci_cache(f"{dest}|{metode}", data_bytes)
    state_key = f"{dest}|{metode}|{up.name}|{len(data_bytes)}"

    if go_btn:
        try:
            hasil = None
            if am.cari_folder(metode, dest) is None:
                hasil = fe.muat_cache(key)          # cache hasil training lama
            if hasil is None:
                hasil = am.jalankan_metode(dest, data_clean, metode)
                if not hasil.get("loaded_from_folder"):
                    fe.simpan_cache(key, hasil)

            _kp = "adm_" + metode.replace(" ", "_").replace("-", "_")
            st.session_state[f"{_kp}_menu"] = "Interpolasi Linear"
            st.session_state[f"_tahap_{_kp}_menu"] = "Interpolasi Linear"

            st.session_state["adm_result"] = {"key": state_key, "hasil": hasil}
        except Exception as e:
            st.error(f"Gagal memuat hasil metode {metode}: {e}")
            dash_footer()
            return

    res = st.session_state.get("adm_result")
    if res and res.get("key") == state_key:
        n0 = int((info["raw_df"]["visitors"] == 0).sum())
        dash_info(f"Hasil metode <b>{metode}</b> untuk destinasi <b>{dest}</b>. "
                  f"Nilai 0 / kosong pada file: <b>{n0}</b>.")
        am.render_hasil_admin(res["hasil"], raw_df=info["raw_df"])
    else:
        periode = (f'{_tgl_id(info["awal"].strftime("%Y-%m-%d"))} – '
                   f'{_tgl_id(info["akhir"].strftime("%Y-%m-%d"))}')
        dash_info(f'Dataset <b>{up.name}</b> berhasil terdeteksi sebagai destinasi <b>{dest}</b> '
                  f'({info["n"]} bulan, {periode}). '
                  f'Metode terpilih: <b>{metode}</b>. '
                  'Klik <b>Mulai Prediksi</b> pada sidebar untuk menjalankan analisis.')
        dash_skeleton()
    dash_footer()'''

norm_content = content.replace("\r\n", "\n")
norm_u_target = user_target.replace("\r\n", "\n")
norm_u_rep = user_replacement.replace("\r\n", "\n")
norm_a_target = admin_target.replace("\r\n", "\n")
norm_a_rep = admin_replacement.replace("\r\n", "\n")

assert norm_u_target in norm_content, "user_target not found in app.py!"
norm_content = norm_content.replace(norm_u_target, norm_u_rep, 1)

assert norm_a_target in norm_content, "admin_target not found in app.py!"
norm_content = norm_content.replace(norm_a_target, norm_a_rep, 1)

with open("app.py", "w", encoding="utf-8", newline="\r\n") as f:
    f.write(norm_content)

print("app.py updated successfully!")
