# نشر MacNavigato على GitHub + تفعيل GitHub Pages

[🇫🇷 Français](../publier.md) · [🇬🇧 English](../en/publish.md) · [🇳🇱 Nederlands](../nl/publiceren.md) · [🇸🇦 العربية](../ar/publish.md)

## 1. إنشاء المستودع ودفع المشروع

من `C:\Users\lazar\MacNavigato` (أو نسختك المستنسخة):

```bash
git init
git add .
git commit -m "MacNavigato 0.1.0: الأساس، مخزن الجذور الموقّع، CI وGitHub Pages"
git branch -M main
```

أنشئ مستودعاً **عاماً** فارغاً باسم `MacNavigato` على https://github.com/new
(أو عبر GitHub CLI: `gh repo create MacNavigato --public --source=. --remote=origin`).

ثم:

```bash
git remote add origin git@github.com:<اسم_المستخدم>/MacNavigato.git
git push -u origin main
```

> إذا لم تكن مفتاح SSH مرتبطاً بحسابك بعد:
> `cat ~/.ssh/id_ed25519.pub` → GitHub → Settings → SSH and GPG keys → New SSH key.

## 2. ضبط اسم المستخدم في الموقع

عدّل `site/config.js`:

```js
window.MACNAVIGATO_CONFIG = {
  owner: "<اسم_المستخدم>",
  repo: "MacNavigato",
  ...
};
```

ثم `git add site/config.js && git commit -m "Config site" && git push`.

## 3. تفعيل GitHub Pages

1. GitHub → مستودع **MacNavigato** → **Settings** → **Pages**.
2. **Build and deployment** → **Source: GitHub Actions**.
3. يُشغَّل سير العمل `.github/workflows/pages.yml` تلقائياً عند كل دفع إلى `main`.
4. الرابط النهائي: **https://<اسم_المستخدم>.github.io/MacNavigato/**.
5. (اختياري) Settings → **General** → **Features** → فعّل «Projects» لإضافة المستودع/الموقع إلى لوحة GitHub Project.

## 4. ضبط أسرار التوقيع (قبل أول إصدار)

```bash
# genera المفتاح خارج المستودع، مثلاً في %USERPROFILE%\macnavigato-keys\
python scripts/sign_update.py --generate-dev-key C:\مسار\خارج\المستودع\update_signing_key.pem \
    --header src/updater/signing_public_key.h
```

⚠️ `--generate-dev-key` للتطوير فقط؛ للإنتاج أنشئ مفتاحاً فريداً عبر
`openssl genpkey -algorithm ed25519 -out update_signing_key.pem`، ثم صدّر الجزء العام
إلى `src/updater/signing_public_key.h` باستخدام `--export-public-key`.

GitHub → Settings → **Secrets and variables → Actions → New repository secret**:

| السرّ | القيمة |
|---|---|
| `MACNAVIGATO_UPDATE_SIGNING_KEY` | المفتاح الخاص Ed25519 بصيغة PEM (يكتبه سير العمل في ملف مؤقت) |
| `MACNAVIGATO_APP_P12` / `MACNAVIGATO_APP_P12_PASSWORD` | ترميز Base64 لشهادة `Developer ID Application` بصيغة `.p12` + كلمة المرور |
| `MACNAVIGATO_INSTALLER_P12` / `MACNAVIGATO_INSTALLER_P12_PASSWORD` | ترميز Base64 لشهادة `Developer ID Installer` بصيغة `.p12` + كلمة المرور |

## 5. مُشغِّل macOS قديم للإصدارات

لم تعد مُشغِّلات GitHub المُستضافة توفر Xcode متوافقاً مع 10.11. استخدم
**self-hosted runner** على macOS 11 + Xcode 12.4 مع تثبيت `depot_tools`:
Settings → **Actions** → **Runners** → **New self-hosted runner** → الوسوم
`self-hosted`، `macOS`، `legacy`.

يستهدف سير العمل `build-release.yml` السطر `runs-on: [self-hosted, macOS, legacy]`.

## 6. نشر إصدار قابل للتنزيل

بعد بناء `.pkg` وتوقيعه:

```bash
gh release create v0.2.0 \
  dist/MacNavigato-0.2.0.pkg \
  dist/MacNavigato-0.2.0.pkg.sha256 \
  dist/release-manifest.json \
  --title "MacNavigato 0.2.0" \
  --notes "أول بناء لنظام macOS 10.11.6 — Chrome Root Store v46"
```

يجلب موقع GitHub Pages أحدث `.pkg` تلقائياً عبر
`https://api.github.com/repos/<owner>/MacNavigato/releases/latest`، ويعرض حجمه
وبصمة SHA-256 وإصدار مخزن الجذور.
