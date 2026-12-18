# ansible-openbao 도메인 문맥

이 저장소는 OpenBao 저장소 거버넌스(스키마·정책·적용 도구·정기 점검)를 소유한다. `infra-automation`은 폐기 예정이므로 기준 원본을 이 공개 저장소로 옮겼다([ADR-0001](docs/adr/0001-openbao-governance-repository.md)). 저장 구조와 접근 정책의 배경은 [ADR-0014](docs/adr/0014-openbao-storage-structure-and-access-policy.md)에 있다.

## 경계

- **이 저장소.** `schemas/openbao/`(문서 경로 패턴과 JSON Schema), `openbao/`(정책 HCL·AppRole·마운트 선언), `scripts/` 도구, `lookup_plugins/_bao_http.py`, `contracts/openbao_roles.yml`, 문서·런북.
- **소비 저장소.** 각 `ansible-*` 저장소의 역할 코드·플레이북·`<역할>_openbao_required` 선언. 공용 읽기 지점(`_openbao_reader.py`, `openbao_connection.py` 등)은 소비 저장소 또는 공통 컬렉션(`ppzxc.infra_common` 후속 결정) 소유다.
- **OpenBao 서버.** `infra` 네임스페이스 아래 KV v2 마운트 `inventory/`(비밀 아님)와 `secrets/`(비밀). 정책과 AppRole은 `openbao_apply.py`가 선언 코드에 맞춘다.

## 핵심 개념

- **Asset.** 서버·스위치·방화벽 등 관리 대상. `inventory/assets/<관리번호>` 문서와 그 하위 `endpoints`, 비밀은 `secrets/assets/<관리번호>/...`에 둔다.
- **Endpoint.** Asset에 접속하는 주소·프로토콜·Credential 참조. 경유(`via`)로 연결할 수 있다.
- **Credential.** 로그인·승격에 쓰는 비밀 문서(`secrets/assets/<id>/credentials/<이름>`). 비밀 값은 문서에만 있고 Git·로그·알림에 없다.
- **Service.** OpenObserve·RustFS·Semaphore·FUNA 등 공용 서비스의 주소(`inventory/services/...`)와 권한 비밀(`secrets/services/...`).
- **Operator.** `infra` 네임스페이스의 userpass 운영자. 전체 읽기(list 포함)와 create/update만 하고 delete·`sys/`는 없다.
- **AppRole / 계열.** Semaphore 템플릿·자동화 작업이 쓰는 기계 인증. 작업 계열(`provision`, `host_agents`, `backup_maintenance`, `openobserve_config`, `host_audit`, `network_backup`, `ledger` 등)마다 하나이고 정책 묶음을 `openbao/roles.yml`에서 조합한다.
- **Periodic Check.** 매일 도는 읽기 전용 정기 점검. 스키마·참조, Semaphore 인벤토리와 Asset 대조, secret_id 만료 30일 전, 코드 밖 객체를 판정한다.
- **기준 원본.** 스키마는 `schemas/openbao/`, 정책·AppRole은 `openbao/`. 다른 저장소 사본·fixture는 하위 집합이며 계약은 `contracts/openbao_roles.yml`에 기록한다.
