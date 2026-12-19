"""Compare CFF fields with the saved DataCite metadata after schema validation."""

import json

from deposit import PROVENANCE, ROOT, baseline, equal
from ruamel.yaml import YAML

source = json.loads((PROVENANCE / "1.0/datacite.json").read_text())
cff = YAML(typ="safe").load(ROOT / "CITATION.cff")
spec = baseline()
org, person = source["creators"]
equal(
    "authors",
    [
        {"name": org["name"]},
        {"family-names": person["familyName"], "given-names": person["givenName"]},
    ],
    cff["authors"],
)
equal("title", source["titles"][0]["title"], cff["title"])
equal("type", source["types"]["resourceTypeGeneral"].lower(), cff["type"])
equal("license", source["rightsList"][0]["rightsIdentifier"].upper(), cff["license"])
for field in ("doi", "version"):
    equal(field, source[field], cff[field])
    equal(field, spec[field], cff[field])
equal("date-released", spec["publication_date"], str(cff["date-released"]))
equal("url", spec["record_url"], cff["url"])
(manager,) = source["contributors"]
equal("contributor role", "DataManager", manager["contributorType"])
credit = f"{manager['givenName']} {manager['familyName']} contributed as Data Manager"
if credit not in cff["message"]:
    raise ValueError(f"Missing credit: {credit}")
print("Matched dataset citation and Data Manager credit.")
