# بنية الشهادات وأمان TLS — MacNavigato

[🇫🇷 Français](../certificats.md) · [🇬🇧 English](../en/certificates.md) · [🇳🇱 Nederlands](../nl/certificaten.md) · [🇸🇦 العربية](../ar/certificates.md)

## المشكلة على macOS 10.11.6

مخزن الجذور في El Capitan متجمّد منذ عام 2015 (آخر تحديث كبير قبل إيقاف الدعم). الجذور التي أُنشئت لاحقاً غير موجودة:

- **ISRG Root X1 / X2** (Let's Encrypt) — انتهت صلاحية التوقيع المتبادل لـ DST Root CA X3؛
- **Google Trust Services**، **Amazon Trust Services**، **Sectigo/UserTrust** الحديثة، **DigiCert Global Root G2/G3**، **GlobalSign R3/R6**…

النتيجة: `NET::ERR_CERT_AUTHORITY_INVALID` على نسبة كبيرة من المواقع حتى مع متصفح حديث. إضافة إلى أن `Security.framework` على 10.11 يتوقف عند **TLS 1.2**.

## حل MacNavigato

```
┌─────────────────────────────────────────────────────────────────┐
│ فحص يومي آلي (CI)                                               │
│  Chrome Root Store (root_store.certs + textproto + md)           │
│  + قائمة سجلات CT v3 (+ HSTS اختياري، CRLSet عبر المُحدِّث)      │
│        │  تحقق متبادل من بصمات SHA-256                            │
│        ▼                                                        │
│  data/security/{roots.pem,roots.json,ct_log_list.json,          │
│                 manifest.json}                                  │
│        │  توقيع Ed25519 (سر GitHub، المفتاح الخاص خارج المستودع)  │
│        ▼                                                        │
│  .pkg موقّع + release-manifest.json + update-payload.bin         │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS (BoringSSL، مخزن مُحدَّث)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ وقت التشغيل على macOS 10.11.6                                   │
│  VerifyEd25519Signature (BoringSSL EVP_DigestVerify)             │
│  → SHA-256(roots.pem) == manifest.files["roots.pem"].sha256      │
│  → RootStoreLoader::Reload() ذرّي مع تراجع تلقائي                │
│  → SecTrustSetAnchorCertificates(..., false)                     │
│      = الجذور المضمّنة + Keychain المستخدم / الشركة              │
│  → BoringSSL: TLS 1.2/1.3، X25519، AES-GCM، ChaCha20-Poly1305   │
│  → CertVerifier: CRLSet، OCSP stapling، CT (SCT)، HSTS،          │
│    رفض SHA-1 / RC4 / 3DES / RSA < 2048 بت                        │
└─────────────────────────────────────────────────────────────────┘
```

## لماذا `SecTrustSetAnchorCertificatesOnly(trust, false)`؟

مع `true` تُقبل الجذور المضمّنة فقط، ما يُعطّل شهادات الشركات (بروكسي MITM) وشهادات مTLS المضافة إلى Keychain. مع `false`، **تُكمّل** الجذور المضمّنة ما اختاره المستخدم صراحةً دون إلغائه.

## تطبيقان لمُتحقِّق الشهادات (انظر `patches/`)

1. **نقل Chrome Certificate Verifier + Chrome Root Store (M108+)** : النهج المستهدف، مستقل عن Keychain النظام للجذور العامة.
2. **حقن الجذور في `ssl_platform_verifier_mac.cc`** : رقعة خفيفة، نقطة بداية مُوصى بها (~150 سطراً)، متوافقة مع `SecTrustEvaluate` على 10.11.

## نقطة مهمة: «جميع الشهادات المستقبلية»

لا يمكن لأي مخزن ثابت تغطية الجذور المستقبلية إلى الأبد (منتدى CA/B يضيف ويحذف جهات الإصدار). التغطية الحقيقية تعتمد على:

- **فحص يومي آلي** (`security-data.yml`) يُعيد توليد البيانات والتحقق منها؛
- **التحديث الموقّع داخل المتصفح** (`src/updater/`)؛
- **نشر الإصدارات بانتظام** من قِبل المشرف.

## التحقق اليدوي

```bash
python3 scripts/verify_security_data.py --data-dir data/security
python3 scripts/verify_security_data.py --data-dir /نسخة/موقعة \
    --public-key tests/fixtures/dev_signing_key.pub --require-signature
python3 -m unittest discover -s tests -v
```

تسرد `tests/badssl_matrix.json` عشر حالات إيجابية وثماني حالات سلبية لاختبار TLS على آلة 10.11.6 افتراضية.
