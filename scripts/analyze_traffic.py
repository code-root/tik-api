#!/usr/bin/env python3
"""
Analyze captured mitmproxy traffic flows for TikTok API endpoints.
Usage: python3 scripts/analyze_traffic.py <flow-file>

Extracts:
- API endpoints and methods
- Request/response headers
- Request parameters and body
- Device signature parameters (X-Gorgon, X-Khronos, X-SS-STUB, etc.)
"""

import sys
import json
from pathlib import Path

try:
    from mitmproxy.io import FlowReader
    from mitmproxy.http import HTTPFlow
except ImportError:
    print("Error: mitmproxy not installed. Run: pip3 install mitmproxy")
    sys.exit(1)


TIKTOK_DOMAINS = [
    "api.tiktokv.com",
    "api16-normal-c-useast1a.tiktokv.com",
    "api16-normal-c-useast2a.tiktokv.com",
    "api22-normal-c-useast1a.tiktokv.com",
    "api22-normal-c-useast2a.tiktokv.com",
    "log.tiktokv.com",
    "mon.tiktokv.com",
    "ib.tiktokv.com",
    "webcast.tiktok.com",
    "mssdk.tiktokv.com",
]

SIGNATURE_HEADERS = [
    "x-gorgon",
    "x-khronos",
    "x-ss-stub",
    "x-ss-req-ticket",
    "x-tt-token",
    "x-bd-client-key",
    "x-bd-kmsv",
    "x-argus",
    "x-ladon",
    "x-helios",
    "x-tyhon",
    "x-tt-dm-status",
    "passport-sdk-version",
]


def analyze_flow(flow_file: str):
    flows = []
    with open(flow_file, "rb") as f:
        reader = FlowReader(f)
        for flow in reader.stream():
            if isinstance(flow, HTTPFlow) and flow.response:
                flows.append(flow)

    print(f"\nTotal flows captured: {len(flows)}")

    tiktok_flows = []
    for flow in flows:
        host = flow.request.host
        if any(domain in host for domain in TIKTOK_DOMAINS) or "tiktok" in host:
            tiktok_flows.append(flow)

    print(f"TikTok API flows: {len(tiktok_flows)}\n")

    for i, flow in enumerate(tiktok_flows, 1):
        req = flow.request
        resp = flow.response
        print(f"{'='*60}")
        print(f"[{i}] {req.method} {req.url[:120]}")
        print(f"    Status: {resp.status_code}")
        print(f"    Host: {req.host}")
        print(f"    Path: {req.path.split('?')[0]}")

        sig_headers = {}
        for h in SIGNATURE_HEADERS:
            val = req.headers.get(h)
            if val:
                sig_headers[h] = val

        if sig_headers:
            print(f"    Signature Headers:")
            for k, v in sig_headers.items():
                print(f"      {k}: {v[:80]}{'...' if len(v) > 80 else ''}")

        if req.query:
            print(f"    Query params: {len(req.query)} params")
            for k, v in list(req.query.items())[:10]:
                print(f"      {k}={v[:60]}{'...' if len(str(v)) > 60 else ''}")

        content_type = resp.headers.get("content-type", "")
        if "json" in content_type and resp.content:
            try:
                body = json.loads(resp.content)
                print(f"    Response (JSON): {json.dumps(body, ensure_ascii=False)[:200]}...")
            except json.JSONDecodeError:
                print(f"    Response: {len(resp.content)} bytes")
        else:
            print(f"    Response: {len(resp.content)} bytes ({content_type})")

        print()


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <flow-file>")
        print(f"  Example: {sys.argv[0]} tools/traffic/capture_20260317.flow")
        sys.exit(1)

    flow_file = sys.argv[1]
    if not Path(flow_file).exists():
        print(f"Error: File not found: {flow_file}")
        sys.exit(1)

    analyze_flow(flow_file)


if __name__ == "__main__":
    main()
