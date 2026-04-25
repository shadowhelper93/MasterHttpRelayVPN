#!/usr/bin/env python3
"""
RelayHttpVPN — macOS Desktop App
A polished PyQt6 GUI wrapper around the MasterHttpRelayVPN proxy core.
"""

import asyncio
import json
import logging
import os
import secrets
import subprocess
import sys

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor, QTextCursor
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox,
    QScrollArea, QFrame, QCheckBox, QStackedWidget, QFileDialog,
    QMessageBox,
)

# ── Paths ──────────────────────────────────────────────────────────────────────
APP_DIR  = os.path.dirname(os.path.abspath(__file__))
CORE_DIR = os.path.join(APP_DIR, "proxy_core")
CONFIG   = os.path.join(APP_DIR, "relay_config.json")

# ── Palette ────────────────────────────────────────────────────────────────────
ACCENT       = "#4F8EF7"
ACCENT_DARK  = "#2563EB"
GREEN        = "#22C55E"
RED          = "#EF4444"
AMBER        = "#F59E0B"
BG_WINDOW    = "#0F172A"
BG_SIDEBAR   = "#1E293B"
BG_CARD      = "#1E293B"
BG_INPUT     = "#0F172A"
TEXT_MAIN    = "#F1F5F9"
TEXT_DIM     = "#94A3B8"
BORDER       = "#334155"

GLOBAL_STYLE = f"""
QMainWindow, QWidget#centralWidget {{
    background: {BG_WINDOW};
}}
QLabel {{
    color: {TEXT_MAIN};
}}
QLineEdit {{
    background: {BG_INPUT};
    color: {TEXT_MAIN};
    border: 1.5px solid {BORDER};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
    font-family: 'SF Mono', 'Menlo', monospace;
}}
QLineEdit:focus {{
    border-color: {ACCENT};
}}
QComboBox {{
    background: {BG_INPUT};
    color: {TEXT_MAIN};
    border: 1.5px solid {BORDER};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
}}
QComboBox QAbstractItemView {{
    background: {BG_CARD};
    color: {TEXT_MAIN};
    selection-background-color: {ACCENT};
}}
QCheckBox {{
    color: {TEXT_MAIN};
    font-size: 13px;
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 18px; height: 18px;
    border-radius: 4px;
    border: 1.5px solid {BORDER};
    background: {BG_INPUT};
}}
QCheckBox::indicator:checked {{
    background: {ACCENT};
    border-color: {ACCENT};
}}
QScrollBar:vertical {{
    background: {BG_WINDOW};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QTextEdit {{
    background: {BG_CARD};
    color: {TEXT_MAIN};
    border: none;
    border-radius: 10px;
    font-family: 'SF Mono', 'Menlo', monospace;
    font-size: 12px;
    padding: 10px;
}}
"""

# ── Config helpers ─────────────────────────────────────────────────────────────
DEFAULT_CONFIG = {
    "mode":         "apps_script",
    "google_ip":    "216.239.38.120",
    "front_domain": "www.google.com",
    "script_id":    "",
    "auth_key":     "",
    "listen_host":  "127.0.0.1",
    "listen_port":  8085,
    "socks5_port":  8086,
    "log_level":    "INFO",
    "verify_ssl":   True,
    "hosts":        {},
}

def load_config():
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG) as f:
                data = json.load(f)
            merged = DEFAULT_CONFIG.copy()
            merged.update(data)
            return merged
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    with open(CONFIG, "w") as f:
        json.dump(cfg, f, indent="\t")

# ── Widget factories ───────────────────────────────────────────────────────────
def make_btn(text, color=None, hover=None, text_color=TEXT_MAIN, bold=False, height=40):
    color = color or BG_CARD
    hover = hover or BORDER
    b = QPushButton(text)
    b.setFixedHeight(height)
    weight = "600" if bold else "400"
    b.setStyleSheet(f"""
        QPushButton {{
            background: {color};
            color: {text_color};
            border: none;
            border-radius: 9px;
            font-size: 14px;
            font-weight: {weight};
            padding: 0 18px;
        }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:pressed {{ background: {color}cc; }}
        QPushButton:disabled {{ background: {BORDER}; color: {TEXT_DIM}; }}
    """)
    return b

def make_card(parent=None):
    f = QFrame(parent)
    f.setStyleSheet(f"QFrame {{ background: {BG_CARD}; border-radius: 12px; border: none; }}")
    return f

def make_sep():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet(f"background: {BORDER}; border: none; max-height: 1px;")
    return line

def make_heading(title, subtitle=""):
    w = QWidget()
    w.setStyleSheet("background:transparent;")
    v = QVBoxLayout(w)
    v.setContentsMargins(0, 0, 0, 12)
    v.setSpacing(2)
    t = QLabel(title)
    t.setStyleSheet(f"color:{TEXT_MAIN}; font-size:22px; font-weight:700; background:transparent;")
    v.addWidget(t)
    if subtitle:
        s = QLabel(subtitle)
        s.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; background:transparent;")
        v.addWidget(s)
    return w

