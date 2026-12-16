#!/usr/bin/env python3
"""Strict offline model-pack archive validator used by CI and importer parity tests."""
from __future__ import annotations
import hashlib, json, re, zipfile
from pathlib import PurePosixPath

MAX_ARCHIVE_BYTES = 8 * 1024**3
MAX_ENTRIES = 10000
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_EXPANDED_BYTES = 16 * 1024**3
ROLES = {"text", "image", "motion", "speech", "audio"}
HEX = re.compile(r"^[0-9a-fA-F]{64}$")

class PackValidationError(ValueError):
    pass

def _safe_path(name: str) -> str:
    if not name or "\\" in name or name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        raise PackValidationError(f"Unsafe archive path: {name!r}")
    normalized = name[:-1] if name.endswith("/") else name
    p = PurePosixPath(normalized)
    if not normalized or any(part in ("", ".", "..") for part in p.parts):
        raise PackValidationError(f"Unsafe archive path: {name!r}")
    return str(p)

def validate_archive(path: str) -> dict:
    if __import__("os").path.getsize(path) > MAX_ARCHIVE_BYTES:
        raise PackValidationError("Archive exceeds maximum compressed size")
    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise PackValidationError("Invalid ZIP archive") from exc
    with zf:
        infos = zf.infolist()
        if not infos or len(infos) > MAX_ENTRIES:
            raise PackValidationError("Archive entry count is invalid")
        by_name = {}
        expanded = 0
        for info in infos:
            name = _safe_path(info.filename)
            if name in by_name:
                raise PackValidationError(f"Duplicate archive entry: {name}")
            # Reject symlinks and special files from Unix ZIP metadata.
            mode = (info.external_attr >> 16) & 0xFFFF
            kind = mode & 0o170000
            if kind not in (0, 0o100000, 0o040000):
                raise PackValidationError(f"Special file is not allowed: {name}")
            if info.flag_bits & 0x1:
                raise PackValidationError("Encrypted ZIP entries are not supported")
            expanded += info.file_size
            if expanded > MAX_EXPANDED_BYTES:
                raise PackValidationError("Expanded archive exceeds safety limit")
            by_name[name] = info
        manifest_info = by_name.get("manifest.json")
        if manifest_info is None or manifest_info.file_size > MAX_MANIFEST_BYTES:
            raise PackValidationError("manifest.json is missing or too large")
        try:
            manifest = json.loads(zf.read(manifest_info).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PackValidationError("manifest.json is not valid UTF-8 JSON") from exc
        if not isinstance(manifest, dict) or manifest.get("offlineOnly") is not True:
            raise PackValidationError("Only explicitly offline model packs are accepted")
        if manifest.get("role") not in ROLES:
            raise PackValidationError("Unsupported model role")
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,63}", str(manifest.get("id", ""))):
            raise PackValidationError("Invalid model pack ID")
        licence = manifest.get("licence")
        required = ("modelName", "source", "licenceId", "redistributionAllowed", "commercialUseAllowed", "attribution")
        if not isinstance(licence, dict) or any(k not in licence for k in required):
            raise PackValidationError("Complete licence metadata is required")
        if not licence["licenceId"] or licence["licenceId"] in ("UNVERIFIED", "UNKNOWN"):
            raise PackValidationError("Unverified licence cannot be installed")
        if licence["redistributionAllowed"] is not True:
            raise PackValidationError("Model licence does not permit redistribution")
        declared = manifest.get("files")
        if not isinstance(declared, list) or not declared:
            raise PackValidationError("Manifest must declare at least one model asset")
        expected = {"manifest.json"}
        for item in declared:
            if not isinstance(item, dict):
                raise PackValidationError("Invalid asset declaration")
            name = _safe_path(str(item.get("path", "")))
            if name == "manifest.json" or name in expected:
                raise PackValidationError("Duplicate or reserved asset path")
            size, digest = item.get("sizeBytes"), item.get("sha256", "")
            if not isinstance(size, int) or size < 1 or not HEX.fullmatch(str(digest)):
                raise PackValidationError(f"Invalid size or SHA-256 for {name}")
            info = by_name.get(name)
            if info is None or info.is_dir() or info.file_size != size:
                raise PackValidationError(f"Missing asset or size mismatch: {name}")
            h = hashlib.sha256()
            with zf.open(info) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    h.update(chunk)
            if h.hexdigest().lower() != digest.lower():
                raise PackValidationError(f"SHA-256 mismatch: {name}")
            expected.add(name)
        actual_files = {n for n, i in by_name.items() if not i.is_dir()}
        if actual_files != expected:
            raise PackValidationError("Archive contains undeclared files or missing declarations")
        manifest["verifiedAssets"] = len(declared)
        manifest["verifiedExpandedBytes"] = sum(int(x["sizeBytes"]) for x in declared)
        return manifest

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    args = parser.parse_args()
    result = validate_archive(args.archive)
    print(json.dumps({"valid": True, "id": result["id"], "version": result.get("version"), "role": result["role"], "verifiedAssets": result["verifiedAssets"]}))
