# 용어

이 저장소에서 쓰는 OpenBao 거버넌스 용어. 코드·테스트·이슈·커밋에서 같은 말을 쓴다.

**기준 원본(Source of truth)**:
스키마·경로 대응표는 `schemas/openbao/`, 정책·AppRole·마운트 선언은 `openbao/`. 다른 저장소의 사본이나 fixture는 기준 원본을 대체하지 않는다.
_Avoid_: 원본 저장소(infra-automation을 뜻할 때 모호함)

**문서(Document)**:
OpenBao KV v2 마운트에 저장되는 YAML/JSON 값 하나. 경로는 `<마운트>/<경로>`이며 `<마운트>`는 `inventory` 또는 `secrets`다.
_Avoid_: 시크릿(값을 뜻할 때), 레코드

**스키마(Schema)**:
문서 한 종류의 JSON Schema(2020-12). 경로 패턴과의 대응은 `schemas/openbao/index.yml`이 유일한 원본이다.
_Avoid_: 양식, 포맷

**경로 패턴**:
`index.yml`의 키. `+`는 `/`를 넘지 않는 경로 한 칸, 끝의 `*`는 하위 전체에 맞는다.
_Avoid_: 글롭, 와일드카드 경로

**규칙 이름(Rule name)**:
검증·점검 위반을 식별하는 snake_case 이름(`via_missing`, `credential_missing`, `inventory_missing_asset`, `not_in_code` 등). 출력은 문서 경로·JSON 포인터·규칙 이름만 담는다.
_Avoid_: 오류 코드, 메시지

**계열(Family)**:
Semaphore 템플릿·자동화 작업의 AppRole 묶음. `openbao/roles.yml`의 `families` 키가 원본이다.
_Avoid_: 역할(AppRole과 혼동), 그룹

**AppRole**:
OpenBao 기계 인증. 작업 계열마다 하나, 별도로 `applier`·`periodic_check`·`agent_session`이 있다.
_Avoid_: 토큰(값을 뜻할 때)

**적용(Applier)**:
`scripts/openbao_apply.py`가 쓰는 AppRole이자 도구. 선언과 서버의 차이만 쓰며 secret_id를 만들지 않고 코드 밖 객체를 지우지 않는다.
_Avoid_: Terraform, 배포

**Periodic Check**:
`openbao_docs.py check`·`openbao_check.py`가 수행하는 정기 점검. 종료 코드 0 정상, 1 위반, 2 설정 오류.
_Avoid_: 모니터링, 감사(Audit)

**위반(Violation)**:
문서 경로·JSON 포인터·규칙 이름의 세 항목. 값은 담지 않는다.
_Avoid_: 발견, 이슈

**계약(Contract)**:
다른 저장소의 `<역할>_openbao_required` 선언과 스키마 사본에 대한 약속. `contracts/openbao_roles.yml`에 적고 `scripts/openbao_contract.py`로 검사한다.
_Avoid_: 인터페이스

**임시 전환 도구**:
`scripts/openbao_migrate.py`. 옛 `infra/prod/host` 구조를 새 구조로 한 번 옮기는 도구이며 옛 구조 삭제 시 함께 삭제한다.
_Avoid_: 마이그레이션 프레임워크
