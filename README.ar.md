# MacNavigato

[🇫🇷 Français](README.md) · [🇬🇧 English](README.en.md) · [🇳🇱 Nederlands](README.nl.md) · [🇸🇦 العربية](README.ar.md)

> MacNavigato متصفح مبني على Chromium يُوزَّع كملف `.pkg` موقّع لنظام macOS 10.11.6 El Capitan وما دونها.
> يضمّن Chrome Root Store وقائمة سجلات Certificate Transparency، يتم التحقق منها وتحديثها عبر تحديثات موقّعة، ليحلّ محلّ مخزن الجذور المجمد في النظام مع الحفاظ على شهادات Keychain الخاصة بالمستخدم والشركات.

---

## لماذا هذا المشروع؟

في macOS 10.11.6، ظلّ مخزن شهادات الجذور في النظام مجمداً منذ عام 2015. الجذور الحديثة (**ISRG Root X1/X2** من Let's Encrypt، **Google Trust Services**، **Amazon Trust Services**، و**Sectigo/UserTrust** و**DigiCert/GlobalSign** الحديثة…) غير موجودة فيه: تفشل Safari وإصدارات Chrome القديمة بخطأ `NET::ERR_CERT_AUTHORITY_INVALID` على نسبة كبيرة من المواقع.

أوقفت Chromium رسمياً دعم 10.11/10.12 بدءاً من **M104**. يعتمد MacNavigato لذلك على:

1. **قاعدة Chromium قديمة لا تزال تُصان** (`blueboxd/chromium-legacy`، متوافقة مع 10.7 → 10.14)؛
2. **Chrome Root Store** و**Chrome Certificate Verifier** (منقولان من M108+)، أو كبديل حقن جذور الثقة عبر `SecTrustSetAnchorCertificates` في مُتحقِّق macOS؛
3. **BoringSSL** لعملية المصافحة (TLS 1.2/1.3، X25519، AES-GCM، ChaCha20-Poly1305)، باستقلال عن TLS المحدود في `Security.framework` على 10.11؛
4. **تحديثات موقّعة** لبيانات الأمان (الجذور، CRLSet، قائمة سجلات CT، HSTS) يتحقق منها BoringSSL (`EVP_DigestVerify`) مع تراجع ذرّي.

> ⚠️ **حالة المشروع**: يحتوي هذا المستودع على كامل هيكل التطبيق، سكربتات البناء والتغليف، رقع دمج Chromium، حزمة بيانات أمان **حقيقية وموثّقة** (Chrome Root Store + قائمة CT)، آلية تحديث موقّعة، CI عبر GitHub Actions وموقع **GitHub Pages**. يجب بناء ملف `.pkg` على جهاز macOS يتوفر عليه checkout من Chromium وشهادة `Developer ID Installer`: لا تُ-versionن شيفرة Chromium (~30 غيغابايت) ولا مفاتيح التوقيع الخاصة عمداً.

## التنزيل

👉 **https://JumperGoroLee.github.io/MacNavigato/** (أو الموقع المضبوط في `site/config.js`)

يجلب موقع GitHub Pages أحدث ملف `.pkg` تلقائياً من **GitHub Releases**، ويعرض بصمة SHA-256، ويتحقق من توافق إصدار macOS، ويدعم التبديل بين **FR / EN / NL / عربي** (من اليمين إلى اليسار).

لنشر إصدار: `python scripts/make_release.py --pkg dist/MacNavigato-1.0.0.pkg --tag v1.0.0` ثم `gh release create ...` (أو عبر سير العمل `.github/workflows/build-release.yml`).

## البدء السريع

```bash
# 1. تثبيت اعتماديات Python لسكربتات الأمان
pip install -r requirements.txt

# 2. إعادة توليد / التحقق من بيانات الأمان (Chrome Root Store + قائمة CT)
python scripts/update_security_data.py
python scripts/verify_security_data.py

# 3. تشغيل الاختبارات
python -m unittest discover -s tests -v

# 4. على جهاز macOS مع Xcode + depot_tools:
./scripts/bootstrap.sh
./scripts/build.sh
./scripts/package.sh --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

## بنية المستودع

| المجلد | الدور |
|---|---|
| `branding/` | هوية MacNavigato: `config.gni`، `Info.plist`، الصلاحيات، أيقونة SVG + مولّد `.icns`، شاشات تثبيت بأربع لغات |
| `scripts/` | التجهيز، البناء بـ GN/Ninja، توليد بيانات الأمان، التوقيع، تغليف `.pkg`، الإصدارات |
| `patches/` | رقع دمج Chromium (مُتحقِّق macOS، نقل Chrome Root Store) |
| `src/updater/` | تنفيذ مرجعي بلغة C++: تحميل الجذور + التحقق من التوقيع عبر BoringSSL |
| `data/security/` | **بيانات حقيقية**: `roots.pem`، `roots.json`، `ct_log_list.json`، `manifest.json` موقّع |
| `tests/` | اختبارات Python و matrice تحقق `badssl.com` |
| `.github/workflows/` | فحص أمان يومي، بناء/نشر `.pkg`، نشر GitHub Pages |
| `docs/` | توثيق تقني بأربع لغات (`docs/`، `docs/en/`، `docs/nl/`، `docs/ar/`): البناء، الشهادات، الأسئلة الشائعة، خارطة الطريق، النشر |
| `site/` | موقع GitHub Pages بأربع لغات FR / EN / NL / AR (الرئيسية، التنزيل، التوافق، البصمات) |

## التوافق

| إصدار macOS | الحالة | ملاحظات |
|---|---|---|
| 10.11.6 El Capitan (15G22010) | ✅ الهدف الأساسي | x86_64، مُختبر على آلة افتراضية مخصصة |
| 10.10.5 Yosemite | ✅ مدعوم | `mac_deployment_target=10.10` |
| 10.9.5 Mavericks | ⚠️ مدعوم مع خيارات | واجهة كلاسيكية، تعطيل GPU compositing |
| 10.12 – 10.14 | ✅ مدعوم عبر النسخة المُشتقة | ليس هدفاً ذا أولوية |
| 10.15+ | ❌ خارج النطاق | استخدم Chrome / Chromium الرسمي |

## قيود معروفة (بشفافية)

- محرك JS/Web مرتبط بفرع Chromium في النسخة القديمة: قد تتطلب بعض المواقع الحديثة جداً واجهات غير متوفرة.
- Widevine/DRM وWebAuthn/FIDO2 محدودة جزئياً على الأنظمة القديمة (راجع توثيق النسخة المُشتقة).
- تغطية «الجذور المستقبلية» تعتمد على **نشر تحديثات موقّعة بانتظام**: بدون صيانة، أي مخزن جذور يتقادم في النهاية.
- المصادقة (Notarization) من Apple ليست مطلوبة ولا قابلة للتطبيق على 10.11.6؛ ملف `.pkg` موقّع بشهادة `Developer ID Installer`.

## الترخيص

الشفرة الأصلية: **BSD-3-Clause** (انظر `LICENSE`). المكوّنات الخارجية: Chromium (BSD)، BoringSSL (ISC/OpenSSL)، Chrome Root Store وMozilla CA Bundle (MPL-2.0 / CC0 حسب المصدر). انظر `docs/certificats.md` و`THIRD_PARTY_NOTICES.md`.

## المساهمة

راجع `docs/build.md` لسلسلة البناء و`SECURITY.md` للإبلاغ عن ثغرة. المساهمات في رقع التوافق واختبارات 10.11.6 وسكربتات الأمان مرحّب بها.
