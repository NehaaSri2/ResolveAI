# ResolveAI — AI-Powered IT Helpdesk & Support Automation

ResolveAI is an intelligent IT helpdesk system designed to automate IT support workflows using Machine Learning, Natural Language Processing, Retrieval-Augmented Generation (RAG), and AI agents.

The system helps employees raise support tickets, receive troubleshooting guidance, and track ticket progress while enabling support teams to manage and prioritize requests efficiently.

## Key Features

- **Intelligent Ticket Classification:** Uses a trained Machine Learning model to predict IT support ticket categories.
- **Priority Detection:** Automatically assigns ticket priority using rule-based keyword detection.
- **AI Troubleshooting Assistant:** Provides answers grounded in an internal IT knowledge base.
- **AI Support Agent:** Uses Gemini function calling to create tickets, check ticket status, update priorities, and escalate tickets.
- **Ticket Management:** Create, view, update, and track support tickets.
- **Analytics Dashboard:** Displays ticket statistics, priorities, categories, and statuses.
- **Report Generation:** Export ticket reports in Excel and PDF formats.
- **Authentication and Role Management:** Provides separate access for employees and support agents.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript, Tailwind CSS |
| Database | SQLite (local), MySQL (deployment configuration) |
| Machine Learning | Scikit-learn, Pandas, NumPy |
| NLP | NLTK |
| RAG | LangChain, FAISS, Sentence Transformers |
| Generative AI | Google Gemini API |
| Reports | OpenPyXL, ReportLab |
| Deployment Preparation | Gunicorn, WhiteNoise, Railway |

## Machine Learning Model

ResolveAI uses a supervised text classification model built with Character-level TF-IDF and Linear Support Vector Classification (LinearSVC).

The model classifies IT support tickets into six categories:

- Support general
- Fileservice
- O365
- Software
- Active Directory
- Computer-Services

**Model evaluation:**
- Test accuracy: 78.45%
- Cross-validation accuracy: 79.22%

These results are based on the project's held-out test dataset and cross-validation evaluation.

## AI Agent Capabilities

The Gemini-powered support agent can perform actions through application tools:

1. Create a support ticket.
2. Check the status of a user's ticket.
3. Update ticket priority.
4. Escalate a ticket.

These actions interact with the Django ticket database rather than simply generating conversational responses.

## RAG-Based Knowledge Assistant

The knowledge assistant retrieves relevant information from a local IT troubleshooting knowledge base using Sentence Transformers embeddings and FAISS.

Gemini uses the retrieved context to generate troubleshooting responses grounded in the available documents.

## Project Structure

```text
Resolve AI/
│
├── artifacts/
│   └── ticket_classifier.joblib
│
├── datasets/
│
├── knowledge_base/
│   ├── documents/
│   ├── ingest.py
│   ├── retrieve.py
│   ├── generate_answer.py
│   └── vector_store/
│
├── resolveai/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── support/
│   ├── ml/
│   ├── models.py
│   ├── views.py
│   ├── agent.py
│   ├── priority.py
│   └── tests.py
│
├── templates/
├── static/
├── media/
├── manage.py
├── requirements.txt
├── Procfile
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/NehaaSri2/ResolveAI.git
cd ResolveAI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

Keep your API key private. Do not commit your `.env` file.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Run the development server

```bash
python manage.py runserver
```

Open:

`http://127.0.0.1:8000/`

## Testing

Run the automated test suite:

```bash
python manage.py test support
```

The project currently includes tests for ticket creation, priority detection, ML classification, and employee dashboard access.

## Project Status

Core ticket management, ML classification, RAG troubleshooting, AI agent actions, analytics, and report exports have been implemented and tested locally.

Deployment configuration has been prepared. Production deployment and database configuration should be verified separately.

## Author

**Nehaa Sri B.**

B.Sc. Computer Science Student | Aspiring Software Developer

- GitHub: https://github.com/NehaaSri2
- LinkedIn: https://linkedin.com/in/nehaa-sri-b-47722b414