# AI Sales Assistant - Agentic Lead Qualification Bot

An AI-powered sales bot that answers buyer questions, recommends suitable services, qualifies high-intent users, captures lead details, and prepares follow-up actions.

The project is intentionally positioned as a reusable **Sales Bot**, while the demo knowledge base uses real FlowZint service/platform data for hackathon relevance and accuracy.

---

## How to Run Locally

**1. Create and activate virtual environment**
```bash

python -m venv venv


..\venv\Scripts\Activate.ps1

# Mac/Linux
source venv/bin/activate
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set up environment variables**

Create a `.env` file in the project root:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

Optional email sending setup:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_gmail_app_password
SMTP_FROM_EMAIL=your_email@gmail.com
SMTP_FROM_NAME=AI Sales Assistant
```

For Gmail, use an app password, not your normal Gmail password. If SMTP values
are not configured, captured-lead emails are saved locally in `email_outbox.json`
so the workflow still works during demos.

**4. Run the CLI agent**
```bash
python app.py
```

Or run directly with the project virtual environment:

```powershell
& ..\venv\Scripts\python.exe app.py
```

If you run from VS Code, select this interpreter:

```text
E:\AI-PROJECTS\Social-agentic\venv\Scripts\python.exe
```

---

## Run The React Demo

Recommended one-command start from the project root:

```powershell
.\dev.ps1
```

Then open:

```text
http://127.0.0.1:5173
```

Manual start:

Start the Python API:

```powershell
& ..\venv\Scripts\python.exe web_api.py
```

In a second terminal, start the React frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

For deployment, set the frontend environment variable `VITE_API_BASE_URL` to your hosted Python API URL.

---

## Example Conversation

```text
User: hi
Agent: Hello! I'm an AI Sales Assistant. I can explain services, qualify your needs...

User: What services can you help with?
Agent: This sales bot can discuss website development, mobile app development, cloud hosting, enterprise software solutions, and AI bot or automation projects using FlowZint service data...

User: I need a sales bot
Agent: Great, I can capture that as a qualified sales lead. To get you started, could you please tell me your name?

User: Mitali
Agent: Nice to meet you! What's your email address so we can send you service details?

User: mitali@gmail.com
Agent: Last question - which service or solution are you interested in?

User: Sales Bot
Agent: You're all set, Mitali! We've captured your details and will reach out to mitali@gmail.com with the right information.I've also sent service details to your email. Is there anything else you'd like to know?
```

---


## Features

- Intent classification for greetings, product/service questions, and high-intent sales messages.
- RAG pipeline over a FlowZint-backed knowledge base.
- Local answer layer for common sales-bot questions.
- Stateful lead-capture workflow.
- Email validation.
- Automated service-details email after lead capture.
- Lead logging to `leads.json`.
- Local email fallback through `email_outbox.json` when SMTP is not configured.
- Extensible follow-up actions for CRM, WhatsApp, email, or Google Sheets.

---

## Architecture

### LLM and RAG

The agent uses Gemini via the Google GenAI SDK. The knowledge base is embedded locally with HuggingFace `all-MiniLM-L6-v2`, indexed with FAISS, and retrieved through LangChain.

### State Management

State is managed using a Python dictionary that persists across conversation turns. The key field is `lead_stage`, which acts as a state machine:

- `initial` -> triggers lead capture flow
- `collecting_name` -> stores user's name
- `collecting_email` -> stores user's email
- `collecting_platform` -> stores service interest and fires `mock_lead_capture()`
- `complete` -> lead successfully captured

When the bot is collecting lead details, intent classification is skipped so names, emails, and service interests are handled as direct answers.

---

## Project Structure

```text
├── app.py              # Main entry point
├── web_api.py          # HTTP API for the React frontend
├── agent.py            # Core agent logic and state management
├── intent.py           # Rule-based intent classifier
├── rag.py              # RAG pipeline (FAISS + HuggingFace + Gemini)
├── tools.py            # Lead capture and follow-up tools
├── frontend/           # React/Vite frontend
├── data/
│   └── knowledge.md    # Sales bot + FlowZint demo knowledge base
├── .env                # API keys (not committed to Git)
├── requirements.txt
└── README.md
```

---


## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.9+ |
| LLM | Gemini (Google GenAI) |
| Embeddings | HuggingFace sentence-transformers |
| Vector Store | FAISS |
| RAG Framework | LangChain |
| Intent Detection | Rule-based keywords |
| State Management | Python dictionary state machine |
