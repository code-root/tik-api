#!/usr/bin/env python3
"""
Extract TikTok APK signing certificate details.
Usage: python3 scripts/extract_tiktok_signature.py <path-to-tiktok-apk>

Extracts:
- Certificate DN, SHA-256, SHA-1, MD5 digests
- Public key info
- Signing scheme versions (v1/v2/v3)
- Package name, version code, version name
"""

import subprocess
import sys
import json
import re
from pathlib import Path


def run_cmd(cmd: list[str]) -> str:
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout + result.stderr
    except FileNotFoundError:
        return f"Error: {cmd[0]} not found. Install Android SDK build-tools."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out."


def extract_apksigner_info(apk_path: str) -> dict:
    output = run_cmd(["apksigner", "verify", "--print-certs", "-v", apk_path])
    info = {"raw_output": output, "signers": [], "schemes": []}

    for match in re.finditer(r"Signer #(\d+) certificate DN: (.+)", output):
        signer = {"id": int(match.group(1)), "dn": match.group(2)}
        sha256 = re.search(rf"Signer #{signer['id']} certificate SHA-256 digest: (\w+)", output)
        sha1 = re.search(rf"Signer #{signer['id']} certificate SHA-1 digest: (\w+)", output)
        md5 = re.search(rf"Signer #{signer['id']} certificate MD5 digest: (\w+)", output)
        if sha256:
            signer["sha256"] = sha256.group(1)
        if sha1:
            signer["sha1"] = sha1.group(1)
        if md5:
            signer["md5"] = md5.group(1)
        info["signers"].append(signer)

    for scheme in ["v1", "v2", "v3", "v4"]:
        if f"Verified using {scheme} scheme" in output:
            verified = "true" in output.split(f"Verified using {scheme} scheme")[1][:20].lower()
            info["schemes"].append({"scheme": scheme, "verified": verified})

    return info


def extract_aapt_info(apk_path: str) -> dict:
    output = run_cmd(["aapt", "dump", "badging", apk_path])
    info = {}

    pkg_match = re.search(r"package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'", output)
    if pkg_match:
        info["package_name"] = pkg_match.group(1)
        info["version_code"] = pkg_match.group(2)
        info["version_name"] = pkg_match.group(3)

    sdk_match = re.search(r"sdkVersion:'(\d+)'", output)
    if sdk_match:
        info["min_sdk"] = int(sdk_match.group(1))

    target_match = re.search(r"targetSdkVersion:'(\d+)'", output)
    if target_match:
        info["target_sdk"] = int(target_match.group(1))

    label_match = re.search(r"application-label:'([^']+)'", output)
    if label_match:
        info["app_label"] = label_match.group(1)

    return info


def extract_keytool_info(apk_path: str) -> str:
    return run_cmd(["keytool", "-printcert", "-jarfile", apk_path])


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <path-to-tiktok-apk>")
        print(f"\nExample: {sys.argv[0]} tools/apk/tiktok.apk")
        sys.exit(1)

    apk_path = sys.argv[1]
    if not Path(apk_path).exists():
        print(f"Error: APK not found: {apk_path}")
        sys.exit(1)

    print("=" * 60)
    print(f"  TikTok APK Signature Analysis")
    print(f"  File: {apk_path}")
    print("=" * 60)

    print("\n[1] Package Information (aapt)")
    print("-" * 40)
    aapt_info = extract_aapt_info(apk_path)
    for k, v in aapt_info.items():
        print(f"  {k}: {v}")

    print("\n[2] Signing Certificate (apksigner)")
    print("-" * 40)
    sig_info = extract_apksigner_info(apk_path)
    for signer in sig_info["signers"]:
        print(f"  Signer #{signer['id']}:")
        print(f"    DN:     {signer['dn']}")
        print(f"    SHA-256: {signer.get('sha256', 'N/A')}")
        print(f"    SHA-1:   {signer.get('sha1', 'N/A')}")
        print(f"    MD5:     {signer.get('md5', 'N/A')}")
    for scheme in sig_info["schemes"]:
        print(f"  {scheme['scheme']} scheme: {'Verified' if scheme['verified'] else 'Not verified'}")

    print("\n[3] Full Certificate Details (keytool)")
    print("-" * 40)
    print(extract_keytool_info(apk_path))

    output_file = Path(apk_path).with_suffix(".signature.json")
    result = {
        "apk_file": apk_path,
        "package_info": aapt_info,
        "signature": {
            "signers": sig_info["signers"],
            "schemes": sig_info["schemes"],
        },
    }
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\nJSON output saved to: {output_file}")


if __name__ == "__main__":
    main()
