---
status: accepted
date: 2026-12-18
---

# 1. OpenBao 저장소 거버넌스와 정기 점검을 ppzxc/ansible-openbao로 분리한다

운영자는 `infra-automation`을 폐기할 예정이다. 그런데 OpenBao 저장소의 스키마·정책·문서 등록 도구·정기 점검이 아직 그 저장소에만 있다. 다른 `ansible-*` 저장소들이 OpenBao 문서를 읽고 정책·스키마 계약을 참조하므로, 폐기할 저장소에 기준 원본을 남길 수 없다.

## Decision

1. 이 저장소(`ppzxc/ansible-openbao`, 공개)를 OpenBao 저장소 거버넌스의 기준 원본으로 둔다. 옮기는 기준 시점은 `infra-automation` 커밋 `d0a9088e739f959d867f15377521bd55a7a8410e`이다.
2. 소유 범위는 `schemas/openbao/`, `openbao/`(정책 HCL·`roles.yml`), `scripts/openbao_*.py`, `scripts/run-periodic-check.sh`, `lookup_plugins/_bao_http.py`, 관련 테스트·fixture·문서·런북·ADR-0014로 한정한다.
3. 동작은 그대로 옮긴다. 출력 형식(`문서 경로<TAB>JSON 포인터<TAB>규칙 이름`, 값 미출력), 종료 코드, `put`의 검증·CAS·프롬프트·파일 거부, `apply plan/apply`의 차이 계산·적용 제약, Periodic Check의 규칙과 알림(값 없는 요약, 최대 50줄), `periodic_check` 정책의 읽기·목록 전용을 유지한다.
4. `infra-automation`은 전환 중 동작을 바꾸지 않는다. 새 저장소를 먼저 검증하고 병행 실행으로 같은 결과를 대조한 뒤 원본 파일을 삭제한다([openbao-repository-cutover](../runbooks/openbao-repository-cutover.md)).
5. 다른 `ansible-*` 저장소의 역할 코드·플레이북·공용 읽기 지점(`_openbao_reader.py`·`openbao_connection.py` 등)은 이 저장소로 옮기지 않는다. 이 저장소는 스키마·정책·역할 선언 계약만 `contracts/openbao_roles.yml`에 두고 `scripts/openbao_contract.py`로 검증한다. 각 소비 저장소의 스키마 사본·fixture 동기화 규칙과 후속 이슈는 [openbao_contract.md](../openbao_contract.md)에 적는다.
6. `scripts/openbao_migrate.py`는 일회용 전환 도구다. 옛 `infra/prod/host` 구조 삭제가 끝나면 스크립트와 테스트를 삭제한다.
7. 공개 저장소 규칙을 지킨다. 실제 주소·계정·토큰·문서 값·점검 결과·장비/호스트 이름을 코드·문서·fixture·이슈에 쓰지 않고 가명만 쓴다. 품질 게이트는 시크릿 검사, 인프라 상세 검사, ruff, mypy, 계약 검사, pytest다.

## 고려한 대안

| 대안 | 결과 | 이유 |
|---|---|---|
| `infra-automation`에 기준 원본 유지 | 기각 | 폐기 예정 저장소에 다른 저장소가 의존하면 삭제 뒤 기준이 사라진다 |
| 정기 점검만 떼어 이 저장소로 옮김 | 기각 | 정기 점검이 의존하는 스키마·검증 코어·정책·AppRole 선언·적용 도구가 계속 폐기 저장소에 남는다 |
| 공통 컬렉션(`ppzxc.infra_common`)에 먼저 옮김 | 보류 | 컬렉션 소유·위치는 후속 결정이다. 현재 `ansible-openbao`가 거버넌스와 도구를 소유한다 |
| 다른 저장소의 역할 코드까지 이 저장소가 직접 읽어 계약 검사 | 기각 | 역할 코드가 여러 저장소에 흩어져 있어 직접 읽기 어렵고 결합이 커진다. 계약 manifest와 소비 저장소 로컬 검사로 나눈다 |

## Consequences

- 스키마·정책·도구의 기준 원본이 공개 저장소 하나로 모여 다른 저장소가 안정적으로 참조할 수 있다.
- 소비 저장소는 역할 선언·스키마 사본을 바꿀 때 `contracts/openbao_roles.yml`과 기준 원본을 맞춰야 한다.
- Semaphore 템플릿·다른 저장소 링크 전환·`infra-automation` 삭제는 사람이 실행하는 운영 단계로 남는다.
