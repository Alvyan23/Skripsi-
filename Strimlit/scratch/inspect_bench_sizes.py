import sys, json, lzma
sys.path.insert(0, ".")
import admin_methods as am

field_sizes = {}
for m, dmap in am.BENCHMARKS_ADMIN.items():
    for d, item in dmap.items():
        for k, v in item.items():
            s = len(json.dumps(v, separators=(",", ":")))
            field_sizes[k] = field_sizes.get(k, 0) + s

for k, s in sorted(field_sizes.items(), key=lambda x: -x[1]):
    print(f"{k:22s}: {s:8d} bytes")
