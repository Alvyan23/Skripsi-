import sys, json, lzma, gzip, base64
sys.path.insert(0, ".")
import admin_methods as am

trimmed = {}
for m, dmap in am.BENCHMARKS_ADMIN.items():
    trimmed[m] = {}
    for d, item in dmap.items():
        it = dict(item)
        it.pop("sub_mode_preds", None)
        if "comps" in it and it["comps"]:
            it["comps"] = {k: [round(float(x), 2) for x in v] for k, v in it["comps"].items()}
        if "ice_data" in it and it["ice_data"]:
            it["ice_data"] = {k: [round(float(x), 2) for x in v] for k, v in it["ice_data"].items()}
        trimmed[m][d] = it

raw = json.dumps(trimmed, separators=(",", ":")).encode("utf-8")
xz = lzma.compress(raw, preset=9)
print(f"Trimmed raw={len(raw)} bytes, xz={len(xz)} bytes, b64={len(base64.b64encode(xz))} chars")
