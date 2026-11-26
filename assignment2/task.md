## Q1. Self-rating

Rated separately for each area.

| Area | Rating |
|---|---|
| ML basics | A |
| Deep Learning | B |
| LLMs | B |
| Backend / system design | A |


---

## Q2. Key architectural components of an LLM chatbot

1. **Frontend / chat interface:** web or mobile UI, with streaming responses.
2. **API / orchestration layer:** a backend (e.g. FastAPI) that handles sessions, authentication, rate limiting and the flow between components. Frameworks like LangChain or LlamaIndex are optional helpers here.
3. **Prompt management:** a system prompt defining role and rules, plus the user message and conversation history, assembled into the final prompt.
4. **LLM:** a hosted API or a self-hosted open model, chosen by cost, latency, quality and data privacy.
5. **Memory / context management:**
   - *Short-term memory* is the recent turns, trimmed or summarised to fit the context window.
   - *Long-term memory* is a stored user profile or past-conversation summaries.
6. **Knowledge retrieval (RAG):** documents are split into chunks, converted to embeddings and stored in a vector database. At query time the system retrieves the most relevant chunks and adds them to the prompt, which reduces hallucination and keeps answers current.
7. **Tools / function calling (optional):** lets the model call APIs, databases or calculators.
8. **Guardrails and security:** input filtering for prompt injection and jailbreaks, output filtering for PII leakage and unsafe content, per-user access control on retrieved documents, and secrets kept out of prompts.
9. **Observability and evaluation:** logging, tracing, cost and latency monitoring, user feedback, and regular tests for answer quality and safety.

### Request flow

```text
user message
  → authentication and input checks
  → retrieve relevant context
  → build prompt
  → LLM call
  → output checks
  → streamed response
  → log and store history
```

---

## Q3. Vector databases

### What it is

A vector database stores **embeddings**, which are numeric vectors produced by a model so that similar meanings sit close together. It finds the nearest vectors to a query vector using approximate nearest neighbour (ANN) indexes such as HNSW or IVF. This makes it fast across millions of items, unlike exact brute-force comparison.

A regular database matches exact values or keywords, while a vector database matches **meaning**. That makes it the retrieval engine behind semantic search, RAG and recommendations. Most also store metadata with each vector and support filtering on it.

### Hypothetical problem

An internal HR and security-policy assistant for a company, with about **2 million document chunks**. The documents are confidential, and different teams may only see certain documents.

### My choice: Qdrant, self-hosted

- **Data control:** it is open source and can run inside the company network, so sensitive documents never go to a third-party service.
- **Metadata filtering:** it filters during the vector search, which lets me enforce per-team access rules (e.g. `department = HR`) at retrieval time. That prevents the chatbot from leaking documents a user shouldn't see.
- **Hybrid search:** it supports combining keyword and vector search, which helps with exact terms like policy IDs.
- **Performance:** it is fast at this scale and easy to deploy with Docker.