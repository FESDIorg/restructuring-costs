# FESDI restructuring costs – dataset, Version 1.0 (frozen on 2 November 2026)

Cite as: FESDI (2026). Restructuring costs in 24 countries, Version 1.0 [dataset]. Zenodo. https://doi.org/10.5281/zenodo.23889748

## What this is
A collection of 1,743 company restructuring plans (collective dismissals) in 24 countries, mostly 2000–2025. For each plan it gives the cost of the job cuts to the employer, expressed in **months of gross salary per job cut**, with the sources used. Country results are job-weighted averages.

Published by FESDI. Compiled in October 2026 by country research teams working with AI assistance (Anthropic's Claude) under the supervision of Oliver Coste. The dataset was checked by AI models instructed to act as independent and as adversarial economists (27, 30 and 31 October 2026); these were automated reviews, not a human audit. To make independent checking possible, every case gives its inputs and sources, and the script below recomputes every published figure.

## What this is not
- **Not a representative sample.** Cases were screened from public sources (mainly Eurofound's European Restructuring Monitor, company filings and national business registers, and the press); a case is retained only when cost, jobs and pay can be measured. Most employers are large firms announcing plans of 100 jobs or more. It is a documented collection, not a census or a probability sample.
- **Not a causal estimate.** Differences between countries reflect law, collective bargaining, tenure, occupation, industry, period and the design of each plan. The data do not isolate the effect of employment-protection law.
- **Not audited.** "Company-disclosed" means the amount comes from the company's own accounts, filings or announcements. It does not mean every amount was audited, or that our allocation of the amount to the plan is the only possible one. The six evidence-quality fields (q1–q6 in the case table) say how solid each part of each case is.

## Three averages for each country (read them together)
1. **All cases** – every retained plan.
2. **Kept sectors** – without former national monopolies, municipal and regional transport, telecom operators, banks, insurers, utilities and State-owned firms with special employment rules, whose dismissal terms are often set by special rules.
3. **Kept sectors, company-disclosed costs only** – kept sectors, using only costs the company disclosed (evidence D or A) and leaving out costs spread from a group to local pay (geographic proxies).

No single figure is "the true cost". Where the three differ a lot, the evidence shares in the results table explain why (payroll models, statutory scenarios, zeros).

Then, separately: **large tech group estimate** – a model, not an observation: the kept-sector average adjusted, country by country, to a tech group with more than 5,000 staff cutting 1,000 qualified jobs. See `large_tech_estimate/README.md` and the notes under the summary table before using it.

## Note on text fields
For this frozen version, the text fields of release_cases.csv (note, flags, sources, key_sensitivity, evidence_detail) were edited for wording only: internal working references (names of team members, internal file and instruction names) were replaced by neutral wording such as "decision of 28 Oct 2026". No figure, code or source changed; recompute.py reproduces every published result. Codes such as R7 or D3 refer to the rules document "FESDI restructuring costs – master method and rules" on the project's public Google Drive (link below). The country data sheets on the project's Google Drive may still show the original wording.

## Files
- `release_cases.csv`: one row per case (see `CODEBOOK.md`).
- `country_results.csv`: the published averages and robustness measures per country.
- `leave_one_employer_out.csv`: each country's kept-sector average with each employer removed in turn.
- `rankings.csv`: each country's rank under every average and variant.
- `audit_sample.csv`: a reproducible sample of 50 cases (the largest kept case of each country, 16 cases drawn in proportion to their weight, 10 payroll estimates, statutory scenarios or zeros), with blank columns for anyone who wants to check them against the sources.
- `recompute.py`: recomputes every published figure from `release_cases.csv` (Python 3, no extra packages): `python recompute.py release_cases.csv`.
- `large_tech_estimate/`: inputs, code and results of the large tech group estimate.
- `summary_tables/`: the Summary, Innovation indicators and Sources and method tabs of the country summary sheet, as CSV.
- `docs/`: PDFs of "Method and status – Version 1.0" (full description of method, results, robustness and limitations) and "START HERE".
- The full evidence (country data sheets, case-review documents, screening sheets and the company reports cited) is on the project's public Google Drive: https://drive.google.com/drive/folders/17j6TBPktz9Y9lsPx9_4jdQevhnQeyUev

## Robustness in brief
- Kept-sector averages hardly move when only employee-only costs, only final amounts or only audited accounts are kept; the high-cost and low-cost groups of countries persist under every variant, although some individual ranks change (`rankings.csv`).
- Case sensitivities supplied by the country teams are in the `key_sensitivity` field of `release_cases.csv` (e.g. Israel kept sectors 12.5 months, 8.4 without Telrad; Switzerland 3.7, 2.7 without upper-bound costs).

## Not included
China (preliminary, not comparable yet) and India (not started). Innovation indicators (R&D, venture capital, unicorns) are published in a separate tab of the summary sheet with their own sources and caveats.

## Licence and citation
Our data, results and code are published under a CC BY 4.0 licence (the company reports in the country folders remain the property of their authors). Cite as: FESDI (2026). Restructuring costs in 24 countries, Version 1.0 [dataset]. Zenodo. https://doi.org/10.5281/zenodo.23889748

## Corrections
Report errors to data@fesdi.org. Corrections are published as a new version with a change log; a frozen version is never altered.
