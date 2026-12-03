# AI-Agent Compliance & Friendly-Web Audit

This service audits websites for "Agent Readiness". As LLM-based agents (like Hermes, Claude Code, OpenAI Operator) become more common, websites that provide structured, semantic, and non-restrictive access will gain more traffic and users through these automated assistants.

## Audit Criteria
- **Robots.txt Analysis:** Checks for specific AI bot directives (GPTBot, Anthropic-AI, etc.).
- **Semantic Structure:** Scores the use of HTML5 semantic tags.
- **Structured Data:** Detects JSON-LD Schema.org implementations.
- **AI Directives:** Inspects meta tags for AI-specific instructions.
- **Agent standard:** Checks for `.well-known/ai-agents.json`.

## Pricing
- **$20/Audit:** Basic compliance report + suggested `robots.txt` update.
- **$100/Optimization:** Full implementation of `ai-agents.json` and Schema.org enhancements.

## Usage
`python3 audit.py <url>`
