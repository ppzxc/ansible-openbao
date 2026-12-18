# ansible-openbao 문서 색인

OpenBao 저장소 거버넌스와 정기 점검 도구의 기준 원본 문서다.

- [OpenBao 문서 도구 (`openbao_docs.md`)](openbao_docs.md) — `validate`·`put`·`check` 하위 명령, 검증 규칙, Periodic Check 판정과 실패 대응
- [OpenBao 정책·AppRole 적용 도구 (`openbao_apply.md`)](openbao_apply.md) — `openbao/roles.yml`·정책 선언과 `openbao_apply.py`의 `plan`·`apply`, 입력 환경변수
- [OpenBao 통합 구조 (`openbao_integration.md`)](openbao_integration.md) — 네임스페이스·마운트, 읽기 지점, 작업 계열별 AppRole과 정책, 필수 문서 누락 규칙
- [OpenBao 스키마·정책·역할 계약 (`openbao_contract.md`)](openbao_contract.md) — 다른 저장소 역할 선언·스키마 사본 대조 규칙과 갱신 규칙
- [OpenBao 저장 구조와 접근 정책 ADR-0014](adr/0014-openbao-storage-structure-and-access-policy.md)
- [OpenBao 거버넌스 분리 ADR-0001](adr/0001-openbao-governance-repository.md)
- [OpenBao 운영 런북](runbooks/openbao-operations.md) — secret_id 발급·교체·만료 대응, 정책 적용, 운영자 추가, 비상용 admin
- [OpenBao 구조 일괄 전환 런북](runbooks/openbao-cutover.md) — 저장 구조 전환 절차, 되돌리기, 옛 구조 삭제
- [OpenBao 거버넌스 저장소 전환 런북](runbooks/openbao-repository-cutover.md) — Semaphore 템플릿 전환·병행 대조·다른 저장소 정리·infra-automation 원본 삭제
- [Semaphore 설정](semaphore-setup.md) — Periodic Check 템플릿과 `periodic_check` Environment
