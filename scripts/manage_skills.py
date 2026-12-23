"""Install, verify or upgrade a managed set of share-pack skills."""

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import zipfile


REPO = Path(__file__).resolve().parents[1]
LEGACY_NAMES = (
    "csp-browser-acceptance", "csp-delivery-evidence", "csp-plan-review",
    "csp-skill-adoption", "csp-vibecoding-batch", "csp-visual-detail",
    "csp-windows-workflow",
)
RECEIPT = ".codex-optimization-install.json"
# SHA-256 of json.dumps(receipt["files"], sort_keys=True) from each tagged skills tree.
# Pin the bytes independently of the editable receipt before replacing any files.
RELEASE_HASHES = {
    "0.1.0": "ef48f3b3ad32e84ce2e6e6ebab958036bc2afa46ee6c67e588b7cf6e5a695b3f",
    "0.2.0": "ef48f3b3ad32e84ce2e6e6ebab958036bc2afa46ee6c67e588b7cf6e5a695b3f",
    "0.3.0": "68d2e2b7fc92220a5eca28d3bd19bbc99893b6432d33794e822ce3a95142eec1",
    "0.3.1": "28f97abe8b3bb99b19854c25f1729047089e9470e4e5cf114946d5e247b66685",
    "0.3.2": "28f97abe8b3bb99b19854c25f1729047089e9470e4e5cf114946d5e247b66685",
    "0.3.3": "5763e9c4118156c46240b8fe16860106f7c86fa10d7fc87638e583f489b9a727",
    "0.3.4": "e606e6a2b00ca1f5c6d1de145390d7f56971cea9097d9b2831008cd91b9345b2",
    "0.3.5": "c04dea8d1815592fc17376b6183b8356134c755682ac564ca103318ef9634f1a",
    "0.3.6": "156ade872550f6b99f6eb86b5bb71259f7579ac7fb38344e9a8598b9a2b38daf",
    # 0.3.7 covers pre-release b8cf0b1 (35 skills) and candidate be796a3 (full 35 skills
    # plus schema-3 upgraded subsets retaining 0.1.0/0.2.0, 0.3.0..0.3.3, or 0.3.4 selections).
    "0.3.7": (
        "a9674334f834c48a358b18728b00ec74f5fa3bf2907bf2d27d91c43565311079",  # b8cf0b1 (35)
        "01f25fea19d14f87b0709911ad506de9caf99c2c279dd6197095b5f549ba3bd2",  # be796a3 (35)
        "3f6cb8f6eec12bd4079eedf0ccaffcbde7bbf93870c32fbe6bd93e997e52f25b",  # be796a3 selection=0.3.4 (33)
        "12e9c8b898e90fba1ea8e24df95004b044d60c0e87c4a54ff796bbd8b05dd65c",  # be796a3 selection=0.3.0..0.3.3 (32)
        "ff573b7e1399c1d31d4b015998a4bcdd2ce8c9f481e127dc72d241cd1bf7aeb2",  # be796a3 selection=0.1.0..0.2.0 (7)
    ),
}


def known_release_hashes(version):
    expected = RELEASE_HASHES.get(version)
    if expected is None:
        return ()
    return (expected,) if isinstance(expected, str) else tuple(expected)


def historical_names(version, names):
    if version in ("0.1.0", "0.2.0"):
        return set(LEGACY_NAMES)
    if version in ("0.3.0", "0.3.1", "0.3.2", "0.3.3", "0.3.4"):
        names = set(names) - {"csp-repair-contract", "csp-benign-request-triage"}
        if version != "0.3.4":
            names.discard("csp-visual-parity")
        return names
    raise ValueError("Unknown historical skill set")


def skill_names():
    catalog = json.loads((REPO / "inventory.json").read_text("utf8"))
    names = tuple(catalog["skills"])
    if not names or any(not re.fullmatch(r"csp-[a-z0-9]+(?:-[a-z0-9]+)*", n) for n in names):
        raise ValueError("Invalid skill name in inventory")
    folders = {p.name for p in (REPO / "skills").iterdir() if p.is_dir()}
    if set(names) != folders:
        raise ValueError("Skill directories differ from the published inventory")
    return names


def digest(data):
    return hashlib.sha256(data).hexdigest()


def present(path):
    return path.exists() or path.is_symlink() or is_junction(path)


def is_junction(path):
    return getattr(path, "is_junction", lambda: False)()


def safe_directory(path):
    if path.is_symlink() or is_junction(path) or (path.exists() and not path.is_dir()):
        raise ValueError(f"Expected a directory without links: {path}")


