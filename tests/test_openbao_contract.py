"""역할·정책·스키마 계약 manifest와 소비 저장소 대조 도구 검사."""
import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import openbao_contract as oc  # noqa: E402

MANIFEST = yaml.safe_load((ROOT / "contracts" / "openbao_roles.yml").read_text(encoding="utf-8"))


def test_manifest_is_internally_consistent():
    assert oc.validate_manifest(MANIFEST, ROOT) == []


def test_manifest_covers_every_role_declared_by_current_consumers():
    assert set(MANIFEST["roles"]) == {
        "funa_env", "openobserve_config", "host_audit", "monitoring", "backup", "cisco_backup", "fortigate_backup",
    }
    assert set(MANIFEST["approle_consumers"]["ppzxc/ansible-provisioning"]["declared_families"]) == {
        "host_agents", "host_agents_v2", "backup_maintenance",
    }


def test_verify_role_accepts_the_declaration_recorded_in_manifest(tmp_path):
    role = "monitoring"
    spec = MANIFEST["roles"][role]
    vars_file = tmp_path / "main.yml"
    vars_file.write_text(yaml.safe_dump({spec["variable"]: spec["required"]}), encoding="utf-8")
    assert oc.verify_role(MANIFEST, role, vars_file) == []


def test_verify_role_reports_missing_pattern_and_key_difference(tmp_path):
    role = "backup"
    spec = MANIFEST["roles"][role]
    changed = dict(spec["required"])
    changed.pop("inventory/services/rustfs")
    changed["secrets/assets/+/agents"] = []
    vars_file = tmp_path / "main.yml"
    vars_file.write_text(yaml.safe_dump({spec["variable"]: changed}), encoding="utf-8")
    errors = oc.verify_role(MANIFEST, role, vars_file)
    assert any("선언에서 빠진 패턴" in e for e in errors)
    assert any("secrets/assets/+/agents" in e and "expected" in e for e in errors)


def _copy_subset(tmp_path, patterns):
    index = (ROOT / "schemas" / "openbao" / "index.yml").read_text(encoding="utf-8").splitlines()
    keep = [line for line in index if any(line.startswith('"%s":' % p) for p in patterns)]
    target = tmp_path / "schemas" / "openbao"
    target.mkdir(parents=True)
    (target / "index.yml").write_text("\n".join(keep) + "\n", encoding="utf-8")
    canonical = oc.parse_index(ROOT / "schemas" / "openbao" / "index.yml")
    for pattern in patterns:
        rel = canonical[pattern]
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((ROOT / "schemas" / "openbao" / rel).read_bytes())
    return target


def test_verify_schema_copy_accepts_an_identical_subset(tmp_path):
    target = _copy_subset(tmp_path, ["inventory/services/rustfs", "inventory/config/config_backup"])
    assert oc.verify_schema_copy(MANIFEST, "ppzxc/ansible-provisioning", target, ROOT) == []


def test_verify_schema_copy_reports_a_drifted_schema_file(tmp_path):
    target = _copy_subset(tmp_path, ["inventory/config/config_backup"])
    schema = target / "inventory" / "config" / "config_backup.schema.json"
    data = json.loads(schema.read_text(encoding="utf-8"))
    data["description"] = "drifted"
    schema.write_text(json.dumps(data), encoding="utf-8")
    errors = oc.verify_schema_copy(MANIFEST, "ppzxc/ansible-provisioning", target, ROOT)
    assert errors == ["ppzxc/ansible-provisioning: 기준 원본과 다른 스키마 사본: inventory/config/config_backup.schema.json"]


def test_verify_schema_copy_reports_unknown_pattern_unless_declared_local_only(tmp_path):
    target = _copy_subset(tmp_path, ["inventory/services/rustfs"])
    with (target / "index.yml").open("a", encoding="utf-8") as fp:
        fp.write('"inventory/config/local_extra": inventory/local_extra.schema.json\n')
    assert any("기준 index에 없는 패턴" in e for e in oc.verify_schema_copy(MANIFEST, "ppzxc/ansible-log-review", target, ROOT))
    # vulnerability fixture는 자체 확장 패턴과 파일을 local_only로 선언한다.
    manifest = dict(MANIFEST)
    manifest["schema_copies"] = dict(MANIFEST["schema_copies"])
    spec = dict(manifest["schema_copies"]["ppzxc/ansible-vulnerability"])
    spec["local_only_patterns"] = [*spec.get("local_only_patterns", []), "inventory/config/local_extra"]
    spec["local_only_files"] = list(spec.get("local_only_files", []))
    manifest["schema_copies"]["ppzxc/ansible-vulnerability"] = spec
    assert oc.verify_schema_copy(manifest, "ppzxc/ansible-vulnerability", target, ROOT) == []


def test_contract_doc_records_update_and_sync_rules():
    doc = (ROOT / "docs" / "openbao_contract.md").read_text(encoding="utf-8")
    for needle in (
        "schemas/openbao/", "contracts/openbao_roles.yml", "verify-role", "verify-schema-copy",
        "기준 원본", "후속 이슈",
    ):
        assert needle in doc
    assert "openbao_contract.md" in (ROOT / "docs" / "INDEX.md").read_text(encoding="utf-8")

@pytest.mark.parametrize("repo", ["ppzxc/ansible-provisioning", "ppzxc/ansible-log-review", "ppzxc/ansible-vulnerability"])
def test_schema_copy_manifest_entries_are_documented(repo):
    assert repo in MANIFEST["schema_copies"]
    assert MANIFEST["schema_copies"][repo]["path"]
