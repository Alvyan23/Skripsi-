import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("User page:")
for l in lines[908:975]:
    print(l, end="")

print("\nAdmin page:")
for l in lines[980:1060]:
    print(l, end="")
