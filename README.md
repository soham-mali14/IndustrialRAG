# 🏭 IndustrialRAG
## AI-Powered Industrial Intelligence Copilot

IndustrialRAG is an AI-powered industrial intelligence and decision-support system that combines **Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), industrial documentation, machine monitoring, and predictive maintenance**.

The system helps users retrieve technical information from industrial manuals, understand machine operating conditions, monitor equipment health, identify anomalies, and obtain AI-assisted maintenance recommendations.

It integrates document-based knowledge with machine-specific operational data to provide contextual and source-grounded responses.

**GitHub Repository:** https://github.com/soham-mali14/IndustrialRAG

---

## 🚀 Key Features

### 1. Intelligent RAG System
- Upload and process industrial technical documents.
- Generate embeddings using Sentence Transformers.
- Store and retrieve document vectors using FAISS.
- Retrieve relevant technical information from industrial manuals.
- Generate contextual answers using LLM integration.
- Display source citations for retrieved information.

### 2. LLM Integration
- Ollama integration for local LLM inference.
- Configurable LLM provider and model.
- Mock LLM support for automated testing.
- Context-aware answer generation.
- Reliability and error-handling mechanisms.

### 3. Industrial Machine Management
- Machine registration and identification.
- Machine-specific document retrieval.
- Machine-aware operational context.
- Machine isolation to prevent cross-machine information leakage.

### 4. Machine Health Monitoring
- Sensor-data monitoring.
- Machine health scoring.
- Health-status classification.
- Anomaly detection and alert generation.
- Multi-machine health comparison.

### 5. Predictive Maintenance
- Maintenance history management.
- Maintenance priority assessment.
- Predictive maintenance analytics.
- AI-assisted maintenance recommendations.
- Operational context-based decision support.

### 6. IoT and Sensor Integration
- Sensor data simulation.
- MQTT communication integration.
- Industrial operational data collection.
- Machine parameter monitoring.

### 7. Interactive Dashboard
- Streamlit-based user interface.
- Machine health monitoring.
- Multi-machine comparison.
- Operational database context.
- RAG responses with source citations.
- Maintenance and anomaly information.

### 8. Conversation Memory
- Conversation history management.
- Context-aware interactions.
- Machine-specific query handling.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Dashboard | Streamlit |
| Database | SQLite |
| ORM | SQLAlchemy |
| Vector Database | FAISS |
| Embeddings | Sentence Transformers |
| AI / LLM | Ollama |
| Machine Learning | scikit-learn |
| Communication | MQTT |
| Testing | Pytest |
| Data Processing | Python |

---

## 🏗️ System Architecture

The application follows a modular architecture that combines document retrieval, operational database information, and LLM-based answer generation.

```text
              User Query
                  |
                  v
          Streamlit Dashboard
                  |
                  v
           RAG Pipeline
                  |
          +-------+-------+
          |               |
          v               v
     FAISS Search    Operational Context
          |               |
          v               v
   Industrial Docs    SQLite Database
          |               |
          +-------+-------+
                  |
                  v
           Context Builder
                  |
                  v
             LLM Engine
                  |
                  v
        Generated Response
                  |
          +-------+-------+
          |               |
          v               v
      AI Answer       Source Citations
```

Additional modules support sensor simulation, MQTT communication, anomaly detection, predictive maintenance, machine health monitoring, and recommendations.

---

## 📊 Implementation Status

The project has progressed through its planned development phases, including the implementation of the core RAG pipeline and industrial intelligence modules.

| Development Area | Status |
|---|---|
| Project Setup | Completed |
| Database Management | Completed |
| Document Processing | Completed |
| Embeddings and FAISS | Completed |
| RAG Pipeline | Completed |
| LLM Integration | Completed |
| Source Citations | Completed |
| Industrial Error-Code System | Completed |
| Machine Management | Completed |
| Maintenance Management | Completed |
| Sensor Simulation | Implemented |
| MQTT Integration | Implemented |
| Anomaly Detection | Implemented |
| Predictive Maintenance | Implemented |
| AI Recommendation Engine | Implemented |
| Conversation Memory | Implemented |
| Streamlit Dashboard | Implemented |
| System Integration | Implemented |
| Automated Testing | Passed |
| Documentation and Verification | Completed |

