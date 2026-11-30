# Development and host verification

Use an isolated Python3.12 environment and `pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v`. Tests use mock transports; never provide a real customer key. The SDK registration test loads actual provider/tool YAML and Python classes. This is local SDK testing, not a Dify app session.

Package from the parent directory with the official CLI: `dify plugin package ./socialmediascraper-dify-plugin`. `.difyignore` excludes tests, caches, environments and local secrets from runtime distribution. Run the current official Marketplace Toolkit validator on the resulting .difypkg; inspect every warning, including the paid-API/financial-wording warning. Do not suppress safety findings to obtain a pass.

In an isolated Dify Cloud or current Community Edition test workspace, verify: provider connection with paid execution disabled, catalog search/filter/pagination, required-field and JSON error outputs, GET/POST previews and price fields, user-controlled confirmation defaults, disabled execution denial, mocked or approved test-account execution, API error/timeout behavior and returned untrusted-data handling. No such application-level test has been completed. Mocked requests are not paid end-to-end evidence.

Only the account owner can decide to configure live credentials and approve a billable call. No account recharge or purchase is part of this project. Review multi-worker budget limitations in README. Publish the actual source repository and review contact metadata before a Marketplace submission; the manifest repo currently points to the planned unpublished destination. The minimum Dify host version is intentionally unspecified until tested.


## Cloud observation (2026-11-30)

The original development package was installed in Dify Cloud and three offline tools plus one invalid-input preview were exercised as private Workflow nodes. See README for the exact scope. Community Edition, paid execution and minimum host version remain untested. This does not establish Marketplace approval.
