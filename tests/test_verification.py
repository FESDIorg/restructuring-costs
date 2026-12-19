"""Run each fault in a private copy and check which rule rejected it."""

import csv
import io
import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from deposit import ARCHIVE, baseline, check_tree, members
from tables import compare, index, rows
from verify import calculate, independent, samples, summary_checks


class VerificationTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = shutil.copytree(ARCHIVE, Path(folder.name) / "archive")
        self.spec = baseline()
        self.outputs = self.spec["expected_outputs"]

    def edit(self, name, field, value, position=0):
        path = self.root / name
        records = list(rows(path))
        records[position][field] = value
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)

    def test_one_changed_input_byte_fails_integrity(self):
        path = self.root / "release_cases.csv"
        data = path.read_bytes()
        path.write_bytes(data[:-1] + b"!")
        with self.assertRaisesRegex(ValueError, "release_cases.csv SHA256"):
            check_tree(self.root)

    def test_duplicate_case_fails_before_aggregation(self):
        self.edit("release_cases.csv", "case_no", "1", 1)
        with self.assertRaisesRegex(ValueError, "duplicate key .*France.*1"):
            samples(self.root, self.spec)

    def test_changed_expected_result_fails_calculation_without_hash_check(self):
        self.edit("country_results.csv", "avg_kept", "28.5019")
        with self.assertRaisesRegex(ValueError, "France.*avg_kept.*28.5019.*28.5018"):
            calculate(self.root, self.outputs)

    def test_independent_calculation_detects_changed_weight(self):
        groups, _ = samples(self.root, self.spec)
        case = ("France", "90")
        groups["avg_kept"][case] = dict(groups["avg_kept"][case], jobs="250.25")
        published = index(rows(self.root / "country_results.csv"), ["country"], "country")
        with self.assertRaisesRegex(ValueError, "France avg_kept"):
            independent(groups, published)

    def test_skipped_scripts_cannot_reuse_published_tables(self):
        for model, script in [(False, "recompute.py"), (True, "large_tech_estimate/model.py")]:
            with self.subTest(script=script):
                (self.root / script).write_text("pass\n")
                with self.assertRaises(FileNotFoundError):
                    calculate(self.root, self.outputs, model)

    def test_model_join_requires_both_key_fields(self):
        self.edit("large_tech_estimate/cases.csv", "case_no", "999")
        with self.assertRaisesRegex(ValueError, "model vs kept key"):
            samples(self.root, self.spec)

    def test_coefficient_tolerance_preserves_blanks_and_rejects_bad_numbers(self):
        spec = self.outputs[-1]
        path = spec["path"]
        first = next(rows(ARCHIVE / path))
        for value in ("", "nan", "inf", "text", str(float(first["cov_intercept"]) + 1e-7)):
            with self.subTest(value=value):
                self.edit(path, "cov_intercept", value)
                with self.assertRaisesRegex(ValueError, "France.*intercept.*cov_intercept"):
                    compare(ARCHIVE / path, self.root / path, spec)
        self.edit(path, "cov_intercept", str(float(first["cov_intercept"]) + 1e-13))
        compare(ARCHIVE / path, self.root / path, spec)

    def test_exact_fields_reject_extra_decimal_places(self):
        spec = self.outputs[3]
        self.edit(spec["path"], "column_M", "31.60")
        with self.assertRaisesRegex(ValueError, "France.*column_M"):
            compare(ARCHIVE / spec["path"], self.root / spec["path"], spec)

    def test_header_and_key_changes_are_detected(self):
        spec = self.outputs[0]
        source = ARCHIVE / spec["path"]
        output = self.root / spec["path"]
        original = source.read_bytes()
        for old, new, reason in [
            (b"avg_all", b"avg_ALL", "header"),
            (b"Germany", b"France", "duplicate key"),
            (b"France", b"Atlantis", "key"),
        ]:
            with self.subTest(reason=reason):
                output.write_bytes(original.replace(old, new, 1))
                with self.assertRaisesRegex(ValueError, reason):
                    compare(source, output, spec)

    def test_summary_uses_current_estimate_by_country(self):
        _, used = samples(self.root, self.spec)
        published = {}
        for item in self.outputs:
            path = self.root / item["path"]
            published[path.name] = index(rows(path), item["key"], path)
        name = self.spec["model_summary_mapping"]["target"]
        column = list(next(rows(self.root / name)))[13]
        self.edit(name, column, "99.9")
        with self.assertRaisesRegex(ValueError, "France.*Summary N.*99.9.*31.6"):
            summary_checks(
                self.root,
                self.spec,
                published["country_results.csv"],
                published["results.csv"],
                used,
                published["coefficients.csv"],
            )

    def test_blank_retained_months_cannot_become_zero(self):
        self.edit("release_cases.csv", "months_salary", "")
        with self.assertRaisesRegex(ValueError, "France.*missing retained months_salary"):
            samples(self.root, self.spec)

    def test_rejects_traversal_and_unlisted_members(self):
        for name in ("../outside", "/absolute", "extra.csv", "docs/../README.md"):
            with self.subTest(name=name), ZipFile(io.BytesIO(), "w") as archive:
                archive.writestr(self.spec["zip_root"] + name, b"")
                with self.assertRaisesRegex(ValueError, "Unsafe or unexpected"):
                    members(archive, self.spec)


if __name__ == "__main__":
    unittest.main()
