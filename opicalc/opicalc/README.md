# OpiCalc for Dify

Search structured clinical drug data and look up a drug pair using the OpiCalc API. Results are reference information for review and do not establish clinical safety.

## Setup

Create an API key at https://www.opicalc.com/developers, install the plugin in Dify, then enter the key in the provider credentials. Access depends on your API plan. Use only drug names and avoid patient identifiers.

The tools return the API's JSON response. A missing interaction match does not establish that a combination is safe. Verify results independently before clinical use.

## Development

Use Python 3.12 and the Dify plugin CLI. Install requirements, configure a Dify debug connection as described in the Dify plugin documentation, and run `python -m main`. Package with `dify plugin package ./opicalc` from the parent directory.

Source and support: https://github.com/jjingofarouk/opicalc-api-examples/tree/main/dify/opicalc and hello@opicalc.com. Privacy details are in PRIVACY.md.
