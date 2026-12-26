DEMO_OUTPUTS = {
    "research": """Generative AI is moving from pilots into core banking workflows.

Key facts:
- Language-heavy work (ops, servicing, KYC, credit memos) is a large share of bank labor.
- Common live use cases: copilot for relationship managers, contact-center assist, document extraction, code generation, fraud/AML investigation support.
- Constraints: model hallucination, data privacy, model risk management, explainability for credit decisions, and legacy core systems.
- Competitive pressure: fintechs and large banks are productizing gen-AI features (search, advice, onboarding) faster than mid-tier banks.
""",
    "analysis": """Opportunities:
- Cost: automate document-heavy middle/back office work and reduce handle time in servicing.
- Revenue: better next-best-action and faster credit/product origination.
- Risk: faster case summarization for AML/fraud, with a human still in the loop.

Risks:
- Hallucinated advice or incorrect extraction in regulated processes.
- Concentration risk in a few model providers and shared training data leakage.
- Uneven workforce adoption; shadow-IT tools used without controls.

Implication: treat gen AI as a governed production system (eval, audit logs, retrieval over bank data), not a chatbot experiment.
""",
    "report": """# Briefing: Generative AI in Banking

## What is changing
Banks are applying generative AI to language-heavy work: servicing, research, document processing, and internal copilots. The technology is no longer only a chatbot on the website; it is entering credit, operations, and risk workflows.

## Opportunities
- **Efficiency:** lower cost-to-serve through summarization, extraction, and agent assist.
- **Growth:** faster origination and more relevant product recommendations.
- **Control functions:** investigation copilot for fraud and AML, with mandatory human review.

## Risks and constraints
Hallucinations, customer-data leakage, weak audit trails, and model-risk rules can block scale. Legacy cores also make it hard to put models next to the systems of record.

## What to do next
1. Pick 2–3 high-volume, low-regret workflows (document intake, RM prep, contact-center assist).
2. Ground models in approved bank data; log prompts, sources, and outputs.
3. Keep humans in the loop for credit, advice, and SAR-related work.
4. Measure handle time, error rate, and compliance exceptions before expanding.

## Bottom line
Generative AI can cut operating cost and speed customer work, but only if banks ship it with the same controls they already use for credit models and customer data.
""",
    "critique": "PASS: The briefing covers change, opportunity, risk, and next steps with enough specificity for an executive skim.",
}
