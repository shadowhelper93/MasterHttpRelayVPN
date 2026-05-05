#!/usr/bin/env python3
"""
GooseRelayVPN — Desktop GUI
A polished PyQt6 GUI wrapper around the GooseRelayVPN goose-client binary.
"""

import json
import os
import secrets
import subprocess
import sys

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QColor, QTextCursor, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit,
    QScrollArea, QFrame, QCheckBox, QStackedWidget, QFileDialog,
    QMessageBox,
)

# ── Paths ──────────────────────────────────────────────────────────────────────
APP_DIR   = os.path.dirname(os.path.abspath(__file__))
BIN_DIR   = os.path.join(APP_DIR, "bin")

def resource_path(rel_path):
    """Resolve a data-file path for both dev and PyInstaller frozen builds."""
    base = getattr(sys, '_MEIPASS', APP_DIR)
    return os.path.join(base, rel_path)
CONFIG    = os.path.join(APP_DIR, "relay_config.json")
CLIENT_CONFIG = os.path.join(BIN_DIR, "client_config.json")
GOOSE_CLIENT  = os.path.join(BIN_DIR, "goose-client")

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
    "socks_host":     "127.0.0.1",
    "socks_port":     1080,
    "google_host":    "216.239.38.120",
    "sni":            ["www.google.com", "mail.google.com", "accounts.google.com"],
    "script_keys":    [],
    "tunnel_key":     "",
    "socks_user":     "",
    "socks_pass":     "",
    "debug_timing":   False,
}

def load_config():
    # Prefer bin/client_config.json (what goose-client actually reads),
    # fall back to relay_config.json for first-run defaults.
    for path in (CLIENT_CONFIG, CONFIG):
        if os.path.exists(path):
            try:
                with open(path) as f:
                    data = json.load(f)
                merged = DEFAULT_CONFIG.copy()
                merged.update(data)
                return merged
            except Exception:
                pass
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    # Write directly to bin/client_config.json — what goose-client reads
    os.makedirs(BIN_DIR, exist_ok=True)
    with open(CLIENT_CONFIG, "w") as f:
        json.dump(cfg, f, indent=2)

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

