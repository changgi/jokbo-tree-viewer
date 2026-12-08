PY ?= python3

.PHONY: data test e2e pii audit check serve shots og clean

data:
	$(PY) scripts/build_data.py

test:
	$(PY) -m pytest

e2e:
	$(PY) scripts/e2e_check.py

pii:
	$(PY) scripts/pii_scan.py

audit:
	bash scripts/audit_local.sh 8131 reports/d17 --fail-on-gate

check: data test pii
	$(PY) harness/check.py

serve:
	$(PY) -m http.server 8080

shots:
	$(PY) scripts/shoot_full.py snapshots

og:
	$(PY) scripts/make_og.py

clean:
	rm -rf __pycache__ .pytest_cache jokbo/__pycache__ tests/__pycache__ reports
