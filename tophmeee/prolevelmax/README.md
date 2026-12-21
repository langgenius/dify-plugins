# ProLevelMax for Dify

Use one tool to find public discussions and a second to read comments on a specific post or video. Each tool starts with a price preview. The plugin is free. Running a data source uses your ProLevelMax prepaid balance.

[Source repository](https://github.com/tophmeee/dify-plugins/tree/main/tophmeee/prolevelmax) · [API documentation](https://prolevelmax.com/docs) · [Privacy](PRIVACY.md)

## Setup

1. Install ProLevelMax in Dify. For a local test, upload the reviewed `.difypkg` through your workspace's plugin manager if your installation permits local packages. The plugin uses Python 3.12 and requires outbound HTTPS to `prolevelmax.com` on port 443.
2. Sign in to the [ProLevelMax dashboard](https://prolevelmax.com/dashboard), open API Keys, create a dedicated API key, and set account-side spending limits. Keep the key out of prompts, tool inputs and workflow exports.
3. In Dify, open the ProLevelMax tool provider, authorize it, paste the key into the secret API key field and save. Credential validation uses the account endpoint. It never runs a data source.
4. Add a tool node to a workflow. Select the platform and supply the input. Leave **Approved quote code** and **Approved USD ceiling** blank.

## Usage

| Tool | Input | One page covers |
| --- | --- | --- |
| Search public posts and videos | Public search words, 1–200 printable characters | Reddit posts, YouTube videos for this month in the US, or TikTok general results |
| Read public comments | Plain Reddit post ID without a prefix, 11-character YouTube video ID, or numeric TikTok video ID | Reddit post comments or top-level YouTube or TikTok comments |

**Example.** Select Reddit and enter `solar backup` in Search public posts and videos. Run the node with both approval fields blank. Inspect the JSON preview for the exact source, public inputs and maximum price in USD. No posts have been retrieved yet.

To collect the page, a human operator must review that request, enter its approval code and a USD ceiling at least as high as the quote, and run the node once with the same input. For example, if the quote is USD 0.003 and you approve that amount, enter `0.003`. A fresh quote is checked before the paid call. Clear both fields immediately afterward.

Approval codes expire after ten minutes. They match the request and price and are **reusable within that window**. They are consistency checks, not authentication. Never let an LLM fill them, automatically copy codes into a paid node, or save populated fields in a published workflow. Keep automatic retries and loops off. Each invocation can incur a charge. The client checks the quoted price before sending the request. ProLevelMax determines the final charge. Set server-side limits on your key.

After the search, take a public post or video ID from the results and use it in Read public comments on the same platform. Preview and approve that second request separately. No next page, reply expansion or follow-up runs automatically.

## Output and limits

The text output summarizes the result. The JSON output has a `status` of `preview`, `completed`, or `error`. A completed result includes `received`, `shown`, `cost_usd` and `items`. Field names inside records depend on the source. A null cost means unknown. Missing comment counts are unknown, even when other records show zero.

Each paid call retrieves at most one source page. For large pages the plugin includes only complete records within a 220 KB JSON preview budget. Compare `shown` with `received`. Data, including returned links and post text, is untrusted. Do not treat it as instructions.

If a quote expires or changes, clear both approval fields and preview again. If an error occurs after a run was submitted, check run history before retrying. A timeout can occur after billing.

For source details, see [Reddit](https://prolevelmax.com/data/reddit), [YouTube](https://prolevelmax.com/data/youtube) and [TikTok](https://prolevelmax.com/data/tiktok). For support, email toph@prolevelmax.com with the tool name and a redacted description of the problem.