def make_field_label(text, tip=""):
    lbl = QLabel(text)
    lbl.setStyleSheet(f"color:{TEXT_MAIN}; font-size:13px; font-weight:600; background:transparent;")
    if tip:
        lbl.setToolTip(tip)
    return lbl

# ── Signal-based logging handler ──────────────────────────────────────────────
class _SignalLogHandler(logging.Handler):
    """Routes Python logging records to a Qt signal (text, tag)."""

    def __init__(self, signal):
        super().__init__()
        self._sig = signal
        self.setFormatter(logging.Formatter(
            "%(asctime)s [%(name)-12s] %(levelname)-7s %(message)s",
            datefmt="%H:%M:%S",
        ))

    def emit(self, record):
        try:
            msg = self.format(record)
            lvl = record.levelname
            tag = lvl if lvl in ("DEBUG", "INFO", "WARNING", "ERROR") else "INFO"
            self._sig.emit(msg, tag)
        except Exception:
            pass


# ── In-process proxy worker ────────────────────────────────────────────────────
class ProxyWorker(QThread):
    """Runs ProxyServer inside this process on a private asyncio event loop."""
    line_ready = pyqtSignal(str, str)   # text, tag
    done       = pyqtSignal()

    def __init__(self, cfg):
        super().__init__()
        self._cfg  = dict(cfg)
        self._loop = None

    def run(self):
        # Make sure proxy_core modules are importable
        if CORE_DIR not in sys.path:
            sys.path.insert(0, CORE_DIR)

        handler  = _SignalLogHandler(self.line_ready)
        root_log = logging.getLogger()
        old_lvl  = root_log.level
        root_log.setLevel(logging.DEBUG)
        root_log.addHandler(handler)

        try:
            from proxy_server import ProxyServer  # noqa: PLC0415
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            try:
                self._loop.run_until_complete(ProxyServer(self._cfg).start())
            except Exception as exc:
                self.line_ready.emit(f"[Proxy] Fatal: {exc}", "ERROR")
            finally:
                # Cancel all pending tasks so asyncio doesn't warn about them
                try:
                    pending = asyncio.all_tasks(self._loop)
                    if pending:
                        for t in pending:
                            t.cancel()
                        self._loop.run_until_complete(
                            asyncio.gather(*pending, return_exceptions=True)
                        )
                except Exception:
                    pass
                try:
                    self._loop.close()
                except Exception:
                    pass
                self._loop = None
        except ImportError as exc:
            self.line_ready.emit(f"[App] Import error: {exc}", "ERROR")
        finally:
            root_log.removeHandler(handler)
            root_log.setLevel(old_lvl)
            self.done.emit()

    def stop(self):
        loop = self._loop
        if loop and loop.is_running():
            loop.call_soon_threadsafe(loop.stop)

# ── Cert installer thread ─────────────────────────────────────────────────────
class CertInstallThread(QThread):
    result = pyqtSignal(bool, str)  # success, message

    def __init__(self, cert_path):
        super().__init__()
        self._cert_path = cert_path

    def run(self):
        import platform
        import plistlib
        import tempfile
        import uuid
        cert = self._cert_path
        if not os.path.exists(cert):
            self.result.emit(False,
                "ca.crt not found. Start the proxy once first so it is generated, then try again.")
            return
        system = platform.system()
        try:
            if system == "Darwin":
                # macOS 12+ blocks `security add-trusted-cert` from non-GUI privileged contexts.
                # The macOS-blessed approach is a .mobileconfig configuration profile —
                # macOS opens it via System Settings which handles the trust UI natively.
                from cryptography import x509
                from cryptography.hazmat.primitives.serialization import Encoding
                with open(cert, "rb") as f:
                    cert_pem = f.read()
                cert_obj = x509.load_pem_x509_certificate(cert_pem)
                cert_der = cert_obj.public_bytes(Encoding.DER)
                profile_uuid = str(uuid.uuid4()).upper()
                cert_uuid = str(uuid.uuid4()).upper()
                profile = {
                    "PayloadContent": [{
                        "PayloadCertificateFileName": "MasterHttpRelayVPN-CA.crt",
                        "PayloadContent": cert_der,
                        "PayloadDescription": "MasterHttpRelayVPN CA Root Certificate",
                        "PayloadDisplayName": "MasterHttpRelayVPN CA",
                        "PayloadIdentifier": f"com.masterhttprelayvpn.ca.{cert_uuid}",
                        "PayloadOrganization": "MasterHttpRelayVPN",
                        "PayloadType": "com.apple.security.root",
                        "PayloadUUID": cert_uuid,
                        "PayloadVersion": 1,
                    }],
                    "PayloadDescription": "Installs the MasterHttpRelayVPN MITM CA certificate",
                    "PayloadDisplayName": "MasterHttpRelayVPN CA",
                    "PayloadIdentifier": f"com.masterhttprelayvpn.profile.{profile_uuid}",
                    "PayloadOrganization": "MasterHttpRelayVPN",
                    "PayloadRemovalDisallowed": False,
                    "PayloadType": "Configuration",
                    "PayloadUUID": profile_uuid,
                    "PayloadVersion": 1,
                }
                profile_data = plistlib.dumps(profile)
                with tempfile.NamedTemporaryFile(
                    suffix=".mobileconfig", delete=False, dir=os.path.expanduser("~")
                ) as tmp:
                    tmp.write(profile_data)
                    tmp_path = tmp.name
                r = subprocess.run(["open", tmp_path], capture_output=True, text=True)
                if r.returncode == 0:
                    self.result.emit(True,
                        "Profile installer launched!\n\n"
                        "• macOS 13/14/15 (Ventura/Sonoma/Sequoia):\n"
                        "  System Settings → Privacy & Security → Profiles → Install\n\n"
                        "• macOS 12 (Monterey):\n"
                        "  System Preferences → Profiles → Install\n\n"
                        "Then fully quit and relaunch Chrome/Brave/Safari.")
                else:
                    self.result.emit(False, r.stderr.strip() or "Failed to open profile installer.")
            elif system == "Windows":
                r = subprocess.run(
                    ["certutil", "-addstore", "-user", "Root", cert],
                    capture_output=True, text=True,
                )
                if r.returncode == 0:
                    self.result.emit(True, "Certificate installed in Windows user Trusted Root store.")
                else:
                    self.result.emit(False, r.stderr.strip() or "certutil failed.")
            else:
                self.result.emit(False, f"Unsupported OS: {system}. Install ca.crt manually.")
        except Exception as exc:
            self.result.emit(False, str(exc))


