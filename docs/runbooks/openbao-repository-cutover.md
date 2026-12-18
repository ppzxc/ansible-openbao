# OpenBao 거버넌스 저장소 전환 런북

`infra-automation`에 남아 있는 OpenBao 저장소 거버넌스와 정기 점검을 `ppzxc/ansible-openbao`로 전환하는 운영 절차다. 이 문서는 자동화된 코드 변경이 아니라 사람이 확인하고 수행하는 단계만 적는다. 공개 저장소이므로 실제 시각·호스트 이름·계정·주소·점검 결과·카나리 값은 이 문서에 쓰지 않는다.

## 1. 전제

- `ppzxc/ansible-openbao`의 코드·테스트·문서·품질 게이트가 `main`에 있다.
- 기준 원본은 `schemas/openbao/`와 `openbao/`이며, 도구는 `scripts/`에 있다.
- `infra-automation`은 전환 중 동작을 바꾸지 않는다. 새 저장소를 먼저 검증한 뒤에 원본을 삭제한다.
- 정기 점검 진입점은 `scripts/run-periodic-check.sh`, Environment는 `periodic_check`(`VAULT_ADDR`, `VAULT_NAMESPACE`, `VAULT_ROLE_ID`, `VAULT_SECRET_ID`만)다.

## 2. Semaphore 템플릿 전환

1. Semaphore의 `[점검] 비밀 저장소 정기 점검 (OpenBao)` 템플릿을 연다.
2. Repository만 `ppzxc/ansible-openbao`로 바꾼다. 템플릿 이름·App `Bash`·Script filename `scripts/run-periodic-check.sh`·Environment `periodic_check`·Survey 변수 없음은 유지한다.
3. `periodic_check` Environment에 `VAULT_TOKEN`이 없고 AppRole 값만 있는지 확인한다. 인증 값은 저장소·문서·이슈에 적지 않는다.
4. 스케줄은 아직 켜지 않는다. 수동 1회 실행으로 먼저 대조한다.

## 3. 병행 대조

1. 기존 `infra-automation` 템플릿 실행 결과와 새 저장소 템플릿 수동 실행 결과를 같은 시점에 대조한다. 결과 화면을 공개 이슈에 붙이지 않는다.
2. 종료 코드(0 정상·1 위반·2 설정 오류), 출력의 `문서 경로<TAB>JSON 포인터<TAB>규칙 이름`, 실패 알림 수신 여부와 본문 줄 수(값 없음, 최대 50줄)가 같은지 본다.
3. 차이가 있으면 새 저장소가 아니라 원인을 먼저 고친다. 비밀 값이 로그·알림에 없는지도 확인한다.
4. 대조가 끝나고 통과하면 Semaphore 스케줄을 새 저장소 템플릿에 건다.

## 4. 다른 저장소 정리

1. 각 `ansible-*` 저장소 문서·테스트에서 `infra-automation`의 OpenBao 스키마·정책·문서를 가리키던 링크가 새 저장소 또는 자기 저장소를 가리키는지 확인한다.
2. [openbao_contract.md](../openbao_contract.md)의 `schema_copies`와 `pending_approles` 후속 이슈를 처리한다. 역할 선언은 `contracts/openbao_roles.yml`과 `scripts/openbao_contract.py verify-role`로 대조한다.
3. 필요한 문서 PR을 각 저장소에 올려 병합한다. 공개 저장소 규칙에 어긋나는 주소·계정·토큰·운영 결과가 새로 들어가지 않게 한다.

## 5. `infra-automation` 원본 삭제

병행 대조와 모든 소비 저장소 전환이 끝난 뒤에만 수행한다. 삭제 전에 raft 스냅샷과 되돌릴 PR 좌표를 비공개 노트에 남긴다.

1. 대상을 확인한다: `scripts/openbao_*.py`, `scripts/run-periodic-check.sh`, `openbao/`, `schemas/openbao/`, 관련 테스트(`tests/test_openbao_*.py`, `tests/test_periodic_check_template.py`, `tests/test_bao_http_no_redirect.py`, `tests/openbao_fake.py`), 관련 문서·런북, 폐기되는 OpenBao 공통 정의의 중복 사본.
2. `scripts/openbao_migrate.py`와 `tests/test_openbao_migrate.py`는 옛 저장 구조(`infra/prod/host`) 삭제가 끝난 시점에 함께 삭제한다. 일회용 도구이며 이 저장소에서도 유지할 필요가 없으면 같은 시점에 삭제한다.
3. `infra-automation`의 README·ADR-0018·CONTEXT.md·docs/INDEX.md에서 OpenBao 거버넌스 기준이 `ppzxc/ansible-openbao`로 옮겨졌음을 갱신한다.
4. `_openbao_reader.py`·`openbao_connection.py` 등 소비 저장소/공통 컬렉션이 소유하는 코드는 삭제 대상에 넣지 않는다.

## 6. 마지막 확인

- 새 저장소의 품질 게이트(`bash scripts/secret-scan.sh --all`, `python3 scripts/check_infra_details.py --all`, `ruff check scripts tests`, `mypy`, `python3 scripts/openbao_contract.py check`, `pytest -q`)가 통과한다.
- 공개 저장소에 실제 주소·관리번호·토큰·문서 값·운영 점검 결과·장비/호스트 이름이 남지 않았는지 확인한다.
- Semaphore 템플릿이 `ppzxc/ansible-openbao`와 `periodic_check` Environment만 쓰고 `VAULT_TOKEN` 경로가 없는지 다시 확인한다.
