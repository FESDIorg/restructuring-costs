"""Reproduce version 1.0 in disposable directories, without network access."""

import argparse
import csv
import shutil
import subprocess
import sys
from collections import Counter
from decimal import Decimal, DecimalException
from pathlib import Path
from tempfile import TemporaryDirectory

from deposit import ARCHIVE, baseline, check_tree, equal
from tables import compare, index, inputs, rows, same_keys

MODEL = "large_tech_estimate"


def samples(root, spec):
    keys = spec["case_key"]
    cases = inputs(root, "release_cases", keys)
    kept = {}
    retained = {}
    disclosed = {}
    for key, row in cases.items():
        if row["in_headline_average"] != "1" or Decimal(row["jobs"]) <= 0:
            continue
        if not row["months_salary"]:
            raise ValueError(f"{key}: missing retained months_salary")
        if row["evidence_type"] == "Z":
            equal(f"{key} months_salary", 0, Decimal(row["months_salary"]))
        retained[key] = row
        if row["kept_sector"] == "Y":
            kept[key] = row
            if row["evidence_type"] in ("D", "A") and row["geographic_proxy"] != "Y":
                disclosed[key] = row

    edges = {
        "fractional_jobs": sum(bool(Decimal(r["jobs"]) % 1) for r in retained.values()),
        "missing_plan_year": sum(not r["plan_year"] for r in retained.values()),
        "unknown_cost_or_pay": [
            {k: r[k] for k in keys + ["evidence_type"]}
            for r in retained.values()
            if "unknown" in (r["cost_used"], r["pay_used"])
        ],
    }
    equal("retained edge cases", spec["retained_edge_cases"], edges)
    audit = index(rows(root / "audit_sample.csv"), keys, "audit")
    for key, row in audit.items():
        for field in row.keys() & retained[key].keys():
            equal(f"audit {key} {field}", retained[key][field], row[field])

    model = inputs(root, "cases", keys)
    same_keys("model vs kept", kept, model)
    excluded = Counter()
    for key, row in model.items():
        equal(f"{key} jobs", Decimal(kept[key]["jobs"]), Decimal(row["jobs"]))
        equal(
            f"{key} months", round(Decimal(kept[key]["months_salary"]), 4), Decimal(row["months"])
        )
        if row["in_model"] == "0":
            excluded[key[0]] += 1
    used = {k: r for k, r in model.items() if r["in_model"] == "1"}
    counts = {
        "screened": len(cases),
        "unique_case_keys": len(cases),
        "countries": len({k[0] for k in retained}),
        "retained": len(retained),
        "screened_out": len(cases) - len(retained),
        "kept": len(kept),
        "kept_disclosed": len(disclosed),
        "model_input": len(model),
        "model_used": len(used),
        "model_excluded_by_country": dict(excluded),
        "audit_sample": len(audit),
    }
    equal("sample sizes", spec["sample_sizes"], counts)
    print("Version", spec["version"], counts)
    return {"avg_all": retained, "avg_kept": kept, "avg_kept_disclosed": disclosed}, used


def weighted(table, country, field):
    group = [row for (c, _), row in table.items() if c == country]
    jobs = sum(Decimal(row["jobs"]) for row in group)
    total = sum(Decimal(row["jobs"]) * Decimal(row[field]) for row in group)
    return len(group), jobs, total / jobs


def independent(tables, country_results):
    countries = {(k[0],): None for k in tables["avg_all"]}
    same_keys("country results", countries, country_results)
    for (country,), result in country_results.items():
        for field, table in tables.items():
            n, jobs, mean = weighted(table, country, "months_salary")
            prefix = "" if field == "avg_all" else field[4:] + "_"
            equal(f"{country} {prefix}cases", n, int(result[prefix + "cases"]))
            equal(f"{country} {prefix}jobs", round(jobs), int(result[prefix + "jobs"]))
            equal(f"{country} {field}", Decimal(result[field]), round(mean, 4))
    print(f"Decimal calculation matched {len(countries) * len(tables)} job-weighted averages.")


def adjustment(used, country, coefficients):
    """Reconstruct the scenario multiplier from the fitted terms and model sample."""
    gap = Decimal(0)
    for (name, term), row in coefficients.items():
        if name != country or term == "intercept":
            continue
        target = 0 if term == "log_jobs_over_1000" else 1
        _, _, mean = weighted(used, country, term)
        gap += Decimal(row["coefficient"]) * (target - mean)
    return gap.exp()


