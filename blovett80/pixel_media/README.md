# PixelDojo and Pixel Router for Dify

Create a still or clip in a workflow and check the result in another node. The two tools separate paid generation from read-only polling so a long video can finish without holding a Dify request open.

[Source code](https://github.com/blovett80/pixel-media-dify) · [Contact and support](https://github.com/blovett80/pixel-media-dify/issues) · [Privacy](PRIVACY.md)

## Credentials

Install the release package in Dify's Plugins screen if your workspace allows local packages. Add one credential per service. The plugin requires outbound HTTPS to pixelrouter.ai or pixeldojo.ai. It does not require an external server of your own.

- [Pixel Router](https://pixelrouter.ai/docs) keys start with pr_. Start with a pr_test_ key and simulated funds. Sandbox returns saved examples. Live requests use prepaid funds. Auto routing quotes a model, checks its price again and applies a per-request USD ceiling.
- [PixelDojo](https://pixeldojo.ai/api-platform/api-keys) uses a different key and charges credits. Every key without the pr_ prefix goes to PixelDojo. Check the key before saving. Use only keys issued by these services. P-Image creates a still. P-Video creates five seconds at 720p. Check [rates](https://pixeldojo.ai/api/v1/models) before enabling paid requests. The Router ceiling does not apply to PixelDojo.

## Example workflow

1. Connect a User Input text field to the **Generate media** prompt. Select an image or video and aspect ratio. Try “Cloud shadows over a vineyard” with a sandbox credential. Paid requests are disabled by default. If enabled, each invocation can charge your workspace. Disable automatic retries on this node.
2. Save the returned JSON job_id. If status is completed, use the url immediately. Otherwise, pass job_id into **Check media status** with the same credential. Poll only that node at intervals of at least five seconds. Limit iterations and stop on completion or failure.
3. Copy the temporary HTTPS result into trusted storage before it expires. If submission times out, check the provider dashboard before running it again. This plugin never automatically resubmits a generation.

## Development

Use Python 3.12 and install requirements.txt. Run python -m unittest and package the runtime directory with the Dify CLI. The SDK and mocked API tests do not cover hosted execution.
