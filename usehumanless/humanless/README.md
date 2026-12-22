# Humanless for Dify

Check whether an app you control sent its staging email. The workflow
can branch on delivery without passing a message body to a model.

1. Install the package and save a [Humanless API key](https://app.usehumanless.com/?via=dify)
   as the provider credential. Allow HTTPS to api.usehumanless.com. Validation
   reads the first page of identities (limit 1) and discards it. Use read
   permission and, for new inboxes, create permission.
2. Run Create a test inbox once. Pass its email to your staging app.
   Each one-hour inbox uses your allowance or [prepaid credits](https://usehumanless.com/pricing).
   Avoid automatic retries on creation.
3. Record the Unix time in milliseconds just before triggering the send.
   Pass it as since_ms with the returned identity_id to Check email delivery.
4. Branch on status. received includes received_at. On timeout you can retry
   with the same boundary. On approval_pending wait for the owner. Stop on
   HTTP 429. Use separate inboxes for parallel sends.

[API reference](https://usehumanless.com/docs/api.md) ·
[Source](https://github.com/usehumanless/integrations/tree/workflow-connectors/dify) · hello@usehumanless.com
