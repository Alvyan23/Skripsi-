import os, glob

datasets = glob.glob("**/*.xlsx", recursive=True) + glob.glob("**/*.csv", recursive=True)
for d in datasets[:30]:
    if not d.startswith("scratch"):
        print(d)
