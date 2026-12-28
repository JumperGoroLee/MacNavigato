# دليل البناء — MacNavigato

[🇫🇷 Français](../build.md) · [🇬🇧 English](../en/build.md) · [🇳🇱 Nederlands](../nl/bouwen.md) · [🇸🇦 العربية](../ar/build.md)

## 1. المتطلبات (جهاز macOS إلزامي)

| العنصر | التوصية | السبب |
|---|---|---|
| نظام المضيف | macOS 10.15 Catalina أو 11 Big Sur (آلة افتراضية مخصصة) | إصدارات Xcode الحديثة لم تعد تستهدف 10.11 بشكل سليم |
| Xcode | 11.7 / 12.4 (`xcode-select -p`) | آخر الأدوات القادرة على ضبط `MACOSX_DEPLOYMENT_TARGET=10.11` مع libc++ متوافق |
| `depot_tools` | يُثبّته `scripts/bootstrap.sh` | `gclient` و`gn` و`ninja` و`fetch` |
| مساحة القرص | ≥ 120 غيغابايت | نسخة Chromium + مخرجات البناء |
| الذاكرة | ≥ 16 غيغابايت (32 غيغابايت مُوصى به) | ترجمة C++ كثيفة |
| الشهادات | `Developer ID Application` + `Developer ID Installer` | توقيع `.app` و`.pkg` |
| Python | 3.8+ مع `cryptography` | توليد بيانات الأمان وتوقيعها |

> ⚠️ لا يمكن لجهاز Windows أو Linux إنتاج ملف `.pkg`: يتطلب `pkgbuild` و`productbuild` و`codesign` و`productsign` وSDK الخاص بـ macOS. يوفّر هذا المستودع مع ذلك جميع السكربتات والرقع وبيانات الأمان وموقع التنزيل.

## 2. التجهيز (Bootstrap)

```bash
pip3 install -r requirements.txt
./scripts/bootstrap.sh
```

يقوم السكربت بما يلي:
1. تثبيت `depot_tools` في `.depot_tools/`؛
2. استنساخ `blueboxd/chromium-legacy` (فرع `master.lion` افتراضياً، قابل للتغيير عبر `CHROMIUM_BRANCH=...`)؛
3. توليد `.gclient` وتشغيل `gclient sync`؛
4. نسخ `branding/Info.plist.template` و`branding/config.gni`؛
5. تطبيق الرقع من `patches/` عبر `git apply --3way`.

متغيرات البيئة المفيدة: `CHROMIUM_ROOT`، `CHROMIUM_SRC`، `CHROMIUM_BRANCH`، `CHROMIUM_REPO`، `DEPOT_TOOLS`.

## 3. بيانات الأمان

```bash
python3 scripts/update_security_data.py
python3 scripts/verify_security_data.py
```

المخرجات في `data/security/`:
- `roots.pem`: **Chrome Root Store** (الإصدار 46، 95 جذراً بتاريخ 2026-12-27)؛
- `roots.json`: بيانات وصفية (الموضوع، الصلاحية، `crs_root_id`، معرّفات EV)؛
- `ct_log_list.json`: قائمة سجلات Certificate Transparency v3؛
- `manifest.json`: بصمات SHA-256 و`canonical_payload_sha256`، يُوقَّع في CI.

أضف `--include-hsts` لتضمين قائمة HSTS preload (~11 ميغابايت، غير مُودعة افتراضياً).
أضف `--key /مسخ/خارج/المستودع/update_signing_key.pem` للتوقيع محلياً.

## 4. الترجمة

```bash
./scripts/build.sh                 # الهدف 10.11 (افتراضي)
./scripts/build.sh --target=10.10  # الهدف 10.10 Yosemite
```

ملف `args.gn` المولَّد في `out/MacNavigato/args.gn`:
`target_os="mac"`، `target_cpu="x64"`، `mac_deployment_target="10.11"`،
`is_official_build=true`، `enable_certificate_transparency=true`، `enable_crlset=true`.

## 5. الأيقونة والتغليف والتحقق

```bash
python3 branding/generate_icns.py
./scripts/package.sh \
  --app-sign "Developer ID Application: Your Name (TEAMID)" \
  --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

يُكتب `.pkg` وملف `.sha256` الخاص به في `dist/`.

## 6. تحضير الإصدار

```bash
python3 scripts/make_release.py \
  --pkg dist/MacNavigato-0.1.0.pkg \
  --tag v0.1.0 \
  --key /مسار/خارج/المستودع/update_signing_key.pem \
  --update-payload
```

ثم انشره على GitHub Releases (انظر `docs/ar/publish.md`). يكتشف موقع GitHub Pages ملف `.pkg` الجديد تلقائياً.

## 7. استكشاف الأخطاء

| العَرَض | السبب المرجّح | الحل |
|---|---|---|
| `ld: symbol not found ...` عند التشغيل على 10.11 | ربط API أحدث من 10.11 | تحقق عبر `otool -l` / `LC_VERSION_MIN_MACOSX` باستخدام `verify.sh` |
| `NET::ERR_CERT_AUTHORITY_INVALID` على letsencrypt.org | الرقع غير مطبّقة | تحقق من `git apply --3way` في `bootstrap.sh` ومن وجود `roots.pem` |
| `Signature Ed25519 invalide` | المفتاح العام المُترجم ≠ مفتاح التوقيع | أعد توليد `src/updater/signing_public_key.h` من المفتاح العام لسرّ CI |
| فشل `gclient sync` | `depot_tools` غير في PATH | `export PATH="$PWD/.depot_tools:$PATH"` |
| رفض تثبيت `.pkg` | غياب التوقيع أو نطاق النظام | `pkgutil --check-signature`، راجع `branding/distribution.xml` |
