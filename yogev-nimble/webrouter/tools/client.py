from web_router import WebRouter

REQUEST_TIMEOUT = 20


def make_router() -> WebRouter:
    return WebRouter(use_environment=False)