# ── GooseClient subprocess worker ─────────────────────────────────────────────
class GooseClientWorker(QThread):
    """Runs goose-client as a subprocess, streaming its stdout/stderr to Qt."""
    line_ready = pyqtSignal(str, str)   # text, tag
    done       = pyqtSignal()

    def __init__(self, config_path, binary_path):
        super().__init__()
        self._config_path = config_path
        self._binary_path = binary_path
        self._proc = None

    def run(self):
        if not os.path.exists(self._binary_path):
            self.line_ready.emit(
                f"[App] goose-client binary not found at: {self._binary_path}\n"
                "      Download it from https://github.com/Kianmhz/GooseRelayVPN/releases\n"
                "      and place it in the bin/ folder next to this app.",
                "ERROR",
            )
            self.done.emit()
            return
        try:
            self._proc = subprocess.Popen(
                [self._binary_path, "-config", self._config_path],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1,
            )
            for line in self._proc.stdout:
                line = line.rstrip()
                tag = "INFO"
                if "ERROR" in line or "error" in line:
                    tag = "ERROR"
                elif "WARN" in line or "warn" in line:
                    tag = "WARNING"
                elif "ready" in line or "starting" in line or "OK" in line:
                    tag = "SUCCESS"
                elif "DEBUG" in line or "debug" in line:
                    tag = "DEBUG"
                self.line_ready.emit(line, tag)
            self._proc.wait()
        except Exception as exc:
            self.line_ready.emit(f"[App] Fatal: {exc}", "ERROR")
        finally:
            self._proc = None
            self.done.emit()

    def stop(self):
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                self._proc.kill()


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
                    # GooseRelayVPN is SOCKS5 only — no HTTP/S MITM
                    subprocess.run(["networksetup", "-setsocksfirewallproxy", svc, self._host, str(self._socks5_port)], capture_output=True)
                    subprocess.run(["networksetup", "-setsocksfirewallproxystate", svc, "on"], capture_output=True)
                else:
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
        root.addWidget(make_heading("Configuration", "Configure your GooseRelayVPN client"))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background:transparent;")
        container = QWidget()
        container.setStyleSheet("background:transparent;")
        cl_outer = QVBoxLayout(container)
        cl_outer.setContentsMargins(0, 0, 12, 0)
        cl_outer.setSpacing(14)

        # ── Tunnel Key ────────────────────────────────────────────────────────
        card1 = make_card()
        cl1 = QVBoxLayout(card1)
        cl1.setContentsMargins(24, 20, 24, 20)
        cl1.setSpacing(12)

        cl1.addWidget(make_field_label("Tunnel Key  (tunnel_key)",
            "64-char hex AES-256 key. Must match the server exactly. Never share this."))
        key_row = QWidget(); key_row.setStyleSheet("background:transparent;")
        kr = QHBoxLayout(key_row); kr.setContentsMargins(0,0,0,0); kr.setSpacing(8)
        self.tunnel_key = QLineEdit(cfg.get("tunnel_key", ""))
        self.tunnel_key.setPlaceholderText("64-character hex string…")
        self.tunnel_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.tunnel_key.setFixedHeight(42)
        kr.addWidget(self.tunnel_key)
        toggle = make_btn("👁", BG_CARD, BORDER, TEXT_MAIN, height=42)
        toggle.setFixedWidth(42)
        toggle.setToolTip("Show / hide key")
        toggle.clicked.connect(self._toggle_key)
        kr.addWidget(toggle)
        gen = make_btn("⚡ Generate", ACCENT, ACCENT_DARK, "#fff", height=42)
        gen.setFixedWidth(140)
        gen.clicked.connect(self._generate_key)
        kr.addWidget(gen)
        cl1.addWidget(key_row)

        cl1.addWidget(make_sep())

        # ── Script Keys (Deployment IDs) ──────────────────────────────────────
        cl1.addWidget(make_field_label("Deployment IDs  (script_keys)",
            "Google Apps Script Deployment IDs, one per line. Add 3–4 for best performance."))
        existing_keys = cfg.get("script_keys", [])
        self.script_keys = QTextEdit()
        self.script_keys.setPlainText("\n".join(existing_keys))
        self.script_keys.setPlaceholderText("AKfycb…\nAKfycb…  (one per line)")
        self.script_keys.setFixedHeight(100)
        self.script_keys.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_INPUT};
                color: {TEXT_MAIN};
                border: 1.5px solid {BORDER};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                font-family: 'SF Mono', 'Menlo', monospace;
            }}
            QTextEdit:focus {{ border-color: {ACCENT}; }}
        """)
        cl1.addWidget(self.script_keys)
        cl_outer.addWidget(card1)

        # ── Network Settings ──────────────────────────────────────────────────
        card2 = make_card()
        cl2 = QVBoxLayout(card2)
        cl2.setContentsMargins(24, 20, 24, 20)
        cl2.setSpacing(12)

        adv = QLabel("Network Settings")
        adv.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:600; background:transparent;")
        cl2.addWidget(adv)

        adv_row = QWidget(); adv_row.setStyleSheet("background:transparent;")
        ar = QHBoxLayout(adv_row); ar.setContentsMargins(0,0,0,0); ar.setSpacing(12)

        def adv_col(label_text, widget):
            col = QWidget(); col.setStyleSheet("background:transparent;")
            cv = QVBoxLayout(col); cv.setContentsMargins(0,0,0,0); cv.setSpacing(4)
            cv.addWidget(make_field_label(label_text))
            cv.addWidget(widget)
            return col

        self.socks_host = QLineEdit(cfg.get("socks_host", "127.0.0.1"))
        self.socks_host.setFixedHeight(38)
        ar.addWidget(adv_col("SOCKS5 Host", self.socks_host))

        self.socks_port = QLineEdit(str(cfg.get("socks_port", 1080)))
        self.socks_port.setFixedHeight(38)
        self.socks_port.setFixedWidth(90)
        ar.addWidget(adv_col("SOCKS5 Port", self.socks_port))

        self.google_host = QLineEdit(cfg.get("google_host", "216.239.38.120"))
        self.google_host.setFixedHeight(38)
        ar.addWidget(adv_col("Google Host", self.google_host))
        ar.addStretch()
        cl2.addWidget(adv_row)

        cl2.addWidget(make_sep())

        cl2.addWidget(make_field_label("SNI Hosts",
            "SNI names for domain-fronting. One per line or a single value."))
        sni_val = cfg.get("sni", ["www.google.com"])
        if isinstance(sni_val, list):
            sni_text = "\n".join(sni_val)
        else:
            sni_text = sni_val
        self.sni = QTextEdit()
        self.sni.setPlainText(sni_text)
        self.sni.setFixedHeight(72)
        self.sni.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_INPUT};
                color: {TEXT_MAIN};
                border: 1.5px solid {BORDER};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                font-family: 'SF Mono', 'Menlo', monospace;
            }}
            QTextEdit:focus {{ border-color: {ACCENT}; }}
        """)
        cl2.addWidget(self.sni)
        cl_outer.addWidget(card2)

        # ── Optional / Advanced ───────────────────────────────────────────────
        card3 = make_card()
        cl3 = QVBoxLayout(card3)
        cl3.setContentsMargins(24, 20, 24, 20)
        cl3.setSpacing(12)

        opt = QLabel("Optional Settings")
        opt.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-weight:600; background:transparent;")
        cl3.addWidget(opt)

        opt_row = QWidget(); opt_row.setStyleSheet("background:transparent;")
        or_ = QHBoxLayout(opt_row); or_.setContentsMargins(0,0,0,0); or_.setSpacing(12)

        self.socks_user = QLineEdit(cfg.get("socks_user", ""))
        self.socks_user.setPlaceholderText("(optional)")
        self.socks_user.setFixedHeight(38)
        or_.addWidget(adv_col("SOCKS5 Username", self.socks_user))

        self.socks_pass = QLineEdit(cfg.get("socks_pass", ""))
        self.socks_pass.setPlaceholderText("(optional)")
        self.socks_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.socks_pass.setFixedHeight(38)
        or_.addWidget(adv_col("SOCKS5 Password", self.socks_pass))
        or_.addStretch()
        cl3.addWidget(opt_row)

        cl3.addWidget(make_field_label("Upstream Proxy  (upstream_proxy)",
            "Optional SOCKS5 proxy to route VPS outbound dials through, e.g. socks5://127.0.0.1:40000"))
        # NOTE: upstream_proxy is a server-side setting — we display it here for reference
        # so users can copy it into their server_config.json
        upstream_info = QLabel(
            "This is a server-side setting.\n"
            "Set it in your server_config.json on the VPS, not here.\n"
            "Example value: socks5://127.0.0.1:40000 (Cloudflare WARP)"
        )
        upstream_info.setStyleSheet(f"color:{TEXT_DIM}; font-size:12px; font-family:'SF Mono','Menlo',monospace; background:transparent;")
        upstream_info.setWordWrap(True)
        cl3.addWidget(upstream_info)

        self.debug_timing = QCheckBox("Enable debug_timing  (logs per-session DNS and TCP dial latency)")
        self.debug_timing.setChecked(cfg.get("debug_timing", False))
        cl3.addWidget(self.debug_timing)

        cl_outer.addWidget(card3)
        cl_outer.addStretch()
        scroll.setWidget(container)
        root.addWidget(scroll)
        root.addSpacing(10)

        self.save_btn = make_btn("💾  Save Configuration", ACCENT, ACCENT_DARK, "#fff", bold=True, height=46)
        self.save_btn.clicked.connect(self._save)
        root.addWidget(self.save_btn)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet(f"color:{GREEN}; font-size:12px; padding-top:6px; background:transparent;")
        root.addWidget(self.status_lbl)

    def _toggle_key(self):
        m = QLineEdit.EchoMode
        self.tunnel_key.setEchoMode(m.Normal if self.tunnel_key.echoMode() == m.Password else m.Password)

    def _generate_key(self):
        import subprocess as _sp
        try:
            key = _sp.check_output(["openssl", "rand", "-hex", "32"], text=True).strip()
        except Exception:
            key = secrets.token_hex(32)
        self.tunnel_key.setText(key)
        self.tunnel_key.setEchoMode(QLineEdit.EchoMode.Normal)
        self._flash("✅  Key generated — copy this exact value into your server_config.json tunnel_key too", GREEN)

    def _save(self):
        key = self.tunnel_key.text().strip()
        raw_keys = [k.strip() for k in self.script_keys.toPlainText().splitlines() if k.strip()]
        port_text = self.socks_port.text().strip()
        errors = []
        if not key:
            errors.append("• Tunnel Key is required.")
        elif len(key) != 64:
            errors.append("• Tunnel Key must be exactly 64 hex characters (use the Generate button).")
        if not raw_keys:
            errors.append("• At least one Deployment ID is required.")
        if not port_text.isdigit() or not (1 <= int(port_text) <= 65535):
            errors.append("• SOCKS5 Port must be 1–65535.")
        if errors:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))
            return

        sni_lines = [s.strip() for s in self.sni.toPlainText().splitlines() if s.strip()]
        sni_val = sni_lines if len(sni_lines) > 1 else (sni_lines[0] if sni_lines else "www.google.com")

        self.cfg.update({
            "tunnel_key":   key,
            "script_keys":  raw_keys,
            "socks_host":   self.socks_host.text().strip() or "127.0.0.1",
            "socks_port":   int(port_text),
            "google_host":  self.google_host.text().strip() or "216.239.38.120",
            "sni":          sni_val,
            "socks_user":   self.socks_user.text().strip(),
            "socks_pass":   self.socks_pass.text().strip(),
            "debug_timing": self.debug_timing.isChecked(),
        })
        save_config(self.cfg)
        self._flash("✅  Configuration saved — client_config.json updated", GREEN)

    def _flash(self, msg, color):
        self.status_lbl.setText(msg)
        self.status_lbl.setStyleSheet(f"color:{color}; font-size:12px; padding-top:6px; background:transparent;")
        QTimer.singleShot(6000, lambda: self.status_lbl.setText(""))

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
        root.addWidget(make_heading("Setup Guide", "Get GooseRelayVPN running in minutes"))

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
            ("1  Get a VPS",
             "You need a Linux VPS with a public IP — any $4/month provider works.\n"
             "The exit server (goose-server) runs there and dials the real internet.", None),
            ("2  Download the goose-client binary  ⬇",
             "Go to: https://github.com/Kianmhz/GooseRelayVPN/releases\n\n"
             "Download the binary for your OS:\n"
             "  • macOS (M1/M2/M3):  GooseRelayVPN-client-vX.Y.Z-darwin-arm64.tar.gz\n"
             "  • macOS (Intel):      GooseRelayVPN-client-vX.Y.Z-darwin-amd64.tar.gz\n"
             "  • Linux:              GooseRelayVPN-client-vX.Y.Z-linux-amd64.tar.gz\n"
             "  • Windows:            GooseRelayVPN-client-vX.Y.Z-windows-amd64.zip\n\n"
             "Extract and place the goose-client binary into the bin/ folder next to this app.", None),
            ("3  Deploy goose-server on your VPS",
             "SSH into your VPS, download and run the server binary:\n\n"
             "  wget https://github.com/Kianmhz/GooseRelayVPN/releases/latest/download/\\\n"
             "       GooseRelayVPN-server-vX.Y.Z-linux-amd64.tar.gz\n"
             "  tar -xzf GooseRelayVPN-server-vX.Y.Z-linux-amd64.tar.gz\n\n"
             "Open port 8443:  sudo ufw allow 8443/tcp\n"
             "Verify:  curl http://YOUR.VPS.IP:8443/healthz  → should return HTTP 200", None),
            ("4  Generate a secret tunnel key  ⚠️  CRITICAL",
             "Run this once on any machine:\n\n"
             "    openssl rand -hex 32\n\n"
             "Or use the ⚡ Generate button on the Configuration page.\n\n"
             "Copy the 64-character output. You will paste the SAME value into:\n"
             "  • This app → Configuration → Tunnel Key\n"
             "  • Your VPS → server_config.json → tunnel_key\n\n"
             "Anyone with this key can use your tunnel — keep it secret.", AMBER),
            ("5  Configure the server (on your VPS)",
             "Create /root/server_config.json:\n\n"
             '  {\n    "server_host": "0.0.0.0",\n    "server_port": 8443,\n'
             '    "tunnel_key":  "PASTE_YOUR_64_CHAR_KEY"\n  }\n\n'
             "Start it:  ./goose-server -config server_config.json\n"
             "For auto-start on reboot see the systemd section in the full README.", None),
            ("6  Set up Google Apps Script",
             "1. Go to https://script.google.com and sign in.\n"
             "2. Click New project. Delete the default code.\n"
             "3. Paste the code from apps_script/Code.gs in the GooseRelayVPN repo.\n"
             "4. Change this line to your VPS IP:\n"
             "       const VPS_URL = 'http://YOUR.VPS.IP:8443/tunnel';\n"
             "5. Click Deploy → New deployment → Web app\n"
             "   Execute as: Me  |  Who has access: Anyone\n"
             "6. Copy the Deployment ID (starts with AKfycb…).", None),
            ("7  Enter credentials in this app",
             "Go to Configuration page:\n"
             "  • Paste the 64-char tunnel key into Tunnel Key\n"
             "  • Paste the Deployment ID(s) into Deployment IDs (one per line)\n"
             "  • Click Save Configuration", None),
            ("8  Start the client & configure your browser",
             "Click Start on the Control page.\n\n"
             "Set your browser to use SOCKS5 proxy:\n"
             "  Host: 127.0.0.1    Port: 1080  (or your custom socks_port)\n\n"
             "Firefox: Settings → Network Settings → Manual → SOCKS5\n"
             "         ☑ Proxy DNS when using SOCKS v5\n"
             "Chrome/Edge: use FoxyProxy or SwitchyOmega extension\n"
             "macOS system-wide: System Settings → Network → (adapter) → Details → Proxies", None),
            ("9  Increase capacity (optional)",
             "Deploy Code.gs on 2–3 more Google accounts and add all Deployment IDs\n"
             "to the list on the Configuration page.\n\n"
             "Each ID adds ~20,000 requests/day quota and 3 concurrent poll workers.\n"
             "Recommended: 3–4 IDs total. More is not always better.", None),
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

        releases_btn = make_btn("🌐  Open GooseRelayVPN Releases", ACCENT, ACCENT_DARK, "#fff", height=40)
        releases_btn.clicked.connect(lambda: subprocess.run(["open", "https://github.com/Kianmhz/GooseRelayVPN/releases"]))
        root.addWidget(releases_btn)

