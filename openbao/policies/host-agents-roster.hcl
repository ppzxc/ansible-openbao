# Host Agents(host_agents_v2, backup_maintenance) 대상 해석: Asset 이름 목록(list) 한 경로만 연다. Asset 문서 읽기는 asset-agents가 이미 준다.
# 목록에는 문서 이름만 보이고 값은 열리지 않는다. LIST 요청의 ACL 경로는 끝에 /가 붙어 정책 경로도 /로 끝난다.
path "inventory/metadata/assets/" {
  capabilities = ["list"]
}
