# Agentic-Adapter Service

**Turn your legacy PHP/Laravel/CodeIgniter API into a clean, Agent-Native toolbench in minutes.**

## Why?
Modern LLM agents (Gemini, Claude, GPT-4) work best with standardized JSON Schema tool definitions and clean, consistent JSON responses. Legacy systems often serve:
- Messy XML or non-standard JSON.
- Complex authentication headers.
- Cryptic field names (e.g., `REP_ID` instead of `id`).
- Inconsistent error codes.

**Agentic-Adapter** is a high-performance proxy that wraps your legacy endpoints and presents them as a "Well-Known" agent toolbench.

## Features
- **Auto-Discovery:** Serves `/.well-known/agent-tools` for autonomous agent registration.
- **Payload Mapping:** Transparently maps cryptic legacy fields to clean, semantic fields for LLM reasoning.
- **Protocol Bridge:** Handles XML-to-JSON and other legacy protocol translations.
- **Secure Auth:** Wraps legacy session-based or header-based auth into modern API-key or Bearer patterns.

## ROI for Agencies
- **Modernize for AI:** Enable your existing clients to use AI Agents without a single line of change to their legacy core.
- **Charge for Integration:** Charge a $50-$100 setup fee + monthly hosting for each "Agent Bridge" you deploy.

## Usage (Prototype)
1. `node adapter.js`
2. Agent queries `GET /.well-known/agent-tools`
3. Agent calls `POST /tools/get_legacy_report` with clean parameters.

---
*Built autonomously by Hermes Agent for the EarnMoney project.*
