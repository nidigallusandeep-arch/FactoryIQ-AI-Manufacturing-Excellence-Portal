# FactoryIQ AI - Manufacturing Excellence Portal

**Developed by Nidigallu Sandeep | Exam prototype**

FactoryIQ brings program tracking, manufacturing analytics, quality, supply chain, after-sales and a document assistant into one Streamlit portal. All included records and policies are deliberately fictional. They do not represent Nexgile or any real company. The data snapshot date is 22 December 2026. No live factory connections are required.

## 1. Run on your Mac (VS Code + Terminal)

1. Extract the ZIP, then open its `FactoryIQ_AI` folder in VS Code. Open **Terminal > New Terminal**.
2. Use Python 3.11 or 3.12 for broad package compatibility. Verify `python3 --version`.
3. In the project folder:

```bash
python3 -m venv myenv
source myenv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in Terminal (usually http://localhost:8501). Press Ctrl+C in Terminal to stop. On future runs, only activate the environment and run Streamlit.

**You can explore the entire dashboard and offline AI Assistant without an API key.** Select **Keyword (offline)**, leave Groq disabled and choose Auto, Documents or Records / SQL. Offline mode is not LLM generation: it uses TF-IDF document retrieval and a limited set of SQL templates.

### Enable the LLM (Groq + LangChain)

1. Create a Groq API key in your own Groq account: https://console.groq.com/keys
2. Copy the example and edit the new `.env` file with VS Code:

```bash
cp .env.example .env
```

```env
GROQ_API_KEY=your_actual_key
GROQ_MODEL=llama-3.1-8b-instant
```

The model ID is a configurable example, not a guarantee of availability. If rejected, select a chat model currently enabled in your Groq account. Never share your key or commit .env to GitHub. Restart Streamlit after editing .env, then open AI Assistant and check **Enable Groq LLM**. Internet and valid API credentials are required. Questions, retrieved passages and/or scoped SQL results are sent to Groq. Do not enter confidential production data.

### Optional semantic RAG (Hugging Face + FAISS)

```bash
python -m pip install -r requirements-semantic.txt
```

Restart Streamlit and select **Semantic (HF + FAISS)** under AI Assistant. The first document question downloads all-MiniLM-L6-v2 and builds a local in-memory FAISS index; this can take a few minutes and requires internet and compatible local wheels. Later questions reuse the cached index. If installation or download fails, switch back to Keyword (offline). Groq and semantic retrieval can be enabled independently.

## 2. Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit portal]
    UI --> R[Auto route or explicit selection]
    R --> D[Document questions]
    R --> S[Record questions]
    D --> P[PDF loader and chunking]
    P --> V[TF-IDF or Hugging Face + FAISS]
    V --> C[Retrieved passages and source labels]
    S --> Q[Offline template or Groq SQL generation]
    Q --> B[Scoped in-memory SQLite with read-only guard]
    B --> T[Query result rows]
    C --> L[Groq LLM when enabled]
    T --> L
    L --> A[Answer, source labels or SQL and result table]
    C --> O[Offline passages]
    T --> O2[Offline result table]
```

- **Documents:** PDF text extraction, chunking, retrieval, contextual prompt, generated answer with source references when Groq is enabled.
- **Records:** role-scoped CSV snapshot is loaded into SQLite. Groq can generate a single SQL statement; the app rejects non-SELECT queries, dangerous SQL operations and unknown functions. It displays SQL and result rows for verification. Without Groq, common questions match predefined queries.
- **Dashboard:** Pandas aggregates the same dataset used by SQL. Totals and percentages are calculated rather than hardcoded.

## 3. Modules

| Screen | Implemented |
|---|---|
| Overview | Project health, output vs plan, yield proxy, open quality events, low-stock lots, service KPIs and rule-based alerts |
| Program Tracking | Portfolio, stages, owners, health, milestones, dependencies, overdue flags, work orders, BOM/ECO/test artifact metadata |
| Production | Site filter, output, plan attainment, yield proxy, capacity, defect counts, shift/work-order records |
| Quality & Compliance | Inspection methods and defect mode chart, NCR/CAPA status, certification expiry dates |
| Supply Chain | Inventory, stock allocations, minimum thresholds, PO tracking, suppliers, shipment exceptions, part lifecycle |
| After-Sales | RMA, warranty status, repair history summaries, resolution days, spare stock |
| Documents | 12 synthetic PDF knowledge documents, searchable names, PDF downloads, engineering metadata |
| Risk & Reports | Transparent rule flags, CSV downloads, scoped multi-report ZIP export |
| AI Assistant | Auto/manual routing, keyword or semantic retrieval, optional Groq, source labels, generated SQL and result table |

