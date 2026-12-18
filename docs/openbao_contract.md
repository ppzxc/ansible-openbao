# OpenBao 스키마·정책·역할 계약

이 저장소는 OpenBao 저장소 거버넌스의 기준 원본이다. `schemas/openbao/`(스키마·`index.yml`)와 `openbao/`(`roles.yml`·정책 HCL)이 원본이며, 다른 `ansible-*` 저장소의 역할 선언과 스키마 사본은 여기 계약과 맞춘다.

## 계약 manifest

`contracts/openbao_roles.yml`가 다음을 적는다.

- `roles`: 저장소별 `<역할>_openbao_required` 선언(문서 패턴과 필수 키), 실행 계열(AppRole family)
- `family_lookup_reads`: 역할 선언 밖에서 공용 lookup 읽기 지점이 대신 읽는 문서 패턴
- `schema_copies`: 다른 저장소에 있는 스키마 사본·fixture의 경로와 허용되는 저장소 전용 확장
- `approle_consumers`: 각 저장소가 실제로 쓰는 AppRole 계열

## 갱신 규칙

1. 역할의 openbao 문서 패턴이나 필수 키를 바꾸는 저장소는 같은 변경에서 `contracts/openbao_roles.yml`의 해당 역할도 고친다.
2. 새 역할이나 새 저장소가 OpenBao 문서를 읽으면 `roles`에 항목을 추가하고 계열을 명시한다. 계열이 없으면 먼저 `openbao/roles.yml`과 `openbao/policies/`를 정한다.
3. 스키마·정책을 바꾸면 기준 원본을 먼저 고치고, 다른 저장소의 사본/fixture는 같은 변경 또는 후속 동기화 이슈로 맞춘다. 사본은 기준 원본의 하위 집합만 둘 수 있고, 같은 패턴·같은 스키마 파일은 내용이 같아야 한다.
4. 다른 저장소 전용 확장 스키마는 `schema_copies.<repo>.local_only_patterns`·`local_only_files`에만 허용한다. 기준 원본에 편입할지 후속 이슈에서 정한다.
5. 새 AppRole을 쓰는 저장소는 `approle_consumers`에 적는다. 새 AppRole과 정책은 먼저 기준 `openbao/roles.yml`·`openbao/policies/`에 선언한 뒤 소비 저장소가 쓰게 한다.

## 검사 명령

이 저장소의 CI·커밋 훅은 manifest 내부 정합성을 검사한다.

```sh
python3 scripts/openbao_contract.py check
```

다른 저장소는 체크아웃에서 자기 선언과 스키마 사본을 이 저장소 기준과 대조할 수 있다. 이 명령은 네트워크를 쓰지 않는다.

```sh
python3 scripts/openbao_contract.py verify-role --role monitoring --vars <vars/main.yml>
python3 scripts/openbao_contract.py verify-schema-copy --repository ppzxc/ansible-provisioning --dir <schemas/openbao>
```

## 편입한 소비 저장소 변경

활성 소비 저장소가 쓰던 다음 변경을 기준 원본에 편입했다.

- 스키마: Asset `host_agents`·`log_review`, Endpoint `legacy_algorithms`, `log_review`의 `holidays`·`host_accounts`·`forgejo`, `host_audit`의 `vulnerability_excluded`
- 문서 패턴: `inventory/config/log_review_assets`·`log_review_mail`·`webapp_targets`, `secrets/webapp/+`, `secrets/accounts/openobserve_reader`, `secrets/services/rustfs/vulnerability`·`vulnerability_fortigate_config`·`sftpgo_fortigate_config`, `secrets/services/sftpgo/admin`·`fortigate_config/+`
- AppRole·정책: `baseline`/`baseline-assets-list`, `host_agents_v2`/`host-agents-roster`, `log_review`/`log_review`, `vulnerability`/`vulnerability`

`ppzxc/ansible-provisioning`의 스키마 사본은 기준 원본과 일치한다.

## 현재 격차와 후속 이슈

- `ppzxc/ansible-log-review`의 `schemas/openbao/` 사본 중 `host_audit`·`log_review` 스키마가 기준 원본과 다르다. 기준 원본 변경 내용(특히 `host_accounts`의 패턴 표기)을 사본에 동기화한다. → ppzxc/ansible-log-review#22
- `ppzxc/ansible-vulnerability` fixture 스키마 중 일부(`asset`·`endpoints`·`alert_notify`·`webapp_targets` 등)가 기준 원본과 다르다. fixture를 기준 원본에 맞춘다. → ppzxc/ansible-vulnerability#123
- `log_review` 정책은 현재 live 동작을 그대로 편입해 `inventory/data/*`·`secrets/data/*` wildcard와 list, 만료 없는 `secret_id`·CIDR 미바인딩을 갖는다. 최소 권한(읽기 전용 문서 경로, list 최소화, `secret_id` TTL·CIDR 바인딩)으로 좁히는 후속 작업이 필요하다.
- `ppzxc/ansible-config-backup`의 역할 선언 계약 테스트와 문서 참조 정리 → ppzxc/ansible-config-backup#18
- `secrets/services/sftpgo/*`·`secrets/accounts/openobserve_reader`는 현재 공개 소비 저장소에서 참조가 보이지 않는다. audit log를 확인해 불용이면 `admin`으로 정리하고 해당 스키마·패턴도 제거한다.
- 공용 lookup 읽기 표(`CONNECTION_READS`·`IDENTITY_READS`·`ADMIN_ACCOUNTS_READS`)의 코드 대조는 플러그인을 소유한 저장소 또는 공통 컬렉션(`ppzxc.infra_common` 후속 결정)의 계약 테스트로 분리한다. 이 저장소는 `family_lookup_reads` 패턴이 계열 정책으로 읽히는지만 검사한다.
- `infra-automation`의 옛 역할(`funa_env`·`openobserve_config`·`host_audit`) 정리와 Semaphore 템플릿 전환은 [openbao-repository-cutover 런북](runbooks/openbao-repository-cutover.md)을 따른다. 옛 역할을 삭제하면 `contracts/openbao_roles.yml`의 해당 항목도 함께 정리한다.
