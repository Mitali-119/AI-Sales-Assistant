import React, { useEffect, useMemo, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

const quickPrompts = [
  'What services can you help with?',
  'How do you qualify leads?',
  'How do you handle objections?',
  'Can you integrate with CRM?',
  'What is pricing?',
  'I need a sales bot'
];

const initialMessages = [
  {
    role: 'assistant',
    content:
      "Hello! I'm an AI Sales Assistant. I can answer buyer questions, recommend services, qualify leads, and capture follow-up details."
  }
];

function App() {
  const [messages, setMessages] = useState(initialMessages);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(() => window.crypto.randomUUID());
  const [state, setState] = useState({ lead_stage: 'initial', intent: '' });
  const [isSending, setIsSending] = useState(false);
  const [isEnded, setIsEnded] = useState(false);
  const [apiStatus, setApiStatus] = useState('checking');
  const listRef = useRef(null);

  const capturedFields = useMemo(() => {
    return [
      { label: 'Stage', value: formatStage(state.lead_stage || 'initial') },
      { label: 'Intent', value: state.intent || 'Not detected' },
      { label: 'Name', value: state.name || 'Pending' },
      { label: 'Email', value: state.email || 'Pending' },
      { label: 'Interest', value: state.service_interest || 'Pending' }
    ];
  }, [state]);

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/health`)
      .then((response) => setApiStatus(response.ok ? 'online' : 'offline'))
      .catch(() => setApiStatus('offline'));
  }, []);

  useEffect(() => {
    listRef.current?.scrollTo({
      top: listRef.current.scrollHeight,
      behavior: 'smooth'
    });
  }, [messages]);

  async function sendMessage(nextMessage = input) {
    const message = nextMessage.trim();
    if (!message || isSending || isEnded) return;

    setInput('');
    setIsSending(true);
    setMessages((current) => [...current, { role: 'user', content: message }]);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, session_id: sessionId })
      });

      const data = await response.json();
      if (data.session_id) setSessionId(data.session_id);
      if (data.state) setState(data.state);
      if (data.ended) setIsEnded(true);

      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: data.reply || 'I could not generate a response. Please try again.'
        }
      ]);
      setApiStatus(response.ok ? 'online' : 'offline');
    } catch (error) {
      setApiStatus('offline');
      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content:
            'The backend API is not reachable. Start the Python API server and try again.'
        }
      ]);
    } finally {
      setIsSending(false);
    }
  }

  async function resetChat() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/reset`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId })
      });
      const data = await response.json();
      setSessionId(data.session_id || window.crypto.randomUUID());
    } catch {
      setSessionId(window.crypto.randomUUID());
    }

    setMessages(initialMessages);
    setState({ lead_stage: 'initial', intent: '' });
    setIsEnded(false);
    setInput('');
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage();
  }

  return (
    <main className="app-shell">
      <section className="workspace" aria-label="AI Sales Assistant workspace">
        <aside className="side-panel" aria-label="Lead qualification status">
          <div className="brand-block">
            <p className="eyebrow">Agentic Sales Workflow</p>
            <h1>AI Sales Assistant</h1>
            <p>
              Buyer Q&A, service recommendation, lead qualification, and follow-up
              capture in one conversation.
            </p>
          </div>

          <div className="status-row">
            <span className={`status-dot ${apiStatus}`} />
            <span>{apiStatus === 'online' ? 'API online' : apiStatus === 'offline' ? 'API offline' : 'Checking API'}</span>
          </div>

          <div className="metric-grid">
            <div>
              <strong>RAG</strong>
              <span>FlowZint data</span>
            </div>
            <div>
              <strong>Lead</strong>
              <span>{state.lead_stage === 'complete' ? 'Captured' : 'In progress'}</span>
            </div>
          </div>

          <div className="state-list" aria-label="Captured lead fields">
            {capturedFields.map((field) => (
              <div className="state-item" key={field.label}>
                <span>{field.label}</span>
                <strong>{field.value}</strong>
              </div>
            ))}
          </div>
        </aside>

        <section className="chat-panel" aria-label="Chat with AI Sales Assistant">
          <header className="chat-header">
            <div>
              <p className="eyebrow">Live Demo</p>
              <h2>Sales Conversation</h2>
            </div>
            <button className="ghost-button" type="button" onClick={resetChat}>
              Reset
            </button>
          </header>

          <div className="prompt-strip" aria-label="Quick prompts">
            {quickPrompts.map((prompt) => (
              <button
                type="button"
                key={prompt}
                onClick={() => sendMessage(prompt)}
                disabled={isSending || isEnded}
              >
                {prompt}
              </button>
            ))}
          </div>

          <div className="message-list" ref={listRef} aria-live="polite">
            {messages.map((message, index) => (
              <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
                <span>{message.role === 'assistant' ? 'Assistant' : 'You'}</span>
                <p>{message.content}</p>
              </article>
            ))}
            {isSending && (
              <article className="message assistant">
                <span>Assistant</span>
                <p>Thinking through the best sales response...</p>
              </article>
            )}
          </div>

          <form className="composer" onSubmit={handleSubmit}>
            <label htmlFor="message-input" className="sr-only">
              Message
            </label>
            <input
              id="message-input"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask about services, pricing, CRM, objections, or say: I need a sales bot"
              autoComplete="off"
              disabled={isEnded}
            />
            <button type="submit" disabled={isSending || isEnded || !input.trim()}>
              {isEnded ? 'Ended' : 'Send'}
            </button>
          </form>
        </section>
      </section>
    </main>
  );
}

function formatStage(stage) {
  return stage
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
}

createRoot(document.getElementById('root')).render(<App />);
