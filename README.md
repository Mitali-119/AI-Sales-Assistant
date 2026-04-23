# Social-to-Lead Agentic Workflow

A conversational AI agent designed to convert social media interactions into qualified leads through intelligent conversation management and automated lead capture.

## Project Overview

This project implements a sophisticated conversational AI system that can engage with potential customers, understand their intent, provide relevant product information, and systematically capture lead information. The system is specifically designed for AutoStream, a video streaming SaaS platform, but can be adapted for any product or service.

## Features

### Intent Detection
- **Multi-intent Classification**: Automatically classifies user messages into greeting, product query, or high-intent categories
- **Rule-based and LLM-based Hybrid Approach**: Combines fast keyword matching with nuanced LLM classification
- **Context-aware Processing**: Maintains conversation context to improve accuracy over time

### Retrieval-Augmented Generation (RAG)
- **Knowledge Base Integration**: Leverages structured product documentation for accurate responses
- **Vector-based Search**: Uses FAISS for efficient similarity search and retrieval
- **LangChain Integration**: Built on industry-standard framework for RAG implementation
- **Free Embedding Models**: Utilizes sentence-transformers for cost-effective deployment

### Lead Capture
- **Progressive Information Collection**: Systematically gathers name, email, and platform preferences
- **State Management**: Maintains conversation state across multiple turns
- **Automated Lead Logging**: Captures and stores lead information in JSON format
- **Follow-up Generation**: Provides personalized follow-up recommendations

## Architecture

The system follows a modular architecture with clear separation of concerns. The core agent orchestrates three main components: intent classification for understanding user intentions, RAG system for knowledge retrieval and response generation, and lead capture tools for systematic information collection. The conversation flow is managed through a state machine that tracks user progress through the lead capture pipeline. Each module operates independently while sharing a common state dictionary, ensuring loose coupling and high maintainability. The RAG component uses FAISS for vector storage and HuggingFace embeddings for semantic search, while the intent classifier combines rule-based keyword matching with LLM-based classification for optimal accuracy. This architecture enables easy extension and modification of individual components without affecting the overall system functionality.

## How to Run Locally

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Social-to-Lead Agentic Workflow_
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables (optional, for OpenAI integration):
```bash
export OPENAI_API_KEY=your_openai_api_key_here
```

### Running the Application

#### Basic CLI Mode
```bash
python app.py
```

#### Interactive Mode (with additional commands)
```bash
python app.py --interactive
```

#### Alternative Entry Point
```bash
python main.py
```

### Usage Examples

1. **Greeting Interaction**:
```
You: Hello
Agent: Hello! I'm here to help you learn about AutoStream, our video streaming platform. What would you like to know?
```

2. **Product Query**:
```
You: What are your pricing plans?
Agent: Great question! AutoStream offers two main pricing plans: Basic Plan at $29/month with 10 videos and 720p quality, and Pro Plan at $79/month with unlimited videos, 4K quality, and AI captions...
```

3. **Lead Capture Flow**:
```
You: I want to subscribe
Agent: Great to hear you're interested in AutoStream! To get you started with the right plan, could you please tell me your name?
You: John Doe
Agent: Nice to meet you, John! Now, to send you more information about AutoStream, what's your email address?
You: john@example.com
Agent: Perfect! Thanks, John. One last question - which platform are you most interested in using AutoStream for?
You: YouTube
Agent: Excellent! I've captured your information, John. You'll receive details about AutoStream for YouTube at john@example.com shortly...
```

## WhatsApp Integration

The system can be integrated with WhatsApp using webhooks for automated customer engagement:

### Webhook Setup
1. **WhatsApp Business API**: Set up a WhatsApp Business account and obtain API credentials
2. **Webhook Endpoint**: Deploy the agent as a web service (Flask/FastAPI) to receive webhook events
3. **Message Processing**: Configure the webhook to process incoming messages through the agent

### Implementation Architecture
```
WhatsApp Platform -> Webhook Endpoint -> Message Parser -> Agent -> Response Generator -> WhatsApp API
```

### Key Components
- **Webhook Receiver**: HTTP endpoint to receive WhatsApp messages
- **Message Formatter**: Convert WhatsApp message format to agent input format
- **Response Handler**: Format agent responses for WhatsApp delivery
- **Session Management**: Maintain conversation state per WhatsApp user

### Example Webhook Implementation
```python
from flask import Flask, request, jsonify
from agent import process_message

app = Flask(__name__)

# Store conversation states per user
user_states = {}

@app.route('/webhook/whatsapp', methods=['POST'])
def whatsapp_webhook():
    data = request.json
    user_id = data['from']  # WhatsApp user identifier
    message = data['message']['text']
    
    # Get or create user state
    state = user_states.get(user_id, {})
    
    # Process message
    response, updated_state = process_message(message, state)
    
    # Store updated state
    user_states[user_id] = updated_state
    
    # Send response via WhatsApp API
    send_whatsapp_message(user_id, response)
    
    return jsonify({'status': 'success'})
```

### Benefits
- **24/7 Availability**: Automated responses at any time
- **Scalable Engagement**: Handle multiple conversations simultaneously
- **Lead Generation**: Automatic capture and qualification of leads
- **Consistent Experience**: Standardized responses and information delivery

## File Structure

```
Social-to-Lead Agentic Workflow_/
|
|-- app.py                 # Main CLI application entry point
|-- agent.py               # Core agent logic and conversation management
|-- intent.py              # Intent classification system
|-- rag.py                 # RAG implementation with FAISS
|-- tools.py               # Lead capture and utility functions
|-- main.py                # Alternative simple implementation
|-- requirements.txt       # Project dependencies
|-- data/
|   |-- knowledge.md        # Product knowledge base
|-- leads.json             # Captured leads storage (auto-generated)
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key for LLM integration (optional)
- `KNOWLEDGE_BASE_PATH`: Path to knowledge base file (default: data/knowledge.md)
- `LEADS_STORAGE_PATH`: Path for leads storage (default: leads.json)

### Customization
- Update `data/knowledge.md` with your product information
- Modify intent keywords in `intent.py` for specific use cases
- Customize lead capture flow in `agent.py` as needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with appropriate tests
4. Submit a pull request with detailed description

## License

This project is licensed under the MIT License.
