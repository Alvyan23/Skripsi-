import os, glob, lzma, gzip, json, struct, base64
import numpy as np

def _join(pat):
    return b"".join(open(p, "rb").read() for p in sorted(glob.glob(pat)))

def main():
    with open("app.py", "wb") as f:
        f.write(lzma.decompress(_join("bundle/app_*.bin")))
    with open("forecasting_engine.py", "wb") as f:
        f.write(lzma.decompress(_join("bundle/fe_*.bin")))

    am_tpl = lzma.decompress(_join("bundle/am_*.bin")).decode("utf-8")

    packed = lzma.decompress(_join("bundle/bench_*.bin"))
    meta_len = struct.unpack("<I", packed[:4])[0]
    meta = json.loads(packed[4:4+meta_len].decode("utf-8"))
    blob = packed[4+meta_len:]

    # Reconstruct uint16 arrays in exact order
    # Collect all (idx, length) pairs
    pos_map = {}
    items_order = []
    for m, dmap in meta.items():
        for d, it in dmap.items():
            for key in ("comps", "ice_data"):
                if key in it and it[key]:
                    for cname, spec in it[key].items():
                        items_order.append((spec[0], spec[1]))
    items_order.sort(key=lambda x: x[0])
    offset = 0
    for idx, length in items_order:
        nbytes = length * 2
        pos_map[idx] = np.frombuffer(blob[offset:offset+nbytes], dtype=np.uint16)
        offset += nbytes

    for m, dmap in meta.items():
        for d, it in dmap.items():
            for key in ("comps", "ice_data"):
                if key in it and it[key]:
                    rec_dict = {}
                    for cname, (idx, length, mn, mx) in it[key].items():
                        q = pos_map[idx].astype(np.float64)
                        arr = (mn + q / 65535.0 * (mx - mn)) if mx > mn else np.full(length, mn)
                        rec_dict[cname] = [round(float(v), 4) for v in arr]
                    it[key] = rec_dict

    raw_json = json.dumps(meta, separators=(",", ":")).encode("utf-8")
    bench_b64 = base64.b64encode(gzip.compress(raw_json, compresslevel=6)).decode("ascii")
    am_full = am_tpl.replace("__BENCH_B64_PLACEHOLDER__", bench_b64, 1)
    with open("admin_methods.py", "w", encoding="utf-8") as f:
        f.write(am_full)

if __name__ == "__main__":
    main()