def _get_network_services():
    """Return list of active macOS network service names."""
    try:
        r = subprocess.run(
            ["networksetup", "-listallnetworkservices"],
            capture_output=True, text=True,
        )
        services = []
        for line in r.stdout.splitlines():
            line = line.strip()
            if line and not line.startswith("*") and line != "An asterisk (*) denotes that a network service is disabled.":
                services.append(line)
        return services
    except Exception:
        return []


class SystemProxyThread(QThread):
    done = pyqtSignal(bool, str)  # enabled, comma-joined service names

    def __init__(self, enable, host, port, socks5_port=None):
        super().__init__()
        self._enable = enable
        self._host = host
        self._port = port
        self._socks5_port = socks5_port if socks5_port else port

    def run(self):
        import platform
        system = platform.system()
        if system == "Darwin":
            self._run_macos()
        elif system == "Windows":
            self._run_windows()
        else:
            self.done.emit(self._enable, "")

    def _run_macos(self):
        services = _get_network_services()
        applied = []
        for svc in services:
            try:
                if self._enable:
                    subprocess.run(["networksetup", "-setwebproxy", svc, self._host, str(self._port)], capture_output=True)
                    subprocess.run(["networksetup", "-setsecurewebproxy", svc, self._host, str(self._port)], capture_output=True)
                    subprocess.run(["networksetup", "-setsocksfirewallproxy", svc, self._host, str(self._socks5_port)], capture_output=True)
                    subprocess.run(["networksetup", "-setwebproxystate", svc, "on"], capture_output=True)
                    subprocess.run(["networksetup", "-setsecurewebproxystate", svc, "on"], capture_output=True)
                    subprocess.run(["networksetup", "-setsocksfirewallproxystate", svc, "on"], capture_output=True)
                else:
                    subprocess.run(["networksetup", "-setwebproxystate", svc, "off"], capture_output=True)
                    subprocess.run(["networksetup", "-setsecurewebproxystate", svc, "off"], capture_output=True)
                    subprocess.run(["networksetup", "-setsocksfirewallproxystate", svc, "off"], capture_output=True)
                applied.append(svc)
            except Exception:
                pass
        self.done.emit(self._enable, ", ".join(applied))

    def _run_windows(self):
        """Set/unset Windows system proxy via registry."""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                0, winreg.KEY_SET_VALUE,
            )
            if self._enable:
                proxy_str = f"{self._host}:{self._port}"
                winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, proxy_str)
                winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
                label = proxy_str
            else:
                winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
                label = ""
            winreg.CloseKey(key)
            # Notify Windows to apply the change immediately
            import ctypes
            ctypes.windll.wininet.InternetSetOptionW(0, 39, 0, 0)  # INTERNET_OPTION_SETTINGS_CHANGED
            ctypes.windll.wininet.InternetSetOptionW(0, 37, 0, 0)  # INTERNET_OPTION_REFRESH
            self.done.emit(self._enable, label)
        except Exception as exc:
            self.done.emit(self._enable, f"(proxy registry error: {exc})")


