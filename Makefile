.PHONY: run test benchmark

run:
	PYTHONPATH=src python -m bondiq.cli

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

benchmark:
	PYTHONPATH=src python benchmarks/benchmark.py
