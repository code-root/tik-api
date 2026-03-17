# AGENTS.md

## Cursor Cloud specific instructions

This repository (`tik-api`) provides tools for analyzing TikTok's Android APK and API communications.

### Installed Tools

| Tool | Version | Path | Purpose |
|------|---------|------|---------|
| Android SDK CLI | latest | `/opt/android-sdk/` | APK management, `adb`, `apksigner`, `aapt` |
| apktool | 2.7.0 | system | APK decompilation (smali + resources) |
| jadx | 1.5.1 | `/opt/jadx/bin/jadx` | APK decompilation (Java source) |
| mitmproxy | 12.2.1 | `~/.local/bin/mitmdump` | HTTPS traffic interception |
| frida | 17.8.2 | `~/.local/bin/frida` | Runtime instrumentation / SSL pinning bypass |
| keytool | JDK 21 | system | Certificate extraction |

### Environment Variables

These are set in `~/.bashrc`:
```
ANDROID_HOME=/opt/android-sdk
PATH includes: $ANDROID_HOME/cmdline-tools/latest/bin, $ANDROID_HOME/platform-tools, $ANDROID_HOME/build-tools/35.0.0, /opt/jadx/bin, ~/.local/bin
```

### Key Scripts

- `scripts/extract_signature.sh <apk>` — Extract APK signing certificate (shell)
- `scripts/extract_tiktok_signature.py <apk>` — Full signature analysis with JSON output (Python)
- `scripts/decompile_apk.sh <apk>` — Decompile APK to smali + Java source
- `scripts/capture_traffic.sh [port]` — Start mitmproxy for traffic capture
- `scripts/tiktok_proxy_addon.py` — mitmproxy addon that filters/logs TikTok API traffic
- `scripts/ssl_bypass_frida.js` — Frida script to bypass SSL pinning on TikTok
- `scripts/analyze_traffic.py <flow>` — Analyze captured mitmproxy flow files

### Caveats

- **No KVM/hardware virtualization** in cloud VM — Android emulator cannot run with HW accel. Use a physical device or local emulator connected via `adb connect`.
- **TikTok APK not bundled** — download manually and place in `tools/apk/`. The APK cannot be auto-downloaded from CDNs.
- **SSL pinning** — TikTok uses certificate pinning. Use `scripts/ssl_bypass_frida.js` with Frida or patch `network_security_config.xml` via apktool.
- **mitmproxy CA** — for Android 7+, system CA certs require root or APK patching. Install CA from `http://mitm.it` on the device.

### Workflow: Extract TikTok Signature

```bash
# Place TikTok APK in tools/apk/
python3 scripts/extract_tiktok_signature.py tools/apk/tiktok.apk
```

### Workflow: Capture API Traffic

```bash
# 1. Start proxy with TikTok filter addon
mitmdump -p 8080 -s scripts/tiktok_proxy_addon.py

# 2. On device/emulator: set proxy to <VM_IP>:8080, install CA from http://mitm.it
# 3. Run Frida SSL bypass:
frida -U -f com.zhiliaoapp.musically -l scripts/ssl_bypass_frida.js --no-pause

# 4. Analyze captured traffic:
python3 scripts/analyze_traffic.py tools/traffic/tiktok_api_log.jsonl
```
