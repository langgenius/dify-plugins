# Tokenlane for Dify

Connect a [Tokenlane business workspace](https://tokenlane.de/) to Dify with one inference key. The provider includes three chat models and BGE-M3 embeddings. [Source and issues](https://github.com/dpa-plus/dify-tokenlane).

## Setup

1. Install the plugin. In the workspace's model provider settings, open Tokenlane and enter a dedicated API key with a spending limit. Use a separate key per workspace. The plugin checks it against `GET https://api.tokenlane.de/v1/key` without generating tokens.
2. Allow outbound HTTPS to `api.tokenlane.de` on port 443 from the plugin runtime. Ensure the key allows the models you select. The preset list is shared across workspaces. Tokenlane enforces the key's access when a request runs.
3. In a chat node select DeepSeek V4.1 Flash 1017, GLM 5.3 Flash or Kimi K3.1 Pro. Start with the automatic route and reasoning defaults. To reduce time to first token choose latency. To prioritize output speed choose throughput. Price prefers cheaper eligible routes. No option overrides workspace policy.

## Internal knowledge example

Create a test knowledge base with the sentence “Project Birch ships on 18 March.” Index it using BGE-M3. Add a Knowledge Retrieval node using the question as the query. Feed its result into the LLM node's context, then ask “When does Project Birch ship?” The answer should include 18 March. Keep the same embedding model for queries and indexing. Rebuild the index before changing embedding models.

## Controls and costs

The chat node can mask phone numbers and emails before inference. This is off by default, uses an extra detector and can incur charges. It does not cover indexing or Dify storage. See [privacy](PRIVACY.md). For structured workflows, use Dify's tools. Gateway defaults for [tool repair](https://tokenlane.de/docs/guides/tool-call-healing) apply.

The listed EUR rates are catalog estimates from 14 December 2026. Routing, cache use, processing and fees affect the final amount. Check the Tokenlane workspace receipt. A valid key does not guarantee model access or available credit.

To disconnect, switch affected workflows and knowledge bases first. Remove the credential in Dify and revoke it in Tokenlane.

Contact the maintainer through [GitHub Issues](https://github.com/dpa-plus/dify-tokenlane/issues). Never post credentials or customer content.
