# ansible-openbao

OpenBao 저장소 거버넌스와 정기 점검의 기준 원본 저장소다. `infra-automation`에서 OpenBao 스키마·정책·도구·문서를 옮겨 왔다(원본 `infra-automation` 기준 커밋 `d0a9088e739f959d867f15377521bd55a7a8410e`, [ADR-0001](docs/adr/0001-openbao-governance-repository.md)).

이 저장소는 다음만 소유한다.

- `schemas/openbao/`: 문서 경로 패턴과 JSON Schema의 기준 원본
- `openbao/roles.yml`, `openbao/policies/*.hcl`: 정책·AppRole·마운트 선언의 기준 원본
- `scripts/`: 문서 검증·등록(`openbao_docs.py`), 적용(`openbao_apply.py`), 정기 점검(`run-periodic-check.sh`·`openbao_check.py`), 계약 검사(`openbao_contract.py`)
- `lookup_plugins/_bao_http.py`: OpenBao 도구가 쓰는 HTTP 리다이렉트 비추종 래퍼
- `docs/`: 도구·운영·전환·계약 문서와 ADR
- `contracts/openbao_roles.yml`: 다른 `ansible-*` 저장소의 역할 선언·스키마 사본 계약 표

소비 저장소의 역할·플레이북·lookup 플러그인(`_openbao_reader.py`, `openbao_connection.py` 등)과 공통 컬렉션은 이 저장소 소유가 아니다.

## 빠른 시작

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-test.txt
pytest -q                                  # 가짜 서버 기반 전체 테스트
python3 scripts/openbao_contract.py check  # 계약 manifest 정합성
```

## 도구

```sh
# 로컬 YAML 트리 검증(OpenBao 접속 없음)
python3 scripts/openbao_docs.py validate <루트>

# 검증 후 등록(비밀 값은 getpass 프롬프트, 이미 있으면 CAS)
python3 scripts/openbao_docs.py put <문서 경로> <입력 YAML> [--merge]

# 정책·AppRole·마운트 차이 확인(종료 코드 2=차이 있음)과 적용
python3 scripts/openbao_apply.py plan
python3 scripts/openbao_apply.py apply
```

`openbao_migrate.py`는 일회용 전환 도구다. 옛 `infra/prod/host` 구조 삭제가 끝나면 이 스크립트와 테스트를 삭제한다.

## Periodic Check

Semaphore 템플릿 `[점검] 비밀 저장소 정기 점검 (OpenBao)`는 `scripts/run-periodic-check.sh`를 실행한다. Environment는 `periodic_check` 하나이며 `VAULT_ADDR`·`VAULT_NAMESPACE`(기본 `infra`)·`VAULT_ROLE_ID`·`VAULT_SECRET_ID`만 둔다. `VAULT_TOKEN` 경로는 없다.

점검은 스키마·참조, Semaphore 인벤토리와 Asset 대조, `secret_id` 만료 30일 알림, 선언 코드 밖 객체를 판정하고 실패 시 값 없는 요약(최대 50줄)을 알린다. 종료 코드는 0(정상)·1(위반)·2(설정 오류)다. 자세한 규칙은 [docs/openbao_docs.md](docs/openbao_docs.md)와 [docs/semaphore-setup.md](docs/semaphore-setup.md)를 따른다.

## 품질 게이트

커밋 전(`lefthook install`)과 CI는 아래를 돈다.

- `bash scripts/secret-scan.sh --all`: 시크릿 검사(gitleaks, 없으면 정규식 대체)
- `python3 scripts/check_infra_details.py --all`: 공개 저장소 인프라 상세 검사(실제처럼 보이는 IP·내부 호스트명·메일 차단)
- `ruff check scripts tests`
- `mypy`
- `python3 scripts/openbao_contract.py check`
- `pytest -q`

## 공개 저장소 규칙

- 실제 주소·계정·토큰·문서 값·점검 결과·장비/호스트 이름을 코드·문서·fixture·이슈에 쓰지 않는다. 예시는 가명(`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, `example.com`, `ns0001` 등)만 쓴다.
- 인증 값은 환경 변수로만 받는다. 비밀 값은 `put` 프롬프트나 파일 경로로만 다루고 출력·알림·Git에 남기지 않는다.
- 도구 출력은 `문서 경로<TAB>JSON 포인터<TAB>규칙 이름` 형식을 지킨다.

## 문서

문서 색인은 [docs/INDEX.md](docs/INDEX.md)다.

- [openbao_docs.md](docs/openbao_docs.md): `validate`·`put`·`check` 규칙과 Periodic Check
- [openbao_apply.md](docs/openbao_apply.md): 정책·AppRole 적용 도구와 입력
- [openbao_integration.md](docs/openbao_integration.md): 저장 구조·읽기 지점·계열 정책
- [openbao_contract.md](docs/openbao_contract.md): 다른 저장소 계약 manifest와 갱신 규칙
- [runbooks/openbao-operations.md](docs/runbooks/openbao-operations.md): secret_id·정책·운영자 운영
- [runbooks/openbao-cutover.md](docs/runbooks/openbao-cutover.md): 저장 구조 일괄 전환
- [runbooks/openbao-repository-cutover.md](docs/runbooks/openbao-repository-cutover.md): 이 저장소 이전과 운영 전환
- [adr/0014-openbao-storage-structure-and-access-policy.md](docs/adr/0014-openbao-storage-structure-and-access-policy.md): 저장 구조와 접근 정책
- [adr/0001-openbao-governance-repository.md](docs/adr/0001-openbao-governance-repository.md): 저장소 분리 결정
