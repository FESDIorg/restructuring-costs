"""Check a local copy of the eight Zenodo downloads or the frozen repository files."""

import argparse
import hashlib
import io
import json
import stat
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "archive/1.0"
PROVENANCE = ROOT / "provenance"
SUMS = "SHA256SUMS.txt"


def equal(where, expected, actual):
    if expected != actual:
        raise ValueError(f"{where}: expected {expected!r}, got {actual!r}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def baseline():
    data = (PROVENANCE / "baseline_v1.0.json").read_bytes()
    equal(
        "baseline SHA256",
        "f4ccdacd0d98c7b00c0ffe22d71c9791ad1227b8384d50563abe21d779fe8ed4",
        digest(data),
    )
    return json.loads(data)


def check_bytes(name, spec, data):
    equal(f"{name} bytes", spec["bytes"], len(data))
    equal(f"{name} SHA256", spec["sha256"], digest(data))


def manifest(data, spec):
    check_bytes(SUMS, spec["deposit_files"][SUMS], data)
    entries = {}
    for line in data.decode().splitlines():
        sha, name = line.split()
        if name in entries:
            raise ValueError(f"Duplicate checksum for {name}")
        entries[name] = sha
    equal("manifest coverage", sorted(spec["sha256sums_covers"]), sorted(entries))
    for name, sha in entries.items():
        equal(name, spec["deposit_files"][name]["sha256"], sha)
    return entries


def check_tree(root=ARCHIVE):
    spec = baseline()
    manifest((PROVENANCE / "1.0" / SUMS).read_bytes(), spec)
    files = []
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink {path}")
        if not path.is_dir():
            files.append(path.relative_to(root).as_posix())
    equal("archive inventory", sorted(spec["archive_members"]), sorted(files))
    for name, item in spec["archive_members"].items():
        check_bytes(name, item, (root / name).read_bytes())


def members(archive, spec):
    # Only permit exact original paths. Never use ZIP paths as extraction targets.
    expected = {spec["zip_root"] + name: name for name in spec["archive_members"]}
    result = {}
    for info in archive.infolist():
        path = info.orig_filename
        kind = stat.S_IFMT(info.external_attr >> 16)
        if path not in expected or kind not in (0, stat.S_IFREG):
            raise ValueError(f"Unsafe or unexpected member {path!r}")
        name = expected[path]
        if name in result:
            raise ValueError(f"Duplicate ZIP member {name}")
        item = spec["archive_members"][name]
        equal(name, item["bytes"], info.file_size)
        result[name] = archive.read(info)
        check_bytes(name, item, result[name])
    equal("ZIP inventory", sorted(expected.values()), sorted(result))
    return result


def downloads(folder):
    spec = baseline()
    data = {name: (folder / name).read_bytes() for name in spec["deposit_files"]}
    for name, sha in manifest(data[SUMS], spec).items():
        equal(name, sha, digest(data[name]))
    for name, item in spec["deposit_files"].items():
        check_bytes(name, item, data[name])
    with ZipFile(io.BytesIO(data[spec["zip"]])) as archive:
        files = members(archive, spec)
    for name, member in spec["standalone_to_archive_member"].items():
        if files[member] != data[name]:
            raise ValueError(f"{name} differs from {member}")
    return files, data[SUMS]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    files, sums = downloads(args.folder)
    check_tree()
    print("Matched 8 downloads, 7 listed hashes, 19 members and 6 standalone copies.")
