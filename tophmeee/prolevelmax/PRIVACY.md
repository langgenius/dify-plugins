# ProLevelMax plugin privacy

This plugin processes the public search terms or content IDs that you provide, a platform choice, a price ceiling and an approval code. Public results can include personal data such as usernames, publicly posted text, channel IDs, avatar links, timestamps and engagement figures. Do not submit private conversations, sensitive personal information, cookies or login details. Only process data you are authorized to use.

## Network and data sharing

Dify supplies the configured ProLevelMax API key to the plugin. The plugin sends it as an authentication header only to fixed HTTPS endpoints on prolevelmax.com. It does not follow redirects, fetch user-provided URLs or contact an analytics service.

| Endpoint | Purpose and information |
| --- | --- |
| GET /v1/whoami | Validates credentials. Account details returned during validation are not output. |
| POST /v1/inspect | Receives the source ID, public query or content ID, and source options to obtain a price. |
| POST /v1/run | Receives the approved request to retrieve one public page. This may use prepaid credit. |

Approval codes and budget fields are checked locally. The plugin returns the preview or public results, selected source, status, run ID when available and charge information to Dify. It excludes the response envelope's wallet and download details. A workflow may send output to an AI provider or other downstream service selected by its operator.

ProLevelMax may share the minimum necessary request information with its infrastructure and data providers to fulfill data jobs. See the [ProLevelMax Privacy Policy](https://prolevelmax.com/privacy) for collection, sharing and retention details. See the [Dify privacy policy](https://dify.ai/privacy) for Dify Cloud. For self-hosted Dify, consult your workspace administrator.

## Storage, retention and choices

Plugin code does not create persistent data storage, log queries or credentials, or sell data. In-memory processing lasts for the invocation. Dify may retain credentials, workflow configuration, inputs and outputs under the workspace's policies. ProLevelMax retains usage, billing and run data under its own policy. Clear approval fields after use, restrict workflow history access and remove credentials in Dify when no longer needed.

Revoke a key, export account data or close the account from the [dashboard](https://prolevelmax.com/dashboard). Contact toph@prolevelmax.com about access, correction or deletion. Do not email credentials.
