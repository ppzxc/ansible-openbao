#!/usr/bin/env python3
"""OpenBao 역할·정책·스키마 계약 검사.

  python3 scripts/openbao_contract.py check
  python3 scripts/openbao_contract.py verify-role --role monitoring --vars <vars/main.yml>
  python3 scripts/openbao_contract.py verify-schema-copy --repository ppzxc/ansible-provisioning --dir <schemas/openbao>

`contracts/openbao_roles.yml`가 다른 저장소의 `<역할>_openbao_required` 선언과 스키마 사본 계약을 적는다.
기준 원본은 이 저장소의 `schemas/openbao/`와 `openbao/`다. 서버에 접속하지 않는다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
MANIFEST = Path("contracts") / "openbao_roles.yml"
SCHEMA_DIR = Path("schemas") / "openbao"
CODE_DIR = Path("openbao")
_POLICY_BLOCK = re.compile(r'\s*path\s+"([^"]+)"\s*\{\s*capabilities\s*=\s*\[([^\]]*)\]\s*\}\s*')


def parse_index(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    out = {}
    for line in text.splitlines():
        m = re.match(r'^"([^"]+)":\s*(\S+)\s*$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def parse_policy(text: str) -> list[tuple[str, list[str]]]:
    body = re.sub(r"(?m)^\s*#.*$", "", text)
    pos, out = 0, []
    while pos < len(body):
        m = _POLICY_BLOCK.match(body, pos)
        if not m:
            raise ValueError("알 수 없는 HCL 문법: %r" % body[pos:pos + 60])
        caps = re.findall(r'"([^"]*)"', m.group(2))
        out.append((m.group(1), caps))
        pos = m.end()
    return out


def _segs(path: str) -> list[str]:
    return [s for s in path.split("/") if s]


def _covers(policy_segs: list[str], pattern_segs: list[str]) -> bool:
    for i, p in enumerate(policy_segs):
        if p == "*":
            return True
        if i >= len(pattern_segs):
            return False
        if p != "+" and p != pattern_segs[i]:
            return False
    return len(policy_segs) == len(pattern_segs)


def _touches(policy_segs: list[str], pattern_segs: list[str]) -> bool:
    for i, p in enumerate(policy_segs):
        if p == "*":
            return True
        if i >= len(pattern_segs):
            return False
        if p != "+" and pattern_segs[i] != "+" and p != pattern_segs[i]:
            return False
    return len(policy_segs) == len(pattern_segs)


def _doc_path(policy_path: str) -> tuple[list[str], str]:
    parts = policy_path.split("/")
    if parts[0] not in ("inventory", "secrets") or len(parts) < 2 or parts[1] not in ("data", "metadata"):
        raise ValueError("KV 경로가 아니다: %s" % policy_path)
    return [parts[0], *parts[2:]], parts[1]


def readable_patterns(code: dict, patterns: dict[str, str], family: str) -> set[str]:
    result: set[str] = set()
    for name in code["roles"][family]["token_policies"]:
        if name not in code["policies"]:
            continue  # default·root 같은 내장 정책은 선언 파일이 없다
        for path, caps in parse_policy(code["policies"][name]):
            if "read" not in caps or path.split("/")[0] not in ("inventory", "secrets"):
                continue
            segs, kind = _doc_path(path)
            if kind != "data":
                continue
            for pattern in patterns:
                if _covers(segs, _segs(pattern)):
                    result.add(pattern)
    return result


def load_code(code_dir: Path) -> dict:
    sys.path.insert(0, str(DEFAULT_ROOT / "scripts"))
    import openbao_code  # noqa: PLC0415

    return openbao_code.load_code(code_dir)


def load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fits(schema: dict, keys: list[str], check_required: bool) -> bool:
    key_set = set(keys)
    for branch in schema.get("oneOf", [schema]):
        if not key_set <= set(branch.get("properties", {})):
            continue
        if not check_required or set(branch.get("required", [])) - {"type"} <= key_set:
            return True
    return False


def validate_manifest(manifest: dict, root: Path) -> list[str]:
    errors: list[str] = []
    if manifest.get("version") != 1:
        errors.append("manifest version은 1이어야 한다")
    code = load_code(root / CODE_DIR)
    index = parse_index(root / SCHEMA_DIR / "index.yml")
    allow_partial = set(manifest.get("allow_partial_required", []))
    roles = manifest.get("roles") or {}
    if not roles:
        errors.append("roles가 비어 있다")
    for role, spec in sorted(roles.items()):
        family = spec.get("family")
        if family not in code["roles"]:
            errors.append("%s: 알 수 없는 family %r" % (role, family))
            continue
        for key in ("repository", "declaration", "variable"):
            if not spec.get(key):
                errors.append("%s: %s가 없다" % (role, key))
        if spec.get("variable") != "%s_openbao_required" % role:
            errors.append("%s: variable 이름이 규칙과 다르다" % role)
        required = spec.get("required") or {}
        if not required:
            errors.append("%s: required 선언이 비어 있다" % role)
            continue
        readable = readable_patterns(code, index, family)
        for pattern, keys in required.items():
            if pattern not in index:
                errors.append("%s: index.yml에 없는 패턴 %s" % (role, pattern))
                continue
            if pattern not in readable:
                errors.append("%s(%s): 정책이 읽지 못하는 패턴 %s" % (role, family, pattern))
            schema = load_schema(root / SCHEMA_DIR / index[pattern])
            if not fits(schema, keys, pattern not in allow_partial):
                errors.append("%s %s: 선언 키가 스키마 required/properties와 맞지 않는다: %s" % (role, pattern, keys))
    for family, patterns in sorted((manifest.get("family_lookup_reads") or {}).items()):
        if family not in code["roles"]:
            errors.append("family_lookup_reads: 알 수 없는 family %r" % family)
            continue
        readable = readable_patterns(code, index, family)
        for pattern in patterns:
            if pattern not in index:
                errors.append("family_lookup_reads %s: index.yml에 없는 패턴 %s" % (family, pattern))
            elif pattern not in readable:
                errors.append("family_lookup_reads %s: 정책이 읽지 못하는 패턴 %s" % (family, pattern))
    for repo, spec in sorted((manifest.get("schema_copies") or {}).items()):
        for key in ("path", "mode"):
            if not spec.get(key):
                errors.append("schema_copies %s: %s가 없다" % (repo, key))
    for repo, spec in sorted((manifest.get("approle_consumers") or {}).items()):
        for family in spec.get("declared_families") or []:
            if family not in code["roles"]:
                errors.append("approle_consumers %s: 기준 roles.yml에 없는 family %s" % (repo, family))
    for item in manifest.get("pending_approles") or []:
        name = item.get("name")
        if not name or not item.get("repository"):
            errors.append("pending_approles: name·repository가 필요하다")
        elif name in code["roles"]:
            errors.append("pending_approles: %s가 이미 기준 roles.yml에 있다" % name)
    return errors


def verify_role(manifest: dict, role: str, vars_path: Path) -> list[str]:
    spec = (manifest.get("roles") or {}).get(role)
    if not spec:
        return ["manifest에 없는 역할: %s" % role]
    try:
        data = yaml.safe_load(vars_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return ["%s를 읽을 수 없다: %s" % (vars_path, type(exc).__name__)]
    actual = data.get(spec["variable"]) if isinstance(data, dict) else None
    if not isinstance(actual, dict):
        return ["%s에 %s 선언이 없다" % (vars_path, spec["variable"])]

    def norm(value: dict) -> dict[str, list[str]]:
        return {str(k): sorted(str(x) for x in (v or [])) for k, v in value.items()}

    expected = norm(spec.get("required") or {})
    got = norm(actual)
    if expected == got:
        return []
    missing = sorted(set(expected) - set(got))
    extra = sorted(set(got) - set(expected))
    errors = []
    if missing:
        errors.append("%s: 선언에서 빠진 패턴 %s" % (role, missing))
    if extra:
        errors.append("%s: manifest에 없는 선언 패턴 %s" % (role, extra))
    for pattern in sorted(set(expected) & set(got)):
        if expected[pattern] != got[pattern]:
            errors.append("%s %s: 키 차이 expected=%s actual=%s" % (role, pattern, expected[pattern], got[pattern]))
    return errors


def verify_schema_copy(manifest: dict, repository: str, copy_dir: Path, root: Path) -> list[str]:
    spec = (manifest.get("schema_copies") or {}).get(repository)
    if not spec:
        return ["manifest에 없는 저장소: %s" % repository]
    canonical_index = parse_index(root / SCHEMA_DIR / "index.yml")
    copy_index = parse_index(copy_dir / "index.yml")
    local_patterns = set(spec.get("local_only_patterns") or [])
    local_files = set(spec.get("local_only_files") or [])
    errors: list[str] = []
    for pattern, rel in sorted(copy_index.items()):
        if pattern not in canonical_index:
            if pattern not in local_patterns:
                errors.append("%s: 기준 index에 없는 패턴 %s" % (repository, pattern))
            continue
        if rel != canonical_index[pattern]:
            errors.append("%s: %s의 스키마 경로가 기준과 다르다 (%s != %s)" % (repository, pattern, rel, canonical_index[pattern]))
            continue
        canonical_file = root / SCHEMA_DIR / rel
        copy_file = copy_dir / rel
        if not copy_file.is_file():
            errors.append("%s: 스키마 파일이 없다: %s" % (repository, rel))
        elif copy_file.read_bytes() != canonical_file.read_bytes():
            errors.append("%s: 기준 원본과 다른 스키마 사본: %s" % (repository, rel))
    extra = set(copy_index) - set(canonical_index) - local_patterns
    if extra:
        errors.append("%s: 기준 index에 없는 패턴 %s" % (repository, sorted(extra)))
    for rel in sorted(local_files):
        if not (copy_dir / rel).is_file():
            errors.append("%s: local_only 파일이 없다: %s" % (repository, rel))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="manifest 내부 정합성 검사")
    p_role = sub.add_parser("verify-role", help="다른 저장소의 역할 vars/main.yml을 manifest와 대조")
    p_role.add_argument("--role", required=True)
    p_role.add_argument("--vars", required=True)
    p_copy = sub.add_parser("verify-schema-copy", help="다른 저장소의 스키마 사본을 기준 원본과 대조")
    p_copy.add_argument("--repository", required=True)
    p_copy.add_argument("--dir", required=True)
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    manifest = yaml.safe_load((root / MANIFEST).read_text(encoding="utf-8"))
    if args.command == "check":
        errors = validate_manifest(manifest, root)
    elif args.command == "verify-role":
        errors = verify_role(manifest, args.role, Path(args.vars))
    else:
        errors = verify_schema_copy(manifest, args.repository, Path(args.dir), root)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
