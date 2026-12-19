"""Fixed-origin generation and read-only receipt lookup."""

import json, math, re, uuid
from http.client import HTTPSConnection
from urllib.parse import urlsplit


def request(key, path, body=None, token=None):
    router = key.startswith("pr_")
    conn = HTTPSConnection("pixelrouter.ai" if router else "pixeldojo.ai", timeout=25)
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    if token:
        headers["Idempotency-Key"] = token
    try:
        conn.request(
            "POST" if body else "GET",
            ("/v1/" if router else "/api/v1/") + path,
            json.dumps(body) if body else None,
            headers,
        )
        res = conn.getresponse()
        if not 200 <= res.status < 300:
            raise ValueError()
        data = json.loads(res.read(524288))
        if router and data.get("sandbox") is not key.startswith("pr_test_"):
            raise ValueError()
        return data
    except Exception:
        raise RuntimeError(
            "Request failed. Check provider activity before submitting again."
        ) from None
    finally:
        conn.close()


def validate(key):
    if not key or key != key.strip():
        raise ValueError("Enter a provider key")
    if key.startswith("pr_"):
        if not re.fullmatch(r"pr_(test_[a-f0-9]{48}|live_[a-f0-9]{64})", key):
            raise ValueError("Invalid Router key")
        request(key, "balance")
    else:
        request(key, "credits")


def result(key, row, expected=None):
    router = key.startswith("pr_")
    ident = row.get("id" if router else "jobId") or expected
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", ident or "") or (
        expected and ident != expected
    ):
        raise ValueError("Unexpected receipt. Check activity before retrying.")
    status = row.get("status")
    data = dict(job_id=ident, status=status, sandbox=key.startswith("pr_test_"))
    if status == "completed":
        output = row.get("output") or {}
        url = (
            output
            if router
            else output.get("video") or (output.get("images") or [None])[0]
        )
        if data["sandbox"] and isinstance(url, str) and url.startswith("/media/"):
            url = "https://pixelrouter.ai" + url
        if (
            not isinstance(url, str)
            or urlsplit(url).scheme != "https"
            or not urlsplit(url).hostname
        ):
            raise ValueError("No media URL. Check receipt " + ident)
        data["url"] = url
    return data


def lookup(key, job_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", job_id):
        raise ValueError("Invalid job ID")
    return result(
        key,
        request(key, ("generations/" if key.startswith("pr_") else "jobs/") + job_id),
        job_id,
    )


def submit(key, prompt, kind, ratio, allow_live=False, cap=0.25):
    if not key or (not key.startswith("pr_test_") and allow_live is not True):
        raise ValueError("Enable paid requests explicitly or use a Router test key")
    if (
        kind not in ("image", "video")
        or ratio not in ("16:9", "9:16", "1:1")
        or not prompt.strip()
    ):
        raise ValueError("Check generation inputs")
    body = dict(prompt=prompt, aspect_ratio=ratio)
    if key.startswith("pr_"):
        cap = float(cap)
        if not math.isfinite(cap) or cap <= 0:
            raise ValueError("Set a positive USD limit")
        body.update(type=kind, model="auto", max_cost=cap)
        for _ in range(2):
            q = request(key, "quotes", body)
            price = q.get("cost_usd")
            model = q.get("model", "")
            if (
                q.get("type") != kind
                or not re.fullmatch(r"[\w.-]+/[\w.-]+", model)
                or body["model"] not in ("auto", model)
                or type(price) not in (float, int)
                or not 0 <= price <= body["max_cost"]
            ):
                raise ValueError("Unexpected or over-budget quote")
            body.update(model=model, max_cost=price or min(0.000001, cap))
        path = "generations"
    else:
        path = "models/p-" + kind + "/run"
        if kind == "video":
            body.update(duration=5, resolution="720p")
    return result(key, request(key, path, body, str(uuid.uuid4())))
