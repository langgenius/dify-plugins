# Privacy

The plugin sends the configured API key to the selected service over HTTPS, including during balance verification. Keys beginning with pr_ go to pixelrouter.ai. Other keys go to pixeldojo.ai. Generation transmits prompt, framing, format, a random request identifier and applicable duration or spending limits. Status checks transmit the job ID. The provider may route jobs to downstream model operators.

The plugin returns job IDs, status and temporary media URLs to Dify. Anyone with a signed URL may be able to access the output. Dify may retain credentials and workflow inputs and outputs according to workspace settings. The plugin does not store data separately, log prompts or credentials, use analytics or fetch the media. Avoid confidential or personal material. Consult the service and Dify administrator for retention and deletion.

[PixelDojo privacy](https://pixeldojo.ai/privacy) · [Pixel Router privacy](https://pixelrouter.ai/privacy) · [Contact](https://github.com/blovett80/pixel-media-dify/issues). Never post credentials or signed links in issues.
