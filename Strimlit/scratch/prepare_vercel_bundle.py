import os, sys, lzma, gzip, json, base64, hashlib, shutil, py_compile

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, ".")

stage = "scratch/vercel_stage"
bdir = os.path.join(stage, "bundle")
b64dir = os.path.join(stage, "b64")
shutil.rmtree(stage, ignore_errors=True)
os.makedirs(bdir, exist_ok=True)
os.makedirs(b64dir, exist_ok=True)

# 1. Compress app.py and forecasting_engine.py
for src, dst in [("app.py", "app.py.xz"), ("forecasting_engine.py", "fe.py.xz")]:
    raw = open(src, "rb").read()
    xz = lzma.compress(raw, preset=9)
    open(os.path.join(bdir, dst), "wb").write(xz)

# 2. Split admin_methods.py into code template + lzma-compressed benchmark JSON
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
# Split am_xz into 2 small chunks (~10 KB each)
open(os.path.join(bdir, "am_00.bin"), "wb").write(am_xz[:10000])
open(os.path.join(bdir, "am_01.bin"), "wb").write(am_xz[10000:])

# Trim unused sub_mode_preds & round visual series comps/ice_data to 2 decimals; keep all metrics & VMD search exact
bm_full = json.loads(gzip.decompress(base64.b64decode(orig_b64.encode("ascii"))).decode("utf-8"))
trimmed = {}
for m, dmap in bm_full.items():
    trimmed[m] = {}
    for d, item in dmap.items():
        it = dict(item)
        it.pop("sub_mode_preds", None)
        if "comps" in it and it["comps"]:
            it["comps"] = {k: [round(float(x), 2) for x in v] for k, v in it["comps"].items()}
        if "ice_data" in it and it["ice_data"]:
            it["ice_data"] = {k: [round(float(x), 2) for x in v] for k, v in it["ice_data"].items()}
        trimmed[m][d] = it

raw_bench_json = json.dumps(trimmed, separators=(",", ":")).encode("utf-8")
bench_xz = lzma.compress(raw_bench_json, preset=9)

chunk_size = 12000
chunks = [bench_xz[i:i+chunk_size] for i in range(0, len(bench_xz), chunk_size)]
for idx, ch in enumerate(chunks):
    open(os.path.join(bdir, f"bench_{idx:02d}.bin"), "wb").write(ch)

# 3. Write unpack.py
unpack_code = '''import os, glob, lzma, gzip, base64

def main():
    with open("app.py", "wb") as f:
        f.write(lzma.decompress(open("bundle/app.py.xz", "rb").read()))
    with open("forecasting_engine.py", "wb") as f:
        f.write(lzma.decompress(open("bundle/fe.py.xz", "rb").read()))

    am_parts = sorted(glob.glob("bundle/am_*.bin"))
    am_tpl = lzma.decompress(b"".join(open(p, "rb").read() for p in am_parts)).decode("utf-8")

    b_parts = sorted(glob.glob("bundle/bench_*.bin"))
    bench_xz = b"".join(open(p, "rb").read() for p in b_parts)
    raw_json = lzma.decompress(bench_xz)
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

# 4. Verify unpack locally
test_dir = "scratch/vercel_test_unpack"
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
finally:
    os.chdir(cwd)
shutil.rmtree(test_dir, ignore_errors=True)
print("UNPACK VERIFICATION PASSED 100%!")

# 5. Generate manifest & base64 files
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
print(f"\nTotal files to deploy: {len(manifest)}")
for m in manifest:
    print(f"  {m['file']:25s} size={m['size']:6d}  b64={m['b64_len']:6d}  sha={m['sha']}")
