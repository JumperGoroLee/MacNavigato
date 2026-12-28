# خارطة الطريق — MacNavigato

[🇫🇷 Français](../feuille-de-route.md) · [🇬🇧 English](../en/roadmap.md) · [🇳🇱 Nederlands](../nl/roadmap.md) · [🇸🇦 العربية](../ar/roadmap.md)

## v0.1.0 — الأساس (مكتمل)
- [x] هوية المشروع وبنية المستودع
- [x] مولّد/مُتحقِّق بيانات الأمان (Chrome Root Store v46 + قائمة CT v105.2)
- [x] توقيع Ed25519 + تنفيذ مرجعي بلغة C++ (`src/updater/`)
- [x] رقعة حقن الجذور + دليل نقل Chrome Certificate Verifier
- [x] سكربتات bootstrap / build / package / verify / make_release
- [x] فحص أمان يومي، بناء/إصدار `.pkg` ونشر GitHub Pages
- [x] موقع تنزيل ثابت بأربع لغات FR / EN / NL / AR + اختبارات وحدة

## v0.2.0 — أول إصدار ثنائي (يتطلب جهاز macOS)
- [ ] البناء على آلة macOS 11 افتراضية + Xcode 12.4 عبر `blueboxd/chromium-legacy`
- [ ] تشغيل مصفوفة `badssl_matrix.json` على آلة 10.11.6 حقيقية
- [ ] التوقيع بـ `Developer ID Application` / `Developer ID Installer`
- [ ] نشر `v0.2.0` على GitHub Releases + `.pkg.sha256`

## v0.3.0 — التعزيز
- [ ] نقل كامل لـ Chrome Certificate Verifier (M108+) محلّ الحل البديل
- [ ] CRLSet عبر component updater + تحديث HSTS preload
- [ ] دمج آلية التحديث الموقّع وقت التشغيل (`update-payload.bin`)

## v1.0.0 — الاستقرار طويل الأمد
- [ ] إعادة تأسيس آلية على الفروع القديمة المُصانة + CI للانحدارات على 10.11.6
- [ ] التحقق من دعم 10.9 / 10.10 على آلات افتراضية
- [ ] توثيق صيانة مفتاح التوقيع وتدويره
