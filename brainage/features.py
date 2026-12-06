"""Turn FreeSurfer stats files into one feature table with age, sex, site and diagnosis."""
import pathlib
import re

import numpy as np
import pandas as pd

APARC_COLS = ["StructName", "NumVert", "SurfArea", "GrayVol", "ThickAvg", "ThickStd",
              "MeanCurv", "GausCurv", "FoldInd", "CurvInd"]
# Global aseg measures worth keeping (all others are subcortical structure volumes)
GLOBAL_MEASURES = ["lhCortexVol", "rhCortexVol", "CorticalWhiteMatterVol", "SubCortGrayVol",
                   "TotalGrayVol", "SupraTentorialVol", "ICV"]
SKIP_ASEG = re.compile(r"(WM-hypointensities|non-WM|Optic-Chiasm|vessel|choroid|5th-Ventricle|CC_)")


def read_aparc(path, hemi):
    rows = [l.split() for l in pathlib.Path(path).read_text().splitlines()
            if l.strip() and not l.startswith("#")]
    df = pd.DataFrame(rows, columns=APARC_COLS).set_index("StructName")
    out = {}
    for region, r in df.iterrows():
        out[f"{hemi}_{region}_thick"] = float(r.ThickAvg)
        out[f"{hemi}_{region}_vol"] = float(r.GrayVol)
        out[f"{hemi}_{region}_area"] = float(r.SurfArea)
    return out


def read_aseg(path):
    out = {}
    for line in pathlib.Path(path).read_text().splitlines():
        if line.startswith("# Measure"):
            parts = [p.strip() for p in line[len("# Measure"):].split(",")]
            if parts[1] in GLOBAL_MEASURES:
                out[parts[1]] = float(parts[3])
        elif line.strip() and not line.startswith("#"):
            f = line.split()
            name = f[4]
            if not SKIP_ASEG.search(name):
                out[f"aseg_{name}"] = float(f[3])
    return out


def build_table(data_dir):
    data_dir = pathlib.Path(data_dir)
    pheno = pd.read_csv(data_dir / "phenotypic.csv")
    pheno = pheno[["SUB_ID", "SITE_ID", "DX_GROUP", "AGE_AT_SCAN", "SEX",
                   "qc_anat_rater_2", "qc_anat_rater_3"]]
    rows = []
    for d in sorted((data_dir / "freesurfer").iterdir()):
        files = [d / "aseg.stats", d / "lh.aparc.stats", d / "rh.aparc.stats"]
        if not all(f.exists() for f in files):
            continue
        sub_id = int(re.search(r"(\d+)$", d.name).group(1))
        feat = {"SUB_ID": sub_id}
        feat.update(read_aseg(files[0]))
        feat.update(read_aparc(files[1], "lh"))
        feat.update(read_aparc(files[2], "rh"))
        rows.append(feat)
    feats = pd.DataFrame(rows)
    df = pheno.merge(feats, on="SUB_ID", how="inner")
    qc_fail = (df.qc_anat_rater_2 == "fail") | (df.qc_anat_rater_3 == "fail")
    df = df[~qc_fail].drop(columns=["qc_anat_rater_2", "qc_anat_rater_3"])
    df = df.rename(columns={"SITE_ID": "site", "AGE_AT_SCAN": "age", "SEX": "sex"})
    df["control"] = df.pop("DX_GROUP") == 2   # ABIDE coding: 1 = autism, 2 = control
    df["sex"] = df["sex"].map({1: "M", 2: "F"})
    df = df.dropna(axis=1, how="any")
    return df.reset_index(drop=True)


def feature_columns(df):
    meta = {"SUB_ID", "site", "age", "sex", "control"}
    return [c for c in df.columns if c not in meta]
