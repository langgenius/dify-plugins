The plugin sends the bearer key and request parameters (email channel,
expiry, identity ID and timestamps as applicable) to api.usehumanless.com
over HTTPS. Humanless stores inboxes and incoming email under the account's
[privacy policy](https://usehumanless.com/privacy). The API may return
sensitive messages to the plugin in memory. The plugin emits only the
new inbox address, ID and expiration or a delivery status and timestamp.
Dify may retain inputs and outputs in workflow history. Use synthetic data.
The plugin has no separate storage, logging or analytics.
