"""Checks for the Wang participant-file derivation; synthetic workbooks only."""
import csv
import io
from pathlib import Path
import sys
import unittest

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import derive_wang_participants as dw

DROPPED = ["common", "depression", "BDI", "invT", "choice_r2"]


def synthetic_workbook(counts=None, header=None, extra_sheet=True):
    """A workbook shaped like all_4_datasets.xlsx, with invented values."""
    counts = counts or {1: 3, 2: 4, 3: 2, 4: 3}
    header = header or ["sub_num", "dataset"] + DROPPED[:2] + [
        c for c in dw.KEEP_COLUMNS if c not in ("sub_num", "dataset")] + DROPPED[2:]
    book = Workbook()
    sheet = book.active
    sheet.title = dw.SHEET
    sheet.append(header)
    sub = 0
    for dataset, n in counts.items():
        for _ in range(n):
            sub += 1
            row = []
            for column in header:
                if column == "dataset":
                    row.append(dataset)
                elif column == "sub_num":
                    row.append(sub)
                elif column in ("gender", "age", "earnings"):
                    row.append(sub * 7 - 20)                 # integers, some negative
                elif column == "initial_mood":
                    row.append(50 if sub % 3 == 0 else 50.25 + sub / 7)
                elif column == "w0":
                    row.append(-3.2e-05 * sub)               # small floats in e-notation
                elif column in DROPPED:
                    row.append(999 + dataset)                # must never appear
                else:
                    row.append(sub / 3)
            sheet.append(row)
    if extra_sheet:
        book.create_sheet("psychometric_dataset").append(["BDI", 12])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


class DeriveTests(unittest.TestCase):
    def setUp(self):
        self.counts = {1: 3, 2: 4, 3: 2, 4: 3}
        self.out = dw.derive(synthetic_workbook(self.counts), expected_counts=self.counts)
        self.rows = list(csv.reader(io.StringIO(self.out.decode("utf-8"), newline="")))

    def test_header_and_columns(self):
        self.assertEqual(self.rows[0], dw.KEEP_COLUMNS)
        self.assertTrue(all(len(r) == len(dw.KEEP_COLUMNS) for r in self.rows))

    def test_clinical_rows_and_dropped_columns_absent(self):
        datasets = [r[0] for r in self.rows[1:]]
        self.assertEqual(len(datasets), 9)
        self.assertNotIn("4", datasets)
        text = self.out.decode()
        for marker in ("1000", "1001", "1002", "1003"):  # dropped-column values
            self.assertNotIn(marker, text)
        for name in DROPPED:
            self.assertNotIn(name, text)

    def test_workbook_order_kept(self):
        subs = [int(r[1]) for r in self.rows[1:]]
        self.assertEqual(subs, list(range(1, 10)))

    def test_value_formatting(self):
        self.assertTrue(self.out.endswith(b"\r\n"))
        self.assertEqual(self.out.count(b"\r\n"), len(self.rows))
        col = {c: i for i, c in enumerate(dw.KEEP_COLUMNS)}
        first = self.rows[1]
        self.assertEqual(first[col["age"]], "-13")
        # Values are copied exactly as openpyxl reads them from the workbook.
        from openpyxl import load_workbook
        sheet = load_workbook(io.BytesIO(synthetic_workbook(self.counts)))[dw.SHEET]
        header = [c.value for c in sheet[1]]
        stored = sheet.cell(row=2, column=header.index("initial_mood") + 1).value
        self.assertEqual(first[col["initial_mood"]], repr(stored))
        self.assertIn("e-05", first[col["w0"]])
        third = self.rows[3]
        self.assertEqual(third[col["initial_mood"]], "50")

    def test_deterministic(self):
        again = dw.derive(synthetic_workbook(self.counts), expected_counts=self.counts)
        self.assertEqual(again, self.out)

    def test_unexpected_counts_rejected(self):
        with self.assertRaises(ValueError):
            dw.derive(synthetic_workbook(self.counts), expected_counts={1: 3, 2: 4, 3: 2, 4: 2})

    def test_missing_column_rejected(self):
        header = [c for c in ["sub_num", "dataset"] + dw.KEEP_COLUMNS[2:] if c != "mood_r2"]
        with self.assertRaises(ValueError):
            dw.derive(synthetic_workbook(self.counts, header=header), expected_counts=None)

    def test_hash_check(self):
        data = b"not the workbook"
        with self.assertRaises(ValueError):
            dw.verify_bytes(dw.WORKBOOK_NAME, data)
        self.assertEqual(dw.git_blob_sha1(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")


if __name__ == "__main__":
    unittest.main()
