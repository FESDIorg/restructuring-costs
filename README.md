# Restructuring costs in 24 countries

This is the official reproducibility repository of the Foundation for the Economic Study of Disruptive Innovation (FESDI) for the dataset Restructuring Costs in 24 Countries, Version 1.0.

The repository provides the data, computational procedures, methodological documentation and verification tools required to reproduce the published results.

Explore the [Cost of Failure Index](https://fesdi.org/cost-of-failure-index) on the FESDI website for interactive country comparisons of restructuring costs.

**Dataset DOI** [10.5281/zenodo.23889748](https://doi.org/10.5281/zenodo.23889748) · **Published** 2 November 2026 · **Licence** [CC BY 4.0](LICENSE.md)

## Study scope

The Foundation for the Economic Study of Disruptive Innovation (FESDI) and Oliver Coste report costs in **months of gross salary per job cut**. [Version 1.0 on Zenodo](https://doi.org/10.5281/zenodo.23889748) covers 1,743 plans in 24 countries, mostly from 2000 to 2025. The observed averages describe documented plans. A separate model estimates costs for a large technology company.

## Reproduce the observed averages

Download the [v1.0 source archive](https://github.com/FESDIorg/restructuring-costs/archive/refs/tags/v1.0.zip) and extract it, or clone this repository at tag `v1.0`. From the repository root, run the following command with Python 3.12. It needs only the standard library. For Sweden, look for `Kept: kept_cases=38, avg_kept=13.8333` and a final `PASS`.

```sh
python3 scripts/verify.py --country Sweden
```

The script checks the archive, runs the published code in an empty directory and compares every field in the country results, rankings and employer exclusions. A separate calculation uses decimal arithmetic to check all 72 averages. For each country and sample, calculate `sum(jobs × months_salary) ÷ sum(jobs)`.

FESDI counts employee costs such as severance, pay in lieu of notice and early retirement packages. It excludes site costs and flags mixed provisions retained as upper bounds. Divide the cost per job by one month’s gross pay (annual gross pay divided by 12). See [Sweden case 39](docs/methods.md) for an example.

| Sample in [country_results.csv](archive/1.0/country_results.csv) | Plans across 24 countries | Filter in [release_cases.csv](archive/1.0/release_cases.csv) |
|---|---:|---|
| All retained, `avg_all` | 1,743 | Of 1,809 screened, keep `in_headline_average = 1` and positive `jobs` |
| Kept sectors, `avg_kept` | 1,303 | Within retained plans, keep `kept_sector = Y` |
| Company disclosures, `avg_kept_disclosed` | 1,026 | Within kept sectors, keep `evidence_type = D` or `A` and exclude `geographic_proxy = Y` |

For the last two samples, FESDI excludes former monopolies, municipal and regional transport, telecom operators, banks, insurers, utilities and state firms with special employment rules. Code `D` means an amount in accounts or filings. Code `A` means an announcement or company figure reported in the press. The proxy flag marks cases where FESDI compares a multinational group’s costs with local salaries. A blank flag passes the filter.

## Reproduce the technology company scenario

The model asks what a group with more than 5,000 employees worldwide might pay to cut 1,000 qualified jobs in roles such as engineering or sales. Install the specified package versions once with internet access. These commands use a macOS or Linux shell with Python 3.12.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --require-hashes --only-binary=:all: -r requirements.lock
python3 scripts/verify.py --full
python3 scripts/verify.py --full --country Sweden
```

## Why does Sweden have three figures?

Sweden’s 38 plans in the selected sectors give **13.8333** months per job cut. The model starts from **5.3** months for 25 plans and adjusts that average to **10.0** months for the technology company.

1. **Observed average.** Divide 273,304.16 salary months by 19,757 jobs to reproduce Sweden’s `avg_kept` to four decimals.
2. **Model sample.** The authors exclude 13 plans from Ericsson, Sony Mobile, Volvo Cars and Scania because they expect departure programmes for long-serving staff to differ from those at newer firms. In the [model input](archive/1.0/large_tech_estimate/cases.csv), select `country = Sweden` and `in_model = 1`. Those plans cover 5,583 jobs. Their average is 5.31242 months before rounding (`column_H`).
3. **Scenario.** Adjusting for group size, industry, staff type and plan size multiplies 5.31242 by about 1.88165. The result rounds to 10.0 in `column_M` of [results.csv](archive/1.0/large_tech_estimate/results.csv) and [Summary column N](archive/1.0/summary_tables/Summary.csv). The [model’s range](archive/1.0/large_tech_estimate/README.md) omits uncertainty in the starting average, covariance between factors and classification errors.

The full Sweden command calculates the multiplier from the [fitted coefficients](archive/1.0/large_tech_estimate/coefficients.csv) and prints these lines.

```text
Model jobs=5583, starting mean=5.31242, multiplier=1.88165
Model: cases=25, column_H=5.3, column_M=10.0
```

## What does a passing check establish?

A pass covers three observed tables by default. The full run also checks two model tables. Italy’s average for all retained plans rounds to 41.3036 in the country table and 41.3035 in the summary sheet. The verifier reports this additional comparison separately from the five table checks. See the [difference and verification procedure](provenance/README.md).

Both checks work offline after setup. On a clean checkout with macOS 27.3 on Apple silicon, Python 3.12.13, NumPy 1.26.4 and pandas 2.2.3, the observed check took 0.10 seconds. The first full run took 4.70 seconds, excluding installation. The scripts discard temporary tables after comparison.

## Trace an estimate to its evidence

The [file guide](docs/methods.md) shows how to join the tables and find a source by country and case number. See the [codebook](archive/1.0/CODEBOOK.md) and [method note](archive/1.0/docs/Method_and_status_v1.0.pdf).

All required inputs and programs are included. [Company reports and country reviews](https://drive.google.com/drive/folders/17j6TBPktz9Y9lsPx9_4jdQevhnQeyUev) are separate. Computational agreement does not verify these sources. The collection is not a representative sample of employers. Country differences cannot establish the causal effects of employment protection law or determine individual severance entitlements.

## Cite the dataset

Foundation for the Economic Study of Disruptive Innovation (FESDI), & Coste, O. (2026). *Restructuring costs in 24 countries* (Version 1.0) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.23889748](https://doi.org/10.5281/zenodo.23889748).

### Contributors

Louis Sellier served as Data Manager. See the [citation file](CITATION.cff), [licence](LICENSE.md), [research and AI credits](docs/research.md), [correction process](CONTRIBUTING.md) and [version history](CHANGELOG.md).