# ══════════════════════════════════════════════════════════════════════════════
# Control Page
# ══════════════════════════════════════════════════════════════════════════════
class ControlPage(QWidget):
    log_message = pyqtSignal(str, str)

    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self._worker = None
        self._proxy_thread = None
        self._auto_proxy = False
        self.setStyleSheet("background:transparent;")
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(14)
        root.addWidget(make_heading("Client Control", "Start or stop the GooseRelayVPN client"))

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
        self.status_main = QLabel("Client stopped")
        self.status_main.setStyleSheet(f"color:{TEXT_DIM}; font-size:17px; font-weight:700; background:transparent;")
        siv.addWidget(self.status_main)
        self.status_addr = QLabel("")
        self.status_addr.setStyleSheet(f"color:{TEXT_DIM}; font-size:13px; font-family:'SF Mono','Menlo',monospace; background:transparent;")
        siv.addWidget(self.status_addr)
        sr.addWidget(si)
        sr.addStretch()
        root.addWidget(sc)

        # Binary path row
        bin_card = make_card()
        bin_layout = QVBoxLayout(bin_card)
        bin_layout.setContentsMargins(20, 14, 20, 14)
        bin_layout.setSpacing(8)
        bin_title = QLabel("goose-client Binary")
        bin_title.setStyleSheet(f"color:{TEXT_MAIN}; font-size:14px; font-weight:700; background:transparent;")
        bin_layout.addWidget(bin_title)
        bin_row = QWidget(); bin_row.setStyleSheet("background:transparent;")
        brl2 = QHBoxLayout(bin_row); brl2.setContentsMargins(0,0,0,0); brl2.setSpacing(8)
        self._bin_path = QLineEdit(GOOSE_CLIENT)
        self._bin_path.setFixedHeight(38)
        self._bin_path.setPlaceholderText("Path to goose-client binary…")
        brl2.addWidget(self._bin_path)
        browse = make_btn("📂 Browse", BG_CARD, BORDER, TEXT_MAIN, height=38)
        browse.setFixedWidth(130)
        browse.clicked.connect(self._browse_binary)
        brl2.addWidget(browse)
        bin_layout.addWidget(bin_row)
        bin_hint = QLabel("Place the binary in the bin/ folder, or browse to its location.")
        bin_hint.setStyleSheet(f"color:{TEXT_DIM}; font-size:11px; background:transparent;")
        bin_layout.addWidget(bin_hint)
        root.addWidget(bin_card)

        # Start/Stop
        br = QWidget()
        br.setStyleSheet("background:transparent;")
        brl = QHBoxLayout(br)
        brl.setContentsMargins(0,0,0,0)
        brl.setSpacing(10)
        self.start_btn = make_btn("▶  Start Client", GREEN, "#16A34A", "#fff", bold=True, height=50)
        self.start_btn.clicked.connect(self.start_proxy)
        brl.addWidget(self.start_btn)
        self.stop_btn = make_btn("■  Stop Client", RED, "#B91C1C", "#fff", bold=True, height=50)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_proxy)
        brl.addWidget(self.stop_btn)
        root.addWidget(br)

        self._auto_proxy_cb = QCheckBox("Automatically set macOS system SOCKS5 proxy when client starts/stops")
        self._auto_proxy_cb.setChecked(False)
        self._auto_proxy_cb.toggled.connect(lambda v: setattr(self, '_auto_proxy', v))
        root.addWidget(self._auto_proxy_cb)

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

    def _browse_binary(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select goose-client binary", APP_DIR)
        if path:
            self._bin_path.setText(path)

    def _ref_text(self):
        h = self.cfg.get("socks_host", "127.0.0.1")
        p = self.cfg.get("socks_port", 1080)
        return (f"SOCKS5 Proxy  →  {h} : {p}\n\n"
                "Firefox: Settings → Network Settings → Manual proxy → SOCKS5\n"
                "         ☑ Proxy DNS when using SOCKS v5\n"
                "Chrome/Edge: use FoxyProxy or SwitchyOmega extension\n"
                "macOS system-wide: System Settings → Network → (adapter) → Details → Proxies")

    def refresh_ref(self):
        self.ref_lbl.setText(self._ref_text())

    def start_proxy(self):
        if self._worker and self._worker.isRunning():
            return
        key = self.cfg.get("tunnel_key", "").strip()
        keys = self.cfg.get("script_keys", [])
        if not key or not keys:
            QMessageBox.warning(self, "Missing Config",
                "Please fill in and save your Tunnel Key and Deployment ID(s) first.")
            return
        save_config(self.cfg)
        binary = self._bin_path.text().strip()
        self._worker = GooseClientWorker(CLIENT_CONFIG, binary)
        self._worker.line_ready.connect(lambda ln, t: self.log_message.emit(ln, t))
        self._worker.done.connect(self._on_proc_done)
        self._worker.start()
        self._set_running(True)
        self.log_message.emit("[App] goose-client started", "SUCCESS")
        if self._auto_proxy:
            self._apply_system_proxy(True)

    def stop_proxy(self):
        if self._worker:
            self._worker.stop()
            self._worker.wait(5000)
            self._worker = None
        self._set_running(False)
        self.log_message.emit("[App] goose-client stopped.", "WARNING")
        if self._auto_proxy:
            self._apply_system_proxy(False)

    def _on_proc_done(self):
        if self._worker is not None:
            self._worker = None
            self._set_running(False)
            self.log_message.emit("[App] goose-client process exited.", "WARNING")
            if self._auto_proxy:
                self._apply_system_proxy(False)

    def _apply_system_proxy(self, enable):
        h  = self.cfg.get("socks_host", "127.0.0.1")
        p  = self.cfg.get("socks_port", 1080)
        self._proxy_thread = SystemProxyThread(enable, h, p, p)
        self._proxy_thread.done.connect(self._on_proxy_set)
        self._proxy_thread.start()

    def _on_proxy_set(self, enabled, services):
        if services:
            action = "set" if enabled else "cleared"
            self.log_message.emit(f"[App] System SOCKS5 proxy {action} for: {services}", "INFO")

    def _set_running(self, running):
        color = GREEN if running else TEXT_DIM
        h = self.cfg.get("socks_host", "127.0.0.1")
        p = self.cfg.get("socks_port", 1080)
        self.status_dot.setStyleSheet(f"color:{color}; font-size:32px; background:transparent;")
        self.status_main.setText("Client running" if running else "Client stopped")
        self.status_main.setStyleSheet(f"color:{color}; font-size:17px; font-weight:700; background:transparent;")
        self.status_addr.setText(f"SOCKS5 on {h}:{p}" if running else "")
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)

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
        clear.setFixedWidth(120)
        clear.clicked.connect(self.clear)
        tbl.addWidget(clear)
        save = make_btn("💾  Save", BG_CARD, BORDER, TEXT_MAIN, height=34)
        save.setFixedWidth(120)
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
        self.setWindowTitle("Goose Relay VPN")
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
        logo_img_path = resource_path("goose-full-logo-transparent.png")
        if os.path.exists(logo_img_path):
            px = QPixmap(logo_img_path)
            img_lbl = QLabel()
            img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            img_lbl.setPixmap(px.scaledToWidth(180, Qt.TransformationMode.SmoothTransformation))
            img_lbl.setStyleSheet("background:transparent;")
            lv.addWidget(img_lbl)
            tagline = QLabel("AES-256-GCM SOCKS5 Tunnel")
            tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
            tagline.setStyleSheet(f"color:{TEXT_DIM}; font-size:10px; background:transparent;")
            lv.addWidget(tagline)
        else:
            for text, style in [
                ("🪿", f"font-size:32px; background:transparent; color:{TEXT_MAIN};"),
                ("Goose Relay VPN", f"color:{TEXT_MAIN}; font-size:15px; font-weight:700; background:transparent;"),
                ("AES-256-GCM SOCKS5 Tunnel", f"color:{TEXT_DIM}; font-size:11px; background:transparent;"),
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
            ("▶    Client Control", 2),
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
                self, "Quit", "The client is still running. Stop it and quit?",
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
    app.setApplicationName("Goose Relay VPN")
    app.setStyleSheet(GLOBAL_STYLE)
    app.setFont(QFont("-apple-system", 13))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
