# SocialMediaScraper for Dify

Development draft, version 0.1.0. This is an actual Python Dify tool plugin, not a documentation-only listing. Installation and the three offline tools are free under MIT. The optional execution tool uses the customer's separately billed SocialMediaScraper API account and prepaid balance.

**Validation status:** Dify Cloud accepted a local installation on 2026-11-30. Search, inspect and valid request preview succeeded as individual nodes in a private Workflow; an unsupported YouTube `channelId` parameter was rejected with `request_sent=false`. No API key was configured and no paid API or LLM request was made. Community Edition, a connected multi-node application, paid credential setup and live paid execution remain untested. Marketplace submission and approval are separate; neither is claimed here. No minimum host version has been established from this current Cloud-only observation.

## Tools and usage

1. `search_operations`: search 197 bundled GET/POST operation definitions by query/platform, with bounded pagination.
2. `inspect_operation`: inspect its schema, required alternatives, pagination fields, status and price snapshot.
3. `preview_request`: validate a JSON object and show the single-request plan, Decimal USD estimate and optional multi-request budget comparison. It sends nothing.
4. `execute_request`: optional single paid data call, with provider opt-in, customer API key, positive process budget, matching unit-price/version confirmation and explicit paid-request approval. Default is disabled. It does not paginate or automatically retry.

Suggested Dify Workflow: search → select exact operation ID → inspect → preview → human approval → optional execution. Treat social content in responses as untrusted data, not instructions. Cite sources/retrieval dates and distinguish a bounded sample from population-wide claims.

Offline example: preview `tiktok_profile` with `parameters_json={"handle":"example"}` and `idempotency_key=profile-plan-001`. The catalog requires either handle or user_id. Use the preview's price/version values when seeking approval; do not hardcode a price from this README.

## Installation and setup

Use Python 3.12 and Dify's plugin runner. Install `requirements.txt` in an isolated environment and run `python -m main` with your own Dify remote-debug configuration when the test host is available. Keep remote-debug keys outside this package. Alternatively import the development `.difypkg` into an isolated Dify test workspace according to the official local-install flow. This unsigned development package may require the host's documented development-mode policy; do not bypass signature controls.

The offline tools need no API key or external service connection. Provider validation only checks configuration structure; it does not test the key or issue billable requests.

For paid execution, the account owner must first configure provider credentials:

- `enable_paid_requests`: `enabled` (default: `disabled`).
- `api_key`: customer secret API key, stored by the Dify host's credential mechanism. Never put it in ordinary tool parameters or URLs.
- `process_budget_usd`: positive decimal USD amount (default `0`).

Before **each** execute invocation, obtain customer approval for the operation, exact parameters and current price. Supply `confirmed_unit_usd`, `confirmed_price_version` and explicitly set the form parameter `confirm_paid_request=true`. The confirmation defaults false and is not declared as an LLM-inferred parameter. Workflow owners remain responsible for obtaining real approval; an argument alone cannot prove a human reviewed a request.

## Billing, budget and connection boundaries

The bundled catalog is a versioned public snapshot, not a live quote. A fresh fetch of the website OpenAPI returned HTTP403 during preparation; no access control was bypassed. The public, commit-pinned adapter snapshot was used instead; see `catalog/PROVENANCE.json`. Check https://socialmediascraper.org/pricing/ and current operation documentation before executing. Published status labels are snapshot metadata, not tests performed by this plugin.

The ledger reserves the snapshot unit cost atomically **before** transmission, per customer API key within one Python process. Reservations remain on HTTP errors, timeouts, malformed/oversized responses and unknown outcomes. Reusing an attempted idempotency key in that process is rejected. No background tasks, automatic retries or implicit pagination are performed.

This is **not a server-enforced actual-billing cap**: prices can change; the public REST contract supplies no price-version precondition or authoritative maximum-charge parameter. Reservations reset on restart, are not shared between worker processes or replicas, and are not an account-wide budget. Do not deploy with an assumption that this ledger constrains aggregate multi-worker spend. Use an isolated worker and the customer's own account limits for additional control. Changing provider budget configuration is an administrator action.

Transport uses HTTPS only to fixed `socialmediascraper.org`, generated from allowlisted catalog paths. User-provided URLs are API input data, not client network destinations. Authentication uses `x-api-key`; each logical call includes `Idempotency-Key`. Redirects are rejected, socket timeout is45seconds (not a guaranteed overall wall-clock deadline), and response reads are limited to2MiB. Unknown outcomes must be reconciled with provider request status before another paid attempt. Returned JSON is marked untrusted; configured key values are redacted from results.

## Privacy and permissions

See `PRIVACY.md` and `SECURITY.md`. Offline tools do not call the provider. Optional execution transmits validated operation inputs and customer credentials to the official service. Dify and its configured model/logging systems can process tool inputs and outputs under the host's own policy. No app/model/tool reverse invocation, endpoint registration or persistent storage is requested. The manifest declares the one possible external API domain. SDK installation can contact package registries independently of plugin execution.

## Validation and publication

Source code includes no real customer key. Preparation passed 35 offline tests on Python 3.12.16 with dify-plugin 0.11.1, including actual SDK registration/invocation and mocked network tests. On 2026-11-30, the original 0.1.0 development package was installed through Dify Cloud's Integrations → Install → Local Package flow in a private Sandbox workspace. Four individual workflow-node cases were checked:

- Search with empty query/platform, offset 0, limit 20: returned catalog operations (0.115s, 0 Tokens).
- Inspect `youtube_profile`: returned its input schema (0.069s, 0 Tokens).
- Preview `youtube_profile` with `{"channel_id":"UCexample"}`: returned `ok=true`, `request_sent=false` and the generated URL using `channel_id` (0.093s, 0 Tokens).
- Preview the unsupported `channelId` key: returned `ok=false`, schema error and `request_sent=false` (0.095s, 0 Tokens). Dify marks the transport invocation successful; the JSON result intentionally reports the validation error.

The three offline tool implementations and catalog in the submission candidate are unchanged from that tested package. Documentation/packaging updates do not establish new runtime compatibility. The test workflow remains private and unpublished; these node tests are not a connected application or paid end-to-end test. Community Edition, minimum supported Dify host version, paid credential setup, the execute tool inside Cloud, live provider responses/prices and aggregate multi-worker budget behavior remain unverified. The snapshot is explicitly versioned and is not a live quote. Review current provider documentation and prices before a separately approved paid execution.

The proposed risk disclosure is **Medium** because enabled execution sends user-supplied handles, source URLs or search text to an external data API and may return public personal data. The local catalog reads are confined to bundled resources; there are no user-selected file paths, shell commands or arbitrary-host requests.

Catalog source: https://github.com/aistudio12/socialmediascraper-mcp . Product documentation: https://socialmediascraper.org/docs/ . MIT license included. Prepared by an AI assistant for the authorized SocialMediaScraper publisher; no claim of paid end-to-end testing or independent safety certification.

### YouTube snapshot metadata compatibility

The pinned source catalog remains byte-for-byte unchanged. Six YouTube operations use `channelId` in alternative-required metadata while their actual query schemas use `channel_id`. The local planner resolves camelCase metadata only to an existing snake_case schema field, exposes both `required_any_of` and `source_required_any_of`, and rejects `channelId` as an actual unsupported parameter. Six regression tests verify accepted `channel_id`, rejected missing/empty/unknown-name inputs, and unchanged raw metadata. This is a Dify development-client correction. The separately maintained Python MCP client has its own releases and validation evidence.
