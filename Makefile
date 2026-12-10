.PHONY: install build offline validate test clean

install:
	pip install -r requirements.txt

build:
	python -m src.main --config config/channels.yaml --out playlist/

offline:
	python -m src.main --offline --out playlist/

validate:
	python scripts/validate_streams.py --playlist playlist/italy.m3u --xmltv playlist/italy.xmltv.xml

test:
	python scripts/test_local.py
	python -m pytest -q

clean:
	rm -rf playlist/*.tmp __pycache__ .pytest_cache
