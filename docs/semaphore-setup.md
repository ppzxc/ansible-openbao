# Semaphore 설정: OpenBao 정기 점검

이 문서는 `ppzxc/ansible-openbao`가 소유하는 OpenBao Periodic Check 템플릿과 Environment 설정만 다룬다.
다른 Ansible 템플릿의 Semaphore 등록 절차는 각 기능 저장소의 문서를 따른다.

## 4. OpenBao Periodic Check Environment

`[점검] 비밀 저장소 정기 점검 (OpenBao)`는 AppRole 자격만 환경 변수로 받는다. 평문 토큰 경로와 옛 마운트·접두사 변수는 쓰지 않는다.

### Periodic Check Environment

Environment 이름은 `periodic_check`이며 다른 템플릿과 공유하지 않는다. 값은 Semaphore UI에만 입력하고 저장소·문서·이슈에 적지 않는다.

| 변수 | 필수 | 설명 |
| --- | --- | --- |
| `VAULT_ADDR` | 예 | OpenBao 주소. 리다이렉트를 따르지 않으므로 활성 노드 주소를 준다 |
| `VAULT_NAMESPACE` | 아니오 | OpenBao 네임스페이스. 생략하면 `infra` |
| `VAULT_ROLE_ID` | 예 | `periodic_check` AppRole의 role_id |
| `VAULT_SECRET_ID` | 예 | `periodic_check` AppRole의 secret_id |

`periodic_check` 정책은 읽기와 metadata 목록만 허용한다. 쓰기·삭제·secret_id 발급 권한은 없다. 운영자가 로컬에서 쓰는 `scripts/` 도구의 인증 방식은 [openbao_docs.md §4](openbao_docs.md)를 따른다.

## 5. Task Template

### Periodic Check 템플릿

| 항목 | 값 |
| --- | --- |
| Name | `[점검] 비밀 저장소 정기 점검 (OpenBao)` |
| App | Bash |
| Script filename | `scripts/run-periodic-check.sh` |
| Repository | `ansible-openbao` |
| Environment | `periodic_check` (위 Environment, 다른 템플릿과 공유하지 않는다) |
| Survey·Extra variables | 없음 |
| 실행 방식 | 매일 1회 스케줄, 수동 실행 가능 |

`scripts/run-periodic-check.sh`는 저장소 루트에서 `python3 scripts/openbao_docs.py check "$@"`를 실행하고 종료 코드를 그대로 전달한다. 러너는 `jsonschema`와 `PyYAML`을 설치해야 한다. 이 저장소는 버전을 `requirements-test.txt`에 고정한다.

## 6. 스케줄

점검은 매일 한 번 실행한다. 점검이 실패(종료 코드 1)하거나 설정 오류(종료 코드 2)로 끝나면 Semaphore 작업이 실패 상태가 되고, 같은 비0 코드가 스크립트 밖으로 나간다. 판정 규칙과 실패 대응은 [openbao_docs.md](openbao_docs.md)를 따른다.

전환 전에는 수동 1회 실행으로 기존 실행과 결과·종료 코드를 대조하고, 전환 뒤에 스케줄을 건다. 절차는 [openbao-cutover 런북](runbooks/openbao-cutover.md)을 따른다.