For detailed implementation information, see:

- `IMPLEMENTATION_STATUS.md`
- `PHASES_11_TO_22.md`
- `PHASE_5.md` through `PHASE_8.md`

---

## 🧪 Testing Results

The complete automated test suite was executed successfully.

| Metric | Result |
|---|---:|
| Total Tests Passed | 104 |
| Failed Tests | 0 |
| Execution Time | 11.65 seconds |
| Testing Framework | Pytest |

Run the complete test suite:

```bash
pytest -q
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Ollama
- Windows, Linux, or macOS

### Step 1: Clone the Repository

```bash
git clone https://github.com/soham-mali14/IndustrialRAG.git
cd IndustrialRAG
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create your local `.env` file using the example:

```powershell
Copy-Item .env.example .env
```

Default Ollama configuration:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT=120

MQTT_HOST=localhost
MQTT_PORT=1883
```

### Step 5: Configure Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2
```

Make sure the Ollama service is running before using the LLM functionality.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The Streamlit application will open in your browser.

### Step 7: Run Tests

```bash
pytest -q
```

---

## 📁 Project Structure

```text
IndustrialRAG/
│
├── analytics/
│   ├── anomaly_detection.py
│   └── predictive_maintenance.py
│
├── config/
├── data/
│   ├── demo/
│   ├── documents/
│   └── faiss/
│
├── database/
│   ├── db.py
│   ├── models.py
│   └── repository.py
│
├── industrial/
├── integrations/
│   └── mqtt_client.py
│
├── ml/
├── rag/
│   ├── embeddings.py
│   ├── generator.py
│   ├── indexer.py
│   ├── pipeline.py
│   ├── retriever.py
│   └── vector_store.py
│
├── sensors/
│   └── simulator.py
│
├── services/
│   ├── conversation_memory.py
│   ├── machine_comparison.py
│   ├── machine_health.py
│   ├── maintenance.py
│   ├── operational_context.py
│   └── recommendations.py
│
├── tests/
├── ui/
├── utils/
│
├── app.py
├── requirements.txt
├── .env.example
├── IMPLEMENTATION_STATUS.md
└── README.md
```

---

## 🔐 Safety and Limitations

IndustrialRAG is designed strictly as an **industrial decision-support application**.

- It must not directly control industrial machinery.
- It must not automatically modify industrial operating parameters.
- AI-generated recommendations must be reviewed by qualified personnel.
- Sensor simulator data is intended for demonstration and testing.
- Demonstration health scores and thresholds are not OEM-certified safety limits.
- Maintenance activities must follow approved industrial procedures.

IndustrialRAG does not replace qualified industrial engineers, technicians, or certified safety systems.

---

## 🎯 Project Objectives

- Demonstrate practical implementation of Retrieval-Augmented Generation.
- Integrate LLMs with industrial documentation and structured operational data.
- Develop machine-specific intelligent information retrieval.
- Demonstrate machine health monitoring and anomaly detection.
- Explore predictive maintenance and AI-assisted recommendations.
- Build a modular industrial intelligence application.

---

## 👨‍💻 Developer

**Soham Mali**

Electronics and Computer Engineering Student

**Interests:** Embedded Systems | IoT | Artificial Intelligence | Machine Learning | Industrial Automation

- GitHub: https://github.com/soham-mali14
- LinkedIn: https://linkedin.com/in/soham-mali14

---

⭐ If you find this project interesting, consider starring the repository!

**IndustrialRAG — Connecting Industrial Knowledge with Artificial Intelligence.**
