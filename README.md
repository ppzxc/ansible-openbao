# ansible-openbao

OpenBao 저장소 거버넌스와 정기 점검의 기준 원본 저장소다. `schemas/openbao/`와 `openbao/`가 스키마, 정책, AppRole 선언의 기준 원본이다. `infra-automation` 커밋 `d0a9088e739f959d867f15377521bd55a7a8410e`에서 옮겼다. 배경은 [ADR-0001](docs/adr/0001-openbao-governance-repository.md)에 있다.

## 실행

```sh
make check
```

도구 사용법은 각 스크립트의 `--help`와 문서 문자열을 본다. 결정 기록은 [docs/adr/](docs/adr/)에 있다.
