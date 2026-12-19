# Research attribution and AI assistance

The [Zenodo record](https://zenodo.org/records/23889748) identifies the Foundation for the Economic Study of Disruptive Innovation (FESDI) and Oliver Coste as creators. FESDI funded the study. Louis Sellier served as Data Manager. The [citation file](../CITATION.cff) follows the [DataCite registration](https://api.datacite.org/dois/10.5281/zenodo.23889748).

## Compilation of the dataset

In October 2026, country research teams compiled the data with assistance from Claude under Oliver Coste’s supervision. The [release documentation](../archive/1.0/README.md) describes automated reviews on 27, 30 and 31 October. The [model notes](../archive/1.0/large_tech_estimate/README.md) describe how the team classified companies and employees and where supporting evidence is incomplete. The [audit sample](../archive/1.0/audit_sample.csv) contains 50 plans for comparison with source documents.

## Preparation of the computational companion

FESDI used OpenAI Codex to assist with the verification programs, tests, metadata and documentation. The checks use the [archived files](../archive/1.0/), [reference values and checksums](../provenance/baseline_v1.0.json) and [registered citation metadata](../provenance/1.0/datacite.json). The repository preserves all 1,809 screened case records and the original calculations.

The [verification procedure](../provenance/README.md) compares computed results with the published tables. It does not assess the accuracy of company disclosures, audit individual classifications or establish the validity of the model assumptions.
