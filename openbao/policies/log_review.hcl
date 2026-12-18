path "inventory/data/*" { capabilities = ["read", "list"] }
path "inventory/metadata/*" { capabilities = ["list"] }
path "secrets/data/*" { capabilities = ["read"] }
path "secrets/metadata/*" { capabilities = ["list"] }
