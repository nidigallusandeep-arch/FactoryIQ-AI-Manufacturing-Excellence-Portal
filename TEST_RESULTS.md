# Validation performed

Tested on Python 3.12 in the development environment, with Streamlit 1.69.0, Pandas 2.2.3, LangChain Core 1.9.6 and LangChain Groq 1.2.1.

- 7 unit tests passed (record consistency, read-only SQL constraints, scoped records, retrieval, offline templates, routing and mocked LLM).
- Streamlit AppTest rendered the Overview and all eight other navigation pages without application exceptions.
- Offline SQL answered the internal project count (18).
- Offline PDF search retrieved the warranty document.
- Switching to customer preview cleared history and returned the scoped project count (6).
- Rendered all 12 single-page PDFs for layout inspection.

Not tested: a real Groq API response, the optional Hugging Face model download/FAISS index, macOS installation or a deployed cloud app. The Groq integration was tested with mock responses only; users must supply their own API key and available model.

Re-run:
```bash
python -m unittest discover -s tests -v
python tests/smoke_app.py
```
