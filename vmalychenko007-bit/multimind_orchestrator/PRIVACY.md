# Privacy Policy for MultiMind Orchestrator

**Last Updated:** December 20, 2026

## 1. Overview
**MultiMind Orchestrator** (`vmalychenko007-bit/multimind_orchestrator`) is a Dify tool plugin designed to orchestrate multi-agent workflows over user-configured OpenAI-compatible APIs. We respect user privacy and follow a strict zero-retention policy.

## 2. Data Processed
During execution, the plugin processes only the inputs explicitly provided by the user or workflow:
- **Task Prompt (`task`):** The text query submitted to the agent pipeline.
- **Workflow Configuration (`workflow_json`):** Agent names, system prompts, model names, and graph connections.
- **API Credentials (`api_key` & `base_url`):** Authentication token and target HTTPS endpoint URL.

## 3. Data Storage and Retention
- **No External Storage:** This plugin does **not** store, log, or transmit your prompts, agent configurations, or API keys to any developer-owned or third-party analytics servers.
- **Ephemeral Execution:** All data exists solely in server memory during the active tool invocation and is discarded immediately once the response is returned to Dify.

## 4. Third-Party Services
To generate agent responses, the plugin sends HTTPS `POST` requests directly from your Dify runtime environment to the LLM provider endpoint specified in `base_url` (e.g., OpenAI, Groq, DeepSeek, or OpenRouter) using your provided `api_key`. Data handling by those endpoints is governed by the privacy policy of the respective LLM provider you choose.

## 5. Contact
For questions, bug reports, or privacy inquiries, please open an issue on GitHub: [https://github.com](https://github.com).