# ══════════════════════════════════════════════════════════════════════════════
# Config Page
# ══════════════════════════════════════════════════════════════════════════════
class ConfigPage(QWidget):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.setStyleSheet("background:transparent;")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(0)
        root.addWidget(make_heading("Configuration", "Connect to your Google Apps Script relay"))

        card = make_card()
        cl = QVBoxLayout(card)
        cl.setContentsMargins(24, 20, 24, 20)
        cl.setSpacing(12)

        # Script ID
        cl.addWidget(make_field_label("Deployment ID  (script_id)",
            "The Deployment ID shown after deploying Apps Script as a Web App"))
        self.script_id = QLineEdit(cfg.get("script_id", ""))
        self.script_id.setPlaceholderText("AKfycb…")
        self.script_id.setFixedHeight(42)
        cl.addWidget(self.script_id)

        # Auth Key
        cl.addWidget(make_field_label("Auth Key  (auth_key)",
            "The secret you set as AUTH_KEY inside Code.gs — keep this private"))
        key_row = QWidget()
        key_row.setStyleSheet("background:transparent;")
        kr = QHBoxLayout(key_row)
        kr.setContentsMargins(0,0,0,0)
        kr.setSpacing(8)
        self.auth_key = QLineEdit(cfg.get("auth_key", ""))
        self.auth_key.setPlaceholderText("your-secret-key")
        self.auth_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.auth_key.setFixedHeight(42)
        kr.addWidget(self.auth_key)
        toggle = make_btn("👁", BG_CARD, BORDER, TEXT_MAIN, height=42)
        toggle.setFixedWidth(42)
        toggle.setToolTip("Show / hide key")
        toggle.clicked.connect(self._toggle_key)
        kr.addWidget(toggle)
        gen = make_btn("⚡ Generate", ACCENT, ACCENT_DARK, "#fff", height=42)
        gen.setFixedWidth(110)
        gen.clicked.connect(self._generate_key)
        kr.addWidget(gen)
        cl.addWidget(key_row)

        cl.addWidget(make_sep())

        adv = QLabel("Advanced Settings")
        adv.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:600; background:transparent;")
        cl.addWidget(adv)

        adv_row = QWidget()
        adv_row.setStyleSheet("background:transparent;")
        ar = QHBoxLayout(adv_row)
        ar.setContentsMargins(0,0,0,0)
        ar.setSpacing(12)

        def adv_col(label_text, widget):
            col = QWidget()
            col.setStyleSheet("background:transparent;")
            cv = QVBoxLayout(col)
            cv.setContentsMargins(0,0,0,0)
            cv.setSpacing(4)
            cv.addWidget(make_field_label(label_text))
            cv.addWidget(widget)
            return col

        self.host = QLineEdit(cfg.get("listen_host", "127.0.0.1"))
        self.host.setFixedHeight(38)
        ar.addWidget(adv_col("Listen Host", self.host))

        self.port = QLineEdit(str(cfg.get("listen_port", 8085)))
        self.port.setFixedHeight(38)
        self.port.setFixedWidth(90)
        ar.addWidget(adv_col("HTTP/S Port", self.port))

        self.socks5_port = QLineEdit(str(cfg.get("socks5_port", 8086)))
        self.socks5_port.setFixedHeight(38)
        self.socks5_port.setFixedWidth(90)
        ar.addWidget(adv_col("SOCKS5 Port", self.socks5_port))

        self.log_level = QComboBox()
        self.log_level.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.log_level.setCurrentText(cfg.get("log_level", "INFO"))
        self.log_level.setFixedHeight(38)
        ar.addWidget(adv_col("Log Level", self.log_level))
        ar.addStretch()
        cl.addWidget(adv_row)

        self.verify_ssl = QCheckBox("Verify SSL certificates")
        self.verify_ssl.setChecked(cfg.get("verify_ssl", True))
        cl.addWidget(self.verify_ssl)

        root.addWidget(card)
        root.addSpacing(14)

        self.save_btn = make_btn("💾  Save Configuration", ACCENT, ACCENT_DARK, "#fff", bold=True, height=46)
        self.save_btn.clicked.connect(self._save)
        root.addWidget(self.save_btn)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet(f"color:{GREEN}; font-size:12px; padding-top:6px; background:transparent;")
        root.addWidget(self.status_lbl)
        root.addStretch()

    def _toggle_key(self):
        m = QLineEdit.EchoMode
        self.auth_key.setEchoMode(m.Normal if self.auth_key.echoMode() == m.Password else m.Password)

    def _generate_key(self):
        self.auth_key.setText(secrets.token_hex(32))
        self.auth_key.setEchoMode(QLineEdit.EchoMode.Normal)
        self._flash("✅  Key generated — save config, then copy it into Code.gs as AUTH_KEY", GREEN)

    def _save(self):
        sid   = self.script_id.text().strip()
        key   = self.auth_key.text().strip()
        port  = self.port.text().strip()
        sport = self.socks5_port.text().strip()
        errors = []
        if not sid:
            errors.append("• Deployment ID is required.")
        if not key:
            errors.append("• Auth Key is required.")
        elif len(key) < 16:
            errors.append("• Auth Key should be at least 16 characters.")
        if not port.isdigit() or not (1 <= int(port) <= 65535):
            errors.append("• HTTP/S Port must be 1–65535.")
        if not sport.isdigit() or not (1 <= int(sport) <= 65535):
            errors.append("• SOCKS5 Port must be 1–65535.")
        if errors:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))
            return
        self.cfg.update({
            "mode": "apps_script", "script_id": sid, "auth_key": key,
            "listen_host": self.host.text().strip() or "127.0.0.1",
            "listen_port": int(port), "socks5_port": int(sport),
            "log_level": self.log_level.currentText(),
            "verify_ssl": self.verify_ssl.isChecked(),
        })
        save_config(self.cfg)
        self._flash("✅  Configuration saved", GREEN)

    def _flash(self, msg, color):
        self.status_lbl.setText(msg)
        self.status_lbl.setStyleSheet(f"color:{color}; font-size:12px; padding-top:6px; background:transparent;")
        QTimer.singleShot(5000, lambda: self.status_lbl.setText(""))

