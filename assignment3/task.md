# Assignment Answers

## 1. A project I built that I'm proud of

**[Multi-Tenant SaaS Backend with AI Agent Guardrails](PASTE_YOUR_GITHUB_REPO_LINK_HERE)**

A FastAPI and PostgreSQL API where many organisations share one database but can never see each other's data, plus an AI assistant that manages projects through tools and stays safe even if the model is fooled by prompt injection.

## 2. Why it's hard

1. **Tenant isolation had to hold at every level, not just in application code.** I enforced it in three layers (identity from the signed JWT, explicit query filters, and PostgreSQL Row-Level Security) and had to handle subtle failures like tenant context leaking across pooled connections and privilege escalation between roles.

2. **Prompt injection can't be solved by detection alone.** My heuristic detector caught 98% of attacks on the dev set but only 58% on a held-out set, so I built layers that don't depend on detection: tool permission policy, signed single-use human confirmation, and output data-loss prevention.

3. **I measured it honestly.** With all guardrails on, 0 of 9 end-to-end attacks succeeded against a deliberately gullible model, and I documented the limitations instead of overclaiming.