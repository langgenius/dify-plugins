# Data processing

The tool sends the entered business hostname, selected mode and a cache-only flag to api.sayod111.com over HTTPS. An optional direct API key is sent to that same host in the Authorization header. Credential validation calls the account endpoint. Dify manages the configured credential and workflow history under the operator's settings. The plugin does not persist requests, forward conversations or contact the entered hostname. Treat returned company data and timestamps according to your organization's retention policy.

[SAYOD 111 provenance information](https://sayod111.com/provenance.html)
