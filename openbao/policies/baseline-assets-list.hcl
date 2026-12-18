# ansible-baseline 대상 선택: baseline.enabled 호스트를 찾으려고 Asset 문서 이름 목록만 읽는다. 문서 내용은 읽지 못한다(connect 정책이 읽는다).
# KV v2의 list 요청 경로는 끝에 /가 붙는다.
path "inventory/metadata/assets/" {
  capabilities = ["list"]
}
