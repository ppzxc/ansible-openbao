"""공개 저장소 인프라 상세 검사 규칙."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_infra_details as cid  # noqa: E402


def test_fake_values_pass():
    text = "ns0001 192.0.2.10 host-a@example.test"
    assert cid.scan_text(text, "x") == []


def test_real_management_id_fails():
    findings = cid.scan_text("inventory/assets/ns0266", "x")  # infra-check: allow
    assert any("management id: ns0266" in f for f in findings)  # infra-check: allow


def test_real_ip_and_internal_host_fail():
    findings = cid.scan_text("10.1.2.3 host.local host-a@private-mail.net", "x")  # infra-check: allow
    assert any("IPv4: 10.1.2.3" in f for f in findings)  # infra-check: allow
    assert any("internal host: host.local" in f for f in findings)  # infra-check: allow
    assert any("mail: host-a@private-mail.net" in f for f in findings)  # infra-check: allow


def test_allow_marker_skips_line():
    assert cid.scan_text("10.1.2.3  # infra-check: allow", "x") == []
