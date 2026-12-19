"""Large tech group estimate (Summary column N), draft for version 1.0, 1 Nov 2026.

Reproduces Summary column N from cases.csv (written as column_M in results.csv). Run: python3 model.py  (needs numpy and pandas)
Writes results.csv (one row per country) and coefficients.csv (coefficients, standard
errors and full covariance matrix of each country's regression).

Profile: a tech group with more than 5,000 staff cutting 1,000 qualified jobs.
"""
import numpy as np
import pandas as pd

cases = pd.read_csv("cases.csv")
# Cases left out of the model (in_model = 0): Sweden's Ericsson, Sony Mobile, Volvo Cars and Scania plans
# (Oliver, 1 Nov 2026), whose legacy workforces push the Swedish cost above what newer tech groups face.
cases = cases[cases.get("in_model", 1) == 1]
FACTORS = ["large_group_gt5000", "tech_industry", "qualified", "log_jobs_over_1000"]
TARGET = {"large_group_gt5000": 1, "tech_industry": 1, "qualified": 1, "log_jobs_over_1000": 0}  # 1,000 jobs -> log(1) = 0

results, coefs = [], []
for country, sub in cases.groupby("country", sort=False):
    n = len(sub)
    share = sub.jobs / sub.jobs.sum()                      # job weights of the published average
    H = (sub.months * share).sum()                         # = Summary column H

    # Factor eligibility: at least 10 cases; binary factors need >= 3 cases on each side;
    # staff type needs >= 3 qualified (Q) and >= 3 production (P) cases; at most n // 6 factors.
    usable, reason = [], {}
    for f in ["large_group_gt5000", "tech_industry"]:
        k = int(sub[f].sum())
        if k >= 3 and n - k >= 3:
            usable.append(f)
        else:
            reason[f] = f"not estimable ({k} of {n} cases with value 1)"
    q, p = int((sub.staff_type == "Q").sum()), int((sub.staff_type == "P").sum())
    if q >= 3 and p >= 3:
        usable.append("qualified")
    else:
        reason["qualified"] = f"not estimable ({q} qualified, {p} production cases)"
    if n >= 10:
        usable.append("log_jobs_over_1000")
    if n < 10:
        usable = []
        for f in FACTORS:
            reason[f] = f"not estimable (fewer than 10 cases: {n})"
    else:
        for f in usable[max(0, n // 6):]:
            reason[f] = f"not estimable (at most {n // 6} factors for {n} cases)"
        usable = usable[: max(0, n // 6)]

    b, se, gap_terms = {}, {}, {}
    if usable:
        # Weighted least squares of log(months + 1), weights sqrt(jobs).
        X = np.column_stack([np.ones(n)] + [sub[f].values for f in usable])
        y = np.log(sub.months.values + 1)
        w = np.sqrt(sub.jobs.values)
        Xw, yw = X * np.sqrt(w)[:, None], y * np.sqrt(w)
        beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
        resid = yw - Xw @ beta
        s2 = (resid @ resid) / max(1, n - len(beta))
        cov = s2 * np.linalg.pinv(Xw.T @ Xw)
        names = ["intercept"] + usable
        for i, fi in enumerate(names):
            row = {"country": country, "term": fi, "coefficient": beta[i], "std_error": np.sqrt(cov[i, i])}
            for k2, fk in enumerate(names):
                row[f"cov_{fk}"] = cov[i, k2]
            coefs.append(row)
        for i, f in enumerate(usable):
            b[f], se[f] = beta[i + 1], np.sqrt(cov[i + 1, i + 1])
            gap_terms[f] = TARGET[f] - (sub[f] * share).sum()   # profile minus the country's job-weighted mix

    # Back-transformation: M = H * exp(sum_f b_f * (target_f - weighted mean_f)).
    gap = sum(b[f] * gap_terms[f] for f in b)
    M = H * np.exp(gap)
    # Range: +/- one standard error of the adjustment only (covariances between factors ignored,
    # sampling uncertainty of H itself not included).
    sd = np.sqrt(sum((se[f] * gap_terms[f]) ** 2 for f in b)) if b else 0.0

    def effect(f):
        if f not in b:
            return reason.get(f, "not estimable")
        x = np.log(2) if f == "log_jobs_over_1000" else 1
        return f"{np.exp(b[f] * x) - 1:+.0%}" + ("*" if abs(b[f]) > 2 * se[f] else "")

    results.append({
        "country": country, "cases": n, "column_H": round(H, 1), "column_M": round(M, 1),
        "adjustment_range_low": round(H * np.exp(gap - sd), 1), "adjustment_range_high": round(H * np.exp(gap + sd), 1),
        "cases_large_group": int(sub.large_group_gt5000.sum()),
        "effect_large_group": effect("large_group_gt5000"), "effect_tech": effect("tech_industry"),
        "effect_qualified": effect("qualified"), "effect_doubling_plan_size": effect("log_jobs_over_1000"),
    })

pd.DataFrame(results).to_csv("results.csv", index=False)
pd.DataFrame(coefs).to_csv("coefficients.csv", index=False)
print(pd.DataFrame(results).to_string(index=False))
