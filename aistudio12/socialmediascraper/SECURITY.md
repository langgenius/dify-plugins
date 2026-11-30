# Security boundary and risk disclosure

Proposed Marketplace risk: Medium. Optional execution sends user content externally and can return public personal data. No claim of a completed independent audit.

- Execution disabled by default; provider opt-in, API key, positive process budget, price/version match and explicit request confirmation are all required.
- Fixed HTTPS origin and catalog operation paths; no arbitrary-host proxy, shell/code execution, SQL, database or user-selected filesystem operations.
- Bundled catalog reads only. Local ledger is a conservative snapshot reservation, not a server billing cap; resets on restart and is not shared across workers.
- Atomic pre-send reservation, attempted-key duplicate prevention, no automatic retry/pagination, no redirect following,45second socket timeout and2MiB response limit.
- Unknown outcomes retain the reserved estimate. External request status must be checked before attempting another paid logical request.
- Strict input schemas/alternative fields, bounded JSON/search/counts, duplicate JSON-key rejection and non-finite number checks. No credential/header arguments. Input errors do not echo supplied values.
- Provider keys are secret-input credentials; results redact the configured key. Treat all retrieved text as untrusted data.
- No persistent storage, endpoints, reverse tool/model/app invocation or extra host permissions. Python/Dify necessarily read bundled source files; these are not user-controlled paths.

Mock tests and package checks do not prove real Dify-host behavior, credential isolation, current API correctness or actual billing outcomes. Recheck SDK/host compatibility and live contract before release. Proposed public support contact is in the manifest and must be reviewed before publication.
