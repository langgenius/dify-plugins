# Privacy

**Search the web** sends the query to You.com at `api.you.com`. **Extract page text** sends the supplied URL to Jina Reader at `r.jina.ai`; Jina Reader retrieves the page. The plugin runner also resolves the initial hostname for URL screening. The services receive normal request metadata, including the runner's network address. Their own policies govern their handling of those requests. [You.com privacy policy](https://you.com/privacy) · [Jina AI privacy policy](https://jina.ai/legal/)

The plugin does not add analytics or persist or log queries, submitted URLs, or returned content. It returns results to Dify. Your Dify deployment may store tool inputs and outputs in execution records. The plugin does not configure API keys or load provider credentials from the runner's environment.

Use public queries and page URLs. Leave out private information, secrets, and signed links.
