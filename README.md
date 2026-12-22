
# 🏭 FactoryIQ AI – Manufacturing Excellence Portal

An AI-powered Manufacturing Excellence Portal using Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), and SQL.

## 🚀 Live Demo

[Launch FactoryIQ AI – Live Streamlit Application](https://factoryiq-ai-manufacturing-excellence-app-6vrwvdzr3z4kqtp8czsn.streamlit.app/)

## 📌 Overview

FactoryIQ AI is a Generative AI-based application designed to help manufacturing companies access and analyze production, quality, inventory, project tracking, supply chain, and after-sales information through a centralized platform.

The application combines LLMs, RAG, and SQL to provide intelligent question answering, interactive dashboards, document retrieval, and manufacturing analytics.

## 🎯 Problem Statement

Manufacturing companies often face difficulties in managing information stored across multiple systems and documents.

Manual information retrieval and data analysis can be time-consuming and lead to inefficient decision-making.

FactoryIQ AI addresses these challenges by providing an AI-powered platform that simplifies information retrieval, manufacturing analytics, and decision-making.

## ✨ Key Features

- Manufacturing analytics dashboard
- Project tracking and milestone monitoring
- Production performance analysis
- Quality management and compliance tracking
- Inventory and supply chain management
- After-sales service and warranty tracking
- AI-powered document question answering
- Natural language to SQL query generation using an LLM
- Customer-specific demo views
- Rule-based risk indicators
- CSV report generation
- Offline document retrieval

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application Development |
| Streamlit | User Interface |
| LangChain | LLM Integration |
| Groq API | LLM Response Generation |
| RAG | Document-based Question Answering |
| Hugging Face | Optional Text Embeddings |
| FAISS | Optional Vector Search |
| SQLite | Database Management |
| Pandas | Data Analysis |
| Scikit-learn | Keyword Retrieval |
| PyPDF | Document Extraction |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Question] --> B[Streamlit Interface]
    B --> C{Query Router}
    C --> D[RAG Pipeline]
    C --> E[SQL Pipeline]
    D --> F[PDF Documents]
    F --> G[Document Retrieval]
    E --> H[SQLite Database]
    H --> I[Query Results]
    G --> J[Large Language Model]
    I --> J
    J --> K[Final Answer with Evidence]
```

## ⚙️ How It Works

1. The user enters a question through the Streamlit interface.
2. The system identifies whether the question requires document retrieval or structured data.
3. RAG retrieves relevant information from PDF documents.
4. SQL retrieves relevant manufacturing records from SQLite.
5. When enabled, the LLM processes the retrieved information and generates a response.
6. The application displays answers with document sources or SQL query results.

## 📊 Dataset

The project includes synthetic manufacturing data:

- 13 CSV datasets
- 543 sample records
- 12 PDF knowledge documents

The datasets cover production, projects, quality, inventory, suppliers, shipments, and customer service.

## 📂 Project Structure

```text
FactoryIQ_AI/
├── app.py
├── assistant.py
├── database.py
├── rag_pipeline.py
├── sql_pipeline.py
├── llm.py
├── generate_demo_data.py
├── datasets/
├── documents/
├── tests/
├── requirements.txt
├── requirements-semantic.txt
├── .env.example
├── .gitignore
└── README.md
```

## 💻 Installation and Setup

### Clone the Repository

```bash
git clone https://github.com/nidigallusandeep-arch/FactoryIQ-AI-Manufacturing-Excellence-Portal.git

cd FactoryIQ-AI-Manufacturing-Excellence-Portal
```

### Create Virtual Environment

```bash
python3 -m venv myenv
source myenv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Groq API Key

Create a `.env` file and add your API key.

```env
GROQ_API_KEY=your_api_key
```

Never upload your actual API key to GitHub.

### Run the Application

```bash
python -m streamlit run app.py
```

## 💬 Sample Questions

- Which projects are delayed?
- How many projects are there?
- Which machine has the highest defects?
- Which lots have low stock?
- What is the warranty period?
- What is NCR and CAPA?
- Which milestones are overdue?
- What is today's production output?

## ✅ Benefits

- Simplifies manufacturing information retrieval.
- Reduces manual analysis.
- Provides centralized operational visibility.
- Supports data-driven decision-making.
- Improves access to manufacturing knowledge.

## ⚠️ Limitations

- Currently uses synthetic manufacturing data.
- Real-time enterprise integrations are not implemented.
- LLM responses may require verification.
- Customer role previews are not secure authentication.

## 🔮 Future Enhancements

- Real-time ERP and MES integration
- Machine learning-based defect prediction
- Secure role-based authentication
- Automated notifications
- Advanced production forecasting
- Multilingual AI assistant

## 👨‍💻 Developer

**Nidigallu Sandeep**

AI/ML | Data Science | Generative AI | LLM | RAG

---

Built using Python, Generative AI, RAG, SQL, and Streamlit.

