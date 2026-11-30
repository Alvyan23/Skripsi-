import os, glob, lzma, gzip, base64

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
