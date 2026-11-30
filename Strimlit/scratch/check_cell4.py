import json

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print("Cell 4 first 5 lines:")
for l in nb["cells"][4]["source"][:5]:
    print(" ", repr(l))
