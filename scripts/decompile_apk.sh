#!/bin/bash
# Decompile APK using apktool (smali) and jadx (Java source)
# Usage: ./scripts/decompile_apk.sh <path-to-apk> [output-dir]

set -e

APK_PATH="${1:?Usage: $0 <path-to-apk> [output-dir]}"
OUTPUT_DIR="${2:-/workspace/tools/apk/decompiled}"

if [ ! -f "$APK_PATH" ]; then
    echo "Error: APK file not found: $APK_PATH"
    exit 1
fi

APK_NAME=$(basename "$APK_PATH" .apk)
SMALI_DIR="$OUTPUT_DIR/${APK_NAME}_smali"
JAVA_DIR="$OUTPUT_DIR/${APK_NAME}_java"

echo "============================================"
echo "  Decompiling: $(basename "$APK_PATH")"
echo "============================================"

echo ""
echo "[1/2] apktool (smali + resources) -> $SMALI_DIR"
apktool d "$APK_PATH" -o "$SMALI_DIR" -f 2>&1 | tail -3
echo ""

echo "[2/2] jadx (Java source) -> $JAVA_DIR"
jadx -d "$JAVA_DIR" "$APK_PATH" --no-res 2>&1 | tail -5
echo ""

echo "Done. Output directories:"
echo "  Smali:  $SMALI_DIR"
echo "  Java:   $JAVA_DIR"
