# AGENTS.md

OpenBao 저장소 거버넌스·도구·정기 점검 저장소. 먼저 [GLOSSARY.md](GLOSSARY.md), [CONTEXT.md](CONTEXT.md), `docs/adr/`를 읽는다. 구조와 도구 사용법은 [README.md](README.md), 문서 색인은 [docs/INDEX.md](docs/INDEX.md)에 있다.

## 규칙

- **기준 원본은 이 저장소다.** `schemas/openbao/`와 `openbao/`(정책·AppRole 선언)을 먼저 고치고 다른 저장소의 사본·계약은 `contracts/openbao_roles.yml`과 같은 변경에서 맞춘다.
- **동작·출력 유지**: 출력은 `문서 경로<TAB>JSON 포인터<TAB>규칙 이름`뿐이고 값은 어디에도 내지 않는다. 종료 코드는 도구별 문서에 고정한다(대부분 0 정상·1 위반/실패·2 설정/사용법 오류, plan은 2=차이 있음).
- **비밀 값 비노출**: 인증·비밀은 환경 변수와 getpass로만 받는다. 비밀 값을 파일·명령행 인자·로그·알림·fixture·이슈에 남기지 않는다.
- **공개 저장소**: 가명만 쓴다(RFC 5737 IP, `example.com`, `ns0001`). 실제 주소·계정·토큰·운영 점검 결과·장비/호스트 이름 금지. `scripts/check_infra_details.py --all`과 `scripts/secret-scan.sh --all`를 통과시킨다.
- **테스트 먼저/경계 테스트**: 가짜 OpenBao(`tests/openbao_fake.py`)·가짜 Semaphore·가짜 알림 수신기로 실패 경로를 검증한다. 정책·스키마 계약은 정적 파일 검사로 검증한다.
- **품질 게이트**: `ruff check scripts tests`, `mypy`, `python3 scripts/openbao_contract.py check`, `pytest -q`를 통과해야 한다. `make check`로 한 번에 돌린다. `--no-verify` 금지.
- **임시 도구**: `scripts/openbao_migrate.py`와 `tests/test_openbao_migrate.py`는 옛 구조 삭제가 끝나면 삭제한다.
- **사람 작업**: Semaphore 템플릿 전환·병행 대조·`infra-automation` 원본 삭제는 자동화가 아니라 [openbao-repository-cutover 런북](docs/runbooks/openbao-repository-cutover.md)을 사람이 수행한다.

## 명령

```sh
make check                                           # 전체 품질 게이트
pytest -q                                            # 전체 테스트
python3 scripts/openbao_contract.py check            # 계약 manifest 검사
python3 scripts/openbao_contract.py verify-role --role <역할> --vars <vars/main.yml>
python3 scripts/openbao_contract.py verify-schema-copy --repository <repo> --dir <schemas/openbao>
```
