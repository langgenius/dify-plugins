# SAYOD 111 Radar for Dify

Use **Get Cached Domain Record** in a Dify workflow to retrieve a previously indexed company observation. The tool sends a hostname and a selected record type to the SAYOD 111 API. Records include source metadata when available.

## Setup and first lookup

Install the packaged plugin on a Dify instance that permits installation from this source. Add its tool to a workflow. Leave the optional credential empty for a public lookup. Set the domain to `coros.com` and the mode to `shopify`, then inspect the returned JSON. The `cached_at` and `source` fields describe the observation. A cache miss returns `cached_record_not_found`. Unknown or failed observations should remain unknown in downstream workflows.

Public access uses the service's preview limits. Use an existing direct SAYOD 111 key only with its authorized plan. Keys for Apify and RapidAPI work on their own platforms. For customer-operated catalog processing, use the [bounded Apify task](https://apify.com/sayod111/shopify-catalog-pricing-scraper/examples/authorized-store-catalog-ten-products) with an authorized storefront.

The plugin requires outbound HTTPS to api.sayod111.com. It does not fetch the submitted domain. [Source repository](https://github.com/sayod111/dify-plugin-sayod111) � [Privacy policy](PRIVACY.md)