# ══════════════════════════════════════════════════════════════════════════════
# Guide Page
# ══════════════════════════════════════════════════════════════════════════════
class GuidePage(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(12)
        root.addWidget(make_heading("Setup Guide", "Deploy your Google Apps Script relay in minutes"))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background:transparent;")

        container = QWidget()
        container.setStyleSheet("background:transparent;")
        vbox = QVBoxLayout(container)
        vbox.setContentsMargins(0, 0, 12, 0)
        vbox.setSpacing(10)

        steps = [
            ("1  Open Google Apps Script",
             "Go to https://script.google.com and sign in with your Google account.", None),
            ("2  Create a New Project",
             "Click + New project in the top-left corner.", None),
            ("3  Paste the relay code",
             "Delete all default code in the editor.\nOpen proxy_core/Code.gs from this app folder and paste its entire contents.", None),
            ("4  Set your AUTH_KEY  ⚠️  CRITICAL",
             'Near the top of Code.gs you will see:\n\n    const AUTH_KEY = "CHANGE_ME_TO_A_STRONG_SECRET";\n\nReplace the placeholder with a strong unique secret. NEVER share it.\nThis key prevents others from using your relay.\n\nTip: use the ⚡ Generate button on the Configuration page.', AMBER),
            ("5  Deploy as a Web App",
             "Click Deploy → New deployment.\n    Type: Web app\n    Execute as: Me\n    Who has access: Anyone\n\nAdd a description and click Deploy.", None),
            ("6  Copy the Deployment ID",
             "After deploying, copy the Deployment ID (starts with AKfycb…).\nThis is your script_id.", None),
            ("7  Enter credentials in this app",
             "Go to Configuration page:\n    • Paste Deployment ID into Deployment ID field\n    • Paste your AUTH_KEY secret into Auth Key field\n    • Click Save Configuration", None),
            ("8  Install the CA Certificate",
             "Go to Proxy Control and click Install CA Certificate.\nThis lets browsers trust HTTPS interception (requires sudo).", None),
            ("9  Start the proxy & configure your browser",
             "Click Start Proxy, then set your browser or macOS system to:\n\n    HTTP / HTTPS Proxy:  127.0.0.1 : 8085\n    SOCKS5 Proxy:        127.0.0.1 : 8085\n\nBoth HTTP and SOCKS5 work on the same port.", None),
        ]

        for title, body, accent in steps:
            sc = make_card()
            sv = QVBoxLayout(sc)
            sv.setContentsMargins(20, 14, 20, 14)
            sv.setSpacing(6)
            tl = QLabel(title)
            tl.setStyleSheet(f"color:{accent or TEXT_MAIN}; font-size:14px; font-weight:700; background:transparent;")
            sv.addWidget(tl)
            bl = QLabel(body)
            bl.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px; font-family:'SF Mono','Menlo',monospace; background:transparent;")
            bl.setWordWrap(True)
            sv.addWidget(bl)
            vbox.addWidget(sc)

        vbox.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)

        reveal = make_btn("📂  Show proxy_core/Code.gs in Finder", BG_CARD, BORDER, TEXT_MAIN, height=40)
        reveal.clicked.connect(lambda: subprocess.run(["open", "-R", os.path.join(CORE_DIR, "Code.gs")]))
        root.addWidget(reveal)

