# Didit verification status for Dify

Read an existing verification session by UUID using a scoped Didit Sessions read API key. The tool returns found, session_id and status; it does not create or modify verification sessions.

## Setup

1. Create a scoped Sessions read API key in https://business.didit.me/ using https://docs.didit.me/console/api-keys. Use a Sandbox app and synthetic data for testing.
2. Install didit-0.0.1.difypkg in Dify and enter the API key in the provider secret field. Never put keys in prompts, workflow inputs, or source.
3. Add Get Didit session status to a workflow and supply a known session UUID. An unknown UUID returns found: false. Outbound HTTPS access to verification.didit.me is required.

## Data and security

The plugin sends the configured API key and session UUID to the fixed Didit HTTPS endpoint. It processes the API response in memory and returns only the matching UUID and status. It has no plugin-managed storage or telemetry; Dify may retain inputs and outputs under its own settings. See [PRIVACY.md](PRIVACY.md), https://didit.me/terms/privacy-policy and https://didit.me/contact/.

## Source and support

Source: https://github.com/erikhsu-create/dify-plugins/tree/main/didit/didit
Contact: erik.hsu@didit.me
Publisher: didit, managed through the Didit corporate account.

## Validation scope

Dify Cloud Sandbox validation was completed on 17 November 2026 with synthetic data: a known session returned found: true and Approved; an unknown UUID returned found: false. This historical runtime test has not been repeated for this documentation-only repack. Dify Community Edition has not been tested. The runtime code is unchanged.
