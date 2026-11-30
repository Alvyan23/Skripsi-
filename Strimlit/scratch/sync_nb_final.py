import json, shutil, time

sys_time = time.strftime("%Y%m%d_%H%M%S")
bak_nb = f"noteboke (1).ipynb.bak_{sys_time}"
shutil.copy("noteboke (1).ipynb", bak_nb)
print(f"Backed up noteboke (1).ipynb to {bak_nb}")

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

# Update Cell 4: forecasting_engine.py
with open("forecasting_engine.py", "r", encoding="utf-8") as f:
    fe_content = f.read()

cell4_lines = ["%%writefile forecasting_engine.py\n"] + [line + "\n" for line in fe_content.splitlines()]
if cell4_lines and cell4_lines[-1].endswith("\n"):
    cell4_lines[-1] = cell4_lines[-1][:-1]

nb["cells"][4]["source"] = cell4_lines
print("Updated Cell 4 (forecasting_engine.py), lines:", len(cell4_lines))

# Update Cell 8: app.py
with open("app.py", "r", encoding="utf-8") as f:
    app_content = f.read()

cell8_lines = ["%%writefile app.py\n"] + [line + "\n" for line in app_content.splitlines()]
if cell8_lines and cell8_lines[-1].endswith("\n"):
    cell8_lines[-1] = cell8_lines[-1][:-1]

nb["cells"][8]["source"] = cell8_lines
print("Updated Cell 8 (app.py), lines:", len(cell8_lines))

with open("noteboke (1).ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print("Saved noteboke (1).ipynb successfully!")
