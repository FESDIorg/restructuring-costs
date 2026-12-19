"""Read keyed CSV tables without inferring types or losing blank cells."""

import csv
import json
import math
from decimal import Decimal, InvalidOperation

from deposit import ROOT, equal


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if not header or "" in header or len(set(header)) != len(header):
            raise ValueError(f"{path}: empty or duplicate header")
        for number, fields in enumerate(reader, 2):
            equal(f"{path} row {number} width", len(header), len(fields))
            yield dict(zip(header, fields))


def index(records, keys, label):
    table = {}
    for row in records:
        key = tuple(row[k] for k in keys)
        if "" in key or key in table:
            raise ValueError(f"{label}: empty or duplicate key {key}")
        table[key] = row
    if not table:
        raise ValueError(f"{label}: no rows")
    return table


def same_keys(label, expected, actual):
    for key in sorted(expected.keys() ^ actual.keys()):
        equal(f"{label} key {key}", key in expected, key in actual)


def inputs(root, name, keys):
    schema = json.loads((ROOT / "schemas" / f"{name}.json").read_text())
    equal(name, keys, schema["primaryKey"])
    fields = schema["fields"]
    table = index(rows(root / schema["path"]), keys, name)
    equal(name, [f["name"] for f in fields], list(next(iter(table.values()))))
    for key, row in table.items():
        for field in fields:
            column = field["name"]
            value = row[column]
            if value in field["missing"]:
                continue
            if "enum" in field and value not in field["enum"]:
                raise ValueError(f"{key} {column}: expected {field['enum']}, got {value!r}")
            if field["type"] in ("number", "integer"):
                try:
                    if not Decimal(value).is_finite() or (
                        field["type"] == "integer" and not value.isdigit()
                    ):
                        raise ValueError
                except (InvalidOperation, ValueError):
                    raise ValueError(
                        f"{key} {column}: expected {field['type']}, got {value!r}"
                    ) from None
    return table


def compare(reference, output, spec):
    label = spec["path"]
    keys = spec["key"]
    expected = index(rows(reference), keys, reference)
    actual = index(rows(output), keys, output)
    equal(f"{label} header", list(next(iter(expected.values()))), list(next(iter(actual.values()))))
    same_keys(label, expected, actual)
    equal(f"{label} rows", spec["rows"], len(actual))
    numeric = spec["compare"] == "exact_keys_and_missingness_with_numeric_tolerance"
    maximum = 0.0
    for key, row in expected.items():
        for column, value in row.items():
            got = actual[key][column]
            if numeric and column not in keys and value and got:
                try:
                    a, b = float(value), float(got)
                except ValueError:
                    raise ValueError(
                        f"{label} {key} {column}: expected {value!r}, got {got!r}"
                    ) from None
                if (
                    math.isfinite(a)
                    and math.isfinite(b)
                    and math.isclose(
                        a, b, abs_tol=spec["absolute_tolerance"], rel_tol=spec["relative_tolerance"]
                    )
                ):
                    maximum = max(maximum, abs(a - b))
                    continue
                raise ValueError(f"{label} {key} {column}: expected {value!r}, got {got!r}")
            equal(f"{label} {key} {column}", value, got)
    detail = f"max absolute difference {maximum:.6g}" if numeric else "exact fields"
    print(f"{label}: {len(actual)} rows, {detail}")
    return actual
