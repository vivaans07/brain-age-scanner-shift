"""Download ABIDE I phenotypics and FreeSurfer 5.1 summary stats from the public
INDI S3 bucket (fcp-indi). No sign-in is needed. Only small text files are fetched:
aseg.stats, lh.aparc.stats, rh.aparc.stats per subject (~25 MB total).

Usage: python download_abide.py OUT_DIR
"""
import concurrent.futures as cf
import pathlib
import sys
import urllib.request

BUCKET = "https://fcp-indi.s3.amazonaws.com"
ROOT = "data/Projects/ABIDE_Initiative"
PHENO = f"{ROOT}/Phenotypic_V1_0b_preprocessed1.csv"
FS = f"{ROOT}/Outputs/freesurfer/5.1"
STATS = ["aseg.stats", "lh.aparc.stats", "rh.aparc.stats"]


def fetch(key, dest):
    dest = pathlib.Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(f"{BUCKET}/{key}", timeout=60) as r:
            data = r.read()
    except Exception:
        return False
    dest.write_bytes(data)
    return True


def list_subjects():
    import re
    subs, token = [], None
    while True:
        url = f"{BUCKET}/?list-type=2&delimiter=/&prefix={FS}/"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        txt = urllib.request.urlopen(url, timeout=60).read().decode()
        subs += [p.rstrip("/").split("/")[-1] for p in re.findall(r"<Prefix>([^<]*)</Prefix>", txt)
                 if p.rstrip("/") != FS]
        m = re.search(r"<NextContinuationToken>([^<]*)</NextContinuationToken>", txt)
        if not m:
            return subs
        token = m.group(1)


def main(out):
    import urllib.parse  # noqa: F401
    out = pathlib.Path(out)
    fetch(PHENO, out / "phenotypic.csv")
    subs = list_subjects()
    print(f"{len(subs)} FreeSurfer subjects listed")
    jobs = [(f"{FS}/{s}/stats/{f}", out / "freesurfer" / s / f) for s in subs for f in STATS]
    with cf.ThreadPoolExecutor(16) as ex:
        ok = list(ex.map(lambda j: fetch(*j), jobs))
    print(f"downloaded {sum(ok)}/{len(ok)} stats files")


if __name__ == "__main__":
    import urllib.parse
    main(sys.argv[1])
