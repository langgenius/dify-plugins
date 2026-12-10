# Didit verification status tool data flow

The tool uses the API key configured in Dify and sends a session UUID over HTTPS to Didit’s verification API. The API can return other fields from the session. The tool processes the response in memory and returns only the matching UUID and status, plus a flag that indicates whether the session was found. It has no plugin-managed storage or telemetry. A Dify installation may retain workflow inputs and outputs under its own settings and policies.

Use a scoped, revocable key with the minimum Sessions read permissions required by your workflow. For sandbox testing, use synthetic data. For Didit’s handling of verification data and privacy requests, see [Didit’s privacy policy](https://didit.me/terms/privacy-policy) and [support](https://didit.me/contact/).