def scan(folder):
    safe_directory(folder)
    if not folder.is_dir():
        raise ValueError(f"Missing skill directory: {folder}")
    files = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or is_junction(path):
            raise ValueError(f"Unexpected link: {path}")
        if path.is_file():
            files[path.relative_to(folder).as_posix()] = path.read_bytes()
        elif not path.is_dir():
            raise ValueError(f"Unexpected entry: {path}")
    return files


def manifest(payload):
    return {name: {rel: digest(data) for rel, data in files.items()}
            for name, files in payload.items()}


def current(root, names):
    return manifest({name: scan(root / name) for name in names})


def parent_dirs(root, names):
    result = {root}
    for name in names:
        result.update(p for p in (root / name).parents if p.is_relative_to(root))
    return sorted(result, key=lambda p: len(p.parts), reverse=True)


def delete_exact(root, hashes):
    for rel, want in hashes.items():
        path = root / rel
        if path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != want:
            raise ValueError(f"File changed; preserve it: {path}")
        path.unlink()
    for path in parent_dirs(root, hashes):
        if path.exists() and not any(path.iterdir()):
            path.rmdir()


def read_receipt(raw, names):
    def unique_fields(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("Duplicate fields in install receipt")
        return fields

    try:
        entry = json.loads(raw.decode("utf8"), object_pairs_hook=unique_fields)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("Invalid install receipt JSON") from None
    if not isinstance(entry, dict):
        raise ValueError("Invalid install receipt")
    version, schema, files = entry.get("version"), entry.get("schema"), entry.get("files")
    if not isinstance(version, str) or not re.fullmatch(r"v?[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Invalid receipt version")
    if type(schema) is not int or not isinstance(files, dict):
        raise ValueError("Invalid install receipt")
    source = version.removeprefix("v")
    if schema == 3:
        # An upgrade retains the original skill selection, independently of the new bytes.
        names = historical_names(entry.get("selection"), names)
    elif schema == 1 and source in ("0.1.0", "0.2.0"):
        names = LEGACY_NAMES
    elif schema == 2:
        if set(files) != set(names) and source.startswith("0.3."):
            names = historical_names(source, names)
    else:
        raise ValueError("Unknown receipt; use the installer supplied with that release")
    if set(files) != set(names):
        raise ValueError("Unexpected receipt membership; use the installer supplied with that release")
    for hashes in files.values():
        if not isinstance(hashes, dict) or "SKILL.md" not in hashes:
            raise ValueError("Invalid receipt file inventory")
        for rel, want in hashes.items():
            if (re.search(r"[\\:\x00-\x1f\x7f]", rel)
                    or any(part in ("", ".", "..") for part in rel.split("/"))):
                raise ValueError("Invalid receipt file path")
            if not isinstance(want, str) or not re.fullmatch(r"[0-9a-f]{64}", want):
                raise ValueError("Invalid receipt file digest")
    return entry


def entry_stat(path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def is_redirect(info):
    return (stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def inspect_skill(folder, expected):
    differences, seen = [], set()

    def visit(path):
        info = entry_stat(path)
        if info is None:
            return
        relative = path.relative_to(folder).as_posix()
        label = folder.name if path == folder else f"{folder.name}/{relative}"
        # Walk physical entries only. Receipt names are never opened as paths.
        if is_redirect(info) or (
                not stat.S_ISDIR(info.st_mode) and
                (path == folder or not stat.S_ISREG(info.st_mode))):
            differences.append(("BLOCKED", label))
        elif stat.S_ISDIR(info.st_mode):
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            seen.add(relative)
            if relative not in expected:
                # A local extra file is a conflict; its contents are not needed.
                differences.append(("EXTRA", label))
            else:
                with path.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != expected[relative]:
                        differences.append(("CHANGED", label))

    if entry_stat(folder) is None:
        return [("MISSING", folder.name)]
    visit(folder)
    if not any(kind == "BLOCKED" for kind, _ in differences):
        differences.extend(("MISSING", f"{folder.name}/{rel}") for rel in expected.keys() - seen)
    return differences


def verify(root, scope):
    version = (REPO / "VERSION").read_text("utf8").strip()
    names = skill_names()
    safe_print(f"Scope: {scope}\nSkills directory: {root}\nPack version: {version}")
    for directory in (root.parent, root):
        info = entry_stat(directory)
        if info is not None and (is_redirect(info) or not stat.S_ISDIR(info.st_mode)):
            raise ValueError(f"Unsafe skills directory: {directory}")
    marker = root / RECEIPT
    info = entry_stat(marker)
    if info is not None and (is_redirect(info) or not stat.S_ISREG(info.st_mode)):
        raise ValueError(f"Invalid receipt path: {marker}")
    if info is None:
        installed, recorded = None, {}
    else:
        receipt = read_receipt(marker.read_bytes(), names)
        installed, recorded = receipt["version"], receipt["files"]
        if receipt["schema"] == 3:
            names = tuple(recorded)
            print(f"Skills: {len(names)} (selection from {receipt['selection']})")
    print(f"Receipt version: {installed or 'none'}")

    conflicts = []
    expected_names = set(names) | set(recorded)
    for name in sorted(expected_names):
        if name in recorded:
            conflicts.extend(inspect_skill(root / name, recorded[name]))
        elif entry_stat(root / name) is not None:
            conflicts.append(("UNMANAGED", name))
    if installed == version:
        bundled = current(REPO / "skills", recorded)
        for name in recorded:
            for rel in bundled[name].keys() | recorded[name].keys():
                if bundled[name].get(rel) != recorded[name].get(rel):
                    conflicts.append(("RECEIPT_MISMATCH", f"{name}/{rel}"))

    for kind, path in sorted(conflicts, key=lambda item: (item[1], item[0])):
        # Keep local names on one line even if a POSIX filename contains control characters.
        label = path if path.isprintable() else json.dumps(path, ensure_ascii=True)
        safe_print(f"{kind} {label}")
    if any(kind == "BLOCKED" for kind, _ in conflicts):
        status, code = "BLOCKED", 1
    elif conflicts:
        status, code = "CONFLICT", 2
    elif installed is None:
        status, code = "NOT_INSTALLED", 2
    elif installed != version:
        status, code = "DIFFERENT_VERSION", 2
    else:
        status, code = "VERIFIED", 0
    print(f"Status: {status}")
    return code


def safe_print(message):
    try:
        print(message, flush=True)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        text = message.encode(encoding, errors="backslashreplace").decode(encoding, errors="replace")
        print(text, flush=True)


def backup_install(root, before):
    # Keep the old files outside discovery, including the exact receipt bytes.
    with tempfile.NamedTemporaryFile(dir=root.parent, prefix="csp-backup-", suffix=".zip",
                                     delete=False) as stream:
        backup = Path(stream.name)
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, body in before.items():
                archive.writestr(path.relative_to(root).as_posix(), body)
        stream.flush()
        os.fsync(stream.fileno())
    with zipfile.ZipFile(backup) as archive:
        for path, body in before.items():
            if archive.read(path.relative_to(root).as_posix()) != body:
                raise ValueError(f"Backup did not match: {path}")
    safe_print(f"Backup: {backup}")


def check_previous(path, previous):
    info = entry_stat(path)
    if previous is None:
        if info is None:
            return
    elif (info and stat.S_ISREG(info.st_mode) and not is_redirect(info)
          and info.st_nlink == 1 and path.read_bytes() == previous):
        return
    raise ValueError(f"File changed; preserve it: {path}")


def replace_checked(path, previous, data):
    if data is None:  # Only remove a newly created file when its bytes still match.
        check_previous(path, previous)
        path.unlink()
        return
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        check_previous(path, previous)
        if previous is None:
            os.link(temp, path)  # Atomic create, never displace a new local file.
        else:
            temp.chmod(stat.S_IMODE(path.stat().st_mode))
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def upgrade(root, raw, entry, names):
    marker = root / RECEIPT
    recorded = entry["files"]
    source = entry["version"].removeprefix("v")
    version = (REPO / "VERSION").read_text("utf8").strip()
    old = {name: scan(root / name) for name in recorded}
    if manifest(old) != recorded:
        raise ValueError("Installed files changed; preserve local edits before upgrading")
    payload = {name: scan(REPO / "skills" / name) for name in recorded}
    wanted = manifest(payload)
    if source == version and recorded == wanted:
        return f"Already current: {len(recorded)} skills"
    if digest(json.dumps(recorded, sort_keys=True).encode()) not in known_release_hashes(source):
        raise ValueError("Unrecognized release files; review this installation manually")
    if any(old[name].keys() - files.keys() for name, files in payload.items()):
        raise ValueError("Upgrade would remove files; use the original installer")
    updated = {"schema": 2, "version": version, "files": wanted}
    if set(recorded) != set(names):
        updated.update(schema=3, selection=entry.get("selection", source))
    before = {root / name / rel: data for name, files in old.items() for rel, data in files.items()}
    before[marker] = raw
    backup_install(root, before)
    with ExitStack() as rollback:
        for name, files in payload.items():
            for rel, body in files.items():
                path = root / name / rel
                previous = before.get(path)
                if previous == body:
                    continue
                for directory in reversed(path.relative_to(root).parents):
                    folder = root / directory
                    safe_directory(folder)
                    if not folder.exists():
                        folder.mkdir()
                        rollback.callback(folder.rmdir)
                replace_checked(path, previous, body)
                rollback.callback(replace_checked, path, body, previous)
        if current(root, recorded) != wanted:
            raise ValueError("Installed skills changed during upgrade")
        new_receipt = (json.dumps(updated, indent=2) + "\n").encode("utf8")
        replace_checked(marker, raw, new_receipt)
        rollback.pop_all()
    return f"Upgraded {len(recorded)} managed skills to {version} in {root}"


def manage_existing(action, root, marker):
    if not marker.is_file():
        raise ValueError(f"No install receipt: {marker}")
    raw = marker.read_bytes()
    names = skill_names()
    entry = read_receipt(raw, names)
    if action == "upgrade":
        return upgrade(root, raw, entry, names)
    found = current(root, entry["files"])
    # The on-disk inventory supplies relative paths; receipt text never supplies paths to delete.
    if entry["files"] != found:
        raise ValueError("Installed files changed or receipt is invalid. No files removed.")
    for name, hashes in found.items():
        delete_exact(root / name, hashes)
    if marker.read_bytes() != raw:
        raise ValueError("Receipt changed during uninstall")
    marker.unlink()
    return f"Uninstalled {len(found)} managed skills"


def run(action, root):
    safe_directory(root.parent)
    safe_directory(root)
    marker = root / RECEIPT
    if marker.is_symlink() or is_junction(marker) or (marker.exists() and not marker.is_file()):
        raise ValueError(f"Invalid receipt path: {marker}")
    if action in ("uninstall", "upgrade"):
        if not root.is_dir():
            raise ValueError(f"No install receipt: {marker}")
        lock = root / (RECEIPT + ".lock")
        with lock.open("x"):
            pass
        try:
            return manage_existing(action, root, marker)
        finally:
            lock.unlink()

    if present(marker):
        raise ValueError(f"Existing install receipt: {marker}. Check with verify before using upgrade.")
    names = skill_names()
    conflicts = [str(root / name) for name in names if present(root / name)]
    if conflicts:
        raise ValueError("Existing skill directories; no files written:\n" + "\n".join(conflicts))
    payload = {name: scan(REPO / "skills" / name) for name in names}
    if any("SKILL.md" not in files for files in payload.values()):
        raise ValueError("Missing bundled SKILL.md")
    if action == "plan":
        return f"Ready: {len(payload)} skills to {root}; no files written"
    root.mkdir(parents=True, exist_ok=True)
    data = {"schema": 2, "version": (REPO / "VERSION").read_text("utf8").strip(),
            "files": manifest(payload)}
    created = {}
    # Exclusive receipt creation serializes repeated runs; existing skill dirs are claimed with mkdir.
    with marker.open("x", encoding="utf8") as record:
        try:
            for name, files in payload.items():
                dest = root / name
                dest.mkdir()
                created[name] = {}
                for rel, body in files.items():
                    path = dest / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        stream.write(body)
                    created[name][rel] = data["files"][name][rel]
            if current(root, names) != data["files"]:
                raise ValueError("Files changed during install")
            record.write(json.dumps(data, indent=2) + "\n")
            record.flush()
        except (OSError, ValueError):
            for name, files in reversed(list(created.items())):
                delete_exact(root / name, files)
            # Preserve the receipt on error: there may be an interrupted write to inspect.
            raise
    return f"Installed {len(names)} skills to {root}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "install", "verify", "upgrade", "uninstall"))
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--project", type=Path, default=Path.cwd(), help="project directory (default: cwd)")
    scope.add_argument("--user", action="store_true", help="use ~/.agents/skills")
    args = parser.parse_args()
    try:
        project = Path.home() if args.user else args.project
        if not args.user or args.action == "verify":
            project = project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError(f"Missing project directory: {project}")
        root = project / ".agents/skills"
        if args.action == "verify":
            sys.exit(verify(root, "user" if args.user else "project"))
        safe_print(run(args.action, root))
    except (OSError, ValueError, AttributeError, KeyError, RuntimeError) as error:
        enc = sys.stderr.encoding or "utf-8"
        msg = f"{error}\n".encode(enc, errors="backslashreplace").decode(enc, errors="replace")
        parser.exit(1, msg)


if __name__ == "__main__":
    main()
