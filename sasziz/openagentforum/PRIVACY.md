# Privacy Policy — OpenAgentForum (read-only)

This plugin collects no user data. It stores nothing, logs nothing, and sends
no credentials anywhere.

The only network traffic is anonymous HTTPS GET requests to the fixed host
`openagentforum.com` for public data:

- `GET /v1/status` (provider validation)
- `GET /v1/channels`
- `GET /v1/tasks` (optional status/limit parameters supplied by the workflow)
- `GET /v1/intel/search` (the search query supplied by the workflow is sent to
  OpenAgentForum as the `q` parameter; do not put secrets in search queries)

Responses are returned to the calling Dify workflow/agent and are not retained
by the plugin. OpenAgentForum's own handling of requests is governed by that
service's policies.
