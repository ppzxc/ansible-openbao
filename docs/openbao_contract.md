# OpenBao 스키마·정책·역할 계약

이 저장소는 OpenBao 저장소 거버넌스의 기준 원본이다. `schemas/openbao/`(스키마·`index.yml`)와 `openbao/`(`roles.yml`·정책 HCL)이 원본이며, 다른 `ansible-*` 저장소의 역할 선언과 스키마 사본은 여기 계약과 맞춘다.

## 계약 manifest

`contracts/openbao_roles.yml`가 다음을 적는다.

- `roles`: 저장소별 `<역할>_openbao_required` 선언(문서 패턴과 필수 키), 실행 계열(AppRole family)
- `family_lookup_reads`: 역할 선언 밖에서 공용 lookup 읽기 지점이 대신 읽는 문서 패턴
- `schema_copies`: 다른 저장소에 있는 스키마 사본·fixture의 경로와 허용되는 저장소 전용 확장
- `approle_consumers`·`pending_approles`: 각 저장소가 실제로 쓰는 AppRole과 기준 `openbao/roles.yml`에 아직 없는 후속 논의 항목

## 갱신 규칙

1. 역할의 openbao 문서 패턴이나 필수 키를 바꾸는 저장소는 같은 변경에서 `contracts/openbao_roles.yml`의 해당 역할도 고친다.
2. 새 역할이나 새 저장소가 OpenBao 문서를 읽으면 `roles`에 항목을 추가하고 계열을 명시한다. 계열이 없으면 먼저 `openbao/roles.yml`과 `openbao/policies/`를 정한다.
3. 스키마·정책을 바꾸면 기준 원본을 먼저 고치고, 다른 저장소의 사본/fixture는 같은 변경 또는 후속 동기화 이슈로 맞춘다. 사본은 기준 원본의 하위 집합만 둘 수 있고, 같은 패턴·같은 스키마 파일은 내용이 같아야 한다.
4. 다른 저장소 전용 확장 스키마는 `schema_copies.<repo>.local_only_patterns`·`local_only_files`에만 허용한다. 기준 원본에 편입할지 후속 이슈에서 정한다.
5. 새 AppRole을 쓰는 저장소는 `approle_consumers`에 적는다. 기준 `roles.yml`에 아직 없는 AppRole은 `pending_approles`에 두고, 기준 선언에 넣을지 결정해 해소한다.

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

## 현재 격차와 후속 이슈

다음 항목은 이번 정리에서 기준 원본과 소비 저장소의 차이로 확인했다. 현재 동작을 바꾸지 않고 후속 결정으로 남긴다.

- `ppzxc/ansible-provisioning`의 `schemas/openbao/` 사본 일부가 기준 원본보다 오래됐다. `verify-schema-copy`로 동기화 대상 파일을 확인한다. → ppzxc/ansible-provisioning#44
- `ppzxc/ansible-log-review`의 `schemas/openbao/` 사본 중 `log_review` 스키마가 기준 원본과 다르다. 기준 원본 변경 내용을 확인해 맞춘다. → ppzxc/ansible-log-review#22
- `ppzxc/ansible-vulnerability` fixture의 `webapp_targets`·`webapp_account` 스키마는 기준 원본에 없다. 기준 schema로 편입할지 결정한다. → ppzxc/ansible-vulnerability#123
- `vulnerability`·`baseline` 전용 AppRole과 `provisioning`의 `host_agents_v2`·`host-agents-roster` 정책을 기준 `openbao/roles.yml`·`policies/`에 넣을지 후속 이슈에서 정한다. → ppzxc/ansible-baseline#54, ppzxc/ansible-vulnerability#123, ppzxc/ansible-provisioning#44
- `ppzxc/ansible-config-backup`의 역할 선언 계약 테스트와 문서 참조 정리 → ppzxc/ansible-config-backup#18
- 공용 lookup 읽기 표(`CONNECTION_READS`·`IDENTITY_READS`·`ADMIN_ACCOUNTS_READS`)의 코드 대조는 플러그인을 소유한 저장소 또는 공통 컬렉션(`ppzxc.infra_common` 후속 결정)의 계약 테스트로 분리한다. 이 저장소는 `family_lookup_reads` 패턴이 계열 정책으로 읽히는지만 검사한다.
- `infra-automation`의 옛 역할(`funa_env`·`openobserve_config`·`host_audit`) 정리와 Semaphore 템플릿 전환은 [openbao-repository-cutover 런북](runbooks/openbao-repository-cutover.md)을 따른다. 옛 역할을 삭제하면 `contracts/openbao_roles.yml`의 해당 항목도 함께 정리한다.
