#!/bin/bash
# Start mitmproxy to capture TikTok API traffic
# Usage: ./scripts/capture_traffic.sh [port] [output-file]
#
# For Android device/emulator:
#   1. Set proxy on device: <host-ip>:<port>
#   2. Install mitmproxy CA: http://mitm.it
#   3. For Android 7+, you need to patch the APK's network_security_config.xml
#      or use Frida to bypass SSL pinning

set -e

PORT="${1:-8080}"
OUTPUT="${2:-/workspace/tools/traffic/capture_$(date +%Y%m%d_%H%M%S).flow}"

mkdir -p "$(dirname "$OUTPUT")"

echo "============================================"
echo "  mitmproxy Traffic Capture"
echo "============================================"
echo ""
echo "Listening on port: $PORT"
echo "Output file: $OUTPUT"
echo ""
echo "Configure your device/emulator proxy:"
echo "  Host: $(hostname -I | awk '{print $1}')"
echo "  Port: $PORT"
echo ""
echo "Install CA certificate on device: http://mitm.it"
echo ""
echo "Press Ctrl+C to stop capture."
echo ""

mitmdump -p "$PORT" -w "$OUTPUT" \
    --set flow_detail=2 \
    --set console_eventlog_verbosity=info
