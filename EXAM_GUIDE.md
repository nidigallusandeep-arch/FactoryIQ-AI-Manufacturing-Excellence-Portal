# FactoryIQ - Viva preparation

## 60-second project introduction

My project is FactoryIQ AI, a Manufacturing Excellence Portal using LLM and RAG.
It provides program tracking, production, quality, supply chain, after-sales service and document knowledge in one application.
I use PDF documents for company process knowledge and CSV records for manufacturing data.
RAG retrieves relevant document passages and uses the LLM to generate an answer with sources.
For structured questions, I use a read-only SQLite query and explain the returned data using the LLM.
Streamlit provides the dashboard, role previews and chatbot. My exam prototype uses synthetic data, so it does not depend on proprietary company records.

## Important viva questions

1. **Why RAG?** RAG retrieves relevant information from documents before generation. This reduces unsupported answers and gives evidence, but does not guarantee correctness.
2. **Why SQL?** SQL calculates exact counts, totals, filters and joins on structured data without asking the model to guess.
3. **What is an embedding?** A numerical representation of text. Similar text generally has similar vectors.
4. **Why FAISS?** FAISS supports efficient similarity search over embedding vectors. It is optional in this prototype; offline keyword retrieval uses TF-IDF.
5. **Why LangChain?** It connects the LLM, message prompts, text splitting and optional vector-store components.
6. **Why Groq?** Groq provides an API for inference using supported language models. The model identifier is configurable.
7. **How is SQL protected?** The app creates a role-scoped database, allows a single SELECT/CTE, uses SQLite query-only mode, a restrictive authorizer, a timeout and row limit.
8. **What is role-based access?** Limiting information based on a user's assigned role. This demo filters data by selected customer but does not authenticate users.
9. **What is yield?** In this demo, the percentage of produced units not marked defective. It is a proxy, not a validated first-pass yield measurement.
10. **What is an NCR?** A nonconformance record that documents a quality issue.
11. **What is CAPA?** Corrective and preventive action for identifying and addressing quality issues.
12. **What is RMA?** Return Material Authorization.
13. **What is EOL?** End of Life, referring to a component lifecycle status.
14. **What are your limitations?** Fictional data, no real-time factory connection, no real authentication, and possible LLM errors.
15. **Future enhancements?** Secure SSO and granular permissions, real ERP/MES/QMS integrations, validated predictive risk models, full collaboration and reporting workflows.

## Quick run

```bash
source myenv/bin/activate
python -m streamlit run app.py
```

Do not show your API key during screen sharing. Leave Groq disabled to demonstrate offline mode if the API or internet is unavailable.