def summary_checks(root, spec, observed, modeled, used, coefficients):
    mapping = spec["model_summary_mapping"]
    data = rows(root / mapping["target"])
    summary = index((r for r in data if (r["Country"],) in observed), ["Country"], "Summary")
    same_keys("Summary", observed, summary)
    same_keys("model", observed, modeled)
    equal("Summary countries", mapping["countries"], len(summary))
    for key, row in summary.items():
        cells = list(row.values())
        result = modeled[key]
        count, _, start = weighted(used, key[0], "months")
        equal(f"{key} model count", count, int(result["cases"]))
        equal(f"{key} model column_H", round(start, 1), Decimal(result["column_H"]))
        multiplier = adjustment(used, key[0], coefficients)
        equal(f"{key} scenario", Decimal(result[mapping["field"]]), round(start * multiplier, 1))
        column = ord(mapping["column"]) - ord("A")
        equal(f"{key} Summary N", cells[column], result[mapping["field"]])
        # The worksheet also carries more digits than the country table.
        for i, (field, value) in enumerate(list(observed[key].items())[1:12], 2):
            places = 0 if field.endswith(("jobs", "cases")) else 4
            if round(Decimal(cells[i]), places) != Decimal(value):
                print(f"TABLE DIFFERENCE {key[0]} Summary {chr(65 + i)}={cells[i]}, {field}={value}")
    print(f"Matched {len(summary)} model estimates to Summary N.")


def calculate(root, specs, model=False):
    with TemporaryDirectory() as temp:
        work = Path(temp)
        if model:
            for name in ("model.py", "cases.csv"):
                shutil.copyfile(root / MODEL / name, work / name)
            args = ["model.py"]
        else:
            args = [root / "recompute.py", root / "release_cases.csv", work]
        subprocess.run(
            [sys.executable, "-I", "-B", *args], cwd=work, check=True, stdout=subprocess.DEVNULL
        )
        results = {}
        for spec in specs:
            path = Path(spec["path"])
            if (path.parent.name == MODEL) == model:
                results[path.name] = compare(root / path, work / path.name, spec)
        return results


def verify(full, country):
    spec = baseline()
    check_tree()
    try:
        tables, used = samples(ARCHIVE, spec)
        observed = calculate(ARCHIVE, spec["expected_outputs"])["country_results.csv"]
        independent(tables, observed)
        if full:
            outputs = calculate(ARCHIVE, spec["expected_outputs"], True)
            modeled = outputs["results.csv"]
            coefficients = outputs["coefficients.csv"]
            summary_checks(ARCHIVE, spec, observed, modeled, used, coefficients)
        for name, example in spec["example_checks"].items():
            for field, value in example.items():
                if field in ("avg_kept", "kept_cases"):
                    actual = observed[name,][field]
                elif full:
                    actual = modeled[name,]["cases" if field == "model_cases" else field]
                else:
                    continue
                equal(f"{name} {field}", Decimal(str(value)), Decimal(actual))
        if country:
            row = observed[country,]
            print(f"{country}, v{spec['version']}. {spec['measure_unit']}.")
            print(f"Kept: kept_cases={row['kept_cases']}, avg_kept={row['avg_kept']}")
            if full:
                _, jobs, start = weighted(used, country, "months")
                multiplier = adjustment(used, country, coefficients)
                print(f"Model jobs={jobs}, starting mean={start:.5f}, multiplier={multiplier:.5f}")
                row = modeled[country,]
                print(
                    f"Model: cases={row['cases']}, column_H={row['column_H']}, column_M={row['column_M']}"
                )
    finally:
        check_tree()
    print(
        "PASS: archive and provenance unchanged. "
        + (
            "Observed and model checks complete."
            if full
            else "Observed checks complete. Use --full for model results."
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also run the large tech model")
    parser.add_argument("--country", help="print a country example after verification")
    args = parser.parse_args()
    try:
        verify(args.full, args.country)
    except (
        ValueError,
        KeyError,
        OSError,
        DecimalException,
        csv.Error,
        subprocess.CalledProcessError,
    ) as error:
        sys.exit(f"FAIL: {error}")
