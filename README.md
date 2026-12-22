# 🏭 FactoryIQ AI – Manufacturing Excellence Portal

An LLM-powered manufacturing analytics and knowledge assistant built using **Generative AI, Retrieval-Augmented Generation (RAG), SQL, LangChain, and Streamlit**.

## 🚀 Live Demo

**[Launch FactoryIQ AI – Live Streamlit Application](YOUR_STREAMLIT_APP_URL)**

Explore manufacturing dashboards, project tracking, production analytics, inventory management, quality control, supply chain visibility, and the AI-powered knowledge assistant.

---

## 📌 Project Overview

FactoryIQ AI is a Generative AI-based manufacturing excellence portal that centralizes manufacturing operations and knowledge in a single application.

It combines **Retrieval-Augmented Generation (RAG)** for document-based question answering with **SQL** for structured manufacturing data analysis.

When configured, a Large Language Model (LLM) generates user-friendly responses grounded in retrieved documents and database results.

## 🎯 Problem Statement

Manufacturing companies often maintain operational information across multiple systems, spreadsheets, and documents.

Employees spend significant time manually searching for information, analyzing records, tracking production, and preparing reports.

FactoryIQ AI addresses these challenges by providing a centralized intelligent portal that simplifies information access, supports operational analysis, and reduces repetitive manual work.

## ✨ Key Features

| Module | Capabilities |
|---|---|
| Manufacturing Overview | Project health, production output, yield indicators, quality events, and inventory KPIs |
| Program Tracking | Project statuses, milestones, work orders, and engineering artifacts |
| Production | Site-wise production performance, output targets, capacity utilization, and machine defects |
| Quality & Compliance | Inspection records, NCR/CAPA tracking, defect trends, and certification expiry |
| Supply Chain | Inventory availability, low-stock alerts, suppliers, purchase orders, and shipment exceptions |
| After-Sales | RMA cases, repair status, warranty indicators, and spare-part availability |
| Documents | Manufacturing knowledge library with searchable PDF documents |
| Risk & Reports | Rule-based risk indicators and downloadable CSV reports |
| AI Assistant | Document Q&A, SQL queries, source references, and optional Groq-powered answers |

## 🧠 System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Portal]
    B --> C{Question Router}

    C -->|Document Question| D[PDF Knowledge Base]
    D --> E[Text Extraction and Chunking]
    E --> F[TF-IDF / Hugging Face Embeddings]
    F --> G[FAISS Vector Search]

    C -->|Data Question| H[SQL Query Generation]
    H --> I[Read-only SQLite Database]
    I --> J[Query Results]

    G --> K[Groq LLM]
    J --> K

    G --> L[Offline Retrieval]
    J --> M[Offline SQL Results]

    K --> N[Evidence-Based Answer]
    L --> N
    M --> N
```

## ⚙️ How It Works

1. **Data Preparation:** Manufacturing information is stored in synthetic CSV datasets and PDF knowledge documents.
2. **Document Processing:** PDF documents are extracted and divided into smaller text chunks.
3. **Document Retrieval:** TF-IDF supports offline keyword retrieval, while optional Hugging Face embeddings and FAISS enable semantic search.
4. **Query Routing:** The AI assistant identifies whether a question requires document retrieval or structured SQL analysis.
5. **SQL Analytics:** CSV datasets are loaded into SQLite, and read-only SQL queries retrieve relevant manufacturing information.
6. **LLM Integration:** LangChain connects retrieved evidence with the Groq LLM to generate contextual answers.
7. **Response Generation:** Streamlit displays answers, source references, SQL results, dashboards, and downloadable reports.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web application |
| Generative AI | Intelligent question answering |
| RAG | Document-based knowledge retrieval |
| LangChain | LLM integration and text processing |
| Groq API | LLM-powered responses |
| Hugging Face | Semantic text embeddings |
| FAISS | Vector similarity search |
| SQLite | Structured database queries |
| Pandas | Data processing and analysis |
| Scikit-learn | TF-IDF document retrieval |
| PyPDF | PDF text extraction |

## 📂 Dataset Information

The project includes:

- **13 synthetic CSV datasets**
- **543 sample records**
- **12 fictional PDF knowledge documents**

The datasets cover:

- Project management
- Work orders
- Production operations
- Quality management
- Inventory management
- Suppliers and procurement
- Logistics and shipments
- After-sales service
- Manufacturing policies

**Note:** All datasets and policies are fictional and intended for educational and demonstration purposes only.

## 📁 Project Structure

```text
FactoryIQ_AI/
│
├── app.py
├── assistant.py
├── database.py
├── rag_pipeline.py
├── sql_pipeline.py
├── llm.py
├── generate_demo_data.py
│
├── datasets/
├── documents/
├── tests/
│
├── .streamlit/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-semantic.txt
└── README.md
```

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nidigallusandeep-arch/FactoryIQ-AI-Manufacturing-Excellence-Portal.git

cd FactoryIQ-AI-Manufacturing-Excellence-Portal
```

