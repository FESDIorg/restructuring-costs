# Trace a country result to a plan

Start with the country and sample in [version 1.0](https://doi.org/10.5281/zenodo.23889748). Match cases on both `country` and `case_no`. A number alone can identify plans in 24 different countries.

## Sweden case 39 contributes to the observed average

1. Find Sweden and `ericsson` in [leave_one_employer_out.csv](../archive/1.0/leave_one_employer_out.csv). Removing that employer removes six plans, including case 39. The kept average falls from 13.8333 to 8.8753 months of gross salary per job cut.
2. Find Sweden and `39` in [release_cases.csv](../archive/1.0/release_cases.csv). Ericsson’s 2009 plan has `in_headline_average = 1`, 1,000 jobs, sector K, evidence D and a blank proxy flag. It enters all three observed samples. FESDI records 780 million Swedish kronor in cost and 510,886 kronor in annual gross pay per job. Dividing 780,000,000 by (1,000 × 510,886 ÷ 12) gives 18.3211127 months per job cut. The recorded `months_salary` is 18.3211164. Both round to 18.3211. Use the recorded field because the displayed inputs may have less precision.
3. Read `sources` in that row. It cites page 4 for cost and page 60, note 2 for pay in `556056-6258_Årsredovisning 2009-12-31.pdf`. Use the [country review and Accounts folder](https://drive.google.com/drive/folders/17j6TBPktz9Y9lsPx9_4jdQevhnQeyUev) for a human check. The job count was announced and the scope of costs is unknown.
4. Match the same key in [model cases](../archive/1.0/large_tech_estimate/cases.csv). It records 18.3211 months and `in_model = 0`. The model excludes 13 Swedish plans across four groups. Removing Ericsson alone answers a different question.

## The archive contains the inputs and reference tables

All paths below start at the [Zenodo ZIP contents](../archive/1.0/). The [release README](../archive/1.0/README.md), [codebook](../archive/1.0/CODEBOOK.md), [starting guide](../archive/1.0/docs/START_HERE_v1.0.pdf) and [method note](../archive/1.0/docs/Method_and_status_v1.0.pdf) describe the study. Consult [FESDI’s methodology](https://fesdi.org/cost-of-failure-index/methodology) for context.

| File | Role and source | Key or selection |
|---|---|---|
| `release_cases.csv` | Input from country sheets, including 66 screened-out plans | Country and case number |
| `country_results.csv` | Reference averages, shares and sensitivity checks from `recompute.py` | Country |
| `rankings.csv` | Reference ranks from the same program, highest cost first | Country |
| `leave_one_employer_out.csv` | Reference sensitivity to removing each employer from kept sectors | Country and employer_group. Split case_numbers on spaces within country |
| `audit_sample.csv` | 50 retained plans selected for human checks | Country and case number. Blank auditor fields record no verdict |
| `large_tech_estimate/cases.csv` | Model input with team classifications | Join one to one to all kept cases before filtering |
| `large_tech_estimate/results.csv` | Current reference estimates, ranges and effects from `model.py` | Country |
| `large_tech_estimate/coefficients.csv` | Reference estimates of regression terms, errors and covariance from the same program | Country and term |
| `large_tech_estimate/results_previous_31Oct2026.csv` | Historical estimates before case updates | Country. Exclude from replication |
| `summary_tables/Summary.csv` | Spreadsheet export including historical column O | Match Country to the 24 published countries. Omit preliminary China, India, totals and notes |
| `summary_tables/Innovation_indicators.csv` | Context from separate research and investment data | Country rows only. No input to costs |
| `summary_tables/Sources_and_method.csv` | Source notes for the innovation indicators | Read as text in sheet order |

## Preserve weights and missing values

The [case schema](../schemas/release_cases.json) and [model schema](../schemas/cases.json) list the columns in file order. Each JSON field gives the type, description, literal missing markers and, where applicable, unit and allowed values. Read identifiers as strings. Decode UTF-8 with an optional byte order mark. The verifier checks each row against its schema.

Use the [three nested filters](../README.md#reproduce-the-observed-averages). Keep the 33 fractional job counts until display. Retain the 27 plans with blank years in undated analyses. Use the recorded `months_salary`, including 3.5 for Austria case 16, a statutory scenario with unknown cost and pay. Code P indicates a payroll or other model. Evidence S indicates a statutory scenario, whereas sector S concerns state employment rules. Evidence Z records zero after a payroll test. A blank month value or unknown monetary amount does not mean zero.

The [model description](../archive/1.0/large_tech_estimate/README.md) explains the broad technology classification and factor eligibility. The model uses four-decimal months for 1,290 of the 1,303 kept plans. It fits log(months + 1) separately by country with square-root job weights. It then multiplies the job-weighted starting average by the exponential of the fitted change in factors. The adjustment range omits uncertainty in that starting average, correlations between estimated coefficients and classification error. Lithuania has three kept plans and no eligible factors. Its zero-width range says nothing about precision.
