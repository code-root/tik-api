#!/bin/bash
# Extract APK signing certificate, SHA-256 digest, and full certificate info
# Usage: ./scripts/extract_signature.sh <path-to-apk>

set -e

APK_PATH="${1:?Usage: $0 <path-to-apk>}"

if [ ! -f "$APK_PATH" ]; then
    echo "Error: APK file not found: $APK_PATH"
    exit 1
fi

echo "============================================"
echo "  APK Signature Analysis: $(basename "$APK_PATH")"
echo "============================================"
echo ""

echo "--- apksigner verify --print-certs ---"
apksigner verify --print-certs "$APK_PATH" 2>&1 | grep -E "^Signer|certificate (DN|SHA)" || true
echo ""

echo "--- keytool certificate details ---"
keytool -printcert -jarfile "$APK_PATH" 2>&1
echo ""

echo "--- Package info (aapt) ---"
aapt dump badging "$APK_PATH" 2>&1 | grep -E "^package:|^application-label:|^sdkVersion:|^targetSdkVersion:" || true
echo ""

echo "Done."