# ══════════════════════════════════════════════════════════════════════════════
# Control Page
# ══════════════════════════════════════════════════════════════════════════════
class ControlPage(QWidget):
    log_message = pyqtSignal(str, str)

    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self._worker = None
        self._cert_thread = None
        self._proxy_thread = None
        self.setStyleSheet("background:transparent;")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(14)
        root.addWidget(make_heading("Proxy Control", "Start or stop the relay proxy"))

        # Status card
        sc = make_card()
        sc.setFixedHeight(90)
        sr = QHBoxLayout(sc)
        sr.setContentsMargins(20, 0, 20, 0)
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(f"color:{TEXT_DIM}; font-size:32px; background:transparent;")
        sr.addWidget(self.status_dot)
        sr.addSpacing(12)
        si = QWidget()
        si.setStyleSheet("background:transparent;")
        siv = QVBoxLayout(si)
        siv.setContentsMargins(0,0,0,0)
        siv.setSpacing(2)
        self.status_main = QLabel("Proxy stopped")
        self.status_main.setStyleSheet(f"color:{TEXT_DIM}; font-size:17px; font-weight:700; background:transparent;")
        siv.addWidget(self.status_main)
        self.status_addr = QLabel("")
        self.status_addr.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-family:'SF Mono','Menlo',monospace; background:transparent;")
        siv.addWidget(self.status_addr)
        sr.addWidget(si)
        sr.addStretch()
        root.addWidget(sc)

        # Start/Stop
        br = QWidget()
        br.setStyleSheet("background:transparent;")
        brl = QHBoxLayout(br)
        brl.setContentsMargins(0,0,0,0)
        brl.setSpacing(10)
        self.start_btn = make_btn("▶  Start Proxy", GREEN, "#16A34A", "#fff", bold=True, height=50)
        self.start_btn.clicked.connect(self.start_proxy)
        brl.addWidget(self.start_btn)
        self.stop_btn = make_btn("■  Stop Proxy", RED, "#B91C1C", "#fff", bold=True, height=50)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_proxy)
        brl.addWidget(self.stop_btn)
        root.addWidget(br)

        root.addWidget(make_sep())

        cert_title = QLabel("Certificate & Browser Setup")
        cert_title.setStyleSheet(f"color:{TEXT_MAIN}; font-size:14px; font-weight:700; background:transparent;")
        root.addWidget(cert_title)
        cert_sub = QLabel("Install the MITM CA certificate so browsers trust the proxy HTTPS interception.")
        cert_sub.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px; background:transparent;")
        root.addWidget(cert_sub)

        cr = QWidget()
        cr.setStyleSheet("background:transparent;")
        crl = QHBoxLayout(cr)
        crl.setContentsMargins(0,0,0,0)
        crl.setSpacing(10)
        self._cert_btn = make_btn("🔐  Install CA Certificate", ACCENT, ACCENT_DARK, "#fff", height=44)
        self._cert_btn.clicked.connect(self._install_cert)
        crl.addWidget(self._cert_btn)
        rev_btn = make_btn("📂  Show ca.crt in Finder", BG_CARD, BORDER, TEXT_MAIN, height=44)
        rev_btn.clicked.connect(self._reveal_cert)
        crl.addWidget(rev_btn)
        crl.addStretch()
        root.addWidget(cr)

        root.addWidget(make_sep())

        ref_title = QLabel("Browser / System Proxy Settings")
        ref_title.setStyleSheet(f"color:{TEXT_MAIN}; font-size:14px; font-weight:700; background:transparent;")
        root.addWidget(ref_title)

        self.ref_card = make_card()
        rcl = QVBoxLayout(self.ref_card)
        rcl.setContentsMargins(20, 14, 20, 14)
        self.ref_lbl = QLabel(self._ref_text())
        self.ref_lbl.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px; font-family:'SF Mono','Menlo',monospace; background:transparent;")
        rcl.addWidget(self.ref_lbl)
        root.addWidget(self.ref_card)
        root.addStretch()

    def _ref_text(self):
        h = self.cfg.get("listen_host", "127.0.0.1")
        p = self.cfg.get("listen_port", 8085)
        sp = self.cfg.get("socks5_port", 8086)
        return (f"HTTP Proxy  →  {h} : {p}\n"
                f"HTTPS Proxy →  {h} : {p}\n"
                f"SOCKS5      →  {h} : {sp}  (dedicated port)\n\n"
                "macOS: System Settings → Network → (connection) → Details → Proxies\n"
                "Firefox: Settings → search 'proxy' → Manual proxy configuration")

    def refresh_ref(self):
        self.ref_lbl.setText(self._ref_text())

    def start_proxy(self):
        if self._worker and self._worker.isRunning():
            return
        sid = self.cfg.get("script_id", "").strip()
        key = self.cfg.get("auth_key", "").strip()
        if not sid or not key:
            QMessageBox.warning(self, "Missing Config",
                "Please fill in and save your Deployment ID and Auth Key first.")
            return
        core_cfg = os.path.join(CORE_DIR, "config.json")
        with open(core_cfg, "w") as f:
            json.dump(self.cfg, f, indent="\t")
        self._worker = ProxyWorker(self.cfg)
        self._worker.line_ready.connect(lambda ln, t: self.log_message.emit(ln, t))
        self._worker.done.connect(self._on_proc_done)
        self._worker.start()
        self._set_running(True)
        self.log_message.emit("[App] Proxy started", "SUCCESS")
        self._apply_system_proxy(True)

    def stop_proxy(self):
        if self._worker:
            self._worker.stop()
            self._worker.wait(5000)
            self._worker = None
        self._set_running(False)
        self.log_message.emit("[App] Proxy stopped.", "WARNING")
        self._apply_system_proxy(False)

    def _on_proc_done(self):
        if self._worker is not None:
            self._worker = None
            self._set_running(False)
            self.log_message.emit("[App] Proxy process exited.", "WARNING")
            self._apply_system_proxy(False)

    def _apply_system_proxy(self, enable):
        h  = self.cfg.get("listen_host", "127.0.0.1")
        p  = self.cfg.get("listen_port", 8085)
        sp = self.cfg.get("socks5_port", 8086)
        self._proxy_thread = SystemProxyThread(enable, h, p, sp)
        self._proxy_thread.done.connect(self._on_proxy_set)
        self._proxy_thread.start()

    def _on_proxy_set(self, enabled, services):
        if services:
            action = "set" if enabled else "cleared"
            self.log_message.emit(
                f"[App] System proxy {action} for: {services}", "INFO")

    def _set_running(self, running):
        color = GREEN if running else TEXT_DIM
        h = self.cfg.get("listen_host", "127.0.0.1")
        p = self.cfg.get("listen_port", 8085)
        self.status_dot.setStyleSheet(f"color:{color}; font-size:32px; background:transparent;")
        self.status_main.setText("Proxy running" if running else "Proxy stopped")
        self.status_main.setStyleSheet(f"color:{color}; font-size:17px; font-weight:700; background:transparent;")
        self.status_addr.setText(f"Listening on {h}:{p}" if running else "")
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)

    def _install_cert(self):
        cert_path = os.path.join(CORE_DIR, "ca", "ca.crt")
        self.log_message.emit("[App] Installing CA certificate…", "INFO")
        self._cert_btn.setEnabled(False)
        self._cert_thread = CertInstallThread(cert_path)
        self._cert_thread.result.connect(self._on_cert_done)
        self._cert_thread.start()

    def _on_cert_done(self, success, message):
        self._cert_btn.setEnabled(True)
        tag = "SUCCESS" if success else "ERROR"
        self.log_message.emit(f"[App] {message}", tag)
        if success:
            QMessageBox.information(self, "Installed", message)
        else:
            QMessageBox.critical(self, "Failed", message)

    def _reveal_cert(self):
        cert_path = os.path.join(CORE_DIR, "ca", "ca.crt")
        if os.path.exists(cert_path):
            subprocess.run(["open", "-R", cert_path])
        else:
            QMessageBox.information(self, "Not Found",
                "ca.crt not found yet.\nStart the proxy once to generate it automatically.")

    def is_running(self):
        return self._worker is not None and self._worker.isRunning()

