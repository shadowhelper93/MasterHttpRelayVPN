# MasterHttpRelayVPN

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey.svg)]()
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![Release](https://img.shields.io/github/v/release/shadowhelper93/MasterHttpRelayVPN)](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases)

**Language**: **English** | [فارسی](README.fa.md)

A sophisticated domain fronting VPN proxy with a beautiful desktop GUI that bypasses DPI (Deep Packet Inspection) censorship by tunneling traffic through trusted CDN domains.

---

## 📦 Latest Release: v1.2.0

**🎉 [Download Latest Release](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/latest)**

### Available Downloads:

#### macOS
- 📥 **[MasterHttpRelayVPN-mac.dmg](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/download/v1.2.0/MasterHttpRelayVPN-mac.dmg)**
- Requirements: macOS 10.13 or later
- Installation: Download, mount DMG, drag app to Applications folder

#### Windows
- 📥 **[MasterHttpRelayVPN-setup.exe](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases/download/v1.2.0/MasterHttpRelayVPN-setup.exe)**
- Requirements: Windows 10 or later
- Installation: Download and run the installer

#### Linux
- 📥 **Run from source**: Clone the repository and follow installation instructions below

### Release Features:
- ✅ PyQt6 modern GUI interface
- ✅ Domain fronting via Google infrastructure
- ✅ HTTP/HTTPS and SOCKS5 proxy support
- ✅ Google Apps Script relay integration
- ✅ One-click CA certificate installation
- ✅ Real-time connection monitoring
- ✅ Multi-platform support (macOS, Windows, Linux)
- ✅ Automated builds via GitHub Actions

**📋 [View All Releases](https://github.com/shadowhelper93/MasterHttpRelayVPN/releases)**

---

## 🎯 What is MasterHttpRelayVPN?

MasterHttpRelayVPN is a local HTTP/SOCKS5 proxy that uses **domain fronting** to bypass internet censorship and DPI filtering. It tunnels your traffic through trusted CDN domains (like Google) while routing requests to your private relay server (Google Apps Script).

### How It Works

1. **TLS SNI Spoofing**: The TLS SNI field shows an allowed domain (e.g., `www.google.com`)
2. **Encrypted Routing**: The actual HTTP Host header (encrypted in TLS) routes to your relay server
3. **Relay Forwarding**: Your Google Apps Script relay forwards requests to the real destination
4. **Transparent Proxy**: Your browser/system uses the local proxy without knowing the underlying magic

This technique makes it nearly impossible for censors to block your traffic without blocking the entire CDN.

---

## ✨ Features

### Core Capabilities
- 🔒 **Domain Fronting**: Bypass DPI censorship using CDN infrastructure
- 🌐 **HTTP/HTTPS Proxy**: Local proxy server on port 8085 (configurable)
- 🧦 **SOCKS5 Support**: SOCKS5 proxy on port 8086 (configurable)
- 📡 **Google Apps Script Relay**: Uses Google's infrastructure as relay server
- 🔐 **HTTPS Interception**: Built-in MITM proxy with auto CA certificate installation
- ⚡ **HTTP/2 Support**: Fast H2 transport for better performance

### Desktop GUI
- 🖥️ **Modern PyQt6 Interface**: Beautiful, native-looking desktop application
- 📊 **Real-time Monitoring**: Live connection status and traffic logs
- 🎛️ **Easy Configuration**: Simple UI for all settings
- 🚀 **One-Click Start/Stop**: Instant proxy control
- 💾 **Config Management**: Save/load different configurations
- 🔧 **Advanced Settings**: Full control over all proxy parameters

### Security & Privacy
- 🔐 Self-signed CA certificate for HTTPS inspection
- 🔑 Authentication key protection for relay access
- ✅ SSL/TLS verification options
- 🚫 No logging of sensitive data

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- macOS, Windows, or Linux

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/sinamashini/MasterHttpRelayVPN.git
cd MasterHttpRelayVPN-App
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:

**macOS/Linux**:
```bash
chmod +x run.command
./run.command
```

Or directly:
```bash
python3 app.py
```

**Windows**:
```bash
python app.py
```
Or double-click `run_windows.bat`

### First-Time Setup

1. **Launch the app** - The GUI will open
2. **Configure your relay**:
   - Enter your Google Apps Script ID
   - Set your authentication key
   - Choose front domain (default: www.google.com)
3. **Install CA Certificate** - Click "Install CA" for HTTPS support
4. **Start Proxy** - Click the "Start" button
5. **Configure your browser/system** - Point to proxy at `127.0.0.1:8085`

---

## ⚙️ Configuration

### relay_config.json

The main configuration file controls all proxy behavior:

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

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `mode` | Relay mode (apps_script) | apps_script |
| `google_ip` | Google IP for domain fronting | 216.239.38.120 |
| `front_domain` | Front domain for SNI | www.google.com |
| `script_id` | Your Google Apps Script deployment ID | Required |
| `auth_key` | Authentication key for relay | Required |
| `listen_host` | Local proxy bind address | 127.0.0.1 |
| `listen_port` | HTTP/HTTPS proxy port | 8085 |
| `socks5_port` | SOCKS5 proxy port | 8086 |
| `log_level` | Logging verbosity | INFO |
| `verify_ssl` | Verify SSL certificates | true |

---

## 🔧 Google Apps Script Relay Setup

To use MasterHttpRelayVPN, you need to deploy the relay script to Google Apps Script:

1. **Open Google Apps Script**:
   - Go to [script.google.com](https://script.google.com)
   - Create a new project

2. **Copy the relay code**:
   - Copy the contents of `proxy_core/Code.gs`
   - Paste into the Apps Script editor

3. **Deploy as Web App**:
   - Click **Deploy** → **New deployment**
   - Choose **Web app**
   - Set "Execute as" to **Me**
   - Set "Who has access" to **Anyone**
   - Click **Deploy**

4. **Copy Deployment ID**:
   - Copy the deployment ID from the URL
   - Paste into `script_id` in `relay_config.json`

5. **Set Authentication Key**:
   - Generate a secure random key: `openssl rand -hex 32`
   - Update both the Apps Script code and `auth_key` in config

---

## 🌐 Browser Configuration

### Firefox
1. Preferences → Network Settings → Manual proxy configuration
2. HTTP Proxy: `127.0.0.1`, Port: `8085`
3. Check "Use this proxy server for all protocols"
4. Check "Proxy DNS when using SOCKS v5"

### Chrome/Edge
1. Settings → System → Open proxy settings
2. Configure system proxy to `127.0.0.1:8085`

### macOS System-Wide
```bash
networksetup -setwebproxy "Wi-Fi" 127.0.0.1 8085
networksetup -setsecurewebproxy "Wi-Fi" 127.0.0.1 8085
```

### SOCKS5 Proxy
For applications that support SOCKS5:
- Host: `127.0.0.1`
- Port: `8086`

---

## 📱 Building Standalone Apps

### macOS Application

Build a `.dmg` installer:

```bash
# Install PyInstaller
pip install pyinstaller

# Build the app
pyinstaller MasterHttpRelayVPN.spec

# Create DMG
hdiutil create -volname "MasterHttpRelayVPN" -srcfolder dist/MasterHttpRelayVPN.app -ov -format UDZO MasterHttpRelayVPN.dmg
```

### Windows Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build
pyinstaller --onefile --windowed --name MasterHttpRelayVPN app.py
```

---

## 🐛 Troubleshooting

### CA Certificate Issues
- **macOS**: Run the app and click "Install CA", then open Keychain Access → System → Find "MasterHttpRelayVPN CA" → Double-click → Trust → Always Trust
- **Windows**: The app installs to Trusted Root Certification Authorities automatically
- **Linux**: Copy `proxy_core/ca/ca-cert.pem` to `/usr/local/share/ca-certificates/` and run `sudo update-ca-certificates`

### Proxy Not Working
1. Check if proxy is running: `netstat -an | grep 8085`
2. Verify configuration in `relay_config.json`
3. Test with curl: `curl -x http://127.0.0.1:8085 http://example.com`
4. Check logs in the GUI console

### Apps Script Errors
- Verify your `script_id` is correct
- Ensure `auth_key` matches in both config and Apps Script
- Check Apps Script execution logs at [script.google.com](https://script.google.com)

### Connection Refused
- Ensure ports 8085 and 8086 are not in use by other applications
- Check firewall settings
- Try changing ports in configuration

---

## 📁 Project Structure

```
MasterHttpRelayVPN-App/
├── app.py                      # PyQt6 GUI application
├── MasterHttpRelayVPN.spec     # PyInstaller build spec
├── relay_config.json           # Main configuration file
├── requirements.txt            # Python dependencies
├── run.command                 # macOS/Linux launcher
├── run_windows.bat             # Windows launcher
├── setup.sh                    # Setup script
├── proxy_core/                 # Core proxy engine
│   ├── main.py                # Main entry point
│   ├── proxy_server.py        # HTTP/SOCKS5 proxy server
│   ├── domain_fronter.py      # Domain fronting logic
│   ├── h2_transport.py        # HTTP/2 transport
│   ├── mitm.py                # HTTPS MITM proxy
│   ├── cert_installer.py      # CA certificate installer
│   ├── ws.py                  # WebSocket support
│   ├── Code.gs                # Google Apps Script relay
│   ├── config.json            # Core configuration
│   └── ca/                    # CA certificates
└── build/                     # PyInstaller build output
```

---

## 🔐 Security Considerations

- **MITM Proxy**: This tool acts as a man-in-the-middle for HTTPS traffic. Only use on networks you control.
- **CA Certificate**: The self-signed CA certificate gives full access to intercept HTTPS. Keep it secure.
- **Auth Key**: Protect your `auth_key` - anyone with it can use your relay.
- **Legal Compliance**: Ensure you comply with local laws regarding VPN/proxy usage.
- **Google Apps Script**: Your relay runs on your Google account. Monitor usage to avoid quota issues.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Domain Fronting**: Inspired by various censorship circumvention techniques
- **PyQt6**: For the beautiful cross-platform GUI framework
- **Google Apps Script**: For providing a reliable relay infrastructure
- **h2**: For HTTP/2 protocol support

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/sinamashini/MasterHttpRelayVPN/issues)
- **Discussions**: [GitHub Discussions](https://github.com/sinamashini/MasterHttpRelayVPN/discussions)

---

## ⚠️ Disclaimer

This tool is provided for educational and research purposes. Users are responsible for ensuring their use complies with applicable laws and regulations. The authors assume no liability for misuse or any damages caused by this software.

---

**Made with ❤️ by the MasterHttpRelayVPN Team**
