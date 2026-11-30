import planner
from executor import execute_request, redact

def invoke(name, parameters, credentials):
    try:
        if name == "execute_request":
            result = execute_request(credentials, **parameters)
        else:
            result = getattr(planner, name)(**parameters)
    except planner.InputError as error:
        result = {"ok": False, "error": str(error), "request_sent": False}
    except (TypeError, KeyError, ValueError, OverflowError, RecursionError):
        result = {"ok": False, "error": "Invalid tool arguments", "request_sent": False}
    return redact(result, credentials.get("api_key", ""))
