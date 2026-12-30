.PHONY: install index ask eval test app

install:
	pip install -r requirements.txt

index:
	PYTHONPATH=src python -m agri_rag.cli build-index

ask:
	PYTHONPATH=src python -m agri_rag.cli ask "$(q)"

eval:
	PYTHONPATH=src python -m agri_rag.cli eval

test:
	PYTHONPATH=src python -m pytest -q

app:
	PYTHONPATH=src streamlit run app.py
