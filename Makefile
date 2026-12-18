.PHONY: help check secrets infra-details lint typecheck contract test

help:
	@echo "make check         - 시크릿·인프라 상세·ruff·mypy·계약·pytest 전체 검사"
	@echo "make secrets       - 전체 시크릿 검사"
	@echo "make infra-details - 공개 저장소 인프라 상세 검사"
	@echo "make lint          - ruff 검사"
	@echo "make typecheck     - mypy"
	@echo "make contract      - OpenBao 계약 manifest 검사"
	@echo "make test          - pytest"

check: secrets infra-details lint typecheck contract test

secrets:
	bash scripts/secret-scan.sh --all

infra-details:
	python3 scripts/check_infra_details.py --all

lint:
	ruff check scripts tests

typecheck:
	mypy

contract:
	python3 scripts/openbao_contract.py check

test:
	pytest -q