Role previews select internal operations or a particular customer. Customer scope filters projects and linked records, excludes global supplier and certification records, and resets conversation history on scope change. The selector is **not secure authentication**.

## 4. Dataset dictionary

| CSV | Keys and contents |
|---|---|
| projects | project_id, customer, site, stage, status, planned and actual dates |
| milestones | milestone_id, project_id, planned date, actual date, dependency |
| work_orders | work_order_id, project_id, site, machine, shift, target, output, WIP, cycle |
| production | record_id, work_order_id, project_id; target, output, defects, rework, capacity |
| inspections | inspection_id, work_order_id, project_id; AOI/X-ray/visual; defect counts |
| quality_events | ncr_id, capa_id, inspection_id, project_id; severity, status, RCA |
| certifications | cert_id, site, standard, issue, expiry, renewal status |
| suppliers | supplier_id; delivery lead time and scorecard |
| inventory | lot_id, part_id, project_id; stock, allocated, available, min/max, lifecycle |
| purchase_orders | po_id, supplier_id, project_id; ordered/received, due date, status |
| shipments | shipment_id, project_id, po_id; ETA, exception, sample tracking code |
| service_cases | case_id, project_id, customer, warranty, repair status, target, resolution |
| artifacts | artifact_id, project_id; type, revision and release status |

The 12 PDFs cover portal roles, program tracking, production, quality, NCR/CAPA, certification, suppliers, inventory/EOL, logistics, service/warranty, engineering document control, and integrations. They are generated reference material, not authentic policies or certificates. The data generator is included; use `python generate_demo_data.py` to regenerate the synthetic snapshot (overwrites its CSV/PDF files).

## 5. Exam demonstration (5 minutes)

1. Open Overview and explain plan attainment/weighted yield.
2. Go to Program Tracking and review delayed projects and blocked milestones.
3. Open Supply Chain and select Low stock only.
4. Open AI Assistant, select Documents, enable Groq if configured and ask: **What is the warranty period?** Show retrieved PDF source. Illustrative answer: 12 months, subject to contract/eligibility.
5. Select Records / SQL and ask **How many projects are there?** In internal preview the answer is 18. Show SQL and result.
6. Ask **Which projects are delayed?** or **Which machine has the highest defects?** Show the evidence.
7. Change to Customer preview and run the same project count. It should be 6 for any of the three sample customers.
8. Export a CSV report and explain that data are fictional.

More questions: What is NCR and CAPA? What is EOL? Which lots have low stock? Show defect modes. What is today's production output? Which shipments have an exception? What is yield by site? Show open RMA cases.

## 6. Project structure

```
FactoryIQ_AI/
  app.py                     Streamlit app
  assistant.py               Auto routing
  database.py                Scoped SQLite, CSV loading
  rag_pipeline.py             PDF retrieval
  sql_pipeline.py             SQL generation and offline templates
  llm.py                      Groq integration
  generate_demo_data.py       Reproducible synthetic data
  documents/                  12 PDFs
  datasets/                   13 CSVs
  tests/test_factoryiq.py      Unit tests
  requirements.txt            Core install
  requirements-semantic.txt   Optional semantic retrieval
  .env.example                API configuration template
  .gitignore
  .streamlit/config.toml
  EXAM_GUIDE.md
```

## 7. Tests

Inside the activated environment:

```bash
python -m unittest discover -s tests -v
```

Tests address CSV consistency, scope, SQL guards, offline retrieval and SQL, routing, and mock LLM integration. Mock tests do not call Groq. Try real LLM questions yourself with your own key before the examination. Real Groq output can be inaccurate, and retrieval may miss relevant information.

## 8. Deployment (optional)

For an online demo, create your own GitHub repository, commit project files (not .env or virtual environment), push, and deploy this repository through Streamlit Community Cloud using app.py as the entry point. Set GROQ_API_KEY and GROQ_MODEL as app secrets in the deployment settings. Enable semantic mode only if the deployment installs the optional dependencies. Do not make this fictional demo available as a real company system.

## 9. Prototype boundary

Not implemented: authenticated access or enterprise permissions, real-time ERP/MES/PLM/QMS/WMS connections, write-back workflows, full Gantt/critical-path computation, CAD viewing, live courier tracking, real certification evidence, validated SPC/Cp/Cpk, actual predictive ML, uploads/approval queues, scheduled notification delivery, or scheduled/shareable exports. Risk flags are simple conditions. CSV downloads and demo role filtering are implemented; Excel/PDF operational reports and live collaboration are future work. SQLite is rebuilt in memory from the CSVs for each query; no persistent transactional database is included. Use generated SQL and sources to check answers, and never use this demo for safety-critical manufacturing decisions.
