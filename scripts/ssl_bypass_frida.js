/*
 * Frida script to bypass SSL pinning on TikTok (com.zhiliaoapp.musically)
 * Usage: frida -U -f com.zhiliaoapp.musically -l scripts/ssl_bypass_frida.js --no-pause
 *
 * This script disables TikTok's SSL certificate pinning to allow
 * traffic interception via mitmproxy.
 */

Java.perform(function () {
    console.log("[*] SSL Pinning Bypass - Starting...");

    // OkHttp3 CertificatePinner bypass
    try {
        var CertificatePinner = Java.use("okhttp3.CertificatePinner");
        CertificatePinner.check.overload("java.lang.String", "java.util.List").implementation = function (hostname, peerCertificates) {
            console.log("[+] OkHttp3 CertificatePinner.check bypassed for: " + hostname);
        };
        console.log("[*] OkHttp3 CertificatePinner bypass installed");
    } catch (e) {
        console.log("[-] OkHttp3 bypass failed: " + e);
    }

    // TrustManagerImpl bypass
    try {
        var TrustManagerImpl = Java.use("com.android.org.conscrypt.TrustManagerImpl");
        TrustManagerImpl.verifyChain.implementation = function (untrustedChain, trustAnchorChain, host, clientAuth, ocspData, tlsSctData) {
            console.log("[+] TrustManagerImpl.verifyChain bypassed for: " + host);
            return untrustedChain;
        };
        console.log("[*] TrustManagerImpl bypass installed");
    } catch (e) {
        console.log("[-] TrustManagerImpl bypass failed: " + e);
    }

    // SSLContext bypass
    try {
        var SSLContext = Java.use("javax.net.ssl.SSLContext");
        SSLContext.init.overload("[Ljavax.net.ssl.KeyManager;", "[Ljavax.net.ssl.TrustManager;", "java.security.SecureRandom").implementation = function (keyManager, trustManager, secureRandom) {
            console.log("[+] SSLContext.init bypassed");
            var TrustManager = Java.use("javax.net.ssl.X509TrustManager");
            var TrustAllCerts = Java.registerClass({
                name: "com.custom.TrustAllCerts",
                implements: [TrustManager],
                methods: {
                    checkClientTrusted: function (chain, authType) { },
                    checkServerTrusted: function (chain, authType) { },
                    getAcceptedIssuers: function () { return []; }
                }
            });
            var trustAllCerts = [TrustAllCerts.$new()];
            this.init(keyManager, trustAllCerts, secureRandom);
        };
        console.log("[*] SSLContext bypass installed");
    } catch (e) {
        console.log("[-] SSLContext bypass failed: " + e);
    }

    console.log("[*] SSL Pinning Bypass - Complete");
});
