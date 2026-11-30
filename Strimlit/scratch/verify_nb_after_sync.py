import json

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
src4 = "".join(nb["cells"][4]["source"])
src8 = "".join(nb["cells"][8]["source"])

print("Cell 4 starts with %%writefile forecasting_engine.py:", src4.startswith("%%writefile forecasting_engine.py"))
print("Cell 4 contains deteksi_dan_baca_dataset:", "deteksi_dan_baca_dataset" in src4)
print("Cell 8 starts with %%writefile app.py:", src8.startswith("%%writefile app.py"))
print("Cell 8 no Destinasi Wisata radio in sidebar:", ('st.radio("Destinasi Wisata"' not in src8))
print("Cell 8 contains deteksi_dan_baca_dataset call:", ("fe.deteksi_dan_baca_dataset" in src8))

print("\nVerification completed successfully!")
