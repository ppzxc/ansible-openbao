"""Periodic Check 템플릿 정적 검사 (Spec #511 / Ticket-9, #520). 운영 서버에 접속하지 않는다."""
import os
import re
import stat
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WRAPPER = ROOT / "scripts" / "run-periodic-check.sh"
CONTRACT = yaml.safe_load((ROOT / "contracts" / "periodic_check_template.yml").read_text(encoding="utf-8"))


def test_runner_dependencies_install_jsonschema():
    requirements = (ROOT / "requirements-test.txt").read_text(encoding="utf-8")
    assert re.search(r"^\s*jsonschema\b", requirements, re.M), "러너 의존성 목록에 jsonschema가 없다"


def test_template_contract():
    template = CONTRACT["template"]
    assert template["name"] == "[점검] 비밀 저장소 정기 점검 (OpenBao)"
    assert template["app"] == "bash"
    assert template["repository"] == "ppzxc/ansible-openbao"
    assert template["script"] == "scripts/run-periodic-check.sh"
    assert template["environment"] == "periodic_check"


def test_environment_uses_approle_without_vault_token():
    env = CONTRACT["environment"]
    assert set(env["variables"]) == {"VAULT_ADDR", "VAULT_NAMESPACE", "VAULT_ROLE_ID", "VAULT_SECRET_ID"}
    assert "VAULT_TOKEN" in env["forbidden_variables"]
    assert not set(env["variables"]) & set(env["forbidden_variables"])


def test_wrapper_is_executable_and_strict():
    assert WRAPPER.stat().st_mode & stat.S_IXUSR
    assert "set -euo pipefail" in WRAPPER.read_text(encoding="utf-8")


def _run(tmp_path, python_exit=None):
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path)}
    if python_exit is not None:
        bindir = tmp_path / "bin"
        bindir.mkdir(exist_ok=True)
        stub = bindir / "python3"
        stub.write_text("#!/bin/sh\nexit %d\n" % python_exit)
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        env["PATH"] = "%s:%s" % (bindir, env["PATH"])
    return subprocess.run(["bash", str(WRAPPER)], env=env, cwd=tmp_path, capture_output=True, text=True)


def test_wrapper_propagates_failure_exit_code(tmp_path):
    assert _run(tmp_path, python_exit=1).returncode == 1
    assert _run(tmp_path, python_exit=2).returncode == 2


def test_wrapper_passes_on_success(tmp_path):
    assert _run(tmp_path, python_exit=0).returncode == 0


def test_wrapper_fails_without_connection_settings(tmp_path):
    # 실제 check: VAULT_ADDR가 없으면 접속하지 않고 설정 오류(2)로 끝난다.
    assert _run(tmp_path).returncode == 2
