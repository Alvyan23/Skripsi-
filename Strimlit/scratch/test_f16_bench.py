import sys, json, lzma, struct, base64, numpy as np
sys.path.insert(0, ".")
import admin_methods as am

meta = {}
q_blobs = []
max_rel_err = 0.0
for m, dmap in am.BENCHMARKS_ADMIN.items():
    meta[m] = {}
    for d, item in dmap.items():
        it = dict(item)
        it.pop("sub_mode_preds", None)
        for key in ("comps", "ice_data"):
            if key in it and it[key]:
                ref = {}
                for cname, arr in it[key].items():
                    a = np.asarray(arr, dtype=np.float64)
                    mn, mx = float(a.min()), float(a.max())
                    if mx > mn:
                        q = np.round((a - mn) / (mx - mn) * 65535.0).astype(np.uint16)
                        rec = mn + q.astype(np.float64) / 65535.0 * (mx - mn)
                    else:
                        q = np.zeros(len(a), dtype=np.uint16)
                        rec = np.full(len(a), mn, dtype=np.float64)
                    err = float(np.max(np.abs(a - rec) / max(mx - mn, 1.0)))
                    max_rel_err = max(max_rel_err, err)
                    idx = len(q_blobs)
                    q_blobs.append(q.tobytes())
                    ref[cname] = [idx, len(a), round(mn, 4), round(mx, 4)]
                it[key] = ref
        meta[m][d] = it

meta_bytes = json.dumps(meta, separators=(",", ":")).encode("utf-8")
blob_bytes = b"".join(q_blobs)
packed = struct.pack("<I", len(meta_bytes)) + meta_bytes + blob_bytes
xz = lzma.compress(packed, preset=9)
print(f"meta={len(meta_bytes)}  q_blobs={len(blob_bytes)}  LZMA={len(xz)} bytes  b64={len(base64.b64encode(xz))} chars")
print(f"Max range-normalized error: {max_rel_err:.8f} ({max_rel_err*100:.6f}%)")
