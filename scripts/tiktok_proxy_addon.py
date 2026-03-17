"""
mitmproxy addon to filter and log TikTok API traffic in real-time.
Usage: mitmdump -p 8080 -s scripts/tiktok_proxy_addon.py

Captures TikTok API requests with their:
- Full URL, method, headers
- Device signature headers (X-Gorgon, X-Khronos, X-Argus, etc.)
- Request/response bodies (JSON)
- Writes structured logs to tools/traffic/tiktok_api_log.jsonl
"""

import json
import os
import time
from datetime import datetime
from mitmproxy import http, ctx

LOG_DIR = "tools/traffic"
LOG_FILE = os.path.join(LOG_DIR, "tiktok_api_log.jsonl")

TIKTOK_HOSTS = [
    "tiktokv.com",
    "tiktok.com",
    "musical.ly",
    "byteoversea.com",
    "ibytedtos.com",
    "byteimg.com",
    "ibyteimg.com",
    "pstatp.com",
    "tiktokcdn.com",
]

SIGNATURE_HEADERS = [
    "x-gorgon", "x-khronos", "x-ss-stub", "x-ss-req-ticket",
    "x-tt-token", "x-bd-client-key", "x-bd-kmsv",
    "x-argus", "x-ladon", "x-helios", "x-tyhon",
    "x-tt-dm-status", "passport-sdk-version",
    "x-tt-store-idc", "x-tt-store-region",
    "sdk-version", "x-tt-trace-id",
]

IMPORTANT_PARAMS = [
    "device_id", "iid", "device_type", "device_brand",
    "os_version", "app_version", "version_code",
    "channel", "aid", "region", "carrier_region",
    "language", "locale", "ac", "os_api",
]


def is_tiktok(host: str) -> bool:
    return any(domain in host for domain in TIKTOK_HOSTS)


class TikTokLogger:
    def __init__(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        self.count = 0

    def response(self, flow: http.HTTPFlow):
        if not is_tiktok(flow.request.host):
            return

        self.count += 1
        req = flow.request
        resp = flow.response

        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "index": self.count,
            "method": req.method,
            "url": req.url,
            "host": req.host,
            "path": req.path.split("?")[0],
            "status_code": resp.status_code,
        }

        sig = {}
        for h in SIGNATURE_HEADERS:
            val = req.headers.get(h)
            if val:
                sig[h] = val
        if sig:
            entry["signature_headers"] = sig

        all_headers = dict(req.headers)
        entry["request_headers"] = all_headers

        params = {}
        for k, v in req.query.items():
            params[k] = v
        if params:
            entry["query_params"] = params
            device_params = {k: v for k, v in params.items() if k in IMPORTANT_PARAMS}
            if device_params:
                entry["device_info"] = device_params

        content_type = resp.headers.get("content-type", "")
        if "json" in content_type and resp.content:
            try:
                entry["response_body"] = json.loads(resp.content)
            except json.JSONDecodeError:
                entry["response_size"] = len(resp.content)
        else:
            entry["response_size"] = len(resp.content) if resp.content else 0

        entry["response_headers"] = dict(resp.headers)

        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

        path_short = req.path.split("?")[0]
        ctx.log.info(
            f"[TikTok #{self.count}] {req.method} {path_short} "
            f"-> {resp.status_code} "
            f"({'SIGNED' if sig else 'unsigned'})"
        )


addons = [TikTokLogger()]