### 2. Create a Virtual Environment

Python 3.11 or 3.12 is recommended.

```bash
python3 -m venv myenv
```

Activate the environment:

**macOS/Linux**

```bash
source myenv/bin/activate
```

**Windows**

```bash
myenv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Groq API (Optional)

Create your API key using the [Groq Console](https://console.groq.com/).

Create a `.env` file:

```bash
cp .env.example .env
```

Add your API credentials:

```env
GROQ_API_KEY=your_actual_groq_api_key
GROQ_MODEL=llama-3.1-8b-instant
```

Use a model ID currently supported by your Groq account.

**Important:** Never upload your `.env` file or API key to GitHub.

### 5. Install Optional Semantic Retrieval Dependencies

```bash
python -m pip install -r requirements-semantic.txt
```

### 6. Run the Application

```bash
python -m streamlit run app.py
```

Open the local application:

```text
http://localhost:8501
```

## 💬 Sample Questions for AI Assistant

Try asking:

- How many projects are there?
- Which projects are delayed?
- Which milestones are overdue?
- Which machine has the highest defects?
- What is today's production output?
- Which inventory lots have low stock?
- What is NCR and CAPA?
- What is the warranty period?
- Which shipments have delivery exceptions?

## 🧪 Testing

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

Run the Streamlit smoke test:

```bash
python tests/smoke_app.py
```

The original local prototype passed seven core unit tests and a Streamlit smoke test covering all nine screens.

Groq integration was tested with mock responses. Live API integration and optional semantic retrieval require separate verification with valid credentials and installed dependencies.

## ☁️ Deployment

The application is designed for deployment using **Streamlit Community Cloud**.

Deployment steps:

1. Push the project to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub repository.
4. Select `app.py` as the main application file.
5. Add `GROQ_API_KEY` and `GROQ_MODEL` under Streamlit Secrets.
6. Deploy the application.

If semantic retrieval is required, ensure the optional dependencies are included in the deployment requirements.

## ⚠️ Limitations

- Uses synthetic manufacturing data instead of real-time factory connections.
- Role previews do not implement secure authentication.
- Risk alerts are rule-based rather than trained predictive models.
- LLM-generated answers may contain inaccuracies and should be verified against source documents.
- ERP, MES, PLM, QMS, and logistics integrations are not implemented.

## 🔮 Future Enhancements

- Real-time ERP, MES, and QMS integrations.
- Secure authentication and role-based access control.
- Machine learning for defect prediction and delivery-delay risk.
- Automated alerts and scheduled reports.
- Advanced RAG evaluation and optimization.
- Multilingual manufacturing knowledge assistant.
- Real-time manufacturing data visualization.

## 👨‍💻 Developer

**Nidigallu Sandeep**

- GitHub: [nidigallusandeep-arch](https://github.com/nidigallusandeep-arch)
- LinkedIn: [sandeepnidagallu](https://www.linkedin.com/in/sandeepnidagallu/)

---

## ⭐ Project Highlights

- Generative AI and LLM integration
- Retrieval-Augmented Generation (RAG)
- SQL-based manufacturing analytics
- Document-based question answering
- Interactive Streamlit dashboards
- Evidence-based AI responses

**FactoryIQ AI** is an educational prototype demonstrating how Generative AI, RAG, SQL, and manufacturing analytics can work together to build an intelligent manufacturing excellence portal.

If you find this project interesting, consider giving the repository a ⭐ on GitHub!
