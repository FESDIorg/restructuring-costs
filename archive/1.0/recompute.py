"""Recompute the FESDI restructuring-cost country results from the case table.

Usage:  python recompute.py release_cases.csv [output_dir]

Input: the release case table (one row per case, see codebook). Output:
  country_results.csv         the published averages (Summary tab, columns C to L) and robustness measures
  leave_one_employer_out.csv  kept-sector average with each employer group removed in turn
  rankings.csv                each country's rank under every average and robustness variant
All averages are job-weighted means of months of gross salary per job cut, unless stated.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


def num(x):
    try:
        return float(str(x).replace(",", ""))
    except ValueError:
        return 0.0


def wmean(cases):
    jobs = sum(c["jobs"] for c in cases)
    return (sum(c["jobs"] * c["months"] for c in cases) / jobs) if jobs else None, jobs


def wquantile_mean(cases, lo, hi):
    """Job-weighted mean of months over the jobs between the lo and hi quantiles (trimmed mean)."""
    total = sum(c["jobs"] for c in cases)
    if not total:
        return None
    a, b, acc, s, w = lo * total, hi * total, 0.0, 0.0, 0.0
    for c in sorted(cases, key=lambda c: c["months"]):
        start, end = acc, acc + c["jobs"]
        part = max(0.0, min(end, b) - max(start, a))
        s += part * c["months"]
        w += part
        acc = end
    return s / w if w else None


def employer(name):
    # Fallback when the table has no employer_group: the plan label up to the first bracket, year or dash.
    base = re.split(r"\s[\(–-]|\s(19|20)\d\d", name)[0]
    return base.strip().lower()


def main(path, out):
    out = Path(out)
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    by_country = defaultdict(list)
    for r in rows:
        year = r.get("plan_year", "")
        c = {
            "country": r["country"],
            "case": r["case_no"],
            "name": r["company_plan"],
            "employer": r.get("employer_group") or employer(r["company_plan"]),
            "jobs": num(r["jobs"]),
            "months": num(r["months_salary"]),
            "year": int(year) if re.fullmatch(r"\d{4}", year or "") else None,
            "headline": r["in_headline_average"] == "1",
            "kept": r["kept_sector"] == "Y",
            "evidence": r["evidence_type"],
            "geo": r["geographic_proxy"] == "Y",
            "q1": r.get("q1_document", ""),
            "q2": r.get("q2_amount_status", ""),
            "q3": r.get("q3_cost_content", ""),
            "q5": r.get("q5_leavers_count", ""),
        }
        if c["headline"] and c["jobs"] > 0:
            by_country[c["country"]].append(c)

    results, loo = [], []
    for country, cases in by_country.items():
        kept = [c for c in cases if c["kept"]]
        disc = [c for c in kept if c["evidence"] in ("D", "A") and not c["geo"]]
        all_m, all_j = wmean(cases)
        kept_m, kept_j = wmean(kept)
        disc_m, disc_j = wmean(disc)

        def share(pred):
            return sum(c["jobs"] for c in kept if pred(c)) / kept_j if kept_j else None

        num_total = sum(c["jobs"] * c["months"] for c in kept)
        top3 = sorted((c["jobs"] * c["months"] for c in kept), reverse=True)[:3]
        dated = [c for c in kept if c["year"]]
        results.append({
            "country": country,
            "cases": len(cases), "jobs": round(all_j), "avg_all": all_m,
            "kept_cases": len(kept), "kept_jobs": round(kept_j), "avg_kept": kept_m,
            "kept_disclosed_cases": len(disc), "kept_disclosed_jobs": round(disc_j), "avg_kept_disclosed": disc_m,
            "share_kept_jobs_P_or_S": share(lambda c: c["evidence"] in ("P", "S")),
            "share_kept_jobs_Z": share(lambda c: c["evidence"] == "Z"),
            "share_kept_jobs_announced_count": share(lambda c: c["q5"].startswith("announced")),
            "share_kept_jobs_plans_before_2015": (sum(c["jobs"] for c in dated if c["year"] < 2015) / sum(c["jobs"] for c in dated)) if dated else None,
            "share_kept_numerator_top3": sum(top3) / num_total if num_total else None,
            # Effective number of kept cases: (sum of jobs)^2 / sum of jobs^2
            "effective_number_kept_cases": (kept_j ** 2 / sum(c["jobs"] ** 2 for c in kept)) if kept else None,
            # Distribution-based alternatives to the job-weighted mean (kept sectors)
            "median_kept_job_weighted": wquantile_mean(kept, 0.4999, 0.5001),
            "trimmed_mean_kept_10pct": wquantile_mean(kept, 0.10, 0.90),
            "avg_kept_plans_2015_or_later": wmean([c for c in dated if c["year"] >= 2015])[0],
            # Evidence-quality sensitivities on the kept sectors (fields Q1-Q3 of the case table)
            "avg_kept_employee_only_cost": wmean([c for c in kept if not c["q3"].startswith("mixed")])[0],
            "avg_kept_final_amounts": wmean([c for c in kept if c["q2"].startswith("final")])[0],
            "avg_kept_audited_accounts": wmean([c for c in kept if c["q1"].startswith("audited accounts")])[0],
            "avg_kept_without_count_proxies": wmean([c for c in kept if not c["q5"].startswith("count proxy")])[0],
        })
        groups = defaultdict(list)
        for c in kept:
            groups[c["employer"]].append(c)
        for emp, own in groups.items():
            rest = [c for c in kept if c not in own]
            m, _ = wmean(rest)
            loo.append({"country": country, "employer_group": emp, "cases_removed": len(own),
                        "case_numbers": " ".join(c["case"] for c in own),
                        "share_of_kept_numerator": sum(c["jobs"] * c["months"] for c in own) / num_total if num_total else None,
                        "avg_kept": kept_m, "avg_kept_without_employer": m})

    def write(name, data):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            w.writeheader()
            for d in data:
                w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()})

    write("country_results.csv", results)
    loo.sort(key=lambda d: (d["country"], -(d["share_of_kept_numerator"] or 0)))
    write("leave_one_employer_out.csv", loo)

    # Rank of each country (1 = highest cost) under each measure
    measures = ["avg_all", "avg_kept", "avg_kept_disclosed", "median_kept_job_weighted", "trimmed_mean_kept_10pct",
                "avg_kept_plans_2015_or_later", "avg_kept_employee_only_cost", "avg_kept_final_amounts",
                "avg_kept_audited_accounts", "avg_kept_without_count_proxies"]
    ranks = [{"country": r["country"]} for r in results]
    for m in measures:
        order = sorted((r for r in results if r[m] is not None), key=lambda r: -r[m])
        pos = {r["country"]: i + 1 for i, r in enumerate(order)}
        for rk in ranks:
            rk["rank_" + m] = pos.get(rk["country"], "")
    write("rankings.csv", ranks)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ".")
