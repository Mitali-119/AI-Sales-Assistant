# Social-to-Lead Agentic Workflow — AutoStream AI Agent

An AI-powered conversational agent that converts social media conversations into qualified business leads for **AutoStream**, a SaaS platform for automated video editing.

---

## How to Run Locally

**1. Clone the repository**
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

**2. Create and activate virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up environment variables**

Create a `.env` file in the project root:
```
GOOGLE_API_KEY=your_gemini_api_key_here
```

**5. Run the agent**
```bash
python app.py
```

---

## Example Conversation
```
User: hi
Agent: Hello! How can I help you today?

User: What are your pricing plans?
Agent: AutoStream offers two plans — Basic ($29/month) and Pro ($79/month)...

User: I want to sign up for the Pro plan
Agent: Great! Could you please tell me your name?

User: Somya Shourya
Agent: Nice to meet you! What is your email address?

User: somya@gmail.com
Agent: Which platform do you create content on?

User: YouTube
→ Lead captured successfully: Somya Shourya, somya@gmail.com, YouTube
```

---

## Architecture

### Why Google Gemini
The agent uses **Gemini** via the Google GenAI SDK as the LLM. Gemini was chosen for its free tier availability and strong instruction-following — essential for a RAG pipeline where the model must answer strictly from retrieved context without hallucinating.

### How State is Managed
State is managed using a Python dictionary that persists across conversation turns. The key field is `lead_stage`, which acts as a state machine:

- `initial` → triggers lead capture flow
- `collecting_name` → stores user's name
- `collecting_email` → stores user's email
- `collecting_platform` → stores platform, fires `mock_lead_capture()`
- `complete` → lead successfully captured

When `lead_stage` is in a collection stage, **intent classification is skipped entirely** — user replies are treated as direct answers, not new queries. This prevents inputs like "Somya" from being misclassified as product questions.

### RAG Pipeline
The knowledge base (`data/knowledge.md`) contains AutoStream's pricing, features, and policies. On startup:
1. Text is split into chunks using `RecursiveCharacterTextSplitter`
2. Chunks are embedded locally using **HuggingFace `all-MiniLM-L6-v2`** (no API key needed)
3. Stored in a **FAISS** vector index

On each product query, top-3 relevant chunks are retrieved and injected into a prompt sent to Gemini, which answers strictly from that context.

---

## WhatsApp Integration via Webhooks

To deploy this agent on WhatsApp:

1. **Register** on Meta's WhatsApp Business API to get a phone number and access token
2. **Create a webhook endpoint** using Flask or FastAPI that receives incoming messages:

```python
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    phone = data["entry"][0]["changes"][0]["value"]["messages"][0]["from"]
    message = data["entry"][0]["changes"][0]["value"]["messages"][0]["text"]["body"]

    state = session_store.get(phone, {})
    response, state = process_message(message, state)
    session_store[phone] = state

    send_whatsapp_message(phone, response)
    return "OK", 200
```

3. **Store session state** per user phone number using Redis or a Python dict so the lead capture flow persists across messages
4. **Deploy** the webhook to a public URL (Railway, Render, or ngrok for testing) and register it in the Meta Developer Console

---

## Project Structure

```
├── app.py              # Main entry point
├── agent.py            # Core agent logic and state management
├── intent.py           # Rule-based intent classifier
├── rag.py              # RAG pipeline (FAISS + HuggingFace + Gemini)
├── tools.py            # mock_lead_capture() tool
├── data/
│   └── knowledge.md    # Knowledge base (pricing, features, policies)
├── .env                # API keys (not committed to Git)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.9+ |
| LLM | Gemini (Google GenAI) |
| Embeddings | HuggingFace sentence-transformers (local) |
| Vector Store | FAISS |
| RAG Framework | LangChain |
| Intent Detection | Rule-based (regex + keywords) |
| State Management | Python dictionary (lead_stage state machine) |