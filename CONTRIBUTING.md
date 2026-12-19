# Report a correction

For vulnerabilities, use the [private reporting process](SECURITY.md).

Use the [correction template](.github/ISSUE_TEMPLATE/correction.md) for public evidence. Send private evidence directly to [data@fesdi.org](mailto:data@fesdi.org). Keep company files, private prompts, credentials and correspondence out of Git and third-party AI services.

1. Identify the version DOI, country, case number and field. Quote the original value and propose a replacement with units.
2. Cite the document, page and public link or reference. Explain the rule and compare affected results before and after the proposal in separate scratch space.
3. For AI assistance, record the task, tool, sources, case keys, verification and human review status with the proposal. See the [AI assistance statement](docs/research.md).
4. Preserve the frozen archive and provenance. Submit the proposal for maintainer review, especially for method, exclusion, attribution, rights or version changes.

## Check repository changes

Run the [setup](README.md#reproduce-the-technology-company-scenario) with Python 3.12. Activate the environment before installing the citation validator. Installation needs internet access. The checks then use local files.

```sh
. .venv/bin/activate
python3 -m pip install --require-hashes -r citation.lock
python3 -m pip check
python3 scripts/verify.py
python3 scripts/verify.py --full
python3 -m unittest discover -s tests -v
cffconvert --validate
python3 scripts/check_citation.py
git diff --exit-code -- archive provenance
```

Report the environment, commands, results and open issues. Keep dependency changes separate from data corrections.

## Review dependency updates

GitHub monitors [model dependencies](requirements.txt) and [citation dependencies](citation/requirements.txt). Each file pins versions and hashes. The original `.lock` paths forward pip to these files so the version 1.0 installation commands still work.

Review the advisory and the proposed changes to both dependencies and hashes. For a direct dependency, keep the corresponding `requirements.in` file in sync. To regenerate a manifest, run the command in its header from the repository root. Repeat the checks above in a fresh environment before merging. Preserve the published tag, archive and provenance files.
