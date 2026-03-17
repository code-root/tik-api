# tik-api

TikTok Android APK analysis and API traffic interception toolkit.

## Tools

| Tool | Purpose |
|------|---------|
| `apksigner` | APK signature verification & certificate extraction |
| `apktool` | APK decompilation (smali + resources) |
| `jadx` | APK decompilation (Java source code) |
| `mitmproxy` | HTTPS traffic interception proxy |
| `frida` | Runtime instrumentation & SSL pinning bypass |
| `adb` | Android Debug Bridge |
| `aapt` | Android Asset Packaging Tool |

## Quick Start

### 1. Extract APK Signature

```bash
# Using shell script
bash scripts/extract_signature.sh path/to/tiktok.apk

# Using Python (full analysis + JSON output)
python3 scripts/extract_tiktok_signature.py path/to/tiktok.apk
```

### 2. Decompile APK

```bash
bash scripts/decompile_apk.sh path/to/tiktok.apk [output-dir]
```

### 3. Capture API Traffic

```bash
# Start proxy with TikTok API filter
mitmdump -p 8080 -s scripts/tiktok_proxy_addon.py

# On Android device: set Wi-Fi proxy to <your-ip>:8080
# Install CA certificate: http://mitm.it

# Bypass SSL pinning with Frida
frida -U -f com.zhiliaoapp.musically -l scripts/ssl_bypass_frida.js --no-pause
```

### 4. Analyze Captured Traffic

```bash
python3 scripts/analyze_traffic.py tools/traffic/capture.flow
```

## Directory Structure

```
tik-api/
├── scripts/
│   ├── extract_signature.sh          # APK signature extraction (shell)
│   ├── extract_tiktok_signature.py   # APK signature extraction (Python)
│   ├── decompile_apk.sh             # APK decompilation
│   ├── capture_traffic.sh           # Traffic capture launcher
│   ├── tiktok_proxy_addon.py        # mitmproxy TikTok filter addon
│   ├── ssl_bypass_frida.js          # Frida SSL pinning bypass
│   └── analyze_traffic.py           # Traffic analysis tool
├── tools/
│   └── apk/                         # Place APK files here
├── config/                           # Configuration files
├── requirements.txt                  # Python dependencies
└── AGENTS.md                        # Cloud agent instructions
```

## Requirements

- Java 11+ (OpenJDK 21 recommended)
- Python 3.10+
- Android SDK (platform-tools, build-tools)

### Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

## TikTok API Signature Headers

Key headers captured by the traffic analysis tools:

| Header | Description |
|--------|-------------|
| `X-Gorgon` | Request signature (device-generated) |
| `X-Khronos` | Timestamp component of signature |
| `X-Argus` | Enhanced request signature |
| `X-Ladon` | Additional signature parameter |
| `X-SS-STUB` | MD5 hash of POST body |
| `X-SS-REQ-TICKET` | Request timestamp ticket |
| `X-TT-Token` | Session token |
| `X-BD-Client-Key` | Client encryption key |
