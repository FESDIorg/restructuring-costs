# Large tech group estimate (Summary column N): reproducible package (Version 1.0, frozen on 2 November 2026)

Running `python3 model.py` in this folder reproduces Summary column N exactly for the 24 countries of version 1.0, from `cases.csv` alone (needs numpy and pandas). China, preliminary, is not part of version 1.0.

## Status

A model estimate, shown after the three observed averages of the summary. It is not an observed cost. Treat it as exploratory.

## Files

| File | Content |
|---|---|
| `cases.csv` | The 1,303 kept-sector cases of Summary columns F–H, one row per case, with jobs, months of salary and their classification. Company name and plan year are in `release_cases.csv` (join on country and case_no) |
| `model.py` | The calculation |
| `results.csv` | Output per country: column H, column N (named `column_M` in the file, for historical reasons), adjustment range, factor effects or "not estimable" with the reason |
| `coefficients.csv` | Each country's regression: coefficients, standard errors and full covariance matrix |
| `results_previous_31Oct2026.csv` | Results of 31 October 2026, before the cases were updated, for comparison |

## Profile

A tech group with more than 5,000 staff worldwide, any owner, cutting 1,000 qualified jobs (R&D, engineering, IT, sales, marketing).

## Method

1. **Cases.** All kept-sector cases with jobs (Summary F–H), synchronised with `release_cases.csv` on 1 November 2026, except the cases with `in_model` = 0 (see "Sweden" below).
2. **Variables per case.**
   - `large_group_gt5000`: group staff above 5,000.
   - `tech_industry`: 1 for technology-intensive industries. This flag is broader than the R&D indicators of the summary: besides ICT and pharma/biotech, it includes vehicle and component makers (e.g. Renault, PSA, Michelin, Volvo Cars, Delphi, Bosch). Aligning it with the narrow ICT and biotech definition is planned for a later version.
   - `qualified`: 1 for qualified staff (Q), 0 for production staff (P), 0.5 for a mixed or unclear workforce (X).
   - `log_jobs_over_1000`: ln(jobs / 1,000).
3. **Regression.** For each country separately, with no pooling across countries: weighted least squares of ln(months + 1) on the eligible factors, with weights equal to the square root of jobs.
4. **Which factors are estimated.** A factor is estimated only when:
   - the country has at least 10 cases;
   - for a 0/1 factor, at least 3 cases on each side;
   - for staff type, at least 3 Q cases and at least 3 P cases;
   - at most one factor per 6 cases, taken in the order group size, tech, staff type, plan size.

   Any other factor is reported as **"not estimable"**, with the reason in `results.csv`, and is not applied.
5. **From the regression to column N.**
   - N = H × exp( Σ b_f × (target_f − x̄_f) ), where H is the job-weighted kept-sector average of the cases used and x̄_f the job-weighted mean of factor f.
   - The targets are 1 for group size, tech and qualified, and 0 for plan size (1,000 jobs).
   - This is a calibration rule (the coefficients of a log(months + 1) regression applied to the job-weighted mean), not a standard back-transformed prediction.
   - With no estimable factor, N = H (Lithuania).
6. **Effects in `results.csv`.** Percentage changes when the factor goes from 0 to 1 (for plan size: doubling the plan). A star (*) marks an effect more than two standard errors from zero.

## Sweden

The 13 Swedish plans of four historic groups, Ericsson, Sony Mobile (the former Sony Ericsson unit), Volvo Cars and Scania, are left out of the Swedish estimate (`in_model` = 0). Under Sweden's last-in-first-out rule (LAS), these employers reduce long-tenured staff by buying departures through voluntary programmes and early retirement, at costs that recently founded tech groups do not face (Klarna 10.3, Sharkmob 10.4, Spotify 11.3 months). With them, Sweden's estimate would be 19.2 months; without them it is 10.0. No other country has cases left out.

## Ranges: adjustment uncertainty only

The low–high range is H × exp(gap ± one standard error of the adjustment). It covers only the uncertainty of the adjustment from the country's case mix to the profile. It does not include the sampling uncertainty of H, the covariance between factors, or classification errors. A country where no factor is estimable shows a zero-width range (Lithuania 2.6–2.6); that does not mean the figure is precise. These ranges are not confidence intervals.

## Classification source and confidence

- Group size band, industry and staff type were classified by the research team (AI-assisted, supervised by Oliver Coste), from the case notes in each country's data sheet and case review and from public company information for the plan year.
- `classification_confidence`: H high, M medium, L low; "not recorded" for cases whose group-size band is shown only as above or below 5,000.
- Group-size figures are not backed by a cited document case by case. The low-confidence cases near the 5,000 threshold are the first to verify.
- AFG Arbonia-Forster (Switzerland, case 8) has 6,186 group staff and is classed above 5,000; Switzerland still has only one large-group case, so its group-size effect is not estimable.

## Known limits

- Small national samples: group size is not estimable in Switzerland and Lithuania; staff type is not estimable in several countries; some ranges are wide (Norway, Sweden).
- Factor effects are associations within each country's own cases, not causal effects.
- In Israel, the target profile (large tech group) is not observed among the kept cases; the estimate there rests on the additive model.
- Column N is static: it must be recomputed when countries change cases.
