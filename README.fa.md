# MasterHttpRelayVPN

<div align="right">

[![مجوز](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![پلتفرم](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)]()
[![پایتون](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![نسخه](https://img.shields.io/github/v/release/shadowhelper93/MasterHttpRelayVPN)](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases)

**زبان**: [English](README.md) | **فارسی**

یک پروکسی VPN پیشرفته با قابلیت Domain Fronting و رابط کاربری گرافیکی زیبا که با استفاده از دامنه‌های معتبر CDN، سانسور DPI (بازرسی عمیق بسته) را دور می‌زند.

---

## 📦 آخرین نسخه: v1.2.0

**🎉 [دانلود آخرین نسخه](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/latest)**

### دانلودهای موجود:

#### macOS
- 📥 **[MasterHttpRelayVPN-mac.dmg](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/download/v1.2.0/MasterHttpRelayVPN-mac.dmg)**
- نیازمندی‌ها: macOS 10.13 یا بالاتر
- نصب: فایل DMG را دانلود کرده، مانت کنید و اپلیکیشن را به پوشه Applications بکشید

#### Windows
- 📥 **[MasterHttpRelayVPN-setup.exe](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/download/v1.2.0/MasterHttpRelayVPN-setup.exe)**
- نیازمندی‌ها: Windows 10 یا بالاتر
- نصب: فایل نصب را دانلود کرده و اجرا کنید

#### Linux
- 📥 **اجرا از سورس**: مخزن را کلون کرده و دستورالعمل‌های نصب زیر را دنبال کنید

### ویژگی‌های نسخه:
- ✅ رابط کاربری مدرن PyQt6
- ✅ Domain Fronting از طریق زیرساخت گوگل
- ✅ پشتیبانی از پروکسی HTTP/HTTPS و SOCKS5
- ✅ یکپارچه‌سازی با Google Apps Script
- ✅ نصب خودکار گواهینامه CA
- ✅ مانیتورینگ زنده اتصال
- ✅ پشتیبانی چند پلتفرمی (macOS، Windows، Linux)
- ✅ ساخت خودکار از طریق GitHub Actions

**📋 [مشاهده تمام نسخه‌ها](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases)**

---

## 🎯 MasterHttpRelayVPN چیست؟

MasterHttpRelayVPN یک پروکسی HTTP/SOCKS5 محلی است که از تکنیک **Domain Fronting** برای دور زدن سانسور اینترنت و فیلترینگ DPI استفاده می‌کند. این ابزار ترافیک شما را از طریق دامنه‌های معتبر CDN (مانند گوگل) عبور می‌دهد در حالی که درخواست‌ها را به سرور رله خصوصی شما (Google Apps Script) هدایت می‌کند.

### نحوه کار

1. **جعل SNI در TLS**: فیلد SNI در TLS یک دامنه مجاز را نشان می‌دهد (مثلاً `www.google.com`)
2. **مسیریابی رمزشده**: هدر HTTP Host واقعی (که در TLS رمزشده است) به سرور رله شما هدایت می‌شود
3. **فوروارد کردن رله**: Google Apps Script شما درخواست‌ها را به مقصد واقعی فورواد می‌کند
4. **پروکسی شفاف**: مرورگر/سیستم شما از پروکسی محلی استفاده می‌کند بدون اینکه از جادوی پشت صحنه خبر داشته باشد

این تکنیک باعث می‌شود مسدود کردن ترافیک شما برای سانسورچی‌ها تقریباً غیرممکن شود، مگر اینکه کل CDN را مسدود کنند.

---

## ✨ ویژگی‌ها

### قابلیت‌های اصلی

- 🔒 **Domain Fronting**: دور زدن سانسور DPI با استفاده از زیرساخت CDN
- 🌐 **پروکسی HTTP/HTTPS**: سرور پروکسی محلی روی پورت 8085 (قابل تنظیم)
- 🧦 **پشتیبانی SOCKS5**: پروکسی SOCKS5 روی پورت 8086 (قابل تنظیم)
- 📡 **رله Google Apps Script**: استفاده از زیرساخت گوگل به عنوان سرور رله
- 🔐 **رهگیری HTTPS**: پروکسی MITM داخلی با نصب خودکار گواهینامه CA
- ⚡ **پشتیبانی HTTP/2**: انتقال سریع H2 برای عملکرد بهتر

### رابط گرافیکی دسکتاپ

- 🖥️ **رابط مدرن PyQt6**: اپلیکیشن دسکتاپ زیبا و بومی
- 📊 **مانیتورینگ لحظه‌ای**: وضعیت اتصال زنده و لاگ‌های ترافیک
- 🎛️ **پیکربندی آسان**: رابط کاربری ساده برای تمام تنظیمات
- 🚀 **استارت/استاپ یک کلیکی**: کنترل فوری پروکسی
- 💾 **مدیریت کانفیگ**: ذخیره/بارگذاری پیکربندی‌های مختلف
- 🔧 **تنظیمات پیشرفته**: کنترل کامل بر روی تمام پارامترهای پروکسی

### امنیت و حریم خصوصی

- 🔐 گواهینامه CA خود امضا شده برای بازرسی HTTPS
- 🔑 محافظت از کلید احراز هویت برای دسترسی به رله
- ✅ گزینه‌های تأیید SSL/TLS
- 🚫 عدم لاگ کردن داده‌های حساس

---

## 🚀 شروع سریع

### پیش‌نیازها

- پایتون 3.8 یا بالاتر
- pip (مدیر بسته پایتون)
- macOS، Windows یا Linux

### نصب

1. **کلون کردن مخزن**:

```bash
git clone https://github.com/sinamashini/MasterHttpRelayVPN.git
cd MasterHttpRelayVPN-App
```

2. **نصب وابستگی‌ها**:

```bash
pip install -r requirements.txt
```

3. **اجرای برنامه**:

**macOS/Linux**:

```bash
chmod +x run.command
./run.command
```

یا مستقیماً:

```bash
python3 app.py
```

**Windows**:

```bash
python app.py
```

یا روی `run_windows.bat` دوبار کلیک کنید

### راه‌اندازی اولیه

1. **اجرای برنامه** - رابط گرافیکی باز خواهد شد
2. **پیکربندی رله خود**:
   - شناسه Google Apps Script خود را وارد کنید
   - کلید احراز هویت خود را تنظیم کنید
   - دامنه front را انتخاب کنید (پیش‌فرض: www.google.com)
3. **نصب گواهینامه CA** - برای پشتیبانی HTTPS روی "Install CA" کلیک کنید
4. **استارت پروکسی** - روی دکمه "Start" کلیک کنید
5. **پیکربندی مرورگر/سیستم** - پروکسی را به `127.0.0.1:8085` اشاره دهید

---

## ⚙️ پیکربندی

### relay_config.json

فایل پیکربندی اصلی که تمام رفتار پروکسی را کنترل می‌کند:

```json
{
  "mode": "apps_script",
  "google_ip": "216.239.38.120",
  "front_domain": "www.google.com",
  "script_id": "YOUR_SCRIPT_ID_HERE",
  "auth_key": "YOUR_AUTH_KEY_HERE",
  "listen_host": "127.0.0.1",
  "listen_port": 8085,
  "socks5_port": 8086,
  "log_level": "INFO",
  "verify_ssl": true,
  "hosts": {}
}
```

### گزینه‌های پیکربندی

| گزینه | توضیحات | پیش‌فرض |
|--------|-------------|---------|
| `mode` | حالت رله (apps_script) | apps_script |
| `google_ip` | IP گوگل برای domain fronting | 216.239.38.120 |
| `front_domain` | دامنه front برای SNI | www.google.com |
| `script_id` | شناسه استقرار Google Apps Script شما | الزامی |
| `auth_key` | کلید احراز هویت برای رله | الزامی |
| `listen_host` | آدرس bind پروکسی محلی | 127.0.0.1 |
| `listen_port` | پورت پروکسی HTTP/HTTPS | 8085 |
| `socks5_port` | پورت پروکسی SOCKS5 | 8086 |
| `log_level` | سطح جزئیات لاگ | INFO |
| `verify_ssl` | تأیید گواهینامه‌های SSL | true |

---

## 🔧 راه‌اندازی رله Google Apps Script

برای استفاده از MasterHttpRelayVPN، باید اسکریپت رله را در Google Apps Script دیپلوی کنید:

1. **باز کردن Google Apps Script**:
   - به [script.google.com](https://script.google.com) بروید
   - یک پروژه جدید ایجاد کنید

2. **کپی کردن کد رله**:
   - محتویات `proxy_core/Code.gs` را کپی کنید
   - در ادیتور Apps Script پیست کنید

3. **دیپلوی به عنوان Web App**:
   - روی **Deploy** → **New deployment** کلیک کنید
   - **Web app** را انتخاب کنید
   - "Execute as" را روی **Me** تنظیم کنید
   - "Who has access" را روی **Anyone** تنظیم کنید
   - روی **Deploy** کلیک کنید

4. **کپی کردن شناسه Deployment**:
   - شناسه deployment را از URL کپی کنید
   - در `script_id` در `relay_config.json` پیست کنید

5. **تنظیم کلید احراز هویت**:
   - یک کلید تصادفی امن تولید کنید: `openssl rand -hex 32`
   - هم کد Apps Script و هم `auth_key` در کانفیگ را به‌روزرسانی کنید

---

## 🌐 پیکربندی مرورگر

### Firefox

1. Preferences → Network Settings → Manual proxy configuration
2. HTTP Proxy: `127.0.0.1`، Port: `8085`
3. "Use this proxy server for all protocols" را چک کنید
4. "Proxy DNS when using SOCKS v5" را چک کنید

### Chrome/Edge

1. Settings → System → Open proxy settings
2. پروکسی سیستم را به `127.0.0.1:8085` پیکربندی کنید

### سیستم‌گستر در macOS

```bash
networksetup -setwebproxy "Wi-Fi" 127.0.0.1 8085
networksetup -setsecurewebproxy "Wi-Fi" 127.0.0.1 8085
```

### پروکسی SOCKS5

برای برنامه‌هایی که از SOCKS5 پشتیبانی می‌کنند:

- Host: `127.0.0.1`
- Port: `8086`

---

## 📱 ساخت اپلیکیشن‌های مستقل

### اپلیکیشن macOS

ساخت نصاب `.dmg`:

```bash
# نصب PyInstaller
pip install pyinstaller

# ساخت اپ
pyinstaller MasterHttpRelayVPN.spec

# ساخت DMG
hdiutil create -volname "MasterHttpRelayVPN" -srcfolder dist/MasterHttpRelayVPN.app -ov -format UDZO MasterHttpRelayVPN.dmg
```

### فایل اجرایی Windows

```bash
# نصب PyInstaller
pip install pyinstaller

# ساخت
pyinstaller --onefile --windowed --name MasterHttpRelayVPN app.py
```

---

## 🐛 عیب‌یابی

### مشکلات گواهینامه CA

- **macOS**: برنامه را اجرا کنید و روی "Install CA" کلیک کنید، سپس Keychain Access → System → "MasterHttpRelayVPN CA" را پیدا کنید → دوبار کلیک → Trust → Always Trust
- **Windows**: برنامه به صورت خودکار در Trusted Root Certification Authorities نصب می‌شود
- **Linux**: فایل `proxy_core/ca/ca-cert.pem` را به `/usr/local/share/ca-certificates/` کپی کرده و `sudo update-ca-certificates` را اجرا کنید

### پروکسی کار نمی‌کند

1. بررسی کنید که پروکسی در حال اجراست: `netstat -an | grep 8085`
2. پیکربندی در `relay_config.json` را تأیید کنید
3. با curl تست کنید: `curl -x http://127.0.0.1:8085 http://example.com`
4. لاگ‌ها را در کنسول GUI بررسی کنید

### خطاهای Apps Script

- بررسی کنید که `script_id` صحیح است
- مطمئن شوید `auth_key` در هر دو کانفیگ و Apps Script یکسان است
- لاگ‌های اجرای Apps Script را در [script.google.com](https://script.google.com) بررسی کنید

### Connection Refused

- مطمئن شوید پورت‌های 8085 و 8086 توسط برنامه‌های دیگر استفاده نمی‌شوند
- تنظیمات فایروال را بررسی کنید
- سعی کنید پورت‌ها را در پیکربندی تغییر دهید

---

## 📁 ساختار پروژه

```
MasterHttpRelayVPN-App/
├── app.py                      # اپلیکیشن PyQt6 GUI
├── MasterHttpRelayVPN.spec     # مشخصات ساخت PyInstaller
├── relay_config.json           # فایل پیکربندی اصلی
├── requirements.txt            # وابستگی‌های پایتون
├── run.command                 # لانچر macOS/Linux
├── run_windows.bat             # لانچر Windows
├── setup.sh                    # اسکریپت راه‌اندازی
├── proxy_core/                 # موتور اصلی پروکسی
│   ├── main.py                # نقطه ورود اصلی
│   ├── proxy_server.py        # سرور پروکسی HTTP/SOCKS5
│   ├── domain_fronter.py      # منطق domain fronting
│   ├── h2_transport.py        # انتقال HTTP/2
│   ├── mitm.py                # پروکسی HTTPS MITM
│   ├── cert_installer.py      # نصب‌کننده گواهینامه CA
│   ├── ws.py                  # پشتیبانی WebSocket
│   ├── Code.gs                # رله Google Apps Script
│   ├── config.json            # پیکربندی اصلی
│   └── ca/                    # گواهینامه‌های CA
└── build/                     # خروجی ساخت PyInstaller
```

---

## 🔐 ملاحظات امنیتی

- **پروکسی MITM**: این ابزار به عنوان man-in-the-middle برای ترافیک HTTPS عمل می‌کند. فقط در شبکه‌هایی که کنترل دارید استفاده کنید.
- **گواهینامه CA**: گواهینامه CA خود امضا شده دسترسی کامل به رهگیری HTTPS را می‌دهد. آن را امن نگه دارید.
- **کلید Auth**: از `auth_key` خود محافظت کنید - هر کسی که آن را داشته باشد می‌تواند از رله شما استفاده کند.
- **انطباق قانونی**: مطمئن شوید که با قوانین محلی در مورد استفاده از VPN/پروکسی مطابقت دارید.
- **Google Apps Script**: رله شما روی حساب Google شما اجرا می‌شود. مصرف را مانیتور کنید تا از مشکلات سهمیه جلوگیری کنید.

---

## 🤝 مشارکت

مشارکت‌ها خوش آمدید هستند! لطفاً راحت باشید و یک Pull Request ارسال کنید. برای تغییرات عمده، لطفاً ابتدا یک issue باز کنید تا در مورد آنچه می‌خواهید تغییر دهید بحث کنید.

---

## 📄 مجوز

این پروژه تحت مجوز MIT منتشر شده است - برای جزئیات فایل [LICENSE](LICENSE) را ببینید.

---

## 🙏 قدردانی‌ها

- **Domain Fronting**: الهام گرفته از تکنیک‌های مختلف دور زدن سانسور
- **PyQt6**: برای فریمورک زیبای GUI چندپلتفرمی
- **Google Apps Script**: برای ارائه زیرساخت رله قابل اعتماد
- **h2**: برای پشتیبانی از پروتکل HTTP/2

---

## 📞 پشتیبانی

- **مشکلات**: [GitHub Issues](https://github.com/sinamashini/MasterHttpRelayVPN/issues)
- **بحث‌ها**: [GitHub Discussions](https://github.com/sinamashini/MasterHttpRelayVPN/discussions)

---

## ⚠️ سلب مسئولیت

این ابزار برای اهداف آموزشی و تحقیقاتی ارائه شده است. کاربران مسئول اطمینان از انطباق استفاده خود با قوانین و مقررات قابل اجرا هستند. نویسندگان هیچ مسئولیتی در قبال سوء استفاده یا هرگونه خسارت ناشی از این نرم‌افزار ندارند.

---

**با ❤️ توسط تیم MasterHttpRelayVPN ساخته شده**

</div>
