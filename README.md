
# AI Customer Support Agent

An AI-powered customer support chatbot built with Python, Streamlit, Ollama, FAISS, and SQLite.

## Features

- AI chatbot powered by a local LLM.
- RAG using FAISS and company policy documents.
- Customer intent classification.
- Positive, negative, and neutral sentiment analysis.
- Automatic human support escalation.
- SQLite-based ticket management.
- Duplicate ticket prevention.
- Conversation memory.
- Order lookup with email verification.
- Admin dashboard with ticket search and filters.
- Customer analytics and visualizations.

## Technology Stack

- Python 3.12
- Streamlit
- Ollama
- Llama 3.2
- Nomic Embed Text
- FAISS
- NumPy
- SQLite

## Project Structure

    ai-customer-support-agent/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── src/
    │   ├── __init__.py
    │   ├── assistant.py
    │   ├── features.py
    │   ├── orders.py
    │   └── tickets.py
    ├── data/
    │   └── knowledge_base/
    │       └── company_policies.txt
    ├── test_assistant.py
    ├── test_day2_assistant.py
    ├── test_features.py
    ├── test_orders.py
    └── test_tickets.py

## Installation and Setup

### 1. Clone the repository

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd ai-customer-support-agent

### 2. Create a virtual environment

    python -m venv .venv

### 3. Activate the environment (Windows PowerShell)

    .venv\Scripts\Activate.ps1

### 4. Install dependencies

    pip install -r requirements.txt

### 5. Install Ollama

Download Ollama:

https://ollama.com/download

### 6. Download AI models

    ollama pull llama3.2
    ollama pull nomic-embed-text

Make sure Ollama is running.

### 7. Start the application

    python -m streamlit run app.py

Open http://localhost:8501 in your browser.

## Running Tests

    python -m unittest discover -v

## Database

SQLite stores customer tickets and order information locally. Database files are excluded from GitHub.

## Security Note

Order verification using an order ID and registered email is intended for demonstration purposes only. Production applications should implement secure authentication and authorization.

## Future Improvements

- Secure customer authentication.
- Real-time order management integration.
- Cloud deployment.
- Email notifications.
- Advanced analytics.

## Author

AI Customer Support Agent — Python and Generative AI Project.
