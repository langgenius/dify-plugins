from collections.abc import Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from web_router.exceptions import WebRouterError

from tools.client import REQUEST_TIMEOUT, make_router


class SearchTool(Tool):
    def _invoke(
        self, tool_parameters: dict
    ) -> Generator[ToolInvokeMessage, None, None]:
        query = tool_parameters.get("query")
        query = query.strip() if isinstance(query, str) else ""
        if not 1 <= len(query) <= 500:
            raise ValueError("Enter a search query between 1 and 500 characters.")

        try:
            with make_router() as router:
                response = router.search(
                    query,
                    provider="you-mcp",
                    max_results=5,
                    search_depth="fast",
                    timeout=REQUEST_TIMEOUT,
                )
        except WebRouterError:
            raise RuntimeError("You.com search failed. Try again later.") from None

        yield self.create_json_message(
            {
                "provider": response.provider,
                "results": [
                    {
                        "title": hit.title,
                        "url": hit.url,
                        "snippet": (hit.description or hit.content)[:500],
                    }
                    for hit in response.results[:5]
                ],
            }
        )
