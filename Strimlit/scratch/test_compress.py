import sys, os, gzip, lzma, json
sys.path.insert(0, ".")

import admin_methods as am
raw_json = json.dumps(am.BENCHMARKS_ADMIN, separators=(",", ":")).encode("utf-8")
gz_j = gzip.compress(raw_json, compresslevel=9)
xz_j = lzma.compress(raw_json, preset=9)
print(f"{'benchmarks_admin.json':25s} raw={len(raw_json):7d}  gz={len(gz_j):7d}  xz={len(xz_j):7d}")

lines = open("admin_methods.py", "r", encoding="utf-8").readlines()
stripped = "".join(l for l in lines if not l.startswith('_BENCHMARKS_ADMIN_B64 = """')).encode("utf-8")
print(f"{'admin_methods (no b64)':25s} raw={len(stripped):7d}  xz={len(lzma.compress(stripped, preset=9)):7d}")

# Also check if we round floats in comps/ice_data to 2 decimals or keep exact
print(f"Total xz (app+fe+am_nob64+bench): {13820 + 13544 + len(lzma.compress(stripped, preset=9)) + len(xz_j)} bytes")
