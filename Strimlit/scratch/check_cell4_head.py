import json

with open("noteboke (1).ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

src4 = "".join(nb["cells"][4]["source"])
print(src4[:200])
