# Verify the source files for version 1.0

On 19 December 2026 the repository check retrieved eight files from [Zenodo record 23889748](https://zenodo.org/records/23889748), published 2 November 2026. The [verification baseline](baseline_v1.0.json) lists source names, sizes, SHA-256 digests, the outer ZIP directory and the six paths with standalone equivalents. It also specifies expected samples and comparisons. The [DataCite extract](1.0/datacite.json) preserves selected registration fields from the [version DOI metadata](https://api.datacite.org/dois/10.5281/zenodo.23889748). See [reuse terms](../LICENSE.md).

## Compare fresh downloads with this checkout

This optional step needs internet access. From the repository root, download each file to a new directory outside Git. Keep the directory only as long as needed for inspection.

```sh
folder=$(mktemp -d)
python3 -c 'import json; print(*json.load(open("provenance/baseline_v1.0.json"))["deposit_files"], sep="\n")' |
while read -r name; do
  curl --fail --location --retry 3 "https://zenodo.org/api/records/23889748/files/$name/content" -o "$folder/$name" || exit 1
done
python3 scripts/deposit.py "$folder"
```

The [original checksum list](1.0/SHA256SUMS.txt) covers the ZIP and six standalone files. It omits itself and the individual ZIP members. The checker reads the original line endings, checks each listed digest and verifies all eight files against the baseline. It accepts only the 19 expected regular file paths under `FESDI_restructuring_costs_v1.0/`. It rejects duplicates and compares the six standalone files byte for byte with the corresponding members. The method PDF sits under `docs/` in the ZIP. Only the outer directory was removed in [archive/1.0](../archive/1.0/).

## Reproduce the calculations offline

Follow the [installation steps](../README.md#reproduce-the-technology-company-scenario). Run these commands from the repository root.

```sh
python3 scripts/verify.py
python3 scripts/verify.py --full
python3 -m unittest discover -s tests -v
```

The verifier checks the frozen tree, manifest and baseline before and after computation. It gives the original observed script an empty output directory. In a separate temporary directory the model starts with only its script and cases. Neither script needs an adapter. No calculation reads a reference table as an input.

The checker compares parsed fields by unique keys with identical headers, counts and missing cells. Only nonblank numeric fields in `coefficients.csv` use Python’s `math.isclose` with absolute tolerance `1e-12` and relative tolerance `1e-10`. This includes standard errors and covariance. A separate calculation uses decimal job weights and rounds once to four places. The full check also compares model `column_M` with Summary N by country.

## Italy’s two published averages differ

The extra comparison of Summary C through M against the country table finds one difference in 264 cells at the table’s precision. For Italy, 77 retained plans give 4,532,780.120344526 salary months divided by 109,743 jobs. This gives 41.303592214 months per job cut, or 41.3036 in `country_results.csv` under `avg_all`. Summary E gives 41.30351449, which rounds to 41.3035. Both display as 41.3 in the method note. The full check reports this as `TABLE DIFFERENCE`. The version 1.0 baseline requires exact reproduction of the country table and checks Summary N separately.
