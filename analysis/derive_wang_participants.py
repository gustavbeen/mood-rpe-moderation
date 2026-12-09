"""Derive the minimised Wang et al. (2026) participant file from the upstream workbook.

The workbook `all_4_datasets.xlsx` also holds the clinical sample and questionnaire
scores. Under the data-minimisation commitment (ARMS P21832) it is not kept on disk:
by default this script downloads it from the pinned upstream commit into memory,
checks its hashes, keeps the non-clinical rows (`dataset` 1-3) and the listed
columns, and writes only the result. Clinical rows never leave memory.

Usage, from the repository root:

    python analysis/derive_wang_participants.py --check   # compare with the existing file
    python analysis/derive_wang_participants.py           # write it (refuses to overwrite)

Paths come from `config.local.toml` (`wang_raw_dir`, `wang_processed_dir`).
The script prints hashes and counts only, never participant values.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.local.toml"

UPSTREAM_REPO = "ZhihaoWangpsyer/depression_anxiety_mood"
UPSTREAM_COMMIT = "ae9508737780aaa85910c81000a33692452b259a"
WORKBOOK_NAME = "all_4_datasets.xlsx"
WORKBOOK_URL = (
    f"https://raw.githubusercontent.com/{UPSTREAM_REPO}/{UPSTREAM_COMMIT}/{WORKBOOK_NAME}"
)
SHEET = "all"
OUTPUT_NAME = "wang_nonclinical_participants.csv"

# Provenance manifest. SHA-256 values were recorded from the archive validated on
# 27 September 2026 (raw/wang/SOURCE.md); git blob SHA-1 values were read from the
# upstream tree at UPSTREAM_COMMIT on 9 December 2026. Both are checked.
UPSTREAM_FILES = {
    "health_data.mat": {
        "sha256": "2940fdca30194bfdc25717c1af09828026352e61c8823962d69b73653763a033",
        "git_blob_sha1": "64f62af1ccf8b59a5d18ed322e4cba6f5444b970",
        "size": 954916,
    },
    WORKBOOK_NAME: {
        "sha256": "9f064d2db1eb60c8e54017bfe122a83a69c37cb7e90f40db32e8e96b61d32026",
        "git_blob_sha1": "68dcbd7de21085c2b210dab2b1f159d5317ec12e",
        "size": 596567,
    },
    "README.md": {
        "sha256": "52cb75377cb7a60f232a7295bc5d6e8ec22382f5d57375ffc9e35e918a02d2fd",
        "git_blob_sha1": "71f10dadc7f2c7086006125efebb31151167d5f9",
        "size": 243,
    },
    "Note.txt": {
        "sha256": "476fc4afc367f8b2d70c21aee294540eb0a72ea4ccc769a15d5deec00dd307c9",
        "git_blob_sha1": "129ce44aaa169022d9c1ed93c6b714f1cdf18ab0",
        "size": 251,
    },
    "LICENSE": {
        "sha256": "ba12c3ba6c1767a9d20d4af85d4240775dbc9fb9d63ebe2184000ab067ccd808",
        "git_blob_sha1": "b960797e6c0d6df2784d700bdbc1b0ef6b20df97",
        "size": 1072,
    },
}
# Files kept in the raw folder; the workbook is deliberately absent.
RAW_KEPT = ["health_data.mat", "README.md", "Note.txt", "LICENSE"]

# SHA-256 of the file derived on 2 December 2026 (processed/wang/README.md).
REFERENCE_OUTPUT_SHA256 = "23eea1b21c6efcc2e654de228fed805a73a20148e133ec13b2c7999338c7fb58"

KEEP_COLUMNS = [
    "dataset", "sub_num", "gender", "age",
    "initial_mood", "final_mood", "meanH", "stdH",
    "gambling_mix", "gambling_gain", "gambling_loss",
    "CR", "EV", "RPE", "gamma", "const", "w0", "mood_r2",
    "earnings",
]
KEEP_DATASETS = (1, 2, 3)  # laboratory, online 1, online 2; same order as health_data.mat
CLINICAL_DATASET = 4
# Row counts in the released workbook (Wang's exclusions already applied).
EXPECTED_COUNTS = {1: 44, 2: 747, 3: 235, 4: 116}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def verify_bytes(name: str, data: bytes) -> None:
    """Raise unless the bytes match the manifest entry for `name`."""
    expected = UPSTREAM_FILES[name]
    found = {"sha256": sha256(data), "git_blob_sha1": git_blob_sha1(data), "size": len(data)}
    if found != expected:
        raise ValueError(f"{name} does not match the manifest: {found} != {expected}")


def fetch_workbook() -> bytes:
    """Download the workbook from the pinned commit into memory and verify it."""
    with urllib.request.urlopen(WORKBOOK_URL, timeout=60) as response:
        data = response.read()
    verify_bytes(WORKBOOK_NAME, data)
    return data


def derive(workbook: bytes, expected_counts: dict[int, int] | None = EXPECTED_COUNTS) -> bytes:
    """Return the minimised CSV as bytes.

    Values are copied unchanged as openpyxl reads them and written with the
    standard csv writer (CRLF line endings, no quoting unless needed), which is
    the format of the 2 December file. Missing cells are written as empty fields.
    """
    from openpyxl import load_workbook

    book = load_workbook(io.BytesIO(workbook), read_only=True, data_only=True)
    try:
        rows = book[SHEET].iter_rows(values_only=True)
        header = list(next(rows))
        missing = [c for c in KEEP_COLUMNS if c not in header]
        if missing:
            raise ValueError(f"Columns missing from sheet {SHEET!r}: {missing}")
        index = [header.index(c) for c in KEEP_COLUMNS]
        dataset_at = header.index("dataset")

        kept, counts = [], {}
        for row in rows:
            if all(v is None for v in row):
                continue
            dataset = row[dataset_at]
            counts[dataset] = counts.get(dataset, 0) + 1
            if dataset in KEEP_DATASETS:
                kept.append(["" if row[i] is None else row[i] for i in index])
    finally:
        book.close()

    if expected_counts is not None and counts != expected_counts:
        raise ValueError(f"Unexpected dataset counts: {counts} != {expected_counts}")
    order = [r[0] for r in kept]
    if order != sorted(order):
        raise ValueError("Non-clinical rows are not grouped by dataset in workbook order.")

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(KEEP_COLUMNS)
    writer.writerows(kept)
    return buffer.getvalue().encode("utf-8")


def read_config() -> tuple[Path, Path]:
    import tomllib

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError("Copy config.example.toml to config.local.toml and set the Wang paths.")
    with CONFIG_PATH.open("rb") as handle:
        settings = tomllib.load(handle)
    paths = []
    for key in ("wang_raw_dir", "wang_processed_dir"):
        value = settings.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Set {key} in config.local.toml.")
        paths.append(CONFIG_PATH.parent / Path(value).expanduser())
    return paths[0], paths[1]


def check_raw_folder(raw_dir: Path) -> dict[str, str]:
    """Verify the kept raw files against the manifest; return their SHA-256 values."""
    hashes = {}
    for name in RAW_KEPT:
        data = (raw_dir / name).read_bytes()
        verify_bytes(name, data)
        hashes[name] = sha256(data)
    if (raw_dir / WORKBOOK_NAME).exists():
        print(f"Note: {WORKBOOK_NAME} is present in the raw folder; it was due to be deleted.")
    return hashes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="compare with the existing file and write nothing")
    parser.add_argument("--workbook", type=Path,
                        help="use a local copy of the workbook instead of downloading it")
    args = parser.parse_args(argv)

    raw_dir, processed_dir = read_config()
    raw_hashes = check_raw_folder(raw_dir)
    print("Raw files match the manifest:", ", ".join(raw_hashes))

    if args.workbook:
        workbook = args.workbook.read_bytes()
        verify_bytes(WORKBOOK_NAME, workbook)
        source = str(args.workbook)
    else:
        workbook = fetch_workbook()
        source = WORKBOOK_URL
    print(f"Workbook verified (SHA-256 {sha256(workbook)}).")

    output = derive(workbook)
    del workbook
    digest = sha256(output)
    target = processed_dir / OUTPUT_NAME
    n_rows = output.count(b"\n") - 1
    print(f"Derived {n_rows} rows; SHA-256 {digest}.")

    if args.check:
        if not target.is_file():
            print(f"No existing {OUTPUT_NAME} to compare with.")
            return 1
        same = target.read_bytes() == output
        print("Identical to the existing file." if same else "DIFFERS from the existing file.")
        print("Matches the 2 December reference hash." if digest == REFERENCE_OUTPUT_SHA256
              else "Does not match the 2 December reference hash.")
        return 0 if same else 1

    if target.exists():
        print(f"{target.name} already exists; not overwritten. Use --check to compare.")
        return 1
    processed_dir.mkdir(parents=True, exist_ok=True)
    target.write_bytes(output)
    log = {
        "written": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "script": "analysis/derive_wang_participants.py",
        "workbook_source": source,
        "upstream_commit": UPSTREAM_COMMIT,
        "inputs_sha256": {**raw_hashes, WORKBOOK_NAME: UPSTREAM_FILES[WORKBOOK_NAME]["sha256"]},
        "output": OUTPUT_NAME,
        "output_sha256": digest,
    }
    (processed_dir / "derivation_log.json").write_text(json.dumps(log, indent=2) + "\n")
    print(f"Wrote {target.name} and derivation_log.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
