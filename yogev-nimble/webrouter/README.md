# WebRouter for Dify

Add **Search the web** and **Extract page text** to a Dify workflow, chatflow, or agent. Both tools use the WebRouter Python SDK.

## Setup

1. In Dify, open **Plugins → Install Plugin → Local Package** and select `webrouter-0.1.0.difypkg`.
2. Add a **WebRouter** tool to a workflow or enable it in an agent. The tools need no API keys or account setup.
3. Allow outbound HTTPS from the plugin runner to `api.you.com` and `r.jina.ai`. Extraction also resolves the supplied hostname through the runner's DNS.

## Usage

- **Search the web** sends one query of up to 500 characters to You.com. It returns up to five results with titles, URLs, and snippets in the tool's JSON output.
- **Extract page text** sends one public HTTPS URL to Jina Reader. It returns the title, URL, and up to 12,000 characters of Markdown in the tool's JSON output. Check `truncated` before treating the result as the full page.

Each tool uses one named service with a 20-second SDK timeout and no fallback. Availability depends on the service's anonymous endpoint. Extraction screens the initial URL. Jina Reader controls its own network resolution and redirect handling. Treat returned web content as untrusted.

See [PRIVACY.md](PRIVACY.md) for what each service receives.

[Plugin source](https://github.com/langgenius/dify-plugins/tree/main/yogev-nimble/webrouter) · [Contact](mailto:support@nimbleway.com) · [WebRouter SDK](https://github.com/Nimbleway/webrouter)
