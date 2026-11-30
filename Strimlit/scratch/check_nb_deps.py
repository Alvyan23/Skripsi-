import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for idx in [0, 1, 2, 9, 10]:
    print(f"=== Cell {idx} ===")
    print("".join(nb["cells"][idx]["source"]))
