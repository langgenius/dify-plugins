# Muken plugin privacy

Dify manages your project key and optional policy IDs. The plugin uses the
key for HTTPS bearer authentication with `api.muken.ai`. Key validation
requests the model catalog and sends no prompt.

For inference, the plugin sends the selected model, messages and history,
tool definitions and results, generation settings, and any configured policy
IDs and prompt cache key to Muken. Do not use personal data in cache keys.
The plugin does not forward Dify's end-user ID, run tools, keep a local
database or send analytics. It does not log credentials or message content.
Dify's own storage, execution logs and any tools you connect are separate.

Muken processes standard inference content in memory. Workers can reuse
cached prompt prefixes. Muken does not write prompts, outputs or tool content
to databases or logs, or use them for training. Muken retains usage and
billing metadata and applicable policy decisions, such as request IDs,
token counts, policy IDs and outcomes.

[Data retention](https://muken.ai/docs/platform/data-retention) ·
[Muken privacy policy](https://muken.ai/privacy) ·
[Contact](mailto:support@muken.ai)
