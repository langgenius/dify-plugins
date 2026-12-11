# Importly

Turn any video or audio link into files, transcripts and metadata, inside your Dify workflows and agents. Works with YouTube, TikTok, X, Instagram, podcasts and 1,000+ other sites, from Dify Cloud or your own server.

## Tools

- **Transcribe a video or audio link**: text plus timestamped segments. Uses the video's captions when it has them and speech-to-text when it doesn't.
- **Download a video or audio file**: a direct download link to the file (valid for 7 days), with title, duration and size. Audio only, quality and an H.264/AAC option for files that play everywhere.
- **Get video or audio metadata**: title, duration and thumbnail, or full metadata, without downloading.

## Setup

1. Create an API key at https://www.importly.io/dashboard/api-key (free to try, no card required).
2. In Dify, open Plugins, find Importly, and paste the key under Authorize.
3. Add a tool to a workflow or agent and pass it a link.

Each tool runs a paid job on your Importly balance; prices are at https://www.importly.io/pricing. Set **Max cost** on the transcribe and download tools to cap what one link can cost.

## Links

- Docs: https://www.importly.io/docs
- Source: https://github.com/importly-io/importly-integrations
- Contact: hello@importly.io
