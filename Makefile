.PHONY: install test benchmark serve

install:
	python -m pip install -e . --no-build-isolation --no-deps

test:
	pytest -v

benchmark:
	python benchmarks/run_benchmarks.py

serve:
	uvicorn product_pulse.main:app --host 127.0.0.1 --port 8021 --reload
