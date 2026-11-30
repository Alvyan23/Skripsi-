import glob

for f in glob.glob("*.py"):
    with open(f, "r", encoding="utf-8") as fp:
        content = fp.read()
        if "baca_dataset" in content:
            print(f"{f} contains baca_dataset")
