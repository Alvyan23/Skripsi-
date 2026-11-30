import json

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for i, cell in enumerate(nb["cells"]):
    src = "".join(cell.get("source", []))
    first_line = cell.get("source", [""])[0].strip() if cell.get("source") else ""
    print(f"Cell {i} ({cell.get('cell_type')}): {first_line[:70]} (len: {len(src)})")
