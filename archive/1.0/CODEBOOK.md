# Codebook – release_cases.csv (Version 1.0, frozen on 2 November 2026)

One row per case (restructuring plan) screened into a country data sheet. Rows with `in_headline_average` = 1 are the retained cases used in every published average.

| Field | Meaning |
|---|---|
| country | Country of the employer that dismissed the staff |
| case_no | Case number in the country data sheet and in its case-review document |
| company_plan | Employer and plan label |
| plan_year | Year the plan was announced or started |
| jobs | Job reductions used as weight (leavers or beneficiaries of the plan) |
| months_salary | Cost of the plan to the employer ÷ (jobs × annual gross pay ÷ 12) |
| in_headline_average | 1 = retained in the country averages; otherwise screened but not retained (reason in the case review) |
| sector_code | K kept; S State-owned with special employment rules; M former national monopoly or municipal/regional transport; T telecom operator; F bank or insurer; U utility (the sector code S is unrelated to the evidence code S) |
| kept_sector | Y = counted in the kept-sector averages (sector code K) |
| evidence_type | D cost disclosed in accounts or filings; A company announcement or company figure reported in the press; P payroll or other model; S statutory scenario (severance computed from law and assumed tenure); Z no cost disclosed (zero after a payroll test) |
| geographic_proxy | Y = a group or worldwide cost set against local pay; left out of the disclosed-only average |
| note | Sector or evidence note from the summary classification |
| evidence_detail | Evidence cell as written in the country sheet |
| flags | Case flags from the country sheet (count proxy, group base, upper bound, old salary base, etc.) |
| q1_document | audited accounts / filing, not audited / company announcement / press / payroll data / law / none |
| q2_amount_status | final / provisional |
| q3_cost_content | employee only / mixed, upper bound |
| q4_our_allocation | none / allocated (the research team split or assigned part of a larger amount; explained in the case review) |
| q5_leavers_count | programme count (actual leavers reported by the company after the plan) / announced count (at or before the start) / count proxy (headcount fall) |
| q6_salary_base | own accounts, plan year (the plan year or the year before) / own accounts, other year / sector or national statistics |
| cost_used | Plan cost entering the calculation, in `currency`, after any adjustment described in the case review |
| currency | ISO currency code |
| pay_used | Annual gross pay per job entering the calculation, same currency |
| pay_year | Year of the pay base |
| pay_year_note | Original text when the pay year is a fiscal year or carries an adjustment (e.g. "2022/23", "2024, CPI-adjusted") |
| sources | Documents used (file name in the country's Accounts folder, note or section; pages for the most influential cases) |
| key_sensitivity | Main alternative assumption for the country's most influential cases, with the resulting kept-sector average |
| employer_group | Stable employer key (parent group as far as identified), used to group the plans of one employer across years and labels |

Identity: for every retained case, months_salary = cost_used ÷ (jobs × pay_used ÷ 12), within rounding. Statutory scenarios (evidence S) computed directly from the law may show cost_used and pay_used as "unknown".

## country_results.csv
One row per country: cases, jobs and job-weighted average months for all cases, kept sectors, and kept sectors with company-disclosed costs only (evidence D or A, no geographic proxy); shares of kept jobs resting on a payroll model or statutory scenario (P or S), on zeros (Z), on announced counts, and in plans before 2015; share of the kept numerator (jobs × months) from the three largest plans; effective number of kept cases ((sum of jobs)² ÷ sum of jobs²); kept-sector job-weighted median, 10% trimmed mean (job-weighted, dropping the lowest and highest 10% of jobs by months) and average of plans from 2015 on; kept-sector average with employee-only costs, with final amounts only, with audited accounts only, and without count proxies.

## rankings.csv
Each country's rank (1 = highest cost) under every average and robustness variant of country_results.csv.

## audit_sample.csv
A reproducible stratified sample of 50 retained cases for an independent human check against the source documents (the largest kept case of each country; 16 cases drawn in proportion to jobs × months; 10 payroll models, statutory scenarios or zeros), with empty columns for the auditor.

## leave_one_employer_out.csv
For each country and employer: number of cases, share of the kept numerator, kept-sector average, and kept-sector average without that employer. Employers are grouped by employer_group.
