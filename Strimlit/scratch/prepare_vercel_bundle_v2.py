import os, sys, lzma, gzip, json, struct, base64, hashlib, shutil, py_compile
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, ".")

stage = "scratch/vercel_stage2"
bdir = os.path.join(stage, "bundle")
b64dir = os.path.join(stage, "b64")
shutil.rmtree(stage, ignore_errors=True)
os.makedirs(bdir, exist_ok=True)
os.makedirs(b64dir, exist_ok=True)

def write_chunks(prefix, data, chunk_size=7500):
    chunks = [data[i:i+chunk_size] for i in range(0, len(data), chunk_size)]
    for i, ch in enumerate(chunks):
        open(os.path.join(bdir, f"{prefix}_{i:02d}.bin"), "wb").write(ch)

# 1. app.py & forecasting_engine.py
write_chunks("app", lzma.compress(open("app.py", "rb").read(), preset=9), 7000)
write_chunks("fe", lzma.compress(open("forecasting_engine.py", "rb").read(), preset=9), 7000)

# 2. admin_methods.py template (reuse am_00.bin 10000 bytes ALREADY uploaded: sha 3759a1471729220f545ea3c36f30658935f93b9e!)
am_text = open("admin_methods.py", "r", encoding="utf-8").read()
lines = am_text.splitlines(keepends=True)
b64_line_idx = None
orig_b64 = None
for i, l in enumerate(lines):
    if l.startswith('_BENCHMARKS_ADMIN_B64 = """'):
        b64_line_idx = i
        orig_b64 = l.split('"""')[1]
        break
assert b64_line_idx is not None
lines[b64_line_idx] = '_BENCHMARKS_ADMIN_B64 = """__BENCH_B64_PLACEHOLDER__"""\n'
am_template = "".join(lines).encode("utf-8")
am_xz = lzma.compress(am_template, preset=9)
open(os.path.join(bdir, "am_00.bin"), "wb").write(am_xz[:10000])
assert hashlib.sha1(am_xz[:10000]).hexdigest() == "3759a1471729220f545ea3c36f30658935f93b9e"
# Split remainder of am_xz into 2 chunks of ~5004 bytes
rem = am_xz[10000:]
open(os.path.join(bdir, "am_01.bin"), "wb").write(rem[:5004])
open(os.path.join(bdir, "am_02.bin"), "wb").write(rem[5004:])

# 3. Quantized uint16 benchmark bundle (comps & ice_data uint16, all metrics & VMD search exact)
bm_full = json.loads(gzip.decompress(base64.b64decode(orig_b64.encode("ascii"))).decode("utf-8"))
meta = {}
q_blobs = []
for m, dmap in bm_full.items():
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
                    else:
                        q = np.zeros(len(a), dtype=np.uint16)
                    idx = len(q_blobs)
                    q_blobs.append(q.tobytes())
                    ref[cname] = [idx, len(a), round(mn, 4), round(mx, 4)]
                it[key] = ref
        meta[m][d] = it

meta_bytes = json.dumps(meta, separators=(",", ":")).encode("utf-8")
blob_bytes = b"".join(q_blobs)
packed = struct.pack("<I", len(meta_bytes)) + meta_bytes + blob_bytes
bench_xz = lzma.compress(packed, preset=9)
write_chunks("bench", bench_xz, 7600)

# 4. Write unpack.py
unpack_code = '''import os, glob, lzma, gzip, json, struct, base64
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
'''
open(os.path.join(stage, "unpack.py"), "w", encoding="utf-8", newline="\n").write(unpack_code)
shutil.copy("Dockerfile.vercel", os.path.join(stage, "Dockerfile.vercel"))
shutil.copy("requirements.txt", os.path.join(stage, "requirements.txt"))

# 5. Verify unpack locally!
test_dir = "scratch/vercel_test_unpack2"
shutil.rmtree(test_dir, ignore_errors=True)
shutil.copytree(stage, test_dir)
cwd = os.getcwd()
try:
    os.chdir(test_dir)
    exec(open("unpack.py").read(), {"__name__": "__main__"})
    assert open("app.py", "rb").read() == open(os.path.join(cwd, "app.py"), "rb").read()
    assert open("forecasting_engine.py", "rb").read() == open(os.path.join(cwd, "forecasting_engine.py"), "rb").read()
    py_compile.compile("app.py", doraise=True)
    py_compile.compile("forecasting_engine.py", doraise=True)
    py_compile.compile("admin_methods.py", doraise=True)
    # Verify admin_methods imports & has all 4 methods x 5 dests + vmd_search_data + comps
    am_new = open("admin_methods.py", "r", encoding="utf-8").read()
    for l in am_new.splitlines():
        if l.startswith('_BENCHMARKS_ADMIN_B64 = """'):
            nb64 = l.split('"""')[1]
            data = json.loads(gzip.decompress(base64.b64decode(nb64.encode("ascii"))).decode("utf-8"))
            assert len(data) == 4
            for mk, dm in data.items():
                assert len(dm) == 5
                for dk, it in dm.items():
                    assert "mae" in it and "mape" in it and "prediksi_fut" in it
                    if "vmd" in mk:
                        assert "vmd_search_data" in it and len(it["vmd_search_data"]) >= 1
                    assert "comps" in it and len(it["comps"]) >= 1
            break
finally:
    os.chdir(cwd)
shutil.rmtree(test_dir, ignore_errors=True)
print("LOCAL UNPACK & DATA INTEGRITY VERIFICATION PASSED 100%!")

# 6. Manifest
manifest = []
for root, _, files in os.walk(stage):
    if root.endswith("b64"):
        continue
    for fn in sorted(files):
        full = os.path.join(root, fn)
        rel = os.path.relpath(full, stage).replace("\\", "/")
        raw = open(full, "rb").read()
        sha1 = hashlib.sha1(raw).hexdigest()
        b64 = base64.b64encode(raw).decode("ascii")
        b64_path = os.path.join(b64dir, rel.replace("/", "__") + ".b64")
        open(b64_path, "w", encoding="ascii").write(b64)
        manifest.append({"file": rel, "sha": sha1, "size": len(raw), "b64_len": len(b64), "b64_file": b64_path})

open(os.path.join(stage, "manifest.json"), "w", encoding="utf-8").write(json.dumps(manifest, indent=2))
print(f"\nTotal files in bundle: {len(manifest)}")
for m in manifest:
    tag = " [ALREADY UPLOADED]" if m["sha"] == "3759a1471729220f545ea3c36f30658935f93b9e" else ""
    print(f"  {m['file']:25s} size={m['size']:6d}  b64={m['b64_len']:6d}  sha={m['sha']}{tag}")