# ══════════════════════════════════════════════════════════════════════════════
# Logs Page
# ══════════════════════════════════════════════════════════════════════════════
class LogsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(10)
        root.addWidget(make_heading("Logs", "Real-time output from the proxy process"))

        tb = QWidget()
        tb.setStyleSheet("background:transparent;")
        tbl = QHBoxLayout(tb)
        tbl.setContentsMargins(0,0,0,0)
        tbl.setSpacing(8)
        clear = make_btn("🗑  Clear", BG_CARD, BORDER, TEXT_MAIN, height=34)
        clear.setFixedWidth(90)
        clear.clicked.connect(self.clear)
        tbl.addWidget(clear)
        save = make_btn("💾  Save", BG_CARD, BORDER, TEXT_MAIN, height=34)
        save.setFixedWidth(90)
        save.clicked.connect(self.save_logs)
        tbl.addWidget(save)
        tbl.addStretch()
        root.addWidget(tb)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        root.addWidget(self.log_box)

    def append(self, text, tag="auto"):
        colors = {
            "ERROR": RED, "WARNING": AMBER,
            "INFO": "#93C5FD", "DEBUG": TEXT_DIM, "SUCCESS": GREEN,
        }
        if tag == "auto":
            if "ERROR" in text:     tag = "ERROR"
            elif "WARNING" in text: tag = "WARNING"
            elif "DEBUG" in text:   tag = "DEBUG"
            elif "started" in text and "[App]" in text: tag = "SUCCESS"
            else:                   tag = "INFO"
        cursor = self.log_box.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        fmt = cursor.charFormat()
        fmt.setForeground(QColor(colors.get(tag, TEXT_MAIN)))
        cursor.setCharFormat(fmt)
        cursor.insertText(text + "\n")
        self.log_box.setTextCursor(cursor)
        self.log_box.ensureCursorVisible()

    def clear(self):
        self.log_box.clear()

    def save_logs(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Logs", "relayhttpvpn.log", "Text files (*.txt);;All files (*)")
        if path:
            with open(path, "w") as f:
                f.write(self.log_box.toPlainText())

# ══════════════════════════════════════════════════════════════════════════════
# Nav button
# ══════════════════════════════════════════════════════════════════════════════
class NavButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setFixedHeight(44)
        self.setCheckable(True)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {TEXT_DIM};
                border: none;
                border-radius: 9px;
                font-size: 13px;
                font-weight: 500;
                text-align: left;
                padding-left: 16px;
            }}
            QPushButton:hover {{ background: #1E3A5F; color: {TEXT_MAIN}; }}
            QPushButton:checked {{ background: {ACCENT_DARK}; color: #FFFFFF; font-weight: 600; }}
        """)

# ══════════════════════════════════════════════════════════════════════════════
# Main Window
# ══════════════════════════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RelayHttpVPN")
        self.resize(1020, 700)
        self.setMinimumSize(860, 580)
        self.cfg = load_config()
        self._build()

    def _build(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        sidebar.setStyleSheet(f"""
            QFrame#sidebar {{
                background: {BG_SIDEBAR};
                border-right: 1px solid {BORDER};
            }}
        """)
        sv = QVBoxLayout(sidebar)
        sv.setContentsMargins(10, 24, 10, 20)
        sv.setSpacing(4)

        logo = QWidget()
        logo.setStyleSheet("background:transparent;")
        lv = QVBoxLayout(logo)
        lv.setContentsMargins(0, 0, 0, 16)
        lv.setSpacing(2)
        for text, style in [
            ("🛡️", f"font-size:32px; background:transparent; color:{TEXT_MAIN};"),
            ("RelayHttpVPN", f"color:{TEXT_MAIN}; font-size:15px; font-weight:700; background:transparent;"),
            ("Apps Script Relay", f"color:{TEXT_DIM}; font-size:11px; background:transparent;"),
        ]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(style)
            lv.addWidget(lbl)
        sv.addWidget(logo)

        self._nav_btns = []
        self._stack = QStackedWidget()
        self._stack.setStyleSheet("background:transparent;")

        nav_items = [
            ("⚙️   Configuration", 0),
            ("📋   Setup Guide",   1),
            ("▶    Proxy Control",  2),
            ("📄   Logs",          3),
        ]
        for label, idx in nav_items:
            nb = NavButton(label)
            nb.clicked.connect(lambda _, i=idx: self._show_page(i))
            sv.addWidget(nb)
            self._nav_btns.append(nb)

        sv.addStretch()

        self._dot  = QLabel("●")
        self._dot.setStyleSheet(f"color:{TEXT_DIM}; font-size:18px; background:transparent;")
        self._stxt = QLabel("Stopped")
        self._stxt.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px; background:transparent;")
        pill = QWidget()
        pill.setStyleSheet("background:transparent;")
        pr = QHBoxLayout(pill)
        pr.setContentsMargins(8,0,0,0)
        pr.setSpacing(6)
        pr.addWidget(self._dot)
        pr.addWidget(self._stxt)
        pr.addStretch()
        sv.addWidget(pill)
        layout.addWidget(sidebar)

        # Pages
        self._config_page  = ConfigPage(self.cfg)
        self._guide_page   = GuidePage()
        self._control_page = ControlPage(self.cfg)
        self._logs_page    = LogsPage()

        self._control_page.log_message.connect(self._on_log)
        self._config_page.save_btn.clicked.connect(self._control_page.refresh_ref)

        for page in [self._config_page, self._guide_page,
                     self._control_page, self._logs_page]:
            self._stack.addWidget(page)

        layout.addWidget(self._stack)
        self._show_page(0)

    def _show_page(self, idx):
        self._stack.setCurrentIndex(idx)
        for i, nb in enumerate(self._nav_btns):
            nb.setChecked(i == idx)

    def _on_log(self, text, tag):
        self._logs_page.append(text, tag)
        running = self._control_page.is_running()
        color = GREEN if running else TEXT_DIM
        self._dot.setStyleSheet(f"color:{color}; font-size:18px; background:transparent;")
        self._stxt.setText("Running" if running else "Stopped")
        self._stxt.setStyleSheet(f"color:{color}; font-size:12px; background:transparent;")

    def closeEvent(self, event):
        if self._control_page.is_running():
            reply = QMessageBox.question(
                self, "Quit", "The proxy is still running. Stop it and quit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._control_page.stop_proxy()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("RelayHttpVPN")
    app.setStyleSheet(GLOBAL_STYLE)
    app.setFont(QFont("-apple-system", 13))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
