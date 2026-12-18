import sys, json, re, shutil, subprocess, time, os, base64, datetime, urllib.request, urllib.error, threading, tempfile
import hashlib, hmac, secrets, getpass, zipfile, tarfile, platform, webbrowser, math
from pathlib import Path
from PySide6.QtCore import Qt, Signal, QPointF, QRectF, QTimer, QMimeData, QByteArray, QSize, QEvent, QObject, QBuffer, QIODevice, QPoint, QUrl
from PySide6.QtGui import QPainterPathStroker, QColor, QBrush, QPen, QFont, QPainterPath, QAction, QDrag, QPainter, QPixmap, QIcon, QFontMetrics, QTextOption, QPolygonF, QShortcut, QKeySequence, QLinearGradient, QRadialGradient, QImage, QPdfWriter, QPageSize, QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QBoxLayout, QSplitter,
    QListWidget, QListWidgetItem, QLineEdit, QPushButton, QLabel, QGraphicsView, QStyledItemDelegate, QStyle,
    QGraphicsScene, QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsTextItem, QGraphicsObject,
    QGraphicsPathItem, QGraphicsProxyWidget, QPlainTextEdit, QTextEdit, QTextBrowser, QGroupBox, QFormLayout, QComboBox,
    QSpinBox, QDialog, QDialogButtonBox, QMessageBox, QFileDialog, QToolBar,
    QCheckBox, QColorDialog, QStatusBar, QStackedWidget, QMenu, QTabWidget, QScrollArea, QFrame, QSizePolicy, QWidgetAction, QGridLayout, QSplashScreen, QToolTip, QProgressDialog, QStyleOptionButton, QStylePainter,
)
from PySide6.QtSvg import QSvgRenderer

APP = 'UNO Studio V33'
# Boîtes de dialogue uniformisées : fond lisible et interface française.
def _dialog_style():
    css = _dialog_style_dark()
    return _v23_light_css(css) if _V23_LIGHT else css

def _dialog_style_dark():
    return """
        QDialog { background:#0b1220; color:#f8fafc; }
        QWidget { background:transparent; color:#f8fafc; }
        QLabel { color:#f8fafc; background:transparent; }
        QLineEdit, QComboBox {
            background:#111a2b; color:#f8fafc; border:1px solid #334155;
            border-radius:6px; padding:7px;
        }
        QComboBox QAbstractItemView { background:#0b1220; color:#f8fafc; selection-background-color:#2563eb; }
        QPushButton {
            background:#162238; color:#f8fafc; border:1px solid #3b4b63;
            border-radius:6px; padding:7px 16px; min-width:90px;
        }
        QPushButton:hover { background:#203555; border-color:#60a5fa; }
        QPushButton#primary { background:#2563eb; border-color:#2563eb; font-weight:700; }
        QPushButton#danger { background:#991b1b; border-color:#ef4444; color:#ffffff; font-weight:700; }
        QAbstractButton { color:#f8fafc; }
    """


def _message_box(parent, title, text, icon, buttons=None, default=None):
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setModal(True)
    dlg.setStyleSheet(_dialog_style())
    dlg.resize(480, 190)
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(20, 18, 20, 16)
    layout.setSpacing(14)

    icon_name, icon_bg = {
        QMessageBox.Icon.Information: ('info', '#2563eb'),
        QMessageBox.Icon.Warning: ('warning', '#d97706'),
        QMessageBox.Icon.Critical: ('x', '#dc2626'),
        QMessageBox.Icon.Question: ('help', '#7c3aed'),
    }.get(icon, ('info', '#2563eb'))
    top = QHBoxLayout()
    badge = QLabel()
    badge.setFixedSize(46, 46)
    badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
    badge.setStyleSheet('background:%s;border-radius:23px;' % icon_bg)
    _bpm = _v24_pixmap(icon_name, '#ffffff', 26)
    if _bpm is not None: badge.setPixmap(_bpm)
    top.addWidget(badge)
    message = QLabel(str(text))
    message.setWordWrap(True)
    message.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    message.setStyleSheet('font-size:10pt;color:#f8fafc;')
    top.addWidget(message, 1)
    layout.addLayout(top)

    row = QHBoxLayout()
    row.addStretch()
    result = {'value': QMessageBox.StandardButton.NoButton}

    requested = buttons or QMessageBox.StandardButton.Ok
    if requested & QMessageBox.StandardButton.Yes:
        yes = QPushButton('Oui')
        yes.setObjectName('primary') if requested == QMessageBox.StandardButton.Yes else None
        yes.clicked.connect(lambda: (result.__setitem__('value', QMessageBox.StandardButton.Yes), dlg.accept()))
        row.addWidget(yes)
        if default == QMessageBox.StandardButton.Yes:
            yes.setDefault(True)
            yes.setFocus()
    if requested & QMessageBox.StandardButton.No:
        no = QPushButton('Non')
        no.clicked.connect(lambda: (result.__setitem__('value', QMessageBox.StandardButton.No), dlg.reject()))
        row.addWidget(no)
        if default == QMessageBox.StandardButton.No:
            no.setDefault(True)
            no.setFocus()
    if requested & QMessageBox.StandardButton.Ok:
        ok = QPushButton('OK')
        ok.setObjectName('primary')
        ok.clicked.connect(lambda: (result.__setitem__('value', QMessageBox.StandardButton.Ok), dlg.accept()))
        row.addWidget(ok)
        if default == QMessageBox.StandardButton.Ok:
            ok.setDefault(True)
            ok.setFocus()

    layout.addLayout(row)
    dlg.exec()
    return result['value']


def msg_information(parent, title, text):
    return _message_box(parent, title, text, QMessageBox.Icon.Information)


def msg_warning(parent, title, text):
    return _message_box(parent, title, text, QMessageBox.Icon.Warning)


def msg_critical(parent, title, text):
    return _message_box(parent, title, text, QMessageBox.Icon.Critical)


def msg_question(parent, title, text, default=QMessageBox.StandardButton.No):
    return _message_box(
        parent, title, text, QMessageBox.Icon.Question,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        default,
    )


def _text_input(parent, title, label, default=''):
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setModal(True)
    dlg.setStyleSheet(_dialog_style())
    dlg.resize(460, 170)
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(20, 18, 20, 16)
    layout.setSpacing(12)
    layout.addWidget(QLabel(label))
    edit = QLineEdit(default)
    edit.selectAll()
    layout.addWidget(edit)
    row = QHBoxLayout()
    row.addStretch()
    cancel = QPushButton('Annuler')
    ok = QPushButton('Créer')
    ok.setObjectName('primary')
    cancel.clicked.connect(dlg.reject)
    ok.clicked.connect(dlg.accept)
    row.addWidget(cancel)
    row.addWidget(ok)
    layout.addLayout(row)
    accepted = dlg.exec() == QDialog.DialogCode.Accepted
    return edit.text(), accepted


def _combo_input(parent, title, label, items, accept_text='Ajouter'):
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setModal(True)
    dlg.setStyleSheet(_dialog_style())
    dlg.resize(500, 190)
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(20, 18, 20, 16)
    layout.setSpacing(12)
    layout.addWidget(QLabel(label))
    combo = QComboBox()
    combo.addItems(items)
    layout.addWidget(combo)
    row = QHBoxLayout()
    row.addStretch()
    cancel = QPushButton('Annuler')
    ok = QPushButton(accept_text)
    ok.setObjectName('primary')
    cancel.clicked.connect(dlg.reject)
    ok.clicked.connect(dlg.accept)
    row.addWidget(cancel)
    row.addWidget(ok)
    layout.addLayout(row)
    accepted = dlg.exec() == QDialog.DialogCode.Accepted
    return combo.currentText(), accepted

BASE = Path(__file__).resolve().parent

def _run_cli(cmd, timeout=300):
    """Lance arduino-cli sans jamais bloquer indéfiniment ni faire clignoter de console."""
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor); QApplication.processEvents()
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace',
                              timeout=timeout, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 1, '', f'Délai dépassé ({timeout} s) : Arduino CLI ne répond pas. Vérifiez la carte, le câble USB puis réessayez.')
    except Exception as e:
        return subprocess.CompletedProcess(cmd, 1, '', 'Impossible de lancer Arduino CLI : ' + str(e))
    finally:
        QApplication.restoreOverrideCursor()
DATA_DIR = BASE / 'donnees'
DATA_DIR.mkdir(parents=True, exist_ok=True)
CUSTOM_FILE = DATA_DIR / 'blocs_personnalises.json'
INTEGRATED_FILE = DATA_DIR / 'blocs_integres.json'
PROJECT_INDEX = DATA_DIR / 'projets_index.json'
PROGRAM_HISTORY_FILE = DATA_DIR / 'historique_programmes.json'
SETTINGS_FILE = DATA_DIR / 'uno_studio_settings.json'

# ======================================================================
# V23 — outils communs : chiffrement des clés API, installation d'Arduino CLI,
# adaptation automatique des feuilles de style au mode clair, icône de l'application.
# ======================================================================
_V23_LIGHT = False
V23_SECRET_FILE = DATA_DIR / '.uno_secret'
_V23_PREFIX = 'enc2:'
_V23_KEY = None

def _v23_master_key():
    """Clé locale aléatoire (fichier caché dans « donnees ») liée au nom d'utilisateur Windows."""
    global _V23_KEY
    if _V23_KEY is not None:
        return _V23_KEY
    try:
        if V23_SECRET_FILE.is_file():
            raw = V23_SECRET_FILE.read_bytes()
        else:
            raw = secrets.token_bytes(32)
            V23_SECRET_FILE.write_bytes(raw)
            try:
                if os.name == 'nt':
                    import ctypes
                    ctypes.windll.kernel32.SetFileAttributesW(str(V23_SECRET_FILE), 0x2)
                else:
                    os.chmod(V23_SECRET_FILE, 0o600)
            except Exception:
                pass
    except Exception:
        raw = b'uno-studio-local'
    try:
        user = getpass.getuser()
    except Exception:
        user = 'uno'
    _V23_KEY = hashlib.pbkdf2_hmac('sha256', raw, ('UNO-Studio|' + user).encode('utf-8'), 60000, 32)
    return _V23_KEY

def _v23_stream(key, nonce, n):
    out = b''; i = 0
    while len(out) < n:
        out += hmac.new(key, nonce + i.to_bytes(4, 'big'), hashlib.sha256).digest(); i += 1
    return out[:n]

def v23_encrypt(text):
    if not text or str(text).startswith(_V23_PREFIX):
        return text or ''
    key = _v23_master_key(); nonce = secrets.token_bytes(12); data = str(text).encode('utf-8')
    ct = bytes(a ^ b for a, b in zip(data, _v23_stream(key, nonce, len(data))))
    tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
    return _V23_PREFIX + base64.urlsafe_b64encode(nonce + tag + ct).decode('ascii')

def v23_decrypt(text):
    if not text or not str(text).startswith(_V23_PREFIX):
        return text or ''
    try:
        raw = base64.urlsafe_b64decode(str(text)[len(_V23_PREFIX):].encode('ascii'))
        nonce, tag, ct = raw[:12], raw[12:28], raw[28:]
        key = _v23_master_key()
        if not hmac.compare_digest(tag, hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]):
            return ''
        return bytes(a ^ b for a, b in zip(ct, _v23_stream(key, nonce, len(ct)))).decode('utf-8')
    except Exception:
        return ''

def _v23_ai_transform(d, fn):
    d = json.loads(json.dumps(d))
    for grp in ('providers', 'custom'):
        for slot in (d.get(grp) or {}).values():
            if isinstance(slot, dict):
                for fld in ('api_key', 'key'):
                    v = slot.get(fld)
                    if isinstance(v, str) and v and (fld == 'api_key' or v not in ('openai', 'gemini', 'claude', 'mistral')):
                        slot[fld] = fn(v)
    return d

def _v23_ai_has_plain(d):
    for grp in ('providers', 'custom'):
        for slot in (d.get(grp) or {}).values():
            if isinstance(slot, dict):
                for fld in ('api_key', 'key'):
                    v = slot.get(fld)
                    if isinstance(v, str) and v and not v.startswith(_V23_PREFIX) and (fld == 'api_key' or v not in ('openai', 'gemini', 'claude', 'mistral')):
                        return True
    return False

# ---------------------------------------------------------------- Arduino CLI
V23_CLI_PAGE = 'https://arduino.github.io/arduino-cli/latest/installation/'
V23_CLI_DIR = BASE / 'outils'

def _v23_cli_download_url():
    sysname = platform.system(); mach = platform.machine().lower()
    base = 'https://github.com/arduino/arduino-cli/releases/latest/download/arduino-cli_latest_'
    if sysname == 'Windows':
        return base + ('Windows_64bit.zip' if ('64' in mach or 'amd' in mach) else 'Windows_32bit.zip')
    if sysname == 'Darwin':
        return base + ('macOS_ARM64.tar.gz' if 'arm' in mach else 'macOS_64bit.tar.gz')
    return base + ('Linux_ARM64.tar.gz' if ('aarch64' in mach or 'arm64' in mach) else 'Linux_64bit.tar.gz')

def _v23_install_arduino_cli(parent):
    """Télécharge Arduino CLI dans le dossier « outils » puis installe la carte Arduino UNO. Renvoie le chemin ou None."""
    exe = 'arduino-cli.exe' if os.name == 'nt' else 'arduino-cli'
    url = _v23_cli_download_url(); tmp = V23_CLI_DIR / 'arduino-cli-telechargement.tmp'
    dlg = QProgressDialog('Téléchargement d’Arduino CLI…', 'Annuler', 0, 100, parent)
    dlg.setWindowTitle('Installation d’Arduino CLI'); dlg.setWindowModality(Qt.WindowModality.WindowModal); dlg.setMinimumDuration(0); dlg.setValue(0)
    try:
        V23_CLI_DIR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'UNO-Studio'})
        with urllib.request.urlopen(req, timeout=30) as r, open(tmp, 'wb') as f:
            total = int(r.headers.get('Content-Length') or 0); done = 0
            while True:
                if dlg.wasCanceled():
                    raise RuntimeError('Installation annulée.')
                chunk = r.read(65536)
                if not chunk:
                    break
                f.write(chunk); done += len(chunk)
                if total:
                    dlg.setValue(min(90, int(done * 90 / total)))
                QApplication.processEvents()
        dlg.setLabelText('Extraction du programme…'); dlg.setValue(92); QApplication.processEvents()
        target = V23_CLI_DIR / exe
        if url.endswith('.zip'):
            with zipfile.ZipFile(tmp) as z:
                for n in z.namelist():
                    if Path(n).name == exe:
                        target.write_bytes(z.read(n)); break
                else:
                    raise RuntimeError('Archive inattendue : arduino-cli introuvable dedans.')
        else:
            with tarfile.open(tmp) as t:
                for m in t.getmembers():
                    if Path(m.name).name == exe and m.isfile():
                        target.write_bytes(t.extractfile(m).read()); break
                else:
                    raise RuntimeError('Archive inattendue : arduino-cli introuvable dedans.')
            os.chmod(target, 0o755)
        try: tmp.unlink()
        except Exception: pass
        cli = str(target)
        dlg.setLabelText('Installation du support de la carte Arduino UNO (quelques minutes)…'); dlg.setValue(95); QApplication.processEvents()
        _run_cli([cli, 'core', 'update-index'], 180)
        r2 = _run_cli([cli, 'core', 'install', 'arduino:avr'], 900)
        dlg.setValue(100); dlg.close()
        if r2.returncode != 0:
            msg_warning(parent, 'Arduino CLI', 'Arduino CLI est installé, mais le support de la carte UNO n’a pas pu être téléchargé (connexion Internet ?).\n\nVous pourrez réessayer en cliquant de nouveau sur Compiler.\n\n' + (r2.stderr or '')[-600:])
        else:
            msg_information(parent, 'Arduino CLI', 'Arduino CLI et le support de la carte Arduino UNO sont installés.')
        return cli
    except Exception as e:
        try: dlg.close()
        except Exception: pass
        try: tmp.unlink()
        except Exception: pass
        msg_warning(parent, 'Installation d’Arduino CLI', 'Installation automatique impossible :\n' + str(e) + '\n\nVous pouvez l’installer à la main :\n' + V23_CLI_PAGE)
        return None

def _v23_cli_missing_dialog(parent):
    """Propose d'installer Arduino CLI (automatique, page officielle ou chemin manuel). Renvoie le chemin utilisable ou None."""
    box = QMessageBox(parent); box.setWindowTitle('Arduino CLI introuvable'); box.setIcon(QMessageBox.Icon.Information)
    box.setText('Arduino CLI est nécessaire pour compiler et téléverser, mais il est introuvable sur cet ordinateur.')
    box.setInformativeText('Vous pouvez l’installer automatiquement (téléchargement d’environ 15 Mo plus le support de la carte UNO), ou ouvrir la page officielle d’installation :\n' + V23_CLI_PAGE)
    auto = box.addButton('Installer automatiquement', QMessageBox.ButtonRole.AcceptRole)
    page = box.addButton('Ouvrir la page de téléchargement', QMessageBox.ButtonRole.ActionRole)
    pick = box.addButton('Indiquer arduino-cli…', QMessageBox.ButtonRole.ActionRole)
    box.addButton('Annuler', QMessageBox.ButtonRole.RejectRole)
    box.exec(); c = box.clickedButton()
    if c is auto:
        return _v23_install_arduino_cli(parent)
    if c is page:
        webbrowser.open(V23_CLI_PAGE); return None
    if c is pick:
        path, _ = QFileDialog.getOpenFileName(parent, 'Choisir arduino-cli', '', 'arduino-cli (arduino-cli*);;Tous les fichiers (*)')
        if path and Path(path).is_file():
            main = parent if hasattr(parent, '_v18_prefs') else getattr(parent, 'main', None)
            try:
                main._v18_prefs['arduino_cli_path'] = path; main.save_settings()
            except Exception:
                pass
            return path
    return None

# ---------------------------------------------------------------- mode clair
def _v23_lum(h):
    return (0.299 * int(h[1:3], 16) + 0.587 * int(h[3:5], 16) + 0.114 * int(h[5:7], 16)) / 255.0

def _v23_gray(v, tint=(-5, -2, 2)):
    g = int(max(0.0, min(1.0, v)) * 255)
    return '#%02x%02x%02x' % tuple(max(0, min(255, g + t)) for t in tint)

def _v23_bg_to_light(h):
    l = _v23_lum(h)
    if l < 0.34 and (max(int(h[i:i + 2], 16) for i in (1, 3, 5)) - min(int(h[i:i + 2], 16) for i in (1, 3, 5))) < 90:
        return _v23_gray(0.99 - l * 0.3, (-4, -1, 2))
    return h

def _v23_border_to_light(h):
    l = _v23_lum(h)
    if l < 0.34:
        return _v23_gray(0.87 - l * 0.25, (-8, -2, 6))
    return h

def _v23_text_to_light(h):
    if h.lower() in ('#ffffff', '#fff'):
        return h
    l = _v23_lum(h); sat = max(int(h[i:i + 2], 16) for i in (1, 3, 5)) - min(int(h[i:i + 2], 16) for i in (1, 3, 5))
    if l > 0.78 and sat < 60:
        return _v23_gray(0.10 + (1 - l) * 0.6, (0, 8, 22))
    return h

_V23_HEX = re.compile(r'#[0-9a-fA-F]{6}\b')

def _v23_light_css(css):
    """Convertit une feuille de style pensée pour le mode sombre en équivalent mode clair."""
    def decls(body):
        bg_changed = [False]
        def pass1(m):
            prop = m.group(1).strip().lower(); val = m.group(2)
            if prop.startswith('background') and 'transparent' not in val:
                new = _V23_HEX.sub(lambda mm: _v23_bg_to_light(mm.group(0)), val)
                if new != val: bg_changed[0] = True
                return m.group(1) + ':' + new
            if prop.startswith('border') or prop == 'outline':
                return m.group(1) + ':' + _V23_HEX.sub(lambda mm: _v23_border_to_light(mm.group(0)), val)
            return m.group(0)
        body = re.sub(r'([a-zA-Z-]+)\s*:\s*([^;]*)', pass1, body)
        def pass2(m):
            prop = m.group(1).strip().lower(); val = m.group(2)
            if prop == 'color':
                def tc(mm):
                    h = mm.group(0)
                    if bg_changed[0] and h.lower() in ('#ffffff', '#fff'):
                        return '#0f172a'
                    return _v23_text_to_light(h)
                return m.group(1) + ':' + _V23_HEX.sub(tc, val)
            return m.group(0)
        return re.sub(r'([a-zA-Z-]+)\s*:\s*([^;]*)', pass2, body)
    if '{' in css:
        return re.sub(r'\{([^{}]*)\}', lambda m: '{' + decls(m.group(1)) + '}', css)
    return decls(css)

def _v23_remap_tree(root, light):
    """Applique (ou retire) l'adaptation clair/sombre sur toutes les feuilles de style en ligne d'un arbre de widgets."""
    try:
        widgets = [root] + root.findChildren(QWidget)
    except Exception:
        return
    for w in widgets:
        try:
            cur = w.styleSheet()
            orig = w.property('_uno_ss0'); out = w.property('_uno_ss1')
            if orig is None or cur != out:
                orig = cur
            if not orig:
                continue
            new = _v23_light_css(orig) if light else orig
            if new != cur:
                w.setStyleSheet(new)
            w.setProperty('_uno_ss0', orig); w.setProperty('_uno_ss1', new)
        except RuntimeError:
            pass
        except Exception:
            pass

class _V23ThemeFilter(QObject):
    """Adapte les boîtes de dialogue au mode clair à leur ouverture."""
    def __init__(self, main):
        super().__init__(main); self.main = main
    def eventFilter(self, obj, ev):
        try:
            if ev.type() == QEvent.Type.Show and isinstance(obj, QDialog):
                light = _v211_exec_light(self.main)
                if light or obj.property('_uno_ss0') is not None:
                    _v23_remap_tree(obj, light)
        except Exception:
            pass
        return False

# ---------------------------------------------------------------- icône de l'application
def _v23_make_app_icon():
    ic = QIcon()
    for sz in (16, 24, 32, 48, 64, 128, 256):
        pm = QPixmap(sz, sz); pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        g = QLinearGradient(0, 0, sz, sz); g.setColorAt(0, QColor('#2563eb')); g.setColorAt(1, QColor('#06b6d4'))
        p.setBrush(QBrush(g)); p.setPen(Qt.PenStyle.NoPen); p.drawRoundedRect(QRectF(sz * .04, sz * .04, sz * .92, sz * .92), sz * .22, sz * .22)
        c = QRectF(sz * .28, sz * .28, sz * .44, sz * .44)
        p.setPen(QPen(QColor('#ffffff'), max(1.0, sz * .045))); p.setBrush(QColor(255, 255, 255, 38)); p.drawRoundedRect(c, sz * .06, sz * .06)
        pen = QPen(QColor('#ffffff'), max(1.0, sz * .04)); pen.setCapStyle(Qt.PenCapStyle.RoundCap); p.setPen(pen)
        for i in range(3):
            t = c.left() + c.width() * (i + 1) / 4; u = c.top() + c.height() * (i + 1) / 4
            p.drawLine(QPointF(t, c.top()), QPointF(t, c.top() - sz * .1)); p.drawLine(QPointF(t, c.bottom()), QPointF(t, c.bottom() + sz * .1))
            p.drawLine(QPointF(c.left(), u), QPointF(c.left() - sz * .1, u)); p.drawLine(QPointF(c.right(), u), QPointF(c.right() + sz * .1, u))
        f = QFont(); f.setBold(True); f.setPixelSize(max(6, int(sz * .30))); p.setFont(f); p.setPen(QColor('#ffffff'))
        p.drawText(c, Qt.AlignmentFlag.AlignCenter, 'U'); p.end(); ic.addPixmap(pm)
    return ic

def _v23_app_icon():
    return _v24_app_icon()

# ======================================================================
# V24 — icônes vectorielles à la place des emojis, logo, barres de défilement modernes,
# cartes SD, emplacements de bibliothèques, vérifications du démarrage.
# ======================================================================
_V24_ICONS = {'share': '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/>', 'file': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>', 'folder': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>', 'folder_open': '<path d="M3 17V7a2 2 0 0 1 2-2h4l2 2h6a2 2 0 0 1 2 2v1"/><path d="M3 17l2.2-6.2A2 2 0 0 1 7.1 9.5H21a1 1 0 0 1 1 1.3l-2 6.2a2 2 0 0 1-1.9 1.4H5a2 2 0 0 1-2-1.4z"/>', 'save': '<path d="M5 3h11l4 4v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M7 3v5h8V3"/><rect x="7" y="13" width="10" height="8" rx="1"/>', 'undo': '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>', 'redo': '<path d="m15 14 5-5-5-5"/><path d="M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>', 'library': '<rect x="3" y="4" width="4" height="16" rx="1"/><rect x="9" y="4" width="4" height="16" rx="1"/><path d="m15.5 6.3 3.6-.9 3 13.2-3.6.9z"/>', 'history': '<path d="M3 12a9 9 0 1 0 2.6-6.3L3 8"/><path d="M3 3v5h5"/><path d="M12 7.5V12l3 2"/>', 'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/>', 'help': '<circle cx="12" cy="12" r="9"/><path d="M9.2 9.2a3 3 0 0 1 5.6 1.3c0 2-2.8 2.5-2.8 4.2"/><path d="M12 17.6h.01"/>', 'gear': '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>', 'plus': '<path d="M12 5v14M5 12h14"/>', 'trash': '<path d="M4 7h16"/><path d="M10 11v6M14 11v6"/><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"/><path d="M9 7V4h6v3"/>', 'copy': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>', 'align': '<path d="M3 12h18"/><path d="m7 8-4 4 4 4"/><path d="m17 8 4 4-4 4"/>', 'fit': '<path d="M4 9V5a1 1 0 0 1 1-1h4"/><path d="M20 9V5a1 1 0 0 0-1-1h-4"/><path d="M4 15v4a1 1 0 0 0 1 1h4"/><path d="M20 15v4a1 1 0 0 1-1 1h-4"/><rect x="9" y="9" width="6" height="6" rx="1"/>', 'panel_right': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/>', 'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/>', 'x': '<path d="M6 6l12 12M18 6 6 18"/>', 'check': '<path d="m5 12.5 4.5 4.5L19 7.5"/>', 'warning': '<path d="M10.3 4.2 2.6 18a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0z"/><path d="M12 9.5v4.5"/><path d="M12 17.5h.01"/>', 'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5"/><path d="M12 7.6h.01"/>', 'bulb': '<path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.4 1.1 2.2h5c0-.8.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/>', 'flask': '<path d="M9 3h6"/><path d="M10 3v6.2L4.6 18a2 2 0 0 0 1.7 3h11.4a2 2 0 0 0 1.7-3L14 9.2V3"/><path d="M7.5 15h9"/>', 'pin': '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>', 'wrench': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>', 'refresh': '<path d="M20 11a8 8 0 0 0-14.3-4.5L3 9"/><path d="M3 4v5h5"/><path d="M4 13a8 8 0 0 0 14.3 4.5L21 15"/><path d="M21 20v-5h-5"/>', 'eye': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>', 'eye_off': '<path d="M3 3l18 18"/><path d="M10.6 5.1A10 10 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4"/><path d="M6.6 6.6C3.6 8.4 2 12 2 12s3.6 7 10 7a9.7 9.7 0 0 0 4.4-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>', 'send': '<path d="M21 3 10 14"/><path d="m21 3-7 18-4-7-7-4z"/>', 'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/>', 'download': '<path d="M12 4v11"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>', 'upload': '<path d="M12 16V5"/><path d="m7 9 5-5 5 5"/><path d="M5 20h14"/>', 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>', 'pencil': '<path d="m4 20 1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19z"/><path d="m14.5 6.5 3 3"/>', 'sparkle': '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16v4M17 18h4"/>', 'puzzle': '<path d="M10 4a2 2 0 1 1 4 0v1h4a1 1 0 0 1 1 1v4h-1a2 2 0 1 0 0 4h1v4a1 1 0 0 1-1 1h-4v-1a2 2 0 1 0-4 0v1H6a1 1 0 0 1-1-1v-4h1a2 2 0 1 0 0-4H5V6a1 1 0 0 1 1-1h4z"/>', 'bolt': '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>', 'check_circle': '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>', 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>', 'volume': '<path d="M4 9.5v5h4l5 4v-13l-5 4z"/><path d="M16.5 9a4 4 0 0 1 0 6"/><path d="M19 6.5a8 8 0 0 1 0 11"/>', 'palette': '<path d="M12 3a9 9 0 1 0 0 18c1.5 0 2-1 1.5-2-.6-1.2.3-2.5 1.7-2.5H17a4 4 0 0 0 4-4C21 6.5 17 3 12 3z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10.5" cy="7.5" r="1"/><circle cx="15" cy="8" r="1"/>', 'bot': '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4"/><circle cx="12" cy="3.5" r=".8"/><circle cx="9" cy="13" r="1.2"/><circle cx="15" cy="13" r="1.2"/><path d="M9 17h6"/>', 'key': '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9"/><path d="m16 7 3 3"/>', 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>', 'ban': '<circle cx="12" cy="12" r="9"/><path d="m5.6 5.6 12.8 12.8"/>', 'hourglass': '<path d="M6 3h12M6 21h12"/><path d="M7 3c0 5 5 6 5 9s-5 4-5 9"/><path d="M17 3c0 5-5 6-5 9s5 4 5 9"/>', 'package': '<path d="M3 8 12 3l9 5v8l-9 5-9-5z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>', 'card': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18"/><path d="M7 15h3"/>', 'stop': '<rect x="6" y="6" width="12" height="12" rx="2"/>', 'home': '<path d="m3 11 9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>', 'play': '<path d="m7 4 13 8-13 8z"/>', 'arrow_right': '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>', 'chevron_down': '<path d="m6 9 6 6 6-6"/>', 'chevron_up': '<path d="m6 15 6-6 6 6"/>', 'chevron_left': '<path d="m15 6-6 6 6 6"/>', 'chevron_right': '<path d="m9 6 6 6-6 6"/>', 'sd': '<path d="M7 3h8l4 4v12a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M9 7v3M12 7v3M15 7v3"/>', 'chip': '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="10" y="10" width="4" height="4" rx=".5"/><path d="M9 3v3M12 3v3M15 3v3M9 18v3M12 18v3M15 18v3M3 9h3M3 12h3M3 15h3M18 9h3M18 12h3M18 15h3"/>', 'infinity': '<path d="M12 12c-2-2.6-3.8-4-6-4a4 4 0 0 0 0 8c2.2 0 4-1.4 6-4zm0 0c2 2.6 3.8 4 6 4a4 4 0 0 0 0-8c-2.2 0-4 1.4-6 4z"/><path d="M5 12h2.5M16.5 12H19M17.75 10.75v2.5"/>', 'brain': '<path d="M9.5 3A3.5 3.5 0 0 0 6 6.5V7a3 3 0 0 0-2 2.8 3 3 0 0 0 1 2.2 3.2 3.2 0 0 0 0 2 3 3 0 0 0 2 2.8A3.5 3.5 0 0 0 10.5 21H12V3z"/><path d="M14.5 3A3.5 3.5 0 0 1 18 6.5V7a3 3 0 0 1 2 2.8 3 3 0 0 1-1 2.2 3.2 3.2 0 0 1 0 2 3 3 0 0 1-2 2.8 3.5 3.5 0 0 1-3.5 3.2H12V3z"/>', 'monitor_pulse': '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/><path d="M6 11h3l1.5-3 3 6 1.5-3H18"/>', 'dot': '<circle cx="12" cy="12" r="5" fill="currentColor"/>', 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>', 'ellipsis': '<path d="M5 12h.01M12 12h.01M19 12h.01"/>', 'robot': '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4"/><circle cx="9" cy="13" r="1.2"/><circle cx="15" cy="13" r="1.2"/><path d="M9 17h6"/>', 'sliders': '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>', 'plug': '<path d="M9 3v5M15 3v5"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>'}

_V24_EMOJI = {
    '⚙': 'gear', '＋': 'plus', '⚠': 'warning', '❓': 'help', '✓': 'check', '💡': 'bulb', '🗑': 'trash',
    '📂': 'folder_open', '🧪': 'flask', '◧': 'panel_right', '📁': 'folder', '⧉': 'copy', '🔎': 'search', '🔍': 'search',
    '⌕': 'search', '❌': 'x', '✖': 'x', '📄': 'file', '💾': 'save', '↶': 'undo', '↷': 'redo', 'ℹ': 'info', 'ⓘ': 'info',
    '📌': 'pin', '📍': 'pin', '🛠': 'wrench', '🔧': 'wrench', '↻': 'refresh', '↺': 'refresh', '🔄': 'refresh',
    '📚': 'library', '👁': 'eye', '🙈': 'eye_off', '➤': 'send', '🎤': 'mic', '⬇': 'download', '🌐': 'globe',
    '✎': 'pencil', '✦': 'sparkle', '⭐': 'star', '🧩': 'puzzle', '⬆': 'upload', '🕘': 'history', '⌁': 'bolt',
    '⚡': 'bolt', '▣': 'chip', '✅': 'check_circle', '☰': 'menu', '🔊': 'volume', '🎨': 'palette', '🤖': 'bot',
    '🔐': 'lock', '🔑': 'key', '🚫': 'ban', '⏳': 'hourglass', '📦': 'package', '💳': 'card', '⏹': 'stop',
    '🔗': 'share', '🏠': 'home', '↔': 'align', '⌗': 'grid', '●': 'dot', '📎': 'pin',
}
_V24_CACHE = {}

def _v24_dpr():
    try:
        return max(1.0, float(QApplication.primaryScreen().devicePixelRatio()))
    except Exception:
        return 2.0

def _v24_pixmap(name, color, size=18):
    inner = _V24_ICONS.get(name)
    if inner is None:
        return None
    dpr = max(2.0, _v24_dpr())
    key = (name, color, size, dpr)
    pm = _V24_CACHE.get(key)
    if pm is None:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">'
               '<g fill="none" stroke="%s" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>'
               % (color, inner.replace('currentColor', color)))
        renderer = QSvgRenderer(QByteArray(svg.encode('utf-8')))
        px = int(size * dpr)
        pm = QPixmap(px, px); pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        renderer.render(p, QRectF(0, 0, px, px)); p.end()
        pm.setDevicePixelRatio(dpr)
        _V24_CACHE[key] = pm
    return pm

def _v24_ui_color():
    return '#334155' if _V23_LIGHT else '#cbd5e1'

def _v24_icon(name, color=None, size=18):
    color = color or _v24_ui_color()
    ic = QIcon()
    pm = _v24_pixmap(name, color, size)
    if pm is None:
        return ic
    ic.addPixmap(pm, QIcon.Mode.Normal)
    off = _v24_pixmap(name, '#94a3b8' if _V23_LIGHT else '#475569', size)
    if off is not None:
        ic.addPixmap(off, QIcon.Mode.Disabled)
    return ic

def _v24_png(name, color, size=12):
    """Écrit (une fois) une petite icône PNG, utilisable dans les feuilles de style et le texte riche."""
    try:
        folder = DATA_DIR / 'icones'; folder.mkdir(parents=True, exist_ok=True)
        f = folder / ('%s-%s-%d.png' % (name, color.lstrip('#'), size))
        if not f.is_file():
            pm = _v24_pixmap(name, color, size)
            if pm is None: return ''
            pm.save(str(f), 'PNG')
        return str(f).replace('\\', '/')
    except Exception:
        return ''

def _v24_split_symbol(text):
    """Si le texte commence par un symbole connu, renvoie (nom_icône, texte sans le symbole)."""
    t = (text or '').lstrip()
    if not t:
        return None, text or ''
    name = _V24_EMOJI.get(t[0])
    if not name:
        return None, text or ''
    return name, t[1:].lstrip('\ufe0f\u200d \n\t')

def _v24_ss(w):
    try:
        ss = w.styleSheet()
        return ss if isinstance(ss, str) else ''
    except Exception:
        return ''

def _v24_btn_color(btn):
    ss = _v24_ss(btn)
    m = re.search(r'(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{6}|white|black)', ss)
    if m:
        c = m.group(1); return '#ffffff' if c == 'white' else ('#000000' if c == 'black' else c)
    if btn.objectName() in ('primary', 'danger', 'deleteTool'):
        return '#ffffff'
    return _v24_ui_color()

_QPushButton = QPushButton
class QPushButton(_QPushButton):
    """Bouton : les emojis en début de texte deviennent de vraies icônes vectorielles ; le texte trop long est coupé avec « … »."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self._v24_name = None; self._v24_tip = False
        t = _QPushButton.text(self)
        if t: self._v24_convert(t)
    def setText(self, t):
        _QPushButton.setText(self, t); self._v24_convert(t)
    def _v24_convert(self, t):
        name, rest = _v24_split_symbol(t or '')
        if name:
            self._v24_name = name
            _QPushButton.setText(self, rest)
            self._v24_refresh_icon()
        elif self._v24_name:
            self._v24_name = None; self.setIcon(QIcon())
    def _v24_refresh_icon(self):
        if not self._v24_name: return
        size = 18 if self.height() >= 34 else 16
        self.setIcon(_v24_icon(self._v24_name, _v24_btn_color(self), size)); self.setIconSize(QSize(size, size))
    def setStyleSheet(self, css):
        _QPushButton.setStyleSheet(self, css)
        if self._v24_name: self._v24_refresh_icon()
    def minimumSizeHint(self):
        s = _QPushButton.minimumSizeHint(self)
        if _QPushButton.text(self):
            s.setWidth(min(s.width(), 54 if not self.icon().isNull() else 46))
        return s
    def paintEvent(self, e):
        opt = QStyleOptionButton(); self.initStyleOption(opt)
        fm = self.fontMetrics(); icon_w = (opt.iconSize.width() + 8) if not opt.icon.isNull() else 0
        avail = self.width() - icon_w - 16
        if opt.text and avail > 8 and fm.horizontalAdvance(opt.text) > avail:
            full = opt.text
            opt.text = fm.elidedText(full, Qt.TextElideMode.ElideRight, avail)
            if not self.toolTip(): self.setToolTip(full); self._v24_tip = True
        elif self._v24_tip and self.toolTip() == opt.text:
            pass
        p = QStylePainter(self); p.drawControl(QStyle.ControlElement.CE_PushButton, opt)

_QLabel = QLabel
class QLabel(_QLabel):
    """Étiquette : l'emoji de tête est remplacé par une vraie icône (image) intégrée au texte."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        t = _QLabel.text(self)
        if t: self._v24_fix(t)
    def setText(self, t):
        _QLabel.setText(self, t); self._v24_fix(t)
    def _v24_fix(self, t):
        try:
            if not isinstance(t, str) or '<' in t: return
            name, rest = _v24_split_symbol(t)
            if not name: return
            self._v24_src = t
            color = '#94a3b8'
            m = re.search(r'(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{6})', _v24_ss(self))
            if m: color = m.group(1)
            elif not _V23_LIGHT: color = '#cbd5e1'
            else: color = '#334155'
            if name in ('warning',): color = '#f59e0b'
            elif name in ('check', 'check_circle'): color = '#22c55e'
            elif name in ('x', 'ban'): color = '#ef4444'
            if rest.strip():
                png = _v24_png(name, color, 16)
                if png:
                    _QLabel.setText(self, '<img src="%s" width="16" height="16" style="vertical-align:middle"> &nbsp;%s' % (png, _html.escape(rest)))
                    self.setTextFormat(Qt.TextFormat.RichText)
                else:
                    _QLabel.setText(self, rest)
            else:
                pm = _v24_pixmap(name, color, 16)
                if pm is not None: _QLabel.setPixmap(self, pm)
        except Exception:
            pass

_QGroupBox = QGroupBox
class QGroupBox(_QGroupBox):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        t = self.title()
        if t: self.setTitle(t)
    def setTitle(self, t):
        _QGroupBox.setTitle(self, _v24_split_symbol(t)[1] if _v24_split_symbol(t)[0] else t)

_QTabWidget = QTabWidget
class QTabWidget(_QTabWidget):
    def _v24_tab(self, text):
        name, rest = _v24_split_symbol(text)
        return (name, rest) if name else (None, text)
    def addTab(self, w, *a):
        if len(a) == 1 and isinstance(a[0], str):
            name, rest = self._v24_tab(a[0]); i = _QTabWidget.addTab(self, w, rest)
            if name: self.setTabIcon(i, _v24_icon(name, None, 16))
            return i
        return _QTabWidget.addTab(self, w, *a)
    def setTabText(self, i, text):
        name, rest = self._v24_tab(text); _QTabWidget.setTabText(self, i, rest)
        if name: self.setTabIcon(i, _v24_icon(name, None, 16))

_QListWidgetItem = QListWidgetItem
class QListWidgetItem(_QListWidgetItem):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        if args and isinstance(args[0], str): self._v24_fix(args[0])
    def setText(self, t):
        _QListWidgetItem.setText(self, t); self._v24_fix(t)
    def _v24_fix(self, t):
        name, rest = _v24_split_symbol(t)
        if name:
            _QListWidgetItem.setText(self, rest); self.setData(Qt.ItemDataRole.UserRole + 7, name); self.setIcon(_v24_icon(name, None, 18))

_QListWidget = QListWidget
class QListWidget(_QListWidget):
    """Liste : les textes ajoutés avec un emoji de tête reçoivent une vraie icône."""
    def addItem(self, item):
        if isinstance(item, str): item = QListWidgetItem(item)
        _QListWidget.addItem(self, item)
    def addItems(self, labels):
        for t in labels: self.addItem(t)

def _v24_refresh_icons(root):
    try:
        for b in root.findChildren(QPushButton):
            if b._v24_name: b._v24_refresh_icon()
        for lb in root.findChildren(QLabel):
            src = getattr(lb, '_v24_src', None)
            if src: lb._v24_fix(src)
        for lw in root.findChildren(QListWidget):
            for i in range(lw.count()):
                it = lw.item(i); nm = it.data(Qt.ItemDataRole.UserRole + 7) if it is not None else None
                if nm and isinstance(nm, str): it.setIcon(_v24_icon(nm, None, 18))
    except Exception:
        pass

# ---------------------------------------------------------------- boutons de navigation du haut
_V24_NAV_COLORS = {
    'file': ('#60a5fa', '#2563eb'), 'folder_open': ('#fbbf24', '#d97706'), 'save': ('#a78bfa', '#7c3aed'),
    'undo': ('#94a3b8', '#475569'), 'redo': ('#94a3b8', '#475569'), 'library': ('#34d399', '#059669'),
    'history': ('#94a3b8', '#475569'), 'folder': ('#fbbf24', '#d97706'), 'help': ('#f87171', '#dc2626'), 'share': ('#38bdf8', '#0284c7'),
}

class _V24NavButton(_QPushButton):
    """Bouton du haut : icône vectorielle + texte ; le texte est coupé proprement si la place manque."""
    def __init__(self, text='', parent=None):
        super().__init__(parent)
        self._name = None; self._label = ''
        self.setFlat(True); self.setFocusPolicy(Qt.FocusPolicy.NoFocus); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        if text: self.setText(text)
    def setText(self, text):
        name, rest = _v24_split_symbol((text or '').replace('\n', ' ', 1))
        self._name = name; self._label = rest.strip()
        _QPushButton.setText(self, self._label)
    def _font9(self):
        f = QFont(self.font()); f.setPointSizeF(9); return f
    def sizeHint(self):
        w = QFontMetrics(self._font9()).horizontalAdvance(self._label) + 22
        return QSize(max(58, w), 58)
    def minimumSizeHint(self):
        return QSize(46, 58)
    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        light = _V23_LIGHT; en = self.isEnabled()
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if en and (self.underMouse() or self.isDown()):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(('#d6e2f3' if self.isDown() else '#e6edf7') if light else ('#203555' if self.isDown() else '#162238')))
            p.drawRoundedRect(r, 8, 8)
        accents = _V24_NAV_COLORS.get(self._name, ('#94a3b8', '#475569'))
        icol = (accents[1] if light else accents[0]) if en else ('#b6c0cf' if light else '#3b4a60')
        tcol = ('#1e293b' if light else '#e2e8f0') if (en and (self.underMouse() or self.isDown())) else (('#334155' if light else '#cbd5e1') if en else ('#9aa6b7' if light else '#566377'))
        pm = _v24_pixmap(self._name, icol, 22) if self._name else None
        if pm is not None:
            p.drawPixmap(int((self.width() - 22) / 2), 8, pm)
        p.setFont(self._font9()); p.setPen(QColor(tcol))
        fm = p.fontMetrics(); txt = fm.elidedText(self._label, Qt.TextElideMode.ElideRight, max(10, self.width() - 8))
        p.drawText(QRectF(0, 33, self.width(), self.height() - 36), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, txt)
        if txt != self._label and not self.toolTip(): self.setToolTip(self._label)
        p.end()

# ---------------------------------------------------------------- barres de défilement modernes (flèches en chevrons)
def _v24_scroll_css(light):
    track = '#eef2f7' if light else '#0b1220'
    handle = '#b4c0d0' if light else '#3b4a60'
    handle_h = '#8b9bb0' if light else '#5b6b84'
    col = '#475569' if light else '#9fb0c7'
    up = _v24_png('chevron_up', col, 12); dn = _v24_png('chevron_down', col, 12)
    lf = _v24_png('chevron_left', col, 12); rt = _v24_png('chevron_right', col, 12)
    hov = '#dbe4f0' if light else '#162238'
    S = 'QAbstractScrollArea QScrollBar'
    return f'''/* UNO_V24_SCROLL */
{S}:vertical,QScrollBar:vertical{{background:{track};width:15px;margin:15px 0 15px 0;border:0;border-radius:0;}}
{S}:horizontal,QScrollBar:horizontal{{background:{track};height:15px;margin:0 15px 0 15px;border:0;border-radius:0;}}
{S}::handle:vertical,QScrollBar::handle:vertical{{background:{handle};min-height:34px;border-radius:5px;margin:0 3px;border:0;}}
{S}::handle:horizontal,QScrollBar::handle:horizontal{{background:{handle};min-width:34px;border-radius:5px;margin:3px 0;border:0;}}
{S}::handle:vertical:hover,{S}::handle:horizontal:hover,QScrollBar::handle:hover{{background:{handle_h};}}
{S}::sub-line:vertical,QScrollBar::sub-line:vertical{{background:{track};border:0;height:15px;subcontrol-position:top;subcontrol-origin:margin;}}
{S}::add-line:vertical,QScrollBar::add-line:vertical{{background:{track};border:0;height:15px;subcontrol-position:bottom;subcontrol-origin:margin;}}
{S}::sub-line:horizontal,QScrollBar::sub-line:horizontal{{background:{track};border:0;width:15px;subcontrol-position:left;subcontrol-origin:margin;}}
{S}::add-line:horizontal,QScrollBar::add-line:horizontal{{background:{track};border:0;width:15px;subcontrol-position:right;subcontrol-origin:margin;}}
{S}::sub-line:hover,{S}::add-line:hover{{background:{hov};}}
{S}::up-arrow:vertical,QScrollBar::up-arrow:vertical{{image:url("{up}");width:12px;height:12px;border:0;background:transparent;}}
{S}::down-arrow:vertical,QScrollBar::down-arrow:vertical{{image:url("{dn}");width:12px;height:12px;border:0;background:transparent;}}
{S}::left-arrow:horizontal,QScrollBar::left-arrow:horizontal{{image:url("{lf}");width:12px;height:12px;border:0;background:transparent;}}
{S}::right-arrow:horizontal,QScrollBar::right-arrow:horizontal{{image:url("{rt}");width:12px;height:12px;border:0;background:transparent;}}
{S}::add-page,{S}::sub-page,QScrollBar::add-page,QScrollBar::sub-page{{background:transparent;}}
'''

# ---------------------------------------------------------------- port : cartes SD
def _v24_removable_drives():
    """Liste (chemin, nom) des volumes amovibles accessibles (cartes SD, clés USB)."""
    out = []
    try:
        if os.name == 'nt':
            import ctypes
            k = ctypes.windll.kernel32; mask = k.GetLogicalDrives()
            for i in range(26):
                if mask & (1 << i):
                    root = '%s:\\' % chr(65 + i)
                    if k.GetDriveTypeW(root) == 2 and os.path.isdir(root):
                        buf = ctypes.create_unicode_buffer(261); label = ''
                        try:
                            if k.GetVolumeInformationW(root, buf, 260, None, None, None, None, 0): label = buf.value
                        except Exception: pass
                        out.append((root, label or 'Carte SD'))
        else:
            if sys.platform == 'darwin':
                roots = ['/Volumes']
            else:
                user = os.environ.get('USER') or os.environ.get('LOGNAME') or ''
                roots = ['/media/' + user, '/run/media/' + user, '/media', '/mnt']
            for r in roots:
                if os.path.isdir(r):
                    for n in sorted(os.listdir(r)):
                        p = os.path.join(r, n)
                        if os.path.ismount(p) and os.access(p, os.W_OK): out.append((p, n))
    except Exception:
        pass
    seen = set(); res = []
    for p, n in out:
        if p not in seen: seen.add(p); res.append((p, n))
    return res

class _V24PortCombo(QComboBox):
    """Liste des ports : se met à jour à chaque ouverture (carte SD insérée, Arduino branché…)."""
    aboutToOpen = None
    def showPopup(self):
        try:
            if self.aboutToOpen: self.aboutToOpen()
        except Exception:
            pass
        QComboBox.showPopup(self)

# ---------------------------------------------------------------- bibliothèques : emplacements connus et recherche
def _v24_default_library_paths():
    home = Path.home(); cands = []
    try:
        docs = [home / 'Documents', home / 'OneDrive' / 'Documents', home / 'OneDrive - Personnel' / 'Documents']
        for d in docs: cands.append(d / 'Arduino' / 'libraries')
        cands += [home / 'Arduino' / 'libraries', home / '.arduino15' / 'libraries', home / 'Library' / 'Arduino15' / 'libraries']
        la = os.environ.get('LOCALAPPDATA')
        if la:
            a15 = Path(la) / 'Arduino15'; cands.append(a15 / 'libraries')
            cands += list(a15.glob('packages/*/hardware/*/*/libraries'))
        cands += list((home / '.arduino15').glob('packages/*/hardware/*/*/libraries'))
        for pf in (os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)')):
            if pf:
                cands += [Path(pf) / 'Arduino' / 'libraries', Path(pf) / 'Arduino IDE' / 'resources' / 'app' / 'lib' / 'libraries']
        cands += [Path('/usr/share/arduino/libraries'), Path('/usr/share/arduino/hardware')]
    except Exception:
        pass
    out = []
    for c in cands:
        try:
            if c.is_dir():
                s = str(c.resolve())
                if s not in out: out.append(s)
        except Exception:
            pass
    return out

_V24_SKIP_DIRS = {'windows', '$recycle.bin', 'system volume information', 'node_modules', '.git', '__pycache__',
                  'site-packages', 'windowsapps', 'winsxs', 'recovery', 'temp', 'tmp', 'cache', 'proc', 'sys', 'dev', 'snap'}

def _v24_scan_libraries(stop, result, info, max_seconds=150):
    """Cherche sur l'ordinateur les dossiers qui contiennent des bibliothèques Arduino (library.properties)."""
    start = time.time(); roots = []
    home = Path.home(); roots.append(home)
    if os.name == 'nt':
        import string
        for L in string.ascii_uppercase:
            d = L + ':\\'
            if os.path.isdir(d):
                if L == 'C':
                    for pf in (os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)')):
                        if pf and os.path.isdir(pf): roots.append(Path(pf))
                else:
                    roots.append(Path(d))
    else:
        for d in ('/usr/share', '/opt', '/media', '/mnt', '/Volumes', '/Applications'):
            if os.path.isdir(d): roots.append(Path(d))
    seen = set()
    for root in roots:
        stack = [(str(root), 0)]
        while stack:
            if stop.is_set() or time.time() - start > max_seconds: info['done'] = True; return
            cur, depth = stack.pop()
            try:
                with os.scandir(cur) as it:
                    entries = list(it)
            except Exception:
                continue
            info['dirs'] += 1; info['cur'] = cur
            names = {e.name for e in entries}
            if 'library.properties' in names:
                parent = os.path.dirname(cur)
                if parent not in seen: seen.add(parent); result.append(parent)
                continue
            if depth >= 8: continue
            for e in entries:
                try:
                    if e.is_dir(follow_symlinks=False) and e.name.lower() not in _V24_SKIP_DIRS and not e.name.startswith('.'):
                        stack.append((e.path, depth + 1))
                except Exception:
                    pass
    info['done'] = True

# ---------------------------------------------------------------- vérifications du démarrage
def _v24_find_cli_light():
    try:
        d = json.loads(SETTINGS_FILE.read_text(encoding='utf-8')); p = str((d or {}).get('arduino_cli_path', '') or '').strip()
        if p and Path(p).is_file(): return p
    except Exception:
        pass
    for c in (V23_CLI_DIR / ('arduino-cli.exe' if os.name == 'nt' else 'arduino-cli'), BASE / 'arduino-cli.exe', BASE / 'arduino-cli'):
        if Path(c).is_file(): return str(c)
    return shutil.which('arduino-cli')

def _v24_system_checks_step(key):
    """Renvoie (état, texte, aide) pour une vérification du démarrage. état : ok / warn / err."""
    try:
        if key == 'system':
            if sys.version_info < (3, 9): return 'err', 'Python trop ancien', 'Installez Python 3.9 ou plus récent.'
            try:
                from PySide6 import QtSvg as _qs
            except Exception:
                return 'warn', 'Module Qt SVG absent', 'Les icônes peuvent manquer : réinstallez PySide6 (pip install --force-reinstall PySide6).'
            return 'ok', 'OK', ''
        if key == 'cli':
            cli = _v24_find_cli_light()
            if not cli:
                return 'err', 'Introuvable', 'Arduino CLI est nécessaire pour compiler et téléverser. Il peut être installé automatiquement depuis la fenêtre Bibliothèques ou le bouton Compiler.'
            try:
                r = subprocess.run([cli, 'core', 'list'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=12,
                                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                if 'arduino:avr' not in (r.stdout or ''):
                    return 'warn', 'Carte UNO absente', 'Le support de la carte Arduino UNO (arduino:avr) n’est pas installé : il sera nécessaire pour compiler.'
            except Exception:
                pass
            return 'ok', 'Détecté', ''
        if key == 'data':
            try:
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                t = DATA_DIR / '.test_ecriture'; t.write_text('ok', encoding='utf-8'); t.unlink()
            except Exception as e:
                return 'err', 'Non modifiable', 'Le dossier « donnees » n’est pas accessible en écriture (' + str(e)[:80] + '). Déplacez UNO Studio dans un dossier où vous pouvez écrire.'
            return 'ok', 'OK', ''
        if key == 'ia':
            try:
                d = json.loads(AI_FILE.read_text(encoding='utf-8'))
                has = False
                for grp in ('providers', 'custom'):
                    for slot in (d.get(grp) or {}).values():
                        if isinstance(slot, dict) and slot.get('api_key'): has = True
                if has: return 'ok', 'Prêt', ''
            except Exception:
                pass
            return 'warn', 'À configurer', 'Aucune clé API enregistrée : l’assistant IA est inutilisable tant qu’un profil n’est pas configuré (Paramètres de l’assistant).'
        if key == 'serial':
            try:
                import serial  # noqa
                import serial.tools.list_ports  # noqa
            except Exception:
                return 'err', 'pyserial absent', 'Le moniteur série et la liste des ports ont besoin de pyserial : installez-le avec « pip install pyserial ».'
            return 'ok', 'Prêt', ''
    except Exception as e:
        return 'warn', 'Non vérifié', str(e)[:100]
    return 'ok', 'OK', ''

_QAction = QAction
class QAction(_QAction):
    """Action de menu : l'emoji de tête devient une icône vectorielle."""
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        t = _QAction.text(self)
        if t: self._v24_fix(t)
    def setText(self, t):
        super().setText(t); self._v24_fix(t)
    def _v24_fix(self, t):
        name, rest = _v24_split_symbol(t)
        if name:
            _QAction.setText(self, rest); self.setIcon(_v24_icon(name, None, 16))

CATS = {
    'ENTRÉES': [
        ('Lire un bouton','button'),('Lire une broche numérique','digital_read'),('Lire une entrée analogique','analog_read'),
        ('Membrane switch 4x4','membrane_switch'),('Joystick','joystick'),('Encodeur rotatif','rotary_encoder'),
        ('Récepteur IR','ir_receiver'),('Capteur de son','sound_sensor'),("Capteur d'eau",'water_sensor'),
        ('HC-SR501 PIR','pir'),('DHT11 température / humidité','dht11'),('Photo-résistance','photoresistor'),
        ('Thermistance','thermistor'),('Potentiomètre 10K','potentiometer'),('Interrupteur à bille (Tilt)','tilt'),('Ultrasonic Sensor','ultrasonic')
    ],
    'SORTIES': [
        ('Allumer la LED intégrée','builtin_led'),('Écrire HIGH / LOW','digital_write'),('PWM','pwm'),
        ('Servo Motor SG90','servo_sg90'),('Active buzzer','active_buzzer'),('Passive buzzer','passive_buzzer'),
        ('Relais 5V','relay'),('Moteur / ventilateur 3-6V','fan_motor'),('LED RGB','rgb_led'),
        ('LED couleur','led')
    ],
    'LOGIQUE': [('SI / SINON','if_else'),('SI','if'),('TANT QUE','while'),('RÉPÉTER','repeat'),('ET','and'),('OU','or'),('NON','not'),('Comparer','compare')],
    'TEMPS': [('Attendre','delay'),('Chronomètre','timer')],
    'VARIABLES': [('Créer une variable','var_create'),('Modifier une variable','var_set'),('Lire une variable','var_get')],
    'COMMUNICATION': [
        ('Envoyer sur le port série','serial_write'),('Recevoir du port série','serial_read'),('Effacer le port série','serial_clear'),
        ('RC522 RFID','rfid'),('DS1307 RTC','rtc_ds1307')
    ],
    'CAPTEURS / MODULES': [('GY-521 (MPU6050)','gy521')],
    'AFFICHAGE': [('LCD1602 16 broches','lcd1602'),('MAX7219','max7219'),('1 digit 7 segments','sevenseg1'),('4 digit 7 segments','sevenseg4')],
    'MOTEURS': [('Stepper Motor','stepper'),('ULN2003 Stepper Motor','uln2003_stepper'),('L293D','l293d')],
    'COMPOSANTS': [
        ('Prototype Expansion Module','info_prototype'),('Power Supply','info_power'),('830 tie-points breadboard','info_breadboard'),
        ('Pile 9V + clip','info_battery'),('Adaptateur 9V 1A','info_adapter'),('Résistance','info_resistor'),
        ('Diode rectifier','info_diode'),('Condensateur électrolytique 100uF / 10uF','info_electrolytic'),
        ('Transistor NPN PN2222 / S8050','info_transistor'),('Condensateur céramique 104 / 22pF','info_ceramic')
    ]
}
COLORS = {
    'ENTRÉES':'#2563eb','SORTIES':'#16a34a','LOGIQUE':'#eab308','TEMPS':'#f97316','VARIABLES':'#9333ea',
    'COMMUNICATION':'#0891b2','CAPTEURS / MODULES':'#14b8a6','AFFICHAGE':'#8b5cf6','MOTEURS':'#f43f5e',
    'COMPOSANTS':'#64748b','PERSONNALISÉ':'#db2777'
}
DEFAULTS = {
    'button':{'broche':'2','nom':'bouton'}, 'digital_read':{'broche':'2','nom':'valeur'}, 'analog_read':{'broche':'A0','nom':'valeur'},
    'membrane_switch':{'r1':'2','r2':'3','r3':'4','r4':'5','c1':'6','c2':'7','c3':'8','c4':'9','touche':'A'},
    'joystick':{'x':'A0','y':'A1','bouton':'2','nom_x':'joystick_x','nom_y':'joystick_y'},
    'rotary_encoder':{'clk':'2','dt':'3','sw':'4','nom':'encodeur'}, 'ir_receiver':{'broche':'2'},
    'sound_sensor':{'broche':'A0','nom':'son'}, 'water_sensor':{'broche':'A0','nom':'eau'}, 'pir':{'broche':'2','nom':'mouvement'},
    'dht11':{'broche':'2','nom_temp':'temperature','nom_hum':'humidite'}, 'photoresistor':{'broche':'A0','nom':'lumiere'},
    'thermistor':{'broche':'A0','resistance':'10000','nom':'temperature'}, 'potentiometer':{'broche':'A0','nom':'potentiometre'}, 'tilt':{'broche':'2','nom':'inclinaison'},
    'ultrasonic':{'trig':'7','echo':'6','nom':'distance'}, 'builtin_led':{'etat':'HIGH'}, 'digital_write':{'broche':'13','etat':'HIGH'},
    'pwm':{'broche':'9','valeur':'128'}, 'servo_sg90':{'broche':'9','angle':'90'},
    'active_buzzer':{'broche':'8','etat':'HIGH'}, 'passive_buzzer':{'broche':'8','frequence':'1000','duree':'200'},
    'relay':{'broche':'7','etat':'HIGH'}, 'fan_motor':{'broche':'5','vitesse':'200'}, 'rgb_led':{'r':'9','g':'10','b':'11','rouge':'0','vert':'0','bleu':'255'},
    'led':{'broche':'13','etat':'HIGH','couleur':'Rouge'}, 'if_else':{'expression':'digitalRead(2) == HIGH'}, 'if':{'expression':'digitalRead(2) == HIGH'},
    'while':{'expression':'digitalRead(2) == HIGH'}, 'repeat':{'fois':'10'}, 'and':{'gauche':'true','droite':'true'}, 'or':{'gauche':'false','droite':'false'},
    'not':{'expression':'false'}, 'compare':{'gauche':'0','operateur':'==','droite':'0'}, 'delay':{'millisecondes':'500'},
    'timer':{'nom':'chronometre'}, 'var_create':{'nom':'valeur','valeur':'0'}, 'var_set':{'nom':'valeur','valeur':'0'}, 'var_get':{'nom':'valeur'},
    'serial_write':{'message':'Bonjour !'}, 'serial_read':{}, 'serial_clear':{},
    'rfid':{'ss':'10','rst':'9'}, 'rtc_ds1307':{'adresse':'0x68'}, 'gy521':{'adresse':'0x68'},
    'lcd1602':{'rs':'12','e':'11','d4':'5','d5':'4','d6':'3','d7':'2','ligne':'0','colonne':'0','texte':'Bonjour !'}, 'max7219':{'din':'11','clk':'13','cs':'10','valeur':'5'},
    'sevenseg1':{'a':'3','b':'4','c':'5','d':'6','e':'7','f':'8','g':'9','dp':'10','chiffre':'8'},
    'sevenseg4':{'a':'2','b':'3','c':'4','d':'5','e':'6','f':'7','g':'8','dp':'9','d1':'10','d2':'11','d3':'12','d4':'13','nombre':'1234'},
    'stepper':{'in1':'8','in2':'9','in3':'10','in4':'11','pas':'2048','vitesse':'8'},
    'uln2003_stepper':{'in1':'8','in2':'9','in3':'10','in4':'11','pas':'512','vitesse':'8'},
    'l293d':{'in1':'4','in2':'5','enable':'6','vitesse':'200','sens':'AVANT'},
    'info_prototype':{'description':"Module d'extension / prototypage : aucun code direct."}, 'info_power':{'description':'Alimentation : respecter la tension et la masse commune.'},
    'info_breadboard':{'description':"Plaque d'essai 830 points : composant de câblage, aucun code direct."}, 'info_battery':{'description':'Pile 9V + clip : alimentation externe, ne pas injecter 9V sur une broche 5V.'},
    'info_adapter':{'description':'Adaptateur 9V 1A : alimentation externe adaptée au montage.'}, 'info_resistor':{'description':'Résistance : composant passif, valeur selon le montage.'},
    'info_diode':{'description':'Diode de redressement : composant passif.'}, 'info_electrolytic':{'description':'Condensateur électrolytique : respecter la polarité.'},
    'info_transistor':{'description':'Transistor NPN : utile pour commander des charges, avec résistance de base.'}, 'info_ceramic':{'description':'Condensateur céramique 104 / 22pF : composant passif.'}
}

def normalized_params(kind, params=None):
    """Paramètres sûrs : une valeur vide reprend la valeur par défaut du bloc standard."""
    base=dict(DEFAULTS.get(kind, {}))
    for key, value in (params or {}).items():
        if kind in DEFAULTS and (value is None or str(value).strip() == '') and key in base:
            continue
        base[key]=value
    return base

def node_height(kind): return 118 if kind == 'if_else' else 88

class Socket(QGraphicsEllipseItem):
    def __init__(self, node, role, branch=None):
        super().__init__(-7,-7,14,14,node); self.node=node; self.role=role; self.branch=branch
        self.setBrush(QBrush(QColor('#0f172a'))); self.setPen(QPen(QColor('#cbd5e1'),1.5)); self.setZValue(10)

def _v29_seg_hits(p, q, rects):
    l, r = (p.x(), q.x()) if p.x() <= q.x() else (q.x(), p.x())
    t, b = (p.y(), q.y()) if p.y() <= q.y() else (q.y(), p.y())
    for R in rects:
        if l < R.right() and r > R.left() and t < R.bottom() and b > R.top():
            return True
    return False


def _v29_poly_to_path(pts, radius=16.0):
    clean = []
    for p in pts:
        if not clean or abs(p.x() - clean[-1].x()) > 0.01 or abs(p.y() - clean[-1].y()) > 0.01:
            clean.append(QPointF(p))
    pts = []
    for p in clean:
        while len(pts) >= 2:
            a, b = pts[-2], pts[-1]
            if abs((b.x() - a.x()) * (p.y() - b.y()) - (b.y() - a.y()) * (p.x() - b.x())) < 0.01:
                pts.pop()
            else:
                break
        pts.append(p)
    path = QPainterPath(pts[0])
    for i in range(1, len(pts) - 1):
        prev, cur, nxt = pts[i - 1], pts[i], pts[i + 1]
        d1 = math.hypot(prev.x() - cur.x(), prev.y() - cur.y()); d2 = math.hypot(nxt.x() - cur.x(), nxt.y() - cur.y())
        rr = min(radius, d1 / 2.0, d2 / 2.0)
        if rr < 0.5:
            path.lineTo(cur); continue
        path.lineTo(QPointF(cur.x() + (prev.x() - cur.x()) / d1 * rr, cur.y() + (prev.y() - cur.y()) / d1 * rr))
        path.quadTo(cur, QPointF(cur.x() + (nxt.x() - cur.x()) / d2 * rr, cur.y() + (nxt.y() - cur.y()) / d2 * rr))
    path.lineTo(pts[-1])
    return path


def _v29_node_rects(scene, margin=12.0):
    rects = []
    for it in scene.items():
        if isinstance(it, Node):
            r = QRectF(it.x(), it.y(), it._w, it._h)
            if getattr(it, 'kind', '') == 'repeat':
                r.adjust(0, -34, 0, 0)
            rects.append((it, r.adjusted(-margin, -margin, margin, margin)))
    return rects


def _v291_smooth_path(a, b, a_down, node_rects):
    """Courbe lisse (sans angle) si elle ne traverse aucun bloc, sinon None."""
    dx = max(50.0, abs(b.x() - a.x()) * 0.45)
    if a_down:
        dy = max(40.0, abs(b.y() - a.y()) * 0.45)
        c1 = QPointF(a.x(), a.y() + dy)
    else:
        c1 = QPointF(a.x() + dx, a.y())
    c2 = QPointF(b.x() - dx, b.y())
    path = QPainterPath(a)
    path.cubicTo(c1, c2, b)
    tight = [R.adjusted(8, 8, -8, -8) for (n, R) in node_rects]
    for k in range(1, 40):
        t = k / 40.0
        u = 1 - t
        x = u * u * u * a.x() + 3 * u * u * t * c1.x() + 3 * u * t * t * c2.x() + t * t * t * b.x()
        y = u * u * u * a.y() + 3 * u * u * t * c1.y() + 3 * u * t * t * c2.y() + t * t * t * b.y()
        for R in tight:
            if R.contains(x, y):
                return None
    return path


def _v29_route(a_pt, a_down, b_pt, node_a, node_b, node_rects, used):
    """Trajet orthogonal arrondi qui contourne les blocs (de préférence par le dessus)
    et évite de se superposer aux liaisons déjà tracées. Renvoie None si aucun trajet."""
    stub = 26.0
    P1 = QPointF(a_pt.x(), a_pt.y() + stub) if a_down else QPointF(a_pt.x() + stub, a_pt.y())
    Pe = QPointF(b_pt.x() - stub, b_pt.y())
    others = [R for (n, R) in node_rects if n is not node_a and n is not node_b]
    all_rects = [R for (n, R) in node_rects]
    ra = [R for (n, R) in node_rects if n is not node_a]
    rb = [R for (n, R) in node_rects if n is not node_b]
    xlo, xhi = min(P1.x(), Pe.x()) - 40, max(P1.x(), Pe.x()) + 40
    in_span = [R for R in all_rects if R.right() > xlo and R.left() < xhi]
    cands = []  # (coût_de_base, points)
    # Famille H-V-H (sortie par la droite)
    if not a_down and Pe.x() >= P1.x() + 12:
        mid = (P1.x() + Pe.x()) / 2.0
        xs = [mid]
        k = 1
        while mid - k * 10 >= P1.x() + 6 or mid + k * 10 <= Pe.x() - 6:
            if mid - k * 10 >= P1.x() + 6: xs.append(mid - k * 10)
            if mid + k * 10 <= Pe.x() - 6: xs.append(mid + k * 10)
            k += 1
            if k > 40: break
        for x in xs:
            pts = [a_pt, P1, QPointF(x, P1.y()), QPointF(x, Pe.y()), Pe, b_pt]
            cost = abs(Pe.x() - P1.x()) + abs(Pe.y() - P1.y()) + abs(x - mid) * 0.05 + 70
            cands.append((cost, pts))
    # Famille V-H-V (canal horizontal) : au-dessus (préféré), au milieu, dessous
    top = min([R.top() for R in in_span] + [P1.y(), Pe.y()]) - 8.0
    bottom = max([R.bottom() for R in in_span] + [P1.y(), Pe.y()]) + 8.0
    yl = []
    mid_y = (P1.y() + Pe.y()) / 2.0
    yl.append((mid_y, 0.0))
    y0, y1 = (P1.y(), Pe.y()) if P1.y() <= Pe.y() else (Pe.y(), P1.y())
    yy = y0
    while yy <= y1 + 0.1:
        yl.append((yy, abs(yy - mid_y) * 0.05 + 1.0))
        yy += 8.0
    for k in range(0, 10):
        yl.append((top - k * 10.0, 25.0 + k * 2.0))
        yl.append((bottom + k * 10.0, 90.0 + k * 2.0))
    for y, pen in yl:
        pts = [a_pt, P1, QPointF(P1.x(), y), QPointF(Pe.x(), y), Pe, b_pt]
        cost = abs(P1.y() - y) + abs(Pe.y() - y) + abs(Pe.x() - P1.x()) + 140 + pen
        cands.append((cost, pts))
    def evaluate(cands):
        cands.sort(key=lambda c: c[0])
        best = None; best_total = 1e18
        for base, pts in cands:
            if base >= best_total:
                break
            ok = True
            for i in range(len(pts) - 1):
                rects = ra if i == 0 else (rb if i == len(pts) - 2 else all_rects)
                if _v29_seg_hits(pts[i], pts[i + 1], rects):
                    ok = False; break
            if not ok:
                continue
            pen = 0.0
            for i in range(len(pts) - 1):
                p, q = pts[i], pts[i + 1]
                if abs(p.y() - q.y()) < 0.01:
                    o, c, lo, hi = 'h', p.y(), min(p.x(), q.x()), max(p.x(), q.x())
                elif abs(p.x() - q.x()) < 0.01:
                    o, c, lo, hi = 'v', p.x(), min(p.y(), q.y()), max(p.y(), q.y())
                else:
                    continue
                for (uo, uc, ulo, uhi) in used:
                    if uo == o and abs(uc - c) < 7.0 and min(hi, uhi) - max(lo, ulo) > 3.0:
                        pen += 500.0
            total = base + pen
            if total < best_total:
                best_total = total; best = pts
                if pen == 0:
                    break
        return best
    best = evaluate(cands)
    if best is None:
        # 2e passe : trajets à 3 coudes (passage par un couloir vertical entre deux blocs)
        c2 = []
        ys = [P1.y() + 8 * k for k in range(0, 14)] + [P1.y() - 8 * k for k in range(1, 7)]
        for y1 in ys:
            for k in range(0, 48):
                x2 = Pe.x() - 12 - 10.0 * k
                pts = [a_pt, P1, QPointF(P1.x(), y1), QPointF(x2, y1), QPointF(x2, Pe.y()), Pe, b_pt]
                cost = abs(P1.y() - y1) + abs(x2 - P1.x()) + abs(y1 - Pe.y()) + abs(Pe.x() - x2) + 260
                c2.append((cost, pts))
        best = evaluate(c2)
    return best


def _v29_register_used(pts, used):
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        if abs(p.y() - q.y()) < 0.01:
            used.append(('h', p.y(), min(p.x(), q.x()), max(p.x(), q.x())))
        elif abs(p.x() - q.x()) < 0.01:
            used.append(('v', p.x(), min(p.y(), q.y()), max(p.y(), q.y())))


class Wire(QGraphicsPathItem):
    def __init__(self, a, b):
        super().__init__(); self.a=a; self.b=b; self.setZValue(-2); self.setFlag(QGraphicsPathItem.GraphicsItemFlag.ItemIsSelectable, True); self.setPen(QPen(QColor('#94a3b8'),3)); self.update_path()
    def shape(self):
        st=QPainterPathStroker(); st.setWidth(12); return st.createStroke(self.path())
    def update_path(self, node_rects=None, used=None):
        a=self.a.scenePos(); b=self.b.scenePos()
        try:
            sc=self.scene()
            if node_rects is None: node_rects=_v29_node_rects(sc) if sc is not None else []
            if used is None: used=[]
            a_down=getattr(self.a,'branch',None) in ('oui','non')
            smooth=_v291_smooth_path(a, b, a_down, node_rects) if node_rects else None
            pts=None if smooth is not None else (_v29_route(a, a_down, b, self.a.node, self.b.node, node_rects, used) if node_rects else None)
        except Exception:
            smooth=None; pts=None
        if smooth is not None:
            self.prepareGeometryChange(); self.setPath(smooth); return
        if pts:
            _v29_register_used(pts, used)
            p=_v29_poly_to_path(pts)
        else:
            dx=max(60,abs(b.x()-a.x())*.45)
            p=QPainterPath(a); p.cubicTo(a.x()+dx,a.y(),b.x()-dx,b.y(),b.x(),b.y())
        self.prepareGeometryChange(); self.setPath(p)

class Node(QGraphicsObject):
    repeatEditRequested=Signal(object)
    def __init__(self,title,kind,cat,params=None,code='',color=None):
        super().__init__()
        self.title=title; self.kind=kind; self.cat=cat
        self.p=normalized_params(kind, params)
        self.code=code; self.custom_color=color
        self._w=250; self._h=node_height(kind)
        self.setFlags(self.GraphicsItemFlag.ItemIsSelectable)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.detail_text=''
        self.refresh()

        self.ins=Socket(self,'in')
        self.ins.setPos(0,self._h/2)
        self.out=Socket(self,'out')
        self.out.setPos(self._w,self._h/2)
        self.oui=self.non=None
        if kind=='if_else':
            self.oui=Socket(self,'out','oui'); self.oui.setPos(82,self._h)
            self.non=Socket(self,'out','non'); self.non.setPos(168,self._h)
        self.pencil_proxy=None
        self.pencil_button=None
        if kind=='repeat':
            # Vrai bouton Qt au-dessus du bloc : plus fiable qu'une simple zone
            # dessinée dans paint(), notamment lorsque la vue est en RubberBandDrag.
            self.pencil_button=QPushButton('✎  Choisir')
            self.pencil_button.setFixedSize(98,26)
            self.pencil_button.setCheckable(True)
            self.pencil_button.setCursor(Qt.CursorShape.PointingHandCursor)
            self.pencil_button.setToolTip('Choisir les blocs à répéter : cliquez, puis sélectionnez les blocs dans le logigramme')
            self.pencil_button.setStyleSheet(
                "QPushButton{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #fcd34d,stop:1 #f59e0b);color:#1f2937;border:1px solid rgba(255,255,255,210);border-radius:13px;font-size:9pt;font-weight:700;padding:0 8px;min-width:0;}"
                "QPushButton:hover{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #fde68a,stop:1 #fbbf24);}"
                "QPushButton:checked{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #6ee7b7,stop:1 #10b981);color:#052e16;border-color:#ffffff;}"
                "QPushButton:pressed{background:#d97706;}"
            )
            self.pencil_button.toggled.connect(lambda on,b=self.pencil_button:b.setText('✓  Terminer' if on else '✎  Choisir'))
            self.pencil_button.clicked.connect(lambda: self.repeatEditRequested.emit(self))
            self.pencil_proxy=QGraphicsProxyWidget(self)
            self.pencil_proxy.setWidget(self.pencil_button)
            self.pencil_proxy.setPos(self._w-106,4)
            self.pencil_proxy.setZValue(30)

    def boundingRect(self):
        return QRectF(0,0,self._w,self._h)

    def paint(self,painter,option,widget=None):
        painter.setRenderHint(QPainter.RenderHint.Antialiasing,True)
        base=QColor('#ffffff' if _V23_LIGHT else '#111827')
        accent=QColor(self.custom_color or COLORS.get(self.cat,'#64748b'))
        painter.setPen(QPen(QColor('#c4cedb' if _V23_LIGHT else '#334155'),1))
        painter.setBrush(QBrush(base))
        painter.drawRoundedRect(0,0,self._w,self._h,10,10)

        painter.setPen(QPen(accent,2 if self.isSelected() else 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(0,0,self._w,self._h,10,10)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(accent))
        painter.drawRoundedRect(0,0,self._w,32,10,10)
        painter.drawRect(0,16,self._w,16)

        # small category icon
        painter.setPen(QColor('white'))
        painter.setFont(QFont('Segoe UI',9,QFont.Weight.Bold))
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor('white')); painter.drawEllipse(QPointF(16,16),3.2,3.2); painter.setPen(QColor('white'))
        painter.drawText(27,21,self.title[:28])

        painter.setPen(QColor('#475569' if _V23_LIGHT else '#cbd5e1'))
        painter.setFont(QFont('Segoe UI',8))
        painter.drawText(14,55,self.detail_text[:43])

        if self.kind=='if_else':
            painter.setPen(QColor('#22c55e')); painter.setFont(QFont('Segoe UI',8,QFont.Weight.Bold))
            painter.drawText(70,self._h-8,'OUI')
            painter.setPen(QColor('#ef4444'))
            painter.drawText(158,self._h-8,'NON')

    def refresh(self):
        p=self.p; k=self.kind
        if k in ('button','digital_read','analog_read'): s=f"Broche {p.get('broche','2')}  •  {p.get('nom','valeur')}"
        elif k=='ultrasonic': s=f"TRIG D{p.get('trig','7')}  •  ECHO D{p.get('echo','6')}"
        elif k=='builtin_led': s=f"LED intégrée  →  {p.get('etat','HIGH')}"
        elif k=='digital_write': s=f"D{p.get('broche','13')}  →  {p.get('etat','HIGH')}"
        elif k=='pwm': s=f"D{p.get('broche','9')}  →  {p.get('valeur','128')}"
        elif k in ('servo','servo_sg90'): s=f"D{p.get('broche','9')}  →  {p.get('angle','90')}°"
        elif k in ('buzzer','passive_buzzer'): s=f"D{p.get('broche','8')}  •  {p.get('frequence','1000')} Hz"
        elif k=='serial_write': s=f"« {p.get('message','Bonjour !')} »"
        elif k in ('if_else','if','while'): s=p.get('expression','digitalRead(2) == HIGH')
        elif k=='repeat': s=f"{p.get('fois','10')} fois"
        elif k=='delay': s=f"{p.get('millisecondes','500')} ms"
        elif k in ('var_create','var_set'): s=f"{p.get('nom','valeur')} = {p.get('valeur','0')}"
        elif k=='var_get': s=p.get('nom','valeur')
        elif k in ('and','or'): s=f"{p.get('gauche','A')}  •  {p.get('droite','B')}"
        elif k=='not': s=p.get('expression','A')
        elif k=='compare': s=f"{p.get('gauche','valeur')} {p.get('operateur','==')} {p.get('droite','HIGH')}"
        elif k=='timer': s=p.get('nom','chronometre')
        elif k in ('membrane_switch',): s=f"4x4 → {p.get('touche','A')}"
        elif k=='joystick': s=f"X {p.get('x','A0')} • Y {p.get('y','A1')} • SW {p.get('bouton','2')}"
        elif k=='rotary_encoder': s=f"CLK {p.get('clk','2')} • DT {p.get('dt','3')}"
        elif k in ('ir_receiver','pir','tilt'): s=f"D{p.get('broche','2')}"
        elif k in ('sound_sensor','water_sensor','photoresistor','thermistor','potentiometer'): s=f"{p.get('broche','A0')} → {p.get('nom','valeur')}"
        elif k=='dht11': s=f"D{p.get('broche','2')} • T / H"
        elif k=='gy521': s=f"I2C {p.get('adresse','0x68')}"
        elif k=='rfid': s=f"SS {p.get('ss','10')} • RST {p.get('rst','9')}"
        elif k=='rtc_ds1307': s=f"I2C {p.get('adresse','0x68')}"
        elif k=='lcd1602': s=f"RS D{p.get('rs','12')} • E D{p.get('e','11')} • D4-D7 {p.get('d4','5')},{p.get('d5','4')},{p.get('d6','3')},{p.get('d7','2')} • {p.get('texte','Bonjour !')}"
        elif k=='max7219': s=f"DIN {p.get('din','11')} • CS {p.get('cs','10')}"
        elif k=='sevenseg1': s=f"Chiffre {p.get('chiffre','8')}"
        elif k=='sevenseg4': s=f"Nombre {p.get('nombre','1234')}"
        elif k in ('stepper','uln2003_stepper'): s=f"{p.get('pas','512')} pas • {p.get('vitesse','8')} ms"
        elif k=='l293d': s=f"Moteur {p.get('sens','AVANT')} • PWM {p.get('vitesse','200')}"
        elif k in ('active_buzzer','passive_buzzer','relay','fan_motor','led'): s=f"D{p.get('broche','8')}"
        elif k=='rgb_led': s=f"R{p.get('r','9')} G{p.get('g','10')} B{p.get('b','11')}"
        elif k.startswith('info_'): s=p.get('description','Composant matériel')
        elif k=='custom': s=self.p.get('description','Bloc personnalisé')
        else: s=''
        self.detail_text=s
        self.update()

    def sock(self,branch=None):
        return self.oui if branch=='oui' else self.non if branch=='non' else self.out

    def _pencil_hit(self, p):
        return self.kind == 'repeat' and p.x() >= self._w - 110 and p.x() <= self._w - 4 and p.y() <= 36

    def mousePressEvent(self,e):
        # Le crayon est une zone d'action indépendante de la sélection/mobilité du bloc.
        if e.button()==Qt.MouseButton.LeftButton and self._pencil_hit(e.pos()):
            self.repeatEditRequested.emit(self)
            e.accept()
            return
        super().mousePressEvent(e)

    def mouseReleaseEvent(self,e):
        # Empêche le clic sur le crayon de provoquer un déplacement du bloc RÉPÉTER.
        if e.button()==Qt.MouseButton.LeftButton and self._pencil_hit(e.pos()):
            e.accept()
            return
        super().mouseReleaseEvent(e)


class SelectionFrame(QGraphicsRectItem):
    """Cadre transparent autour d'un groupe de blocs sélectionnés."""
    def __init__(self):
        super().__init__()
        self.setZValue(-1.5)
        self.setPen(QPen(QColor(234,179,8,190), 2, Qt.PenStyle.DashLine))
        self.setBrush(QBrush(QColor(234,179,8,35)))
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable, False)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)

class Canvas(QGraphicsView):
    selected=Signal(object); changed=Signal(); message=Signal(str); placeRequested=Signal(object,QPointF); repeatEditRequested=Signal(object)
    def __init__(self):
        super().__init__(); self.scene=QGraphicsScene(self); self.setScene(self.scene); self.scene.setSceneRect(0,0,2400,1500)
        self.setBackgroundBrush(QColor('#080f1c')); self.setFrameShape(QGraphicsView.Shape.NoFrame); self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse); self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        # Evite les artefacts/traînées blanches lors du déplacement des blocs, des fils
        # et du défilement/zoom du quadrillage sombre.
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setCacheMode(QGraphicsView.CacheModeFlag.CacheNone)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, True)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontSavePainterState, False)
        self.wires=[]; self.pending=None; self.drag_title=None; self.pending_library=None; self.move_mode=False; self.repeat_select_mode=False; self.active_repeat=None; self.repeat_groups={}; self.frame_repeat=None; self.dragging_nodes=False; self.drag_start_scene=None; self.drag_initial_positions={}; self.selection_frame=SelectionFrame(); self.scene.addItem(self.selection_frame); self.selection_frame.hide()
    def drawBackground(self,painter,rect):
        painter.fillRect(rect,QColor('#f4f7fb' if _V23_LIGHT else '#080f1c'))
        painter.setPen(QPen(QColor('#e1e8f1' if _V23_LIGHT else '#111c2d'),1))
        left=int(rect.left())-int(rect.left())%24
        top=int(rect.top())-int(rect.top())%24
        x=left
        while x<=rect.right():
            painter.drawLine(x,rect.top(),x,rect.bottom()); x+=24
        y=top
        while y<=rect.bottom():
            painter.drawLine(rect.left(),y,rect.right(),y); y+=24

    def set_pending_library_block(self, data):
        self.pending_library=data
        self.viewport().setCursor(Qt.CursorShape.CrossCursor)
        self.message.emit(f"Bloc sélectionné dans la bibliothèque : {data.get('title','Bloc')}. Cliquez dans l’organigramme pour le placer.")

    def dragEnterEvent(self,e):
        if e.mimeData().hasText(): e.acceptProposedAction()
        else: e.ignore()

    def dragMoveEvent(self,e):
        if e.mimeData().hasText(): e.acceptProposedAction()
        else: e.ignore()

    def dropEvent(self,e):
        if not e.mimeData().hasText():
            e.ignore(); return
        try: data=json.loads(e.mimeData().text())
        except Exception:
            e.ignore(); return
        p=self.mapToScene(e.position().toPoint())
        self.placeRequested.emit(data,QPointF(p.x(),p.y()))
        self.pending_library=None; self.viewport().unsetCursor()
        e.acceptProposedAction()

    def paintEvent(self,e):
        # Fond uni avant le rendu de la scène : évite que des zones invalidées
        # gardent des fragments blancs après déplacement/défilement.
        painter=QPainter(self.viewport())
        painter.fillRect(self.viewport().rect(), QColor('#f4f7fb' if _V23_LIGHT else '#080f1c'))
        painter.end()
        super().paintEvent(e)

    def nodes(self): return [x for x in self.scene.items() if isinstance(x,Node)]
    def update_scene_bounds(self):
        # Le tableau s'agrandit automatiquement pour contenir tous les blocs,
        # même lorsqu'un bloc est déplacé très loin de la zone initiale.
        r=self.scene.itemsBoundingRect()
        if r.isValid():
            r=r.adjusted(-900,-700,900,700)
            r.setWidth(max(r.width(),3200)); r.setHeight(max(r.height(),2000))
            self.scene.setSceneRect(r)

    def add_node(self,title,kind,cat,params=None,code='',pos=(100,100),color=None):
        n=Node(title,kind,cat,params,code,color); n.repeatEditRequested.connect(self.repeatEditRequested.emit); self.scene.addItem(n); n.setPos(*pos); self.update_scene_bounds(); self.changed.emit(); return n
    def remove_wire(self,w):
        if w in self.wires: self.wires.remove(w)
        self.scene.removeItem(w); self.update_scene_bounds(); self.changed.emit()
    def connect(self,a,b,branch=None):
        s=a.sock(branch)
        if not s or not b.ins: return
        for w in list(self.wires):
            if w.a is s or w.b is b.ins: self.remove_wire(w)
        w=Wire(s,b.ins); self.scene.addItem(w); self.wires.append(w); self.update_wires(); self.changed.emit(); self.message.emit('Connexion créée.')
    def update_wires(self):
        rects=_v29_node_rects(self.scene); used=[]
        for w in self.wires: w.update_path(rects, used)
    def _scene_pos_from_event(self,e):
        return self.mapToScene(e.position().toPoint())

    def finish_repeat_selection(self, keep_frame=True):
        if self.active_repeat is not None:
            group={n for n in self.selected_nodes() if n is not self.active_repeat}
            self.repeat_groups[self.active_repeat]=group
            self.frame_repeat=self.active_repeat if group else (self.frame_repeat if keep_frame else None)
        finished_repeat=self.active_repeat
        self.repeat_select_mode=False
        self.active_repeat=None
        if finished_repeat is not None and getattr(finished_repeat,'pencil_button',None):
            finished_repeat.pencil_button.setChecked(False)
        self.viewport().setCursor(Qt.CursorShape.ArrowCursor)
        self.update_selection_frame(force_repeat=True)
        self.viewport().update()

    def mousePressEvent(self,e):
        scene_pos=self._scene_pos_from_event(e)

        # Pencil: enter/leave RÉPÉTER group editing before any normal selection/drag.
        if e.button()==Qt.MouseButton.LeftButton:
            item=self.itemAt(e.position().toPoint())
            if isinstance(item, Node):
                local=item.mapFromScene(scene_pos)
                if item._pencil_hit(local):
                    self.repeatEditRequested.emit(item)
                    e.accept()
                    return

        # RÉPÉTER group editing: clicking a block toggles membership; blank grid ends edit.
        if self.repeat_select_mode and e.button()==Qt.MouseButton.LeftButton:
            item=self.itemAt(e.position().toPoint())
            if isinstance(item, Socket):
                item=item.node
            if isinstance(item, Node):
                if item is self.active_repeat:
                    self.update_selection_frame(force_repeat=True)
                    e.accept(); return
                # Toggle only the clicked node; do not start a drag.
                item.setSelected(not item.isSelected())
                self.update_selection_frame(force_repeat=True)
                self.selected.emit(self.current_selection())
                self.message.emit('Bloc ajouté au groupe.' if item.isSelected() else 'Bloc retiré du groupe.')
                e.accept(); return
            # Blank grid: end the mode and keep the frame.
            self.finish_repeat_selection(keep_frame=True)
            self.message.emit('Sélection du groupe terminée.')
            e.accept(); return

        # Library placement.
        if e.button()==Qt.MouseButton.LeftButton and self.pending_library:
            data=self.pending_library; self.pending_library=None
            self.viewport().unsetCursor()
            self.placeRequested.emit(data,QPointF(scene_pos.x(),scene_pos.y()))
            e.accept(); return

        item=self.itemAt(e.position().toPoint())
        if isinstance(item, Socket):
            if item.role=='out':
                self.pending=item; item.setBrush(QBrush(QColor('#22c55e'))); self.message.emit('Choisis l’entrée du bloc suivant.'); e.accept(); return
            if item.role=='in' and self.pending and item.node is not self.pending.node:
                self.connect(self.pending.node,item.node,self.pending.branch); self.pending.setBrush(QBrush(QColor('#0f172a'))); self.pending=None; e.accept(); return

        # In normal "Déplacer" mode, handle movement ourselves so the block never jumps
        # relative to the cursor. Multi-selection is moved with the same exact delta.
        if isinstance(item, Node) and e.button()==Qt.MouseButton.LeftButton and self.move_mode:
            self.frame_repeat=None
            if not item.isSelected():
                self.scene.clearSelection(); item.setSelected(True)
            selected=[n for n in self.selected_nodes()]
            self.dragging_nodes=True
            self.drag_start_scene=QPointF(scene_pos)
            self.drag_initial_positions={n:QPointF(n.pos()) for n in selected}
            self.selected.emit(item)
            e.accept(); return

        if isinstance(item, Wire):
            self.frame_repeat=None
            self.scene.clearSelection(); item.setSelected(True); self.update_selection_frame(); self.selected.emit(item)
            self.message.emit('Liaison sélectionnée. Cliquez sur Supprimer pour la retirer.'); e.accept(); return

        # Un clic vide ne doit pas effacer la surbrillance du dernier groupe RÉPÉTER.

        super().mousePressEvent(e)
        self.update_selection_frame()
        self.selected.emit(self.current_selection())

    def mouseMoveEvent(self,e):
        if self.dragging_nodes and self.drag_start_scene is not None:
            current=self._scene_pos_from_event(e)
            delta=current-self.drag_start_scene
            for n,initial in self.drag_initial_positions.items():
                n.setPos(initial.x()+delta.x(), initial.y()+delta.y())
            self.update_wires()
            self.update_selection_frame()
            self.update_scene_bounds()
            self.viewport().update()
            return
        super().mouseMoveEvent(e)
        self.update_wires()
        self.update_selection_frame()
        self.viewport().update()

    def mouseReleaseEvent(self,e):
        if self.dragging_nodes:
            self.dragging_nodes=False
            self.drag_start_scene=None
            self.drag_initial_positions={}
            self.update_wires(); self.update_scene_bounds(); self.update_selection_frame(); self.viewport().update(); self.changed.emit(); self.selected.emit(self.current_selection())
            e.accept(); return
        super().mouseReleaseEvent(e); self.update_wires(); self.update_scene_bounds(); self.update_selection_frame(); self.viewport().update(); self.changed.emit(); self.selected.emit(self.current_selection())

    def selected_nodes(self):
        return [x for x in self.scene.selectedItems() if isinstance(x,Node)]

    def update_selection_frame(self, force_repeat=False):
        self._v25_update_repeat_frames()
        # While editing: show the active repeat + its selected members.
        # After editing: keep showing the last completed repeat group.
        if self.active_repeat is not None:
            repeat=self.active_repeat
            group=set(self.selected_nodes()) - {repeat}
        elif self.frame_repeat is not None and self.frame_repeat in self.nodes():
            repeat=self.frame_repeat
            group=set(self.repeat_groups.get(repeat,set()))
        else:
            repeat=None; group=set()

        if repeat is not None and group:
            rr=repeat.mapToScene(repeat.boundingRect()).boundingRect()
            rect=None
            for n in group:
                r=n.mapToScene(n.boundingRect()).boundingRect()
                rect=r if rect is None else rect.united(r)
            if rect is not None:
                # Left edge passes through the middle of the RÉPÉTER block.
                rect.setLeft(rr.left()+rr.width()/2)
                rect=rect.adjusted(0,-14,14,14)
                self.selection_frame.setRect(rect)
                self.selection_frame.setPen(QPen(QColor(234,179,8,200),2,Qt.PenStyle.DashLine))
                self.selection_frame.setBrush(QBrush(QColor(234,179,8,42)))
                self.selection_frame.show(); self.selection_frame.setZValue(-1.5)
                return

        # Normal multi-selection frame (outside a repeat group).
        nodes=self.selected_nodes()
        if len(nodes) >= 2 and self.active_repeat is None and self.frame_repeat is None:
            rect=None
            for n in nodes:
                r=n.mapToScene(n.boundingRect()).boundingRect()
                rect=r if rect is None else rect.united(r)
            rect=rect.adjusted(-14,-14,14,14)
            self.selection_frame.setRect(rect)
            c=QColor(96,165,250,190)
            self.selection_frame.setPen(QPen(c,2,Qt.PenStyle.DashLine))
            self.selection_frame.setBrush(QBrush(QColor(c.red(),c.green(),c.blue(),38)))
            self.selection_frame.show(); self.selection_frame.setZValue(-1.5)
            return

        self.selection_frame.hide()


    def _v25_update_repeat_frames(self):
        """Cadre transparent permanent autour des blocs répétés (option des paramètres)."""
        try:
            frames=getattr(self,'_v25_frames',None)
            if frames is None: frames=self._v25_frames={}
            on=bool(getattr(self,'repeat_frames_always',False)); nodes=set(self.nodes())
            shown=self.active_repeat if self.active_repeat is not None else (self.frame_repeat if self.frame_repeat in nodes else None)
            for r in list(frames):
                it=frames[r]
                try: alive=it.scene() is not None
                except RuntimeError: alive=False
                if not alive or r not in nodes:
                    frames.pop(r,None)
                    if alive:
                        try: self.scene.removeItem(it)
                        except Exception: pass
            for r,group in list(self.repeat_groups.items()):
                it=frames.get(r)
                members=[n for n in group if n in nodes] if group else []
                if not on or r not in nodes or not members or r is shown:
                    if it is not None: it.hide()
                    continue
                rr=r.mapToScene(r.boundingRect()).boundingRect(); rect=None
                for n in members:
                    q=n.mapToScene(n.boundingRect()).boundingRect(); rect=q if rect is None else rect.united(q)
                rect.setLeft(rr.left()+rr.width()/2); rect=rect.adjusted(0,-14,14,14)
                if it is None:
                    it=SelectionFrame(); self.scene.addItem(it); frames[r]=it
                it.setRect(rect); it.setPen(QPen(QColor(234,179,8,150),1.6,Qt.PenStyle.DashLine)); it.setBrush(QBrush(QColor(234,179,8,26))); it.setZValue(-1.6); it.show()
        except RuntimeError:
            pass
    def current_selection(self):
        items=self.scene.selectedItems()
        return next((x for x in items if isinstance(x,(Node,Wire))),None)
    def current_node(self):
        return next((x for x in self.scene.selectedItems() if isinstance(x,Node)),None)
    def mouseDoubleClickEvent(self,e):
        item=self.itemAt(e.position().toPoint())
        if isinstance(item,Node): self.selected.emit(item)
        super().mouseDoubleClickEvent(e)
    def keyPressEvent(self,e):
        if e.key()==Qt.Key.Key_Delete:
            wires=[x for x in self.scene.selectedItems() if isinstance(x,Wire)]
            nodes=[x for x in self.scene.selectedItems() if isinstance(x,Node)]
            for w in wires: self.remove_wire(w)
            for n in nodes: self.remove_node(n)
            self.update_selection_frame()
            if wires and not nodes: self.message.emit('Liaison supprimée.')
            elif nodes: self.message.emit('Bloc supprimé.')
            return
        if e.key()==Qt.Key.Key_Escape and self.pending_library:
            self.pending_library=None; self.viewport().unsetCursor(); self.message.emit('Placement du bloc annulé.'); return
        if e.key()==Qt.Key.Key_Escape and self.repeat_select_mode:
            self.finish_repeat_selection(keep_frame=True); self.message.emit('Sélection du groupe terminée.'); return
        if e.key()==Qt.Key.Key_Escape and self.pending:
            self.pending.setBrush(QBrush(QColor('#0f172a'))); self.pending=None; return
        super().keyPressEvent(e)
    def wheelEvent(self,e):
        if e.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.scale(1.15 if e.angleDelta().y()>0 else .87,1.15 if e.angleDelta().y()>0 else .87)
            self.viewport().update()
        else:
            super().wheelEvent(e)
            self.viewport().update()
    def remove_node(self,n):
        for w in list(self.wires):
            if w.a.node is n or w.b.node is n: self.remove_wire(w)
        if n in self.repeat_groups:
            self.repeat_groups.pop(n,None)
        for r in list(self.repeat_groups):
            self.repeat_groups[r].discard(n)
        if self.frame_repeat is n:
            self.frame_repeat=None
        self.scene.removeItem(n); self.update_scene_bounds(); self.update_selection_frame(); self.changed.emit()
    def fit_all(self):
        self.update_scene_bounds()
        r=self.scene.itemsBoundingRect()
        if r.isValid(): self.fitInView(r.adjusted(-80,-80,80,80),Qt.AspectRatioMode.KeepAspectRatio)

class ColorLibraryDelegate(QStyledItemDelegate):
    """Paint library rows with strong category colors and visible group headers."""
    def paint(self, painter, option, index):
        data=index.data(Qt.ItemDataRole.UserRole)
        rect=option.rect.adjusted(4,2,-4,-2)
        painter.save()

        if data:
            cat=data.get('cat','')
            accent=QColor(data.get('color') or COLORS.get(data.get('cat') or data.get('category'),'#64748b'))
            selected=bool(option.state & QStyle.StateFlag.State_Selected)
            fill=accent.lighter(110 if selected else 100)
            painter.setBrush(fill)
            painter.setPen(QPen(accent.lighter(135),1))
            painter.drawRoundedRect(rect,6,6)
            painter.setPen(QColor('#ffffff'))
            font=option.font; font.setBold(bool(selected)); painter.setFont(font)
            tx=12; nm=index.data(Qt.ItemDataRole.UserRole+7)
            if nm and isinstance(nm,str):
                _pm=_v24_pixmap(nm,'#ffffff',18)
                if _pm is not None: painter.drawPixmap(rect.left()+10,rect.top()+(rect.height()-18)//2,_pm); tx=34
            avail=max(20,rect.width()-tx-12)
            painter.drawText(rect.adjusted(tx,0,-8,0),Qt.AlignmentFlag.AlignVCenter,painter.fontMetrics().elidedText(str(index.data(Qt.ItemDataRole.DisplayRole)),Qt.TextElideMode.ElideRight,avail))
        else:
            # Group headers stay visible and carry the category color.
            label=str(index.data(Qt.ItemDataRole.DisplayRole))
            cat=label.replace('▾','').strip()
            accent=QColor(COLORS.get(cat,'#cbd5e1'))
            _light_hdr=option.palette.base().color().lightness()>150
            painter.fillRect(option.rect,QColor('#e8eef7' if _light_hdr else '#0f1728'))
            painter.setPen(accent)
            font=option.font; font.setBold(True); painter.setFont(font)
            painter.drawText(option.rect.adjusted(10,0,-8,0),Qt.AlignmentFlag.AlignVCenter,label)
        painter.restore()

    def sizeHint(self, option, index):
        # V23 : la largeur suit celle de la liste (jamais celle du texte le plus long).
        try: w=max(120,option.widget.viewport().width())
        except Exception: w=220
        return QSize(w,40 if index.data(Qt.ItemDataRole.UserRole) else 32)

class BlockList(QListWidget):
    def __init__(self):
        super().__init__()
        self.setDragEnabled(True)
        self.setAcceptDrops(False)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.setDragDropMode(QListWidget.DragDropMode.DragOnly)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.setWordWrap(False)
        try: self.setResizeMode(QListWidget.ResizeMode.Adjust)
        except Exception: pass
        self.setMouseTracking(True)

    def resizeEvent(self,e):
        super().resizeEvent(e)
        self.doItemsLayout()

    def viewportEvent(self,e):
        if e.type()==QEvent.Type.ToolTip:
            it=self.itemAt(e.pos())
            if it is not None and it.data(Qt.ItemDataRole.UserRole):
                QToolTip.showText(e.globalPos(),it.text(),self); return True
            QToolTip.hideText()
        return super().viewportEvent(e)

    def startDrag(self, supported):
        it=self.currentItem(); data=it.data(Qt.ItemDataRole.UserRole) if it else None
        if not data: return
        mime=QMimeData(); mime.setText(json.dumps(data,ensure_ascii=False))
        drag=QDrag(self); drag.setMimeData(mime); drag.exec(Qt.DropAction.CopyAction)

PARAM_OPTIONS = {
    'etat': ['HIGH', 'LOW'],
    'operateur': ['==', '!=', '>', '<', '>=', '<='],
    'sens': ['AVANT', 'ARRIÈRE', 'STOP'],
    'couleur': ['Rouge', 'Jaune', 'Bleu', 'Vert', 'Blanc'],
}
CATEGORY_OPTIONS = list(CATS.keys()) + ['Mes blocs']

def parameter_widget(key, value, parent=None):
    if key in PARAM_OPTIONS:
        combo = QComboBox(parent)
        combo.addItems(PARAM_OPTIONS[key])
        combo.setCurrentText(str(value))
        return combo
    return QLineEdit(str(value), parent)

class CustomDialog(QDialog):
    def __init__(self,parent=None,data=None):
        super().__init__(parent); self.setWindowTitle('Créer / modifier un bloc personnalisé'); self.resize(560,500); data=data or {}
        self.setStyleSheet('''
            QDialog { background:#0b1220; color:#e5e7eb; }
            QLabel { color:#cbd5e1; }
            QLineEdit, QPlainTextEdit {
                background:#111a2b; color:#f8fafc; border:1px solid #334155;
                border-radius:6px; padding:7px; selection-background-color:#2563eb;
            }
            QLineEdit:focus, QPlainTextEdit:focus { border:1px solid #3b82f6; }
            QPushButton {
                background:#162238; color:#f8fafc; border:1px solid #3b4b63;
                border-radius:6px; padding:7px 12px;
            }
            QPushButton:hover { background:#1e3150; border-color:#60a5fa; }
            QDialogButtonBox QPushButton { min-width:90px; }
        ''')
        l=QVBoxLayout(self); l.setContentsMargins(18,18,18,18); l.setSpacing(10)
        title=QLabel('Créer / modifier un bloc personnalisé'); title.setStyleSheet('font-size:13pt;font-weight:700;color:' + ('#111827' if _v19_is_light(self) else '#f8fafc') + ';'); l.addWidget(title)
        f=QFormLayout(); f.setLabelAlignment(Qt.AlignmentFlag.AlignRight); f.setHorizontalSpacing(12); f.setVerticalSpacing(9)
        self.name=QLineEdit(data.get('name','')); self.desc=QLineEdit(data.get('description','Bloc personnalisé')); self.cat=QComboBox(); self.cat.addItems(CATEGORY_OPTIONS); saved_cat=data.get('category','Mes blocs'); self.cat.setCurrentText(saved_cat if saved_cat in CATEGORY_OPTIONS else 'Mes blocs')
        self.code=QPlainTextEdit(data.get('code','// Code Arduino du bloc\n')); self.code.setPlaceholderText('Code Arduino à insérer dans le programme…'); self.code.setMinimumHeight(220)
        self.color=QPushButton('Choisir la couleur'); self.color_value=data.get('color','#db2777'); self.update_color_button(); self.color.clicked.connect(self.pick)
        f.addRow('Nom :',self.name); f.addRow('Description :',self.desc); f.addRow('Catégorie :',self.cat); f.addRow('Couleur :',self.color); l.addLayout(f)
        code_label=QLabel('Code Arduino :'); code_label.setStyleSheet('font-weight:600;color:#e2e8f0;'); l.addWidget(code_label); l.addWidget(self.code,1)
        buttons=QHBoxLayout(); buttons.addStretch(); cancel=QPushButton('Annuler'); cancel.clicked.connect(self.reject); save=QPushButton('Enregistrer'); save.setObjectName('primary'); save.clicked.connect(self.accept); buttons.addWidget(cancel); buttons.addWidget(save); l.addLayout(buttons)
    def update_color_button(self):
        self.color.setStyleSheet(f'''QPushButton {{ background:{self.color_value}; color:white; border:1px solid #cbd5e1; border-radius:6px; padding:7px 12px; font-weight:600; }} QPushButton:hover {{ border:2px solid white; }}''')
    def pick(self):
        dlg=QColorDialog(QColor(self.color_value), self)
        dlg.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        box=dlg.findChild(QDialogButtonBox)
        if box:
            if box.button(QDialogButtonBox.StandardButton.Ok): box.button(QDialogButtonBox.StandardButton.Ok).setText('Valider')
            if box.button(QDialogButtonBox.StandardButton.Cancel): box.button(QDialogButtonBox.StandardButton.Cancel).setText('Annuler')
        c=dlg.currentColor()
        if dlg.exec()==QDialog.DialogCode.Accepted:
            c=dlg.selectedColor()
        else:
            c=QColor()
        if c.isValid(): self.color_value=c.name(); self.update_color_button()
    def data(self): return {'name':self.name.text().strip(),'description':self.desc.text().strip(),'category':self.cat.currentText() or 'Mes blocs','code':self.code.toPlainText(),'color':self.color_value}



class HistoryDialog(QDialog):
    def __init__(self,parent,history):
        super().__init__(parent); self.history=history; self.setWindowTitle('Historique des programmes'); self.resize(1000,700)
        self.setStyleSheet("""QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#dbe4ef;} QListWidget,QPlainTextEdit,QLineEdit{background:#050b14;color:#f8fafc;border:1px solid #334155;border-radius:6px;} QListWidget::item{padding:10px;margin:2px;border-radius:6px;} QListWidget::item:selected{background:#1d4ed8;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #3b4b63;border-radius:6px;padding:8px 14px;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton#danger{background:#991b1b;border-color:#ef4444;font-weight:700;}""")
        l=QVBoxLayout(self); l.setContentsMargins(16,16,16,16); l.setSpacing(9); h=QLabel('🕘 HISTORIQUE DES PROGRAMMES'); h.setStyleSheet('font-size:14pt;font-weight:700;color:#f8fafc;'); l.addWidget(h)
        self.search=QLineEdit(); self.search.setPlaceholderText('Rechercher un projet, une action ou un port…'); self.search.textChanged.connect(self.refresh_list); l.addWidget(self.search)
        body=QHBoxLayout(); self.list=QListWidget(); self.list.itemSelectionChanged.connect(self.show_item); body.addWidget(self.list,2); self.code=QPlainTextEdit(); self.code.setReadOnly(True); body.addWidget(self.code,3); l.addLayout(body,1)
        settings_row=QHBoxLayout(); settings_row.addWidget(QLabel('Conserver les codes non épinglés :')); self.retention=QComboBox(); self.retention.addItems(['7 jours','30 jours','90 jours','Jamais']); self.retention.setCurrentText(self.parent().history_retention if hasattr(self.parent(),'history_retention') else '30 jours'); self.retention.currentTextChanged.connect(lambda v:self.parent().set_history_retention(v)); settings_row.addStretch(); settings_row.addWidget(self.retention); l.addLayout(settings_row)
        row=QHBoxLayout(); pin=QPushButton('📌 Épingler / désépingler'); pin.clicked.connect(self.toggle_pin); row.addWidget(pin); cp=QPushButton('Copier le code'); cp.clicked.connect(lambda: QApplication.clipboard().setText(self.code.toPlainText())); row.addWidget(cp); res=QPushButton('Restaurer comme projet'); res.clicked.connect(self.restore); row.addWidget(res); rem=QPushButton('🗑 Supprimer'); rem.setObjectName('danger'); rem.clicked.connect(self.delete_item); row.addWidget(rem); row.addStretch(); close=QPushButton('Fermer'); close.clicked.connect(self.reject); row.addWidget(close); l.addLayout(row)
        self.refresh_list()
    def visible(self):
        q=self.search.text().lower().strip(); return [(i,h) for i,h in enumerate(self.history) if not q or q in json.dumps(h,ensure_ascii=False).lower()]
    def refresh_list(self):
        self.list.clear();
        for i,h in self.visible():
            pin='Épinglé · ' if h.get('pinned') else ''; self.list.addItem(f"{pin}{h.get('date','')} {h.get('time','')} — {h.get('project','')} — {h.get('action','')}{(' — '+h.get('port','')) if h.get('port') else ''}")
        if self.list.count(): self.list.setCurrentRow(0)
    def selected_index(self):
        row=self.list.currentRow(); vals=self.visible(); return vals[row][0] if 0<=row<len(vals) else -1
    def show_item(self):
        i=self.selected_index(); self.code.setPlainText(self.history[i].get('code','') if i>=0 else '')
    def toggle_pin(self):
        i=self.selected_index();
        if i>=0: self.history[i]['pinned']=not self.history[i].get('pinned',False); self.parent().save_program_history(); self.refresh_list()
    def delete_item(self):
        i=self.selected_index();
        if i<0:return
        if self.history[i].get('pinned'): msg_information(self,'Historique','Un code épinglé doit être désépinglé avant suppression.'); return
        self.history.pop(i); self.parent().save_program_history(); self.refresh_list()
    def restore(self):
        i=self.selected_index();
        if i>=0:self.parent().load_source_as_project(self.history[i].get('code',''),self.history[i].get('project','Projet restauré')); self.accept()


class DeveloperDialog(QDialog):
    def __init__(self,parent):
        super().__init__(parent); self.main=parent; self.setWindowTitle('Paramètres développeur — Blocs intégrés'); self.resize(940,650)
        self.setStyleSheet("""QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#dbe4ef;} QLineEdit,QComboBox,QPlainTextEdit,QListWidget{background:#050b14;color:#f8fafc;border:1px solid #334155;border-radius:6px;padding:6px;} QListWidget::item{padding:8px;border-radius:6px;} QListWidget::item:selected{background:#1d4ed8;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #3b4b63;border-radius:6px;padding:8px 12px;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton#primary{background:#2563eb;border-color:#2563eb;font-weight:700;} QPushButton#danger{background:#991b1b;border-color:#ef4444;color:#ffffff;font-weight:700;} QPushButton#danger:hover{background:#b91c1c;border-color:#f87171;}""")
        self.data=self.main.load_integrated()
        l=QVBoxLayout(self); h=QLabel('⚙ PARAMÈTRES DÉVELOPPEUR — BLOCS INTÉGRÉS'); h.setStyleSheet('font-size:13pt;font-weight:700;color:#f8fafc;'); l.addWidget(h)
        body=QHBoxLayout(); self.list=QListWidget(); body.addWidget(self.list,2)
        form=QFormLayout(); self.name=QLineEdit(); self.cat=QComboBox(); self.cat.addItems(list(CATS.keys())); self.color=QPushButton('Choisir la couleur'); self.color_value='#64748b'; self.lib=QLineEdit(); self.code=QPlainTextEdit(); self.code.setPlaceholderText('Code Arduino utilisé par ce bloc…'); self.code.setMinimumHeight(180)
        form.addRow('Nom :',self.name); form.addRow('Catégorie :',self.cat); form.addRow('Couleur :',self.color); form.addRow('Bibliothèque Arduino :',self.lib); code_label=QLabel('Code actuel du bloc :'); code_label.setStyleSheet('font-weight:600;color:#e2e8f0;'); form.addRow(code_label,self.code)
        right=QVBoxLayout(); right.addLayout(form); right.addStretch(); body.addLayout(right,3); l.addLayout(body,1)
        br=QHBoxLayout(); new=QPushButton('＋ Créer un bloc intégré'); new.setObjectName('primary'); delete=QPushButton('Supprimer'); delete.setObjectName('danger'); save=QPushButton('Enregistrer'); br.addWidget(new); br.addWidget(delete); br.addStretch(); br.addWidget(save); l.addLayout(br)
        self.color.clicked.connect(self.pick); self.list.itemSelectionChanged.connect(self.load_selected); new.clicked.connect(self.create_new); delete.clicked.connect(self.delete_selected); save.clicked.connect(self.save_and_close)
        self.delete_btn=delete
        self.populate()
    def _all_defs(self):
        out=[]; seen=set()
        for cat,blocks in CATS.items():
            for title,kind in blocks:
                d=self.data.get(kind,{})
                out.append((kind,{'title':d.get('title',title),'cat':d.get('cat',cat),'color':d.get('color',COLORS.get(cat,'#64748b')),'library':d.get('library',''),'code':d.get('code','')})); seen.add(kind)
        for kind,d in self.data.items():
            if kind not in seen: out.append((kind,d))
        return out
    def populate(self,select_key=None):
        self.list.clear(); defs=self._all_defs(); self.keys=[k for k,_ in defs]
        for _,d in defs: self.list.addItem(d.get('title','Bloc'))
        if self.keys:
            idx=self.keys.index(select_key) if select_key in self.keys else 0; self.list.setCurrentRow(idx)
    def load_selected(self):
        i=self.list.currentRow()
        if not(0<=i<len(self.keys)): return
        k=self.keys[i]; d=next(d for kk,d in self._all_defs() if kk==k)
        self.name.setText(d.get('title',k)); self.cat.setCurrentText(d.get('cat',list(CATS.keys())[0]))
        self.color_value=d.get('color','#64748b'); self.lib.setText(d.get('library',''))
        saved_code=d.get('code','')
        self.code.setPlainText(saved_code)
        # Affiche toujours le code actuellement utilisé par UNO Studio pour ce bloc.
        # S'il existe une définition développeur enregistrée, c'est cette définition ;
        # sinon on calcule un aperçu du générateur natif du bloc.
        preview=saved_code.strip()
        if not preview:
            try:
                cat=self.cat.currentText() or (list(CATS.keys())[0])
                title=d.get('title',k)
                dummy=Node(title,k,cat,DEFAULTS.get(k,{}),color=d.get('color'))
                generated=self.main.seq(dummy,set(),1)
                preview='\n'.join(line.strip() for line in generated if line.strip())
            except Exception as exc:
                preview='// Aperçu indisponible : '+str(exc)
        self.code.setPlainText(preview)
        self.update_color()
    def update_color(self): self.color.setStyleSheet(f'QPushButton{{background:{self.color_value};color:white;border:1px solid #cbd5e1;border-radius:6px;padding:7px 12px;}}')
    def pick(self):
        dlg=QColorDialog(QColor(self.color_value), self)
        dlg.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        box=dlg.findChild(QDialogButtonBox)
        if box:
            if box.button(QDialogButtonBox.StandardButton.Ok): box.button(QDialogButtonBox.StandardButton.Ok).setText('Valider')
            if box.button(QDialogButtonBox.StandardButton.Cancel): box.button(QDialogButtonBox.StandardButton.Cancel).setText('Annuler')
        c=dlg.currentColor()
        if dlg.exec()==QDialog.DialogCode.Accepted:
            c=dlg.selectedColor()
        else:
            c=QColor()
        if c.isValid(): self.color_value=c.name(); self.update_color()
    def save_selected(self):
        i=self.list.currentRow()
        if not(0<=i<len(self.keys)): return False
        k=self.keys[i]; old=dict(self.data.get(k,{})); new={'title':self.name.text().strip() or k,'cat':self.cat.currentText(),'color':self.color_value,'library':self.lib.text().strip(),'code':self.code.toPlainText()}
        mode=self.main._v25_confirm_block_update(self,k,old,new)
        if mode is None: return False
        self.data[k]=new; self.main.save_integrated(self.data); self.main._v25_apply_block_update(k,old,new,mode); self.main.populate(); self.main.generate(); self.populate(k)
        self.main.status('Bloc mis à jour (bibliothèque et logigramme).' if mode=='all' else 'Bloc mis à jour (bibliothèque uniquement).'); return True
    def save_and_close(self):
        if self.save_selected(): self.accept()
    def delete_selected(self):
        i=self.list.currentRow()
        if not(0<=i<len(self.keys)): return
        k=self.keys[i]
        if k not in self.data:
            msg_information(self,'Suppression impossible','Ce bloc est un bloc natif de UNO Studio et ne peut pas être supprimé.\n\nVous pouvez modifier sa définition ici, mais le bloc de base reste disponible dans l’application.')
            return
        title=self.data[k].get('title',k)
        if msg_question(self,'Supprimer le bloc',f'Supprimer « {title} » ?')==QMessageBox.StandardButton.Yes:
            self.data.pop(k,None)
            self.main.save_integrated(self.data)
            self.main.populate()
            self.main.generate()
            self.populate()
            self.main.status('Bloc intégré supprimé.')
    def create_new(self):
        name,ok=_text_input(self,'Nouveau bloc intégré','Nom du nouveau bloc :')
        if not(ok and name.strip()): return
        slug=re.sub(r'[^A-Za-z0-9_]+','_',name.strip()).strip('_') or 'bloc'; key='integrated_'+slug+'_'+str(int(time.time())); cat=list(CATS.keys())[-1]
        self.data[key]={'title':name.strip(),'cat':cat,'color':'#64748b','library':'','code':'// Code Arduino du bloc\n'}; self.main.save_integrated(self.data); self.main.populate(); self.populate(key); self.main.status('Nouveau bloc intégré créé.')


AI_FILE = DATA_DIR / 'uno_studio_ai.json'
AI_MAX_VISIBLE = 4
AI_BUILTINS = {
    'OpenAI': {
        'key':'openai', 'endpoint':'https://api.openai.com/v1/responses',
        'model':'gpt-5.6-luna', 'integrated':True,
    },
    'Gemini': {
        'key':'gemini', 'endpoint':'https://generativelanguage.googleapis.com/v1beta/interactions',
        'model':'gemini-3.7-flash', 'integrated':True,
    },
    'Claude': {
        'key':'claude', 'endpoint':'https://api.anthropic.com/v1/messages',
        'model':'claude-sonnet-5', 'integrated':True,
    },
    'Mistral AI': {
        'key':'mistral', 'endpoint':'https://api.mistral.ai/v1/chat/completions',
        'model':'mistral-small-latest', 'integrated':True,
    },
}

# Modèles texte/chat compatibles avec les endpoints utilisés par UNO Studio.
# Les listes sont maintenues comme choix pratiques ; un utilisateur peut toujours
# ajouter un modèle supplémentaire avec « ＋ Ajouter un modèle… ».
AI_MODEL_PRESETS = {
    'OpenAI': [
        ('GPT-5.6 Sol','gpt-5.6-sol'),
        ('GPT-5.6 Terra','gpt-5.6-terra'),
        ('GPT-5.6 Luna','gpt-5.6-luna'),
    ],
    'Gemini': [
        ('Gemini 3.7 Flash','gemini-3.7-flash'),
        ('Gemini 3.6 Flash','gemini-3.6-flash'),
        ('Gemini 3.5 Flash','gemini-3.5-flash'),
        ('Gemini 3.5 Flash-Lite','gemini-3.5-flash-lite'),
        ('Gemini 3.1 Flash-Lite','gemini-3.1-flash-lite'),
        ('Gemini 2.5 Flash','gemini-2.5-flash'),
        ('Gemini 2.5 Flash-Lite','gemini-2.5-flash-lite'),
        ('Gemini 2.5 Pro','gemini-2.5-pro'),
    ],
    'Claude': [
        ('Claude Opus 5','claude-opus-5'),
        ('Claude Sonnet 5','claude-sonnet-5'),
        ('Claude Haiku 4.5','claude-haiku-4-5-20251001'),
        ('Claude Sonnet 4.6','claude-sonnet-4-6'),
        ('Claude Opus 4.8','claude-opus-4-8'),
        ('Claude Opus 4.7','claude-opus-4-7'),
        ('Claude Opus 4.6','claude-opus-4-6'),
    ],
    'Mistral AI': [
        ('Mistral Medium 3.5','mistral-medium-latest'),
        ('Mistral Large 3','mistral-large-latest'),
        ('Mistral Small 4','mistral-small-latest'),
        ('Codestral','codestral-latest'),
        ('Ministral 3 14B','ministral-14b-latest'),
        ('Ministral 3 8B','ministral-8b-latest'),
        ('Ministral 3 3B','ministral-3b-latest'),
    ],
}


class AIRobotDecoration(QWidget):
    """Petit élément décoratif dessiné en Qt pour la page de configuration IA."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 150)

    def paintEvent(self, event):
        painter=QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(QPen(QColor('#64748b'), 2))
        painter.setBrush(QBrush(QColor('#111a2b')))
        painter.drawRoundedRect(128, 12, 76, 48, 14, 14)
        painter.setPen(QColor('#cbd5e1')); painter.setBrush(QBrush(QColor('#cbd5e1')))
        painter.drawEllipse(145, 32, 5, 5); painter.drawEllipse(158, 32, 5, 5); painter.drawEllipse(171, 32, 5, 5)
        painter.setPen(QPen(QColor('#60a5fa'), 3)); painter.drawLine(91, 28, 91, 17)
        painter.setBrush(QBrush(QColor('#60a5fa'))); painter.drawEllipse(87, 9, 8, 8)
        painter.setPen(QPen(QColor('#60a5fa'), 2)); painter.setBrush(QBrush(QColor('#162238')))
        painter.drawRoundedRect(48, 28, 86, 65, 16, 16)
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QBrush(QColor('#f8fafc')))
        painter.drawEllipse(70, 49, 10, 10); painter.drawEllipse(101, 49, 10, 10)
        painter.setPen(QPen(QColor('#60a5fa'), 3)); painter.drawArc(77, 65, 28, 15, 200 * 16, 140 * 16)
        painter.setPen(QPen(QColor('#60a5fa'), 2)); painter.setBrush(QBrush(QColor('#111a2b')))
        painter.drawRoundedRect(61, 101, 60, 34, 10, 10)
        painter.drawLine(61, 112, 45, 124); painter.drawLine(121, 112, 137, 124)
        painter.drawLine(76, 135, 69, 145); painter.drawLine(106, 135, 113, 145)
        painter.end()


class AILogoButton(QPushButton):
    """Bouton circulaire avec les marques graphiques des fournisseurs intégrés."""
    SVG_PATHS = {
        'OpenAI': ('#f8fafc', 'M22.282 9.821a6 6 0 0 0-.516-4.91a6.05 6.05 0 0 0-6.51-2.9A6.065 6.065 0 0 0 4.981 4.18a6 6 0 0 0-3.998 2.9a6.05 6.05 0 0 0 .743 7.097a5.98 5.98 0 0 0 .51 4.911a6.05 6.05 0 0 0 6.515 2.9A6 6 0 0 0 13.26 24a6.06 6.06 0 0 0 5.772-4.206a6 6 0 0 0 3.997-2.9a6.06 6.06 0 0 0-.747-7.073M13.26 22.43a4.48 4.48 0 0 1-2.876-1.04l.141-.081l4.779-2.758a.8.8 0 0 0 .392-.681v-6.737l2.02 1.168a.07.07 0 0 1 .038.052v5.583a4.504 4.504 0 0 1-4.494 4.494M3.6 18.304a4.47 4.47 0 0 1-.535-3.014l.142.085l4.783 2.759a.77.77 0 0 0 .78 0l5.843-3.369v2.332a.08.08 0 0 1-.033.062L9.74 19.95a4.5 4.5 0 0 1-6.14-1.646M2.34 7.896a4.5 4.5 0 0 1 2.366-1.973V11.6a.77.77 0 0 0 .388.677l5.815 3.354l-2.02 1.168a.08.08 0 0 1-.071 0l-4.83-2.786A4.504 4.504 0 0 1 2.34 7.872zm16.597 3.855l-5.833-3.387L15.119 7.2a.08.08 0 0 1 .071 0l4.83 2.791a4.494 4.494 0 0 1-.676 8.105v-5.678a.79.79 0 0 0-.407-.667m2.01-3.023l-.141-.085l-4.774-2.782a.78.78 0 0 0-.785 0L9.409 9.23V6.897a.07.07 0 0 1 .028-.061l4.83-2.787a4.5 4.5 0 0 1 6.68 4.66zm-12.64 4.135l-2.02-1.164a.08.08 0 0 1-.038-.057V6.075a4.5 4.5 0 0 1 7.375-3.453l-.142.08L8.704 5.46a.8.8 0 0 0-.393.681zm1.097-2.365l2.602-1.5l2.607 1.5v2.999l-2.597 1.5l-2.607-1.5Z'),
        'Gemini': ('#6f8cff', 'M11.04 19.32Q12 21.51 12 24q0-2.49.93-4.68.96-2.19 2.58-3.81t3.81-2.55Q21.51 12 24 12q-2.49 0-4.68-.93a12.3 12.3 0 0 1-3.81-2.58 12.3 12.3 0 0 1-2.58-3.81Q12 2.49 12 0q0 2.49-.96 4.68-.93 2.19-2.55 3.81a12.3 12.3 0 0 1-3.81 2.58Q2.49 12 0 12q2.49 0 4.68.96 2.19.93 3.81 2.55t2.55 3.81'),
        'Claude': ('#f97316', 'M17.3041 3.541h-3.6718l6.696 16.918H24Zm-10.6082 0L0 20.459h3.7442l1.3693-3.5527h7.0052l1.3693 3.5528h3.7442L10.5363 3.5409Zm-.3712 10.2232 2.2914-5.9456 2.2914 5.9456Z'),
        'Mistral AI': ('#fa520f', 'M17.143 3.429v3.428h-3.429v3.429h-3.428V6.857H6.857V3.43H3.43v13.714H0v3.428h10.286v-3.428H6.857v-3.429h3.429v3.429h3.429v-3.429h3.428v3.429h-3.428v3.428H24v-3.428h-3.43V3.429z'),
    }
    badge = 0
    def __init__(self, provider, parent=None):
        super().__init__(parent); self.provider=provider; self.active=False; self.setFixedSize(42,42); self.setCursor(Qt.CursorShape.PointingHandCursor); self.setToolTip(provider); self.setFlat(True)
    def set_active(self,active): self.active=bool(active); self.update()
    def paintEvent(self,event):
        # V23 : pastille nette, adaptée au mode clair, logo recoloré si nécessaire, initiale pour les profils personnalisés.
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing,True); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)
        light=self.palette().window().color().lightness()>150
        c=QPointF(self.width()/2,self.height()/2); hover=self.underMouse() and not self.active
        radius=19 if self.active else (18 if hover else 17)
        radius=18 if self.active else (18 if hover else 17)
        ring=(QColor('#334155') if light else QColor('#e2e8f0')) if self.active else QColor('#94a3b8' if light else '#334155')
        fill=QColor('#ffffff' if light else ('#1b2a44' if self.active else '#162238'))
        p.setPen(QPen(ring,1.8 if self.active else 1.4)); p.setBrush(QBrush(fill)); p.drawEllipse(c,radius,radius)
        if self.provider in self.SVG_PATHS:
            color,path=self.SVG_PATHS[self.provider]
            if light and _v23_lum(color if re.fullmatch(r'#[0-9a-fA-F]{6}',color or '') else '#000000')>0.8: color='#111827'
            if self.provider=='Gemini':
                svg=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><defs><linearGradient id="g" x1="3" y1="21" x2="21" y2="3" gradientUnits="userSpaceOnUse">'
                     '<stop offset="0" stop-color="#4285f4"/><stop offset="0.55" stop-color="#9b72cb"/><stop offset="1" stop-color="#d96570"/></linearGradient></defs>'
                     f'<path fill="url(#g)" d="{path}"/></svg>').encode('utf-8')
            else:
                svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="{color}" d="{path}"/></svg>'.encode('utf-8')
            renderer=QSvgRenderer(QByteArray(svg)); size=27 if self.active else 25
            renderer.render(p,QRectF(c.x()-size/2,c.y()-size/2,size,size))
        else:
            name=str(self.provider or '?').strip(); letter=(name[:1] or '?').upper()
            hue=sum(ord(ch) for ch in name)%360; badge=QColor.fromHsv(hue,150,215)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(badge); p.drawEllipse(c,radius-4,radius-4)
            f=self.font(); f.setBold(True); f.setPixelSize(17); p.setFont(f); p.setPen(QColor('#ffffff'))
            p.drawText(QRectF(c.x()-radius,c.y()-radius,radius*2,radius*2),Qt.AlignmentFlag.AlignCenter,letter)
        if self.badge and self.badge>1:
            bc=QPointF(self.width()-9.5,self.height()-9.5)
            p.setPen(QPen(QColor('#0b1628' if not light else '#ffffff'),1.6)); p.setBrush(QColor('#475569')); p.drawEllipse(bc,7.5,7.5)
            f=self.font(); f.setBold(True); f.setPixelSize(10); p.setFont(f); p.setPen(QColor('#ffffff'))
            p.drawText(QRectF(bc.x()-8,bc.y()-8,16,16),Qt.AlignmentFlag.AlignCenter,str(self.badge))
        p.end()



class AIAPIError(RuntimeError):
    """Erreur API normalisée avec classement, code fournisseur et possibilité de réessayer."""
    def __init__(self, provider, http_status=None, api_code='', message='', body='', retryable=False, kind='unknown', retry_after=None):
        self.provider = provider or ''
        self.http_status = http_status
        self.api_code = api_code or ''
        self.provider_message = message or ''
        self.body = body or ''
        self.retryable = bool(retryable)
        self.kind = kind or 'unknown'
        self.retry_after = retry_after
        label = f'Connexion refusée ({http_status})' if http_status else 'Connexion impossible'
        if api_code:
            label += f' — {api_code}'
        super().__init__(f'{label}. {self.provider_message or self.body}'.strip())


def _json_error_details(body):
    try:
        d=json.loads(body or '')
    except Exception:
        return '', '', None
    if isinstance(d,dict):
        err=d.get('error')
        if isinstance(err,dict):
            code=str(err.get('code') or err.get('status') or '')
            msg=str(err.get('message') or err.get('detail') or '')
            return code,msg,d
        code=str(d.get('code') or d.get('type') or d.get('status') or '')
        msg=str(d.get('message') or d.get('detail') or '')
        return code,msg,d
    return '', '', d


def _classify_api_error(status, code='', message=''):
    c=(code or '').lower(); m=(message or '').lower()
    if c in ('authentication','authentication_error','unauthorized','invalid_api_key') or status==401:
        return 'auth', False
    if c in ('permission_denied','permission_error','forbidden') or status==403:
        return 'permission', False
    if c in ('model_not_found','not_found','not_found_error') or status==404:
        return 'not_found', False
    if c in ('rate_limit_exceeded','quota_exceeded','rate_limit_error') or status==429:
        return 'rate_limit', True
    if c in ('service_unavailable','overloaded_error','api_error','timeout_error','deadline_exceeded') or status in (408,500,502,503,504,529):
        return 'server', True
    if c in ('request_too_large',) or status==413:
        return 'too_large', False
    if status==422:
        return 'validation', False
    if status==402:
        return 'billing', False
    if c in ('invalid_request','parameter_unknown','invalid_request_error') or status==400:
        return 'request', False
    if status==499 or c=='cancelled':
        return 'cancelled', False
    if 'timed out' in m or 'timeout' in m:
        return 'server', True
    return 'unknown', False


class GrowingTextEdit(QPlainTextEdit):
    """Zone de saisie multilignes qui grandit avec le texte et les retours à la ligne."""
    sendRequested = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)
        self._min_height=74; self._max_height=240
        self.setMinimumHeight(self._min_height); self.setMaximumHeight(self._max_height)
        self.setPlaceholderText('Écrire un message…')
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.document().contentsChanged.connect(self.update_height)
        QTimer.singleShot(0,self.update_height)
    def update_height(self):
        try:
            width=max(80,self.viewport().width()-6)
            self.document().setTextWidth(width)
            h=int(self.document().documentLayout().documentSize().height())+30
        except Exception:
            h=max(1,self.blockCount())*self.fontMetrics().lineSpacing()+30
        self.setFixedHeight(max(self._min_height,min(self._max_height,h)))
    def resizeEvent(self,e):
        super().resizeEvent(e); QTimer.singleShot(0,self.update_height)
    def keyPressEvent(self,e):
        if e.key() in (Qt.Key.Key_Return,Qt.Key.Key_Enter) and not (e.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.sendRequested.emit(); e.accept(); return
        super().keyPressEvent(e); QTimer.singleShot(0,self.update_height)






def make_ai_icon(kind, color='#f4c95d'):
    """Icône vectorielle simple et nette pour microphone/haut-parleur."""
    paths = {
        'mic': 'M12 14a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v5a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-3.08A7 7 0 0 0 19 11h-2Zm-5 5.9A5.92 5.92 0 0 1 6.1 11H4a8 8 0 0 0 7 7.93V21h2v-2.07A8 8 0 0 0 20 11h-2.1a5.92 5.92 0 0 1-5.9 5.9Z',
        'speaker': 'M4 9v6h4l5 4V5L8 9H4Zm11.1-2.4v2.1a3.5 3.5 0 0 1 0 6.6v2.1a5.5 5.5 0 0 0 0-10.8ZM18 4.7v2.1c2.9 1.05 5 3.86 5 7.2s-2.1 6.15-5 7.2v2.1c4.02-1.12 7-4.8 7-9.3s-2.98-8.18-7-9.3Z',
        'pause': 'M6 5h4v14H6zm8 0h4v14h-4z',
        'play': 'M8 5v14l11-7z',
    }
    path = paths.get(kind, '')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="{color}" d="{path}"/></svg>'.encode('utf-8')
    pix = QPixmap(22, 22)
    pix.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(svg))
    painter = QPainter(pix)
    renderer.render(painter, pix.rect())
    painter.end()
    return QIcon(pix)





class GuideSpotlightOverlay(QWidget):
    """Voile de mise en évidence : assombrit la fenêtre en gardant une zone claire autour de la cible."""
    def __init__(self,parent,target,padding=8):
        super().__init__(parent)
        self.target=target
        self.padding=padding
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground,True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents,True)
        self.setObjectName('GuideSpotlightOverlay')
        self.setGeometry(parent.rect())

    def target_rect(self):
        try:
            pos=self.target.mapTo(self.parentWidget() or self,QPointF(0,0).toPoint())
            return self.target.rect().translated(pos).adjusted(-self.padding,-self.padding,self.padding,self.padding)
        except Exception:
            return None

    def paintEvent(self,event):
        painter=QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing,True)
        painter.fillRect(self.rect(),QColor(0,0,0,170))
        rect=self.target_rect()
        if rect is not None and rect.isValid():
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(Qt.BrushStyle.SolidPattern)
            painter.drawRoundedRect(rect,8,8)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            painter.setPen(QPen(QColor('#ffffff'),2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect,8,8)
        painter.end()





# ========================= V18 =========================
# Evolution de l'interface IA et du centre de paramètres.
# V18 réellement activée : classes et comportements injectés avant le lancement.
# Cette section est ajoutée avant le lancement afin que les classes V18 soient actives.

import html as _html


class AIMessageText(QTextBrowser):
    # Classe fusionnée (V23) : regroupe les couches AIMessageText, V18AIMessageText.
    # Texte d'une bulle rendu en Markdown, sans barre de défilement pour le texte courant.
    # Rendu HTML lisible : titres, listes, citations, séparateurs et code inline.
    # ---- couche AIMessageText
    def _L0_resizeEvent(self,e):
        super().resizeEvent(e); QTimer.singleShot(0,self.update_height)
    # ---- couche V18AIMessageText
    def __init__(self, content='', code=False, parent=None):
        QTextBrowser.__init__(self, parent)
        self.setReadOnly(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setOpenExternalLinks(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        if code:
            self.setPlainText(content)
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            self.setMaximumHeight(420)
            self.setStyleSheet('QTextBrowser{background:#07101d;border:1px solid #26364d;border-radius:8px;padding:10px;color:#dbeafe;font-family:Consolas,monospace;font-size:9.5pt;}')
        else:
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.setStyleSheet('QTextBrowser{background:transparent;border:none;padding:0;margin:0;color:#f1f5f9;font-size:10pt;}')
            self.setHtml(self._to_html(content or ''))
        self.document().contentsChanged.connect(self.update_height)
        QTimer.singleShot(0, self.update_height)
    @staticmethod
    def _inline(text):
        text = _html.escape(text, quote=False)
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'__([^_]+)__', r'<strong>\1</strong>', text)
        text = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', text)
        text = re.sub(r'(?<!_)_([^_\n]+)_(?!_)', r'<em>\1</em>', text)
        text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<a href="\2">\1</a>', text)
        return text
    @classmethod
    def _to_html(cls, md):
        lines = (md or '').replace('\r\n','\n').replace('\r','\n').split('\n')
        out=[]; in_ul=False; in_ol=False
        def close_lists():
            nonlocal in_ul,in_ol
            if in_ul: out.append('</ul>'); in_ul=False
            if in_ol: out.append('</ol>'); in_ol=False
        for line in lines:
            if not line.strip():
                close_lists(); continue
            if re.match(r'^\s*([-*_])\s*(?:[-*_]\s*){2,}$', line):
                close_lists(); out.append('<hr class="sep">'); continue
            m=re.match(r'^\s*(#{1,6})\s+(.+?)\s*#*\s*$', line)
            if m:
                close_lists(); lvl=min(4,len(m.group(1))); out.append(f'<h{lvl}>{cls._inline(m.group(2))}</h{lvl}>'); continue
            if re.match(r'^\s*>\s?', line):
                close_lists(); txt=re.sub(r'^\s*>\s?','',line); out.append(f'<div class="quote">{cls._inline(txt)}</div>'); continue
            m=re.match(r'^\s*[-•]\s+(.+)$', line)
            if m:
                if in_ol: out.append('</ol>'); in_ol=False
                if not in_ul: out.append('<ul>'); in_ul=True
                out.append(f'<li>{cls._inline(m.group(1))}</li>'); continue
            m=re.match(r'^\s*\d+[.)]\s+(.+)$', line)
            if m:
                if in_ul: out.append('</ul>'); in_ul=False
                if not in_ol: out.append('<ol>'); in_ol=True
                out.append(f'<li>{cls._inline(m.group(1))}</li>'); continue
            close_lists(); out.append(f'<p>{cls._inline(line)}</p>')
        close_lists()
        css="""<style>
            body{font-family:"Segoe UI";font-size:10pt;color:#f1f5f9;background:transparent;line-height:1.42;margin:2px;}
            p{margin:5px 0;} h1,h2,h3,h4{margin:9px 0 5px;color:#f8fafc;} h1{font-size:15pt;} h2{font-size:13pt;} h3{font-size:11.5pt;} h4{font-size:10.5pt;}
            ul,ol{margin:4px 0 6px 18px;} li{margin:2px 0;} strong{font-weight:700;color:#ffffff;} em{color:#dbeafe;}
            code{background:#162238;color:#fde68a;border:1px solid #334155;border-radius:4px;padding:1px 4px;font-family:Consolas,monospace;}
            .quote{border-left:3px solid #64748b;padding:2px 0 2px 11px;margin:7px 0;color:#cbd5e1;}
            hr.sep{border:0;border-top:1px solid #475569;margin:12px 0;} a{color:#93c5fd;}
        </style>"""
        return css + ''.join(out)
    def update_height(self):
        try:
            self.document().setTextWidth(max(80,self.viewport().width()-8))
            if self.verticalScrollBarPolicy()==Qt.ScrollBarPolicy.ScrollBarAlwaysOff:
                self.setFixedHeight(max(28,int(self.document().documentLayout().documentSize().height())+10))
        except Exception:
            pass
    def resizeEvent(self,e):
        self._L0_resizeEvent(e); QTimer.singleShot(0,self.update_height)





class V18GrowingTextEdit(GrowingTextEdit):
    """Zone de saisie V18, jusqu'à 320 px avec dernière ligne toujours visible."""
    def __init__(self,parent=None):
        super().__init__(parent); self._min_height=82; self._max_height=320
        self.setMinimumHeight(self._min_height); self.setMaximumHeight(self._max_height)
    def update_height(self):
        super().update_height()
        try:self.ensureCursorVisible()
        except Exception:pass












# Activer réellement les classes V18 avant le lancement.







# ========================= V19 =========================
# V19 consolide la V18 qui fonctionnait et ajoute les améliorations demandées.

import os as _os_v19
import tempfile as _tempfile_v19


def _v19_info(parent, title, text):
    try:
        QMessageBox.information(parent, title, text)
    except Exception:
        pass


def _v19_dialog_theme_css(parent=None):
    """Theme overrides shared by V19 dialogs."""
    main = getattr(parent, 'parent_main', None)
    if main is None and hasattr(parent, 'main'):
        main = parent.main
    prefs = getattr(main, '_v18_prefs', {}) if main is not None else {}
    mode = prefs.get('appearance', 'Sombre')
    if mode == 'Système':
        try:
            app = QApplication.instance()
            mode = 'Clair' if app and app.styleHints().colorScheme() == Qt.ColorScheme.Light else 'Sombre'
        except Exception:
            mode = 'Sombre'
    if mode == 'Clair':
        return """
        QDialog{background:#f4f7fb;color:#111827;}
        QLabel,QCheckBox,QGroupBox,QTabWidget,QListWidget,QComboBox,QLineEdit,QTextBrowser,QTextEdit,QPlainTextEdit{color:#111827;}
        QLineEdit,QTextBrowser,QPlainTextEdit,QTextEdit,QComboBox,QListWidget{background:#ffffff;border:1px solid #cbd5e1;}
        QGroupBox{border:1px solid #cbd5e1;border-radius:8px;margin-top:10px;padding:10px;}
        QGroupBox::title{color:#111827;subcontrol-origin:margin;left:10px;padding:0 4px;}
        QTabBar::tab{background:#e5e7eb;color:#111827;padding:7px 12px;border-radius:7px;margin-right:3px;}
        QTabBar::tab:selected{background:#2563eb;color:white;}
        QToolTip{background:#ffffff;color:#111827;border:1px solid #94a3b8;}
        """
    return ''


def _v19_is_light(widget):
    """Retourne True lorsque l'application/parent est configuré en mode clair.

    Cette fonction est globale car plusieurs widgets V19 peuvent l'utiliser
    pendant leur construction, avant que le panneau IA soit complètement installé.
    """
    obj = widget
    try:
        while obj is not None:
            prefs = getattr(obj, '_v18_prefs', None)
            if isinstance(prefs, dict):
                mode = prefs.get('appearance', 'Sombre')
                if mode == 'Clair':
                    return True
                if mode == 'Système':
                    try:
                        app = QApplication.instance()
                        if app is not None:
                            return app.styleHints().colorScheme() == Qt.ColorScheme.Light
                    except Exception:
                        pass
                return False
            obj = obj.parent() if hasattr(obj, 'parent') else None
    except Exception:
        pass
    return False


class V19InfoButton(QPushButton):
    """Petit bouton ⓘ rond pour expliquer une option sans surcharger l'écran."""
    def __init__(self, title, text, parent=None):
        super().__init__('ⓘ', parent)
        self.setFixedSize(26, 26)
        self.setToolTip('En savoir plus')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet('QPushButton{background:#162238;color:#dbeafe;border:1px solid #475569;border-radius:13px;font-weight:700;font-size:10pt;padding:0;} QPushButton:hover{background:#203555;border-color:#60a5fa;}')
        self.clicked.connect(lambda: _v19_info(parent or self, title, text))


class V19ScrollAssets:
    @staticmethod
    def ensure():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        files = {
            'uno_arrow_up.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="m12 6 7 8h-4v4H9v-4H5z"/></svg>',
            'uno_arrow_down.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="m12 18-7-8h4V6h6v4h4z"/></svg>',
            'uno_arrow_left.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M6 12 14 5v4h5v6h-5v4z"/></svg>',
            'uno_arrow_right.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="m18 12-8-7v4H5v6h5v4z"/></svg>',
        }
        paths = {}
        for name, content in files.items():
            p = DATA_DIR / name
            try:
                if not p.exists() or p.read_text(encoding='utf-8') != content:
                    p.write_text(content, encoding='utf-8')
            except Exception:
                pass
            paths[name] = str(p).replace('\\', '/')
        return paths

    @staticmethod
    def stylesheet():
        p = V19ScrollAssets.ensure()
        return f'''QScrollBar:vertical{{background:#0b1220;width:14px;margin:0;border:1px solid #26364d;border-radius:7px;}}
QScrollBar::handle:vertical{{background:#475569;min-height:28px;border-radius:6px;margin:16px 2px;}}
QScrollBar::handle:vertical:hover{{background:#64748b;}}
QScrollBar::sub-line:vertical{{height:16px;subcontrol-position:top;subcontrol-origin:margin;background:#162238;border:0;border-radius:7px;image:url("{p['uno_arrow_up.svg']}");}}
QScrollBar::add-line:vertical{{height:16px;subcontrol-position:bottom;subcontrol-origin:margin;background:#162238;border:0;border-radius:7px;image:url("{p['uno_arrow_down.svg']}");}}
QScrollBar::sub-line:vertical:hover,QScrollBar::add-line:vertical:hover{{background:#203555;}}
QScrollBar:horizontal{{background:#0b1220;height:14px;margin:0;border:1px solid #26364d;border-radius:7px;}}
QScrollBar::handle:horizontal{{background:#475569;min-width:28px;border-radius:6px;margin:2px 16px;}}
QScrollBar::handle:horizontal:hover{{background:#64748b;}}
QScrollBar::sub-line:horizontal{{width:16px;subcontrol-position:left;subcontrol-origin:margin;background:#162238;border:0;border-radius:7px;image:url("{p['uno_arrow_left.svg']}");}}
QScrollBar::add-line:horizontal{{width:16px;subcontrol-position:right;subcontrol-origin:margin;background:#162238;border:0;border-radius:7px;image:url("{p['uno_arrow_right.svg']}");}}
QScrollBar::sub-line:horizontal:hover,QScrollBar::add-line:horizontal:hover{{background:#203555;}}'''

















# ========================= V19 COMPLETE PATCH =========================
# Complemente la V19 fonctionnelle avec toutes les améliorations convenues.










# Les boites finales réutilisent les dialogues V19 déjà complets :
# ils contiennent la recherche, les boutons d'information et les actions fonctionnelles.






# Rendre la grille configurable sans toucher au reste du moteur.
if not hasattr(Canvas,'show_grid'):
    Canvas.show_grid=True
_original_canvas_draw_background_v19_complete=Canvas.drawBackground
def _v19_complete_draw_background(self,painter,rect):
    if not getattr(self,'show_grid',True):
        light=False
        try:light=_v19_is_light(self)
        except Exception:pass
        painter.fillRect(rect,QColor('#f7f9fc' if light else '#080f1c'));return
    _original_canvas_draw_background_v19_complete(self,painter,rect)
Canvas.drawBackground=_v19_complete_draw_background


# ========================= V19.2 =========================
# Corrections ciblées : bulles compactes, voix Windows fiable, lecture vocale fiable,
# ouverture d'historique en bas, bouton dernier message au-dessus du micro,
# flèches de défilement en triangles simples et duplication de groupe.

import tempfile as _tempfile_v192


def _v192_triangle_scrollbar_stylesheet():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    assets = {
        'uno_triangle_up.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M12 5 5 16h14z"/></svg>',
        'uno_triangle_down.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="m12 19 7-11H5z"/></svg>',
        'uno_triangle_left.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M5 12 16 5v14z"/></svg>',
        'uno_triangle_right.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="m19 12-11-7v14z"/></svg>',
    }
    paths={}
    for name,content in assets.items():
        p=DATA_DIR/name
        try:
            if not p.exists() or p.read_text(encoding='utf-8') != content:
                p.write_text(content,encoding='utf-8')
        except Exception:
            pass
        paths[name]=str(p).replace('\\','/')
    return f'''QScrollBar:vertical{{background:#0b1220;width:12px;margin:0;border:0;}}
QScrollBar::handle:vertical{{background:#475569;min-height:28px;border-radius:5px;margin:14px 2px;}}
QScrollBar::handle:vertical:hover{{background:#64748b;}}
QScrollBar::sub-line:vertical{{height:14px;subcontrol-position:top;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_up.svg']}");}}
QScrollBar::add-line:vertical{{height:14px;subcontrol-position:bottom;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_down.svg']}");}}
QScrollBar::sub-line:vertical:hover,QScrollBar::add-line:vertical:hover{{background:#162238;border-radius:6px;}}
QScrollBar:horizontal{{background:#0b1220;height:12px;margin:0;border:0;}}
QScrollBar::handle:horizontal{{background:#475569;min-width:28px;border-radius:5px;margin:2px 14px;}}
QScrollBar::handle:horizontal:hover{{background:#64748b;}}
QScrollBar::sub-line:horizontal{{width:14px;subcontrol-position:left;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_left.svg']}");}}
QScrollBar::add-line:horizontal{{width:14px;subcontrol-position:right;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_right.svg']}");}}
QScrollBar::sub-line:horizontal:hover,QScrollBar::add-line:horizontal:hover{{background:#162238;border-radius:6px;}}'''













# ========================= V19.4 =========================
# Extension construite DIRECTEMENT sur V19.2 :
# - carte d'accueil du chat adaptative (2 colonnes -> 1 colonne)
# - conversation ouverte/restaurée en bas
# - largeur des bulles proportionnelle au panneau, sans largeur fixe excessive
# - redimensionnement sans reconstruire la conversation à chaque mouvement
# - conservation des triangles simples de défilement V19.2
# - conservation de la barre d'état et de toutes les fonctions V19.2










# Activation V19.4 avant le lancement : V19.2 est la base directe.






# ========================= V19.5 / V19.6 =========================
# Corrections ciblées :
# - zone de saisie réellement multi-ligne (6 lignes visibles puis défilement)
# - bulles utilisateur/IA compactes et responsives, sans grands blancs
# - accueil toujours visible même sans session de discussion
# - cartes d'accueil responsives dans un panneau étroit
# - triangles simples sur les barres de défilement, réappliqués après le thème
# - redimensionnement débouncé sans reconstruction de la conversation

class V19_5GrowingTextEdit(QPlainTextEdit):
    """Zone de saisie : hauteur initiale alignée sur les deux boutons, puis 6 lignes max visibles."""
    sendRequested = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)
        # Deux boutons de 48 px empilés : la zone texte commence à une hauteur comparable.
        self._min_height = 96
        self._max_height = 176
        self.setMinimumHeight(self._min_height)
        self.setMaximumHeight(self._max_height)
        self.setPlaceholderText('Écrire un message…')
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.document().contentsChanged.connect(self.update_height)
        QTimer.singleShot(0, self.update_height)

    def update_height(self):
        try:
            width = max(120, self.viewport().width() - 10)
            self.document().setTextWidth(width)
            doc_h = float(self.document().documentLayout().documentSize().height())
            line_h = max(18, self.fontMetrics().lineSpacing())
            # 6 lignes environ, en gardant les marges internes.
            target = max(line_h * 2.0, doc_h) + 26
            desired = int(max(self._min_height, min(self._max_height, target)))
        except Exception:
            desired = self._min_height
        self.setFixedHeight(desired)
        try:
            sb = self.verticalScrollBar()
            if sb.maximum() > 0:
                sb.setValue(sb.maximum())
            self.ensureCursorVisible()
        except Exception:
            pass

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self.update_height)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.sendRequested.emit(); event.accept(); return
        super().keyPressEvent(event)
        QTimer.singleShot(0, self.update_height)


















# ========================= V19.7 =========================
# V19.7 : finitions ciblées demandées après V19.6, sans reconstruire le reste.
# - Paramètres de l'application disponibles à l'assistant en lecture seule.
# - Conversation : conserve la position précédente ; première ouverture après démarrage -> dernier message.
# - Saisie : hauteur initiale plus proche de la colonne micro/envoyer et maintien automatique de la dernière ligne visible.
# - Bulles : largeur réellement responsive avec le panneau, sans débordement.
# - État vide : carte présente et boutons empilés si le panneau est trop étroit.
# - Défilement : triangles simples.
# - Barre d'état : diagnostic de démarrage visible en bas.

def _v197_triangle_scrollbar_stylesheet():
    """Barres de défilement très simples : petits triangles pleins."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    assets = {
        'uno_triangle_up_v197.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M12 5l7 9H5z"/></svg>',
        'uno_triangle_down_v197.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M5 10h14l-7 9z"/></svg>',
        'uno_triangle_left_v197.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M5 12l9-7v14z"/></svg>',
        'uno_triangle_right_v197.svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#e5e7eb" d="M19 12l-9 7V5z"/></svg>',
    }
    paths = {}
    for name, content in assets.items():
        p = DATA_DIR / name
        try:
            if not p.exists() or p.read_text(encoding='utf-8') != content:
                p.write_text(content, encoding='utf-8')
        except Exception:
            pass
        paths[name] = str(p).replace('\\', '/')
    return f'''QScrollBar:vertical{{background:#0b1220;width:12px;margin:0;border:0;}}
QScrollBar::handle:vertical{{background:#475569;min-height:28px;border-radius:5px;margin:14px 1px;}}
QScrollBar::handle:vertical:hover{{background:#64748b;}}
QScrollBar::sub-line:vertical{{height:14px;subcontrol-position:top;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_up_v197.svg']}");}}
QScrollBar::add-line:vertical{{height:14px;subcontrol-position:bottom;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_down_v197.svg']}");}}
QScrollBar::sub-line:vertical:hover,QScrollBar::add-line:vertical:hover{{background:#162238;border-radius:5px;}}
QScrollBar:horizontal{{background:#0b1220;height:12px;margin:0;border:0;}}
QScrollBar::handle:horizontal{{background:#475569;min-width:28px;border-radius:5px;margin:1px 14px;}}
QScrollBar::handle:horizontal:hover{{background:#64748b;}}
QScrollBar::sub-line:horizontal{{width:14px;subcontrol-position:left;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_left_v197.svg']}");}}
QScrollBar::add-line:horizontal{{width:14px;subcontrol-position:right;subcontrol-origin:margin;background:transparent;border:0;image:url("{paths['uno_triangle_right_v197.svg']}");}}
QScrollBar::sub-line:horizontal:hover,QScrollBar::add-line:horizontal:hover{{background:#162238;border-radius:5px;}}'''







# V19.7 : nouvelle couche réellement active au démarrage.




# ========================= V20 STARTUP SPLASH =========================
# Splash screen deliberately uses only Qt painting. No external image file is required.
# IMPORTANT: The splash uses QBrush(Qt.BrushStyle.NoBrush) for unfilled shapes
# and always finish the painter explicitly before leaving the draw routine.








# V20.1 : couche de démarrage réellement active.





# ========================= V20.2 POLISH / SPLASH / RIGHT PANE =========================
# V20.2 is intentionally a thin override layer over the tested V20.1.









# V20.2 : activate only the new splash and main wrapper; all application logic remains inherited.






# ========================= V20.3 PATCH / UX / THEME =========================
# Directly based on the tested V20.2.

from PySide6.QtCore import qInstallMessageHandler
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QProxyStyle

V20_3_ERROR_LOG = DATA_DIR / 'uno_studio_errors.log'

def _v203_append_log(text):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with V20_3_ERROR_LOG.open('a', encoding='utf-8') as fh:
            fh.write(f'[{stamp}] {text}\n')
    except Exception:
        pass

def _v203_install_error_logging():
    app = QApplication.instance()
    if app is None or getattr(app, '_v203_logging_installed', False):
        return
    app._v203_logging_installed = True
    old_hook = sys.excepthook
    def excepthook(exc_type, exc_value, exc_tb):
        import traceback
        _v203_append_log('Exception non interceptée:\n' + ''.join(traceback.format_exception(exc_type, exc_value, exc_tb)))
        try: old_hook(exc_type, exc_value, exc_tb)
        except Exception: pass
    sys.excepthook = excepthook
    try:
        old_thread_hook = threading.excepthook
        def thread_hook(args):
            import traceback
            _v203_append_log('Exception dans un thread:\n' + ''.join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback)))
            try: old_thread_hook(args)
            except Exception: pass
        threading.excepthook = thread_hook
    except Exception:
        pass
    def qt_handler(mode, context, message):
        if message: _v203_append_log(f'Qt message ({int(mode)}): {message}')
    try:
        app._v203_qt_handler = qt_handler
        app._v203_previous_qt_handler = qInstallMessageHandler(qt_handler)
    except Exception:
        pass












# ========================= V21 FINAL =========================
# V21 : finitions et corrections demandées, bâties DIRECTEMENT sur la V20.3 corrigée.
# Aucune fonction existante de la V20.3 n'est supprimée ; cette couche remplace uniquement
# les éléments ciblés et rend les réglages effectivement opérationnels.

from PySide6.QtCore import QEvent, QPoint
from PySide6.QtGui import QTextDocument, QTextCursor, QPalette

V21_ERROR_LOG = V20_3_ERROR_LOG


def _v21_log(message):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with V21_ERROR_LOG.open('a', encoding='utf-8') as fh:
            fh.write(f'[{stamp}] {message}\n')
    except Exception:
        pass





class ErrorLogDialog(QDialog):
    # Classe fusionnée (V23) : regroupe les couches V20_3ErrorLogDialog, V21ErrorLogDialog.
    # ---- couche V20_3ErrorLogDialog
    def _L0_init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Journal des erreurs — '+APP)
        self.resize(900, 600)
        self._apply_theme()
        root=QVBoxLayout(self)
        title=QLabel('🛠  JOURNAL DES ERREURS'); title.setStyleSheet('font-size:14pt;font-weight:700;'); root.addWidget(title)
        info=QLabel('Les erreurs Python et certains messages Qt sont enregistrés localement dans le dossier donnees.\nLes clés API et mots de passe ne sont volontairement pas enregistrés dans ce journal.')
        info.setWordWrap(True); info.setStyleSheet('color:#94a3b8;'); root.addWidget(info)
        self.viewer=QPlainTextEdit(); self.viewer.setReadOnly(True); root.addWidget(self.viewer,1)
        row=QHBoxLayout()
        copy_btn=QPushButton('⧉ Copier le journal'); copy_btn.clicked.connect(self._copy_log)
        refresh_btn=QPushButton('↻ Actualiser'); refresh_btn.clicked.connect(self.refresh)
        clear_btn=QPushButton('🗑 Effacer le journal'); clear_btn.clicked.connect(self.clear_log)
        close_btn=QPushButton('Fermer'); close_btn.clicked.connect(self.accept)
        row.addWidget(copy_btn); row.addWidget(refresh_btn); row.addWidget(clear_btn); row.addStretch(); row.addWidget(close_btn); root.addLayout(row)
        self.refresh()
    def _apply_theme(self):
        light=False
        try: light=_v19_is_light(self.parent())
        except Exception: pass
        self.setStyleSheet('QDialog{background:#f4f7fb;color:#111827;} QLabel{color:#111827;} QPlainTextEdit{background:#ffffff;color:#1f2937;border:1px solid #cbd5e1;border-radius:7px;}' if light else 'QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#f8fafc;} QPlainTextEdit{background:#050b14;color:#dbe4ef;border:1px solid #243247;border-radius:7px;}')
    def _copy_log(self):
        QApplication.clipboard().setText(self.viewer.toPlainText()); self.viewer.setToolTip('Journal copié')
    def refresh(self):
        try:
            self.viewer.setPlainText(V20_3_ERROR_LOG.read_text(encoding='utf-8') if V20_3_ERROR_LOG.exists() else 'Aucune erreur enregistrée.')
            self.viewer.moveCursor(self.viewer.textCursor().MoveOperation.End)
        except Exception as e: self.viewer.setPlainText('Impossible de lire le journal : '+str(e))
    def clear_log(self):
        box=QMessageBox(self); box.setWindowTitle('Effacer le journal'); box.setText('Voulez-vous vraiment effacer le journal des erreurs ?'); yes=box.addButton('Effacer',QMessageBox.ButtonRole.AcceptRole); box.addButton('Annuler',QMessageBox.ButtonRole.RejectRole); box.exec()
        if box.clickedButton() is yes:
            try: V20_3_ERROR_LOG.write_text('',encoding='utf-8')
            except Exception: pass
            self.refresh()
    # ---- couche V21ErrorLogDialog
    def __init__(self, parent=None):
        self._L0_init__(parent)
        self.setWindowTitle('Journal des erreurs — '+APP)
        try:
            light = _v19_is_light(parent)
            if light:
                self.setStyleSheet('QDialog{background:#f4f7fb;color:#111827;} QLabel{color:#111827;} QPlainTextEdit{background:#ffffff;color:#1f2937;border:1px solid #cbd5e1;border-radius:7px;} QPushButton{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:8px;padding:7px 11px;} QPushButton:hover{background:#eff6ff;color:#111827;border-color:#2563eb;}')
            else:
                self.setStyleSheet('QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#f8fafc;} QPlainTextEdit{background:#050b14;color:#dbe4ef;border:1px solid #243247;border-radius:7px;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:7px 11px;} QPushButton:hover{background:#203555;color:#ffffff;border-color:#60a5fa;}')
        except Exception:
            pass











class HelpGuideDialog(QDialog):
    # Classe fusionnée (V23) : regroupe les couches GuideDialogV19, V21GuideDialog.
    # Aide générale V19, beaucoup plus complète et entièrement recherchable.
    # ---- couche GuideDialogV19
    def _L0_init__(self,parent=None):
        super().__init__(parent);self.parent_main=parent;self.setWindowTitle('Aide — Guide '+APP);self.resize(1080,720);self.setStyleSheet(_dialog_style()+_v19_dialog_theme_css(self));root=QVBoxLayout(self);title=QLabel('❓  GUIDE D’UTILISATION — '+APP.upper());title.setStyleSheet('font-size:14pt;font-weight:700;color:' + ('#111827' if _v19_is_light(self) else '#f8fafc') + ';');root.addWidget(title);search=QLineEdit();search.setPlaceholderText('🔎 Rechercher ce que vous voulez faire…');root.addWidget(search);body=QHBoxLayout();nav=QListWidget();nav.setFixedWidth(270);page=QTextBrowser();page.setOpenExternalLinks(True);page.setStyleSheet('QTextBrowser{background:' + ('#ffffff' if _v19_is_light(self) else '#050b14') + ';color:' + ('#111827' if _v19_is_light(self) else '#dbe4ef') + ';border:1px solid #cbd5e1;border-radius:8px;padding:14px;}');body.addWidget(nav);body.addWidget(page,1);root.addLayout(body,1)
        sections=[
            ('Bienvenue','Découvrez UNO Studio : créez un projet, ajoutez des blocs, reliez-les, compilez puis téléversez le programme. Utilisez l’aide interactive pour trouver chaque bouton.','blocks'),
            ('Créer un programme','Choisissez un projet, ouvrez la bibliothèque, placez vos blocs dans l’organigramme, puis créez les liaisons. Sélectionnez un bloc pour modifier ses propriétés.','blocks'),
            ('Blocs et propriétés','La sélection d’un bloc affiche ses propriétés. Les paramètres sont modifiables et la suppression importante demande une confirmation.','proprietes'),
            ('Bibliothèque','Recherchez un bloc intégré ou personnalisé. Les bibliothèques Arduino nécessaires sont vérifiées avant compilation lorsque cela est possible.','bibliotheques'),
            ('Compiler','Cliquez sur Compiler pour générer puis compiler le code. En cas d’erreur, consultez le détail et utilisez Tester mon programme avec le contexte autorisé.','compiler'),
            ('Téléverser','Sélectionnez la carte Arduino et le port COM puis téléversez. Une absence de port est expliquée avant l’envoi.','upload'),
            ('Moniteur série','Rafraîchissez les ports, connectez le moniteur et échangez des messages. Les derniers messages peuvent être donnés à l’IA si vous l’autorisez.','serial'),
            ('Assistant IA','Le panneau IA permet de discuter, expliquer un bloc, tester le programme, copier les réponses, utiliser la voix et conserver les conversations.','assistant'),
            ('Profils IA','Créez plusieurs profils, y compris plusieurs profils du même fournisseur. Chaque profil garde son nom, sa clé, son modèle, ses options et son historique.','ai_settings'),
            ('Clés API','Une clé est testée avant d’être déclarée fonctionnelle. Les erreurs d’authentification, de quota, de modèle, de serveur et de réseau sont distinguées.','ai_settings'),
            ('Modèles','Choisissez un modèle dans la liste du fournisseur ou ajoutez un identifiant personnalisé avec « Ajouter un modèle ».','ai_settings'),
            ('Discussions','L’historique permet de rechercher les titres et le contenu des messages, d’apercevoir une conversation sans quitter la page et de rouvrir celle choisie.','ai_discussions'),
            ('Voix','Le microphone utilise la reconnaissance vocale native de Windows. Le haut-parleur propre à chaque réponse permet la lecture, la pause et la reprise.','assistant'),
            ('Tester mon programme','L’assistant peut rechercher des conflits de broches, erreurs logiques, bibliothèques manquantes et améliorations à partir du contexte autorisé. Il ne modifie jamais automatiquement le programme.','assistant'),
            ('Erreur IA','Les erreurs 400, 401, 403, 404, 429 et les erreurs 5xx reçoivent des messages et actions adaptés. Les détails techniques restent accessibles.','assistant'),
            ('Paramètres','Le centre de paramètres contient Général, Apparence, Éditeur, Assistant IA, Voix, Données, Arduino, Développeur et À propos.','app_settings'),
            ('Apparence','Le mode Sombre, Clair ou Système agit sur l’interface. La couleur d’accent peut être personnalisée et réinitialisée.','app_settings'),
            ('Données','Les données locales sont conservées dans le dossier donnees. Les clés API ne sont jamais incluses dans le code Arduino généré.','app_settings'),
            ('Développeur','Les outils développeur, blocs intégrés et blocs personnalisés restent disponibles dans leur espace dédié.','developer'),
            ('Je veux…','Créer un programme • Configurer une IA • Choisir un modèle • Parler à l’assistant • Écouter une réponse • Rechercher une discussion • Corriger une erreur.','assistant'),
            ('Raccourcis clavier','Ctrl+N nouveau • Ctrl+O ouvrir • Ctrl+S enregistrer • Ctrl+Z annuler • Ctrl+Y rétablir • F5 compiler • Ctrl+U téléverser • Ctrl+F rechercher un bloc • Ctrl+B volet droit • F1 aide.',''),
        ]
        for n,_,_ in sections:nav.addItem(n)
        locate=QPushButton('📍 Montrer dans l’application');locate.setObjectName('primary');close=QPushButton('Fermer');rr=QHBoxLayout();rr.addWidget(locate);rr.addStretch();rr.addWidget(close);root.addLayout(rr)
        def render(i):
            if not 0<=i<len(sections):return
            n,b,t=sections[i];ls=b.split(' • ');content='<ul>'+''.join('<li>'+_html.escape(x)+'</li>' for x in ls)+'</ul>' if len(ls)>1 else '<p>'+_html.escape(b)+'</p>';page.setHtml('<h2>'+_html.escape(n)+'</h2>'+content);locate.setProperty('guideTarget',t);locate.setEnabled(bool(t))
        def filt(q):
            q=q.strip().lower()
            for i,(n,b,_) in enumerate(sections):nav.item(i).setHidden(bool(q and q not in (n+' '+b).lower()))
            for i in range(nav.count()):
                if not nav.item(i).isHidden():nav.setCurrentRow(i);break
        def loc():
            t=locate.property('guideTarget')
            if t:self.accept();QTimer.singleShot(120,lambda:self.parent_main.guide_locate(t) if self.parent_main else None)
        search.textChanged.connect(filt);nav.currentRowChanged.connect(render);locate.clicked.connect(loc);close.clicked.connect(self.accept);nav.setCurrentRow(0)
    # ---- couche V21GuideDialog
    def __init__(self, parent=None):
        self._L0_init__(parent)
        try: self.setStyleSheet(_v21_dialog_css(_v19_is_light(parent)))
        except Exception: pass


def _v21_dialog_css(light):
    if light: return 'QDialog{background:#f4f7fb;color:#111827;} QLabel{color:#111827;} QListWidget{background:#ffffff;color:#111827;} QListWidget::item:selected{background:#2563eb;color:#ffffff;} QLineEdit,QTextBrowser{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:7px;} QPushButton{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:8px;padding:7px 11px;} QPushButton:hover{background:#eff6ff;color:#111827;border-color:#2563eb;}'
    return 'QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#f8fafc;} QListWidget{background:#0b1628;color:#e5e7eb;} QListWidget::item:selected{background:#2563eb;color:#ffffff;} QLineEdit,QTextBrowser{background:#0b1628;color:#e5e7eb;border:1px solid #334155;border-radius:7px;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:7px 11px;} QPushButton:hover{background:#203555;color:#ffffff;border-color:#60a5fa;}'






# ========================= V21.1 =========================
# Corrections V21.1 : paramètres transactionnels, thème complet, outil Arduino,
# bouton du volet dans la barre d'outils et chat responsive fiable.
import copy as _v211_copy
try:
    from PySide6.QtCore import qInstallMessageHandler as _v211_qInstallMessageHandler
except Exception:
    _v211_qInstallMessageHandler = None

def _v211_qt_log(mode, context, message):
    try: _v21_log(f'Qt[{mode}] {context}: {message}')
    except Exception: pass
if _v211_qInstallMessageHandler is not None:
    try: _v211_qInstallMessageHandler(_v211_qt_log)
    except Exception: pass

def _v211_exec_light(main):
    try:
        mode=main._v18_prefs.get('appearance','Sombre')
        if mode=='Clair': return True
        if mode=='Système': return QApplication.instance().styleHints().colorScheme()==Qt.ColorScheme.Light
    except Exception: pass
    return False










# ========================= V21.2 =========================
# Corrections ciblées : bouton volet compact, bandeaux de nom transparents,
# navigation haute sans cadre parasite.







# Active V21.2 layer.





# ========================= UNO STUDIO V22 =========================
V22_DATA_FILE = DATA_DIR / 'uno_studio_v22.json'

def _v22_load_store():
    try:
        d=json.loads(V22_DATA_FILE.read_text(encoding='utf-8'))
        return d if isinstance(d,dict) else {}
    except Exception:return {}

def _v22_save_store(d):
    try:
        DATA_DIR.mkdir(parents=True,exist_ok=True); tmp=V22_DATA_FILE.with_suffix('.tmp'); tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); os.replace(tmp,V22_DATA_FILE)
    except Exception as e:_v21_log('V22 stockage : '+repr(e))

def _v22_icon_file():
    p=BASE/'uno_studio_icon.ico'; return p if p.is_file() else None

_V24_LOGO_B64 = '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'

def _v24_logo_pixmap():
    pm = QPixmap()
    try:
        pm.loadFromData(base64.b64decode(_V24_LOGO_B64), 'PNG')
    except Exception:
        pass
    return pm

def _v24_app_icon():
    lp = _v24_logo_pixmap()
    if lp.isNull():
        return _v23_make_app_icon()
    ic = QIcon()
    for s in (16, 20, 24, 32, 40, 48, 64, 128, 256):
        ic.addPixmap(lp.scaled(s, s, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    return ic

class AppSplash(QSplashScreen):
    """Écran de démarrage : logo, anneau de progression et vérifications réelles du bon fonctionnement."""
    CHECKS = [('system', 'Vérification système', 'chip', '#3b82f6'),
              ('cli', 'Arduino CLI', 'infinity', '#22d3ee'),
              ('data', 'Données locales', 'folder', '#fbbf24'),
              ('ia', 'Assistant IA', 'brain', '#a78bfa'),
              ('serial', 'Moniteur série', 'monitor_pulse', '#4ade80')]
    def __init__(self, app):
        self._size = QSize(960, 660); self._progress = 0; self._status = 'Initialisation de l’application…'; self._detail = ''
        self._phase = 0.0; self._states = {k: ('wait', '…') for k, *_ in self.CHECKS}; self._logo = _v24_logo_pixmap()
        pix = QPixmap(self._size); pix.fill(QColor('#081120'))
        super().__init__(pix, Qt.WindowType.FramelessWindowHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self._timer = QTimer(self); self._timer.setInterval(50); self._timer.timeout.connect(self._tick); self._timer.start()
        self._redraw()
    def _tick(self):
        self._phase = (self._phase + 0.15) % (2 * math.pi); self._redraw()
    def set_status(self, progress, status, detail=''):
        self._progress = max(0, min(100, int(progress))); self._status = str(status); self._detail = str(detail)
        self._redraw()
        try: QApplication.processEvents()
        except Exception: pass
    def set_check(self, key, state, text):
        self._states[key] = (state, text); self._redraw()
        try: QApplication.processEvents()
        except Exception: pass
    @staticmethod
    def _mix(c1, c2, t):
        a = QColor(c1); b = QColor(c2)
        return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t), int(a.blue() + (b.blue() - a.blue()) * t))
    def _redraw(self):
        W, H = self._size.width(), self._size.height()
        pm = QPixmap(self._size); pm.fill(QColor('#091322'))
        p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing, True); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        g = QRadialGradient(W / 2, 230, 520); g.setColorAt(0, QColor('#101f38')); g.setColorAt(1, QColor('#060d19'))
        p.fillRect(0, 0, W, H, QBrush(g))
        cx, cy, r = W / 2, 213.0, 156.0; ring = QRectF(cx - r, cy - r, 2 * r, 2 * r)
        # piste + arc de progression (or -> vert), départ en haut, sens horaire
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor('#242d3b'), 9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); p.drawEllipse(ring)
        total = self._progress * 3.6
        if total > 0.5:
            glow = QColor('#f6b93b'); glow.setAlpha(34)
            p.setPen(QPen(glow, 20, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); p.drawArc(ring, 90 * 16, int(-total * 16))
            n = max(1, int(total / 3)); step = total / n
            for i in range(n):
                a0 = i * step; col = self._mix('#f6b93b', '#6aa84f', min(1.0, (a0 + step / 2) / 360.0))
                p.setPen(QPen(col, 9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap if 0 < i < n - 1 else Qt.PenCapStyle.RoundCap))
                p.drawArc(ring, int((90 - a0) * 16), int(-(step + 0.8) * 16))
            ang = math.radians(90 - total); hx = cx + r * math.cos(ang); hy = cy - r * math.sin(ang)
            pulse = 6 + 1.6 * math.sin(self._phase)
            head = self._mix('#f6b93b', '#6aa84f', min(1.0, total / 360.0)); halo = QColor(head); halo.setAlpha(70)
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(halo); p.drawEllipse(QPointF(hx, hy), pulse + 4, pulse + 4)
            p.setBrush(QColor('#ffe9a8')); p.drawEllipse(QPointF(hx, hy), 4.2, 4.2)
        # logo
        d = 224
        if self._logo and not self._logo.isNull():
            lp = self._logo.scaled(d, d, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            p.drawPixmap(int(cx - lp.width() / 2), int(cy - lp.height() / 2), lp)
        # titre
        f = QFont('Segoe UI', 25, QFont.Weight.Bold); p.setFont(f); fm = p.fontMetrics()
        w1 = fm.horizontalAdvance('UNO '); w2 = fm.horizontalAdvance('Studio'); x0 = cx - (w1 + w2) / 2
        p.setPen(QColor('#f4efe4')); p.drawText(QPointF(x0, 415), 'UNO ')
        p.setPen(QColor('#f6b93b')); p.drawText(QPointF(x0 + w1, 415), 'Studio')
        p.setPen(QColor('#8793a8')); p.setFont(QFont('Segoe UI', 11)); p.drawText(QRectF(0, 424, W, 26), Qt.AlignmentFlag.AlignCenter, 'L’environnement visuel pour Arduino & plus')
        lg = QLinearGradient(cx - 170, 0, cx + 170, 0); lg.setColorAt(0, QColor(246, 185, 59, 0)); lg.setColorAt(0.5, QColor(246, 185, 59, 220)); lg.setColorAt(1, QColor(246, 185, 59, 0))
        p.setPen(QPen(QBrush(lg), 2)); p.drawLine(QPointF(cx - 170, 470), QPointF(cx + 170, 470))
        p.setPen(QColor('#e8edf5')); p.setFont(QFont('Segoe UI', 12, QFont.Weight.Medium)); p.drawText(QRectF(20, 481, W - 40, 26), Qt.AlignmentFlag.AlignCenter, self._status)
        p.setPen(QColor('#7fbf5a')); p.setFont(QFont('Segoe UI', 22, QFont.Weight.Bold)); p.drawText(QRectF(0, 507, W, 36), Qt.AlignmentFlag.AlignCenter, '%d%%' % self._progress)
        # panneau des vérifications
        panel = QRectF(28, 556, W - 56, 62); p.setBrush(QBrush(QColor('#0a1525'))); p.setPen(QPen(QColor('#1d2b42'), 1)); p.drawRoundedRect(panel, 14, 14)
        cw = panel.width() / len(self.CHECKS)
        colors = {'ok': '#4ade80', 'warn': '#fbbf24', 'err': '#f87171', 'wait': '#64748b'}
        marks = {'ok': 'check', 'warn': 'warning', 'err': 'x'}
        for i, (key, label, icon, accent) in enumerate(self.CHECKS):
            x0 = panel.left() + i * cw; state, text = self._states.get(key, ('wait', '…'))
            if i:
                p.setPen(QPen(QColor('#1d2b42'), 1)); p.drawLine(QPointF(x0, panel.top() + 12), QPointF(x0, panel.bottom() - 12))
            ic = _v24_pixmap(icon, accent if state != 'wait' else '#3b4a60', 24)
            if ic is not None: p.drawPixmap(int(x0 + 12), int(panel.center().y() - 12), ic)
            p.setFont(QFont('Segoe UI', 8, QFont.Weight.DemiBold)); fm = p.fontMetrics()
            avail = int(cw - 44 - 26); title = fm.elidedText(label, Qt.TextElideMode.ElideRight, avail)
            p.setPen(QColor('#dbe3ef')); p.drawText(QPointF(x0 + 44, panel.top() + 25), title)
            mk = marks.get(state)
            if mk:
                mp = _v24_pixmap(mk, colors[state], 12)
                if mp is not None: p.drawPixmap(int(x0 + cw - 24), int(panel.top() + 14), mp)
            p.setFont(QFont('Segoe UI', 9, QFont.Weight.Bold)); p.setPen(QColor(colors.get(state, '#64748b')))
            st = p.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, int(cw - 44 - 10)); p.drawText(QPointF(x0 + 44, panel.top() + 45), st)
        p.setPen(QColor('#66758b')); p.setFont(QFont('Segoe UI', 10))
        p.drawText(QRectF(0, 626, W, 22), Qt.AlignmentFlag.AlignCenter, 'Version ' + APP.split('V')[-1])
        p.end(); self.setPixmap(pm)

def _v24_report_problems(main, problems):
    """Après le démarrage : liste claire de ce qui manque pour un fonctionnement complet, avec une action quand c'est possible."""
    try:
        dlg = QDialog(main); dlg.setWindowTitle('Vérification au démarrage'); dlg.resize(620, 120 + 78 * len(problems))
        dlg.setStyleSheet(_dialog_style()); root = QVBoxLayout(dlg); root.setSpacing(10)
        t = QLabel('Quelques éléments sont à régler pour que tout fonctionne'); t.setStyleSheet('font-size:13pt;font-weight:700;'); root.addWidget(t)
        names = {k: l for k, l, *_ in AppSplash.CHECKS}
        for key, state, text, hint in problems:
            row = QFrame(); row.setStyleSheet('QFrame{border:1px solid #334155;border-radius:8px;}QLabel{border:0;}')
            rl = QHBoxLayout(row); rl.setContentsMargins(12, 10, 12, 10)
            ic = QLabel(); pm = _v24_pixmap('x' if state == 'err' else 'warning', '#f87171' if state == 'err' else '#fbbf24', 26)
            if pm is not None: ic.setPixmap(pm)
            rl.addWidget(ic, 0, Qt.AlignmentFlag.AlignTop)
            col = QVBoxLayout(); a = QLabel(names.get(key, key) + ' — ' + text); a.setStyleSheet('font-weight:700;'); col.addWidget(a)
            b = QLabel(hint); b.setWordWrap(True); b.setStyleSheet('color:#94a3b8;'); col.addWidget(b); rl.addLayout(col, 1)
            if key == 'cli':
                btn = QPushButton('Installer Arduino CLI'); btn.setObjectName('primary')
                btn.clicked.connect(lambda _=False: (_v23_cli_missing_dialog(main), None))
                rl.addWidget(btn, 0, Qt.AlignmentFlag.AlignVCenter)
            elif key == 'ia':
                btn = QPushButton('Configurer l’IA'); btn.setObjectName('primary')
                btn.clicked.connect(lambda _=False: (dlg.accept(), main.show_right_page(True), main.ai_panel.open_settings()))
                rl.addWidget(btn, 0, Qt.AlignmentFlag.AlignVCenter)
            root.addWidget(row)
        root.addStretch(); close = QPushButton('Continuer'); close.setObjectName('primary'); close.clicked.connect(dlg.accept)
        r2 = QHBoxLayout(); r2.addStretch(); r2.addWidget(close); root.addLayout(r2); dlg.exec()
    except Exception as e:
        _v21_log('Rapport de démarrage : ' + repr(e))

def _v22_create_splash():
    splash=AppSplash(QApplication.instance()); screen=QApplication.primaryScreen()
    if screen: geo=screen.availableGeometry(); splash.move(geo.center()-splash.rect().center())
    return splash

class V22ProjectCard(QFrame):
    openRequested=Signal(object); editRequested=Signal(object)
    def __init__(self,project,parent=None):
        super().__init__(parent); self.project=project; self.setObjectName('V22ProjectCard'); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet('#V22ProjectCard{background:#0b1628;border:1px solid #26364d;border-radius:12px;}#V22ProjectCard:hover{background:#102038;border-color:#60a5fa;}QLabel{background:transparent;color:#e5e7eb;}QPushButton{background:#162238;color:#e5e7eb;border:1px solid #3b4b63;border-radius:6px;padding:0;}QPushButton:hover{background:#203555;border-color:#60a5fa;}')
        root=QVBoxLayout(self); root.setContentsMargins(10,10,10,10); root.setSpacing(7); head=QHBoxLayout(); title=QLabel(project.get('name','Mon projet')); title.setStyleSheet('font-size:10.5pt;font-weight:700;color:#f8fafc;'); title.setWordWrap(True); head.addWidget(title,1)
        edit=QPushButton('✎'); edit.setFixedSize(30,30); edit.setToolTip('Modifier le projet'); edit.clicked.connect(lambda:self.editRequested.emit(self.project)); head.addWidget(edit,0,Qt.AlignmentFlag.AlignTop); root.addLayout(head)
        image=QLabel(); image.setAlignment(Qt.AlignmentFlag.AlignCenter); image.setMinimumHeight(145); image.setMaximumHeight(170); root.addWidget(image); self._set_image(image,project.get('thumbnail','')); info=QLabel(self._info()); info.setWordWrap(True); info.setStyleSheet('color:#94a3b8;font-size:8.5pt;'); root.addWidget(info)
    def _set_image(self,label,data):
        pix=QPixmap(); ok=False
        if data:
            try: ok=pix.loadFromData(base64.b64decode(data.encode('ascii'),validate=False))
            except Exception: ok=False
        if ok and not pix.isNull(): label.setPixmap(pix.scaled(300,155,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)); return
        pm=QPixmap(300,155); pm.fill(QColor('#101d31')); p=QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing,True); p.setBrush(QBrush(QColor('#162238'))); p.setPen(QPen(QColor('#2d4058'),1)); p.drawRoundedRect(8,8,284,139,14,14); p.setPen(QColor('#60a5fa')); p.setFont(QFont('Segoe UI',22,QFont.Weight.Bold)); p.drawText(pm.rect(),Qt.AlignmentFlag.AlignCenter,'UNO\nSTUDIO'); p.end(); label.setPixmap(pm)
    def _info(self):
        path=self.project.get('path',''); n=0; board='Arduino Uno'; desc=''
        try:
            d=json.loads(Path(path).read_text(encoding='utf-8')) if path and Path(path).is_file() else {}; n=len(d.get('nodes',[])); board=d.get('board','Arduino Uno'); desc=str(d.get('project_description','')).strip()
        except Exception: pass
        a=[f"Date : {self.project.get('modified','—')}",f'Blocs : {n}',f'Carte : {board}']; desc and a.append(desc[:90]); return ' • '.join(a)
    def mousePressEvent(self,event):
        if event.button()==Qt.MouseButton.LeftButton:
            if isinstance(self.childAt(event.position().toPoint()),QPushButton): event.accept(); return
            self.openRequested.emit(self.project); event.accept(); return
        super().mousePressEvent(event)

class V22ProjectsDialog(QDialog):
    def __init__(self,parent,projects):
        super().__init__(parent); self.main=parent; self.projects=projects; self.setWindowTitle('Mes projets'); self.resize(1120,650); self.setStyleSheet(_dialog_style())
        root=QVBoxLayout(self); top=QHBoxLayout(); t=QLabel('📁 MES PROJETS'); t.setStyleSheet('font-size:14pt;font-weight:700;'); top.addWidget(t); top.addStretch(); self.search=QLineEdit(); self.search.setPlaceholderText('Rechercher un projet…'); self.search.setFixedWidth(320); self.search.textChanged.connect(self.refresh); top.addWidget(self.search); root.addLayout(top)
        self.scroll=QScrollArea(); self.scroll.setWidgetResizable(True); self.host=QWidget(); self.grid=QGridLayout(self.host); self.grid.setSpacing(12); self.scroll.setWidget(self.host); root.addWidget(self.scroll,1); close=QPushButton('Fermer'); close.clicked.connect(self.accept); row=QHBoxLayout(); row.addStretch(); row.addWidget(close); root.addLayout(row); self.refresh()
    def refresh(self):
        while self.grid.count():
            it=self.grid.takeAt(0)
            if it.widget():it.widget().deleteLater()
        q=self.search.text().strip().lower(); vals=[p for p in self.projects if not q or q in str(p.get('name','')).lower()]
        for i,p in enumerate(vals):
            c=V22ProjectCard(p,self.host); c.openRequested.connect(self.open_project); c.editRequested.connect(self.edit_project); self.grid.addWidget(c,i//3,i%3)
        for i in range(3):self.grid.setColumnStretch(i,1)
    def open_project(self,p):
        try:self.main.open_project_path(p.get('path','')); self.accept()
        except Exception as e:msg_warning(self,'Projet','Impossible d’ouvrir le projet.\n\n'+str(e))
    def edit_project(self,p):self.main.modify_project_card_v22(p); self.projects=self.main.load_project_index(); self.refresh()

class V22LibraryManagerDialog(QDialog):
    def __init__(self,parent,cli_finder):
        super().__init__(parent); self.main=parent; self.cli_finder=cli_finder; self.setWindowTitle('Bibliothèques Arduino'); self.resize(1100,740); self.results=[]; self.current=''; self.installed={}; st=_v22_load_store(); self.paths=list(st.get('arduino_library_paths',[])); self.defaults=dict(st.get('arduino_library_defaults',{})); self.setStyleSheet(_dialog_style()+'''QTabBar::tab{padding:9px 20px;background:#162238;border:1px solid #334155;color:#cbd5e1;border-radius:7px 7px 0 0;margin-right:4px;}QTabBar::tab:selected{background:#2563eb;color:#fff;border-color:#2563eb;}QPushButton#path{min-width:220px;}QPushButton#installed{min-width:190px;}''')
        root=QVBoxLayout(self); title=QLabel('📚 BIBLIOTHÈQUES ARDUINO'); title.setStyleSheet('font-size:14pt;font-weight:700;'); root.addWidget(title)
        self.cli_banner=QLabel(); self.cli_banner.setOpenExternalLinks(True); self.cli_banner.setWordWrap(True); self.cli_banner.setTextFormat(Qt.TextFormat.RichText)
        self.cli_install_btn=QPushButton('⬇ Installer Arduino CLI automatiquement'); self.cli_install_btn.setObjectName('primary'); self.cli_install_btn.clicked.connect(self._install_cli)
        root.addWidget(self.cli_banner); root.addWidget(self.cli_install_btn); self._refresh_cli_banner()
        self.last=QLabel('dernière vérification : jamais'); self.last.setStyleSheet('color:#94a3b8;font-size:8.5pt;'); root.addWidget(self.last)
        sr=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText('Rechercher dans le catalogue Arduino…'); self.search.setToolTip('Recherche dans le catalogue Arduino en ligne.'); self.search.returnPressed.connect(self.search_libs); sr.addWidget(self.search,1); b=QPushButton('📂 Parcourir un emplacement'); b.setObjectName('path'); b.setToolTip('Parcourir les bibliothèques présentes sur l’ordinateur.'); b.clicked.connect(self.add_path); sr.addWidget(b); root.addLayout(sr)
        self.tabs=QTabWidget(); root.addWidget(self.tabs,1); self.all_tab=self._all(); self.up_tab=self._updates(); self.dupe_tab=self._dups(); self.tabs.addTab(self.all_tab,'Toutes'); self.tabs.addTab(self.up_tab,'Mises à jour'); self.tabs.addTab(self.dupe_tab,'Doublons'); self.place_tab=self._places(); self.tabs.addTab(self.place_tab,'Emplacements'); close=QPushButton('Fermer'); close.clicked.connect(self.accept); rr=QHBoxLayout(); rr.addStretch(); rr.addWidget(close); root.addLayout(rr); self.refresh_installed()
    def _ignored(self):
        if not hasattr(self,'_ignored_cache'):
            try: self._ignored_cache=list(_v22_load_store().get('arduino_library_ignored',[]))
            except Exception: self._ignored_cache=[]
        return self._ignored_cache
    def _all_paths(self):
        ign=set(self._ignored()); out=[]
        for p in list(_v24_default_library_paths())+list(self.paths):
            if p not in out and p not in ign: out.append(p)
        return out
    def _save_places(self):
        st=_v22_load_store(); st['arduino_library_paths']=self.paths; st['arduino_library_defaults']=self.defaults; st['arduino_library_ignored']=self._ignored(); _v22_save_store(st)
    def _places(self):
        w=QWidget(); l=QVBoxLayout(w)
        intro=QLabel('Dossiers où UNO Studio cherche des bibliothèques Arduino déjà présentes sur cet ordinateur. Ajoutez-en un avec « Parcourir un emplacement » (en haut), ou lancez la recherche sur tout l’ordinateur.'); intro.setWordWrap(True); l.addWidget(intro)
        self.place_list=QListWidget(); self.place_list.itemSelectionChanged.connect(self._place_select); l.addWidget(self.place_list,1)
        row=QHBoxLayout()
        self.place_remove=QPushButton('Retirer le lien'); self.place_remove.setToolTip('Oublie cet emplacement (les fichiers ne sont pas supprimés).'); self.place_remove.setEnabled(False); self.place_remove.clicked.connect(self._remove_place)
        self.place_open=QPushButton('Ouvrir le dossier'); self.place_open.setEnabled(False); self.place_open.clicked.connect(self._open_place)
        self.place_restore=QPushButton('Restaurer les emplacements retirés'); self.place_restore.clicked.connect(self._restore_places)
        self.place_scan=QPushButton('🔍 Rechercher sur tout l’ordinateur'); self.place_scan.setObjectName('primary'); self.place_scan.clicked.connect(self._scan_computer)
        self.place_stop=QPushButton('Arrêter'); self.place_stop.setEnabled(False); self.place_stop.clicked.connect(lambda:self._scan_stop.set() if hasattr(self,'_scan_stop') else None)
        for b in (self.place_remove,self.place_open,self.place_restore): row.addWidget(b)
        row.addStretch(); row.addWidget(self.place_scan); row.addWidget(self.place_stop); l.addLayout(row)
        self.place_status=QLabel(''); self.place_status.setStyleSheet('color:#94a3b8;'); self.place_status.setWordWrap(True); l.addWidget(self.place_status)
        self.finished.connect(lambda *_: self._scan_stop.set() if hasattr(self,'_scan_stop') else None)
        self._refresh_places(); return w
    def _refresh_places(self):
        try:
            self.place_list.clear()
            for p in self._all_paths():
                try: n=len(list(Path(p).glob('*/library.properties')))
                except Exception: n=0
                it=QListWidgetItem(f'{p}    —    {n} bibliothèque(s)    [{"ajouté par vous" if p in self.paths else "détecté automatiquement"}]'); it.setData(Qt.ItemDataRole.UserRole,p); self.place_list.addItem(it)
            if not self.place_list.count(): self.place_list.addItem('Aucun emplacement connu pour le moment.')
        except Exception: pass
    def _place_select(self):
        ok=bool(self.place_list.currentItem() and self.place_list.currentItem().data(Qt.ItemDataRole.UserRole))
        self.place_remove.setEnabled(ok); self.place_open.setEnabled(ok)
    def _remove_place(self):
        it=self.place_list.currentItem(); p=it.data(Qt.ItemDataRole.UserRole) if it else None
        if not p: return
        if p in self.paths: self.paths.remove(p)
        else: self._ignored().append(p)
        self._save_places(); self._refresh_places(); self.refresh_installed()
    def _restore_places(self):
        self._ignored().clear(); self._save_places(); self._refresh_places(); self.refresh_installed()
    def _open_place(self):
        it=self.place_list.currentItem(); p=it.data(Qt.ItemDataRole.UserRole) if it else None
        if p:
            try:
                if os.name=='nt': os.startfile(p)
                else: subprocess.Popen(['xdg-open' if sys.platform!='darwin' else 'open',p])
            except Exception as e: msg_warning(self,'Emplacement',str(e))
    def _scan_computer(self):
        if getattr(self,'_scan_thread',None) and self._scan_thread.is_alive(): return
        self._scan_stop=threading.Event(); self._scan_res=[]; self._scan_info={'dirs':0,'cur':'','done':False}
        self._scan_thread=threading.Thread(target=_v24_scan_libraries,args=(self._scan_stop,self._scan_res,self._scan_info),daemon=True); self._scan_thread.start()
        self.place_scan.setEnabled(False); self.place_stop.setEnabled(True)
        self._scan_timer=QTimer(self); self._scan_timer.setInterval(400); self._scan_timer.timeout.connect(self._scan_poll); self._scan_timer.start()
    def _scan_poll(self):
        info=self._scan_info
        self.place_status.setText(f'Recherche en cours… {info.get("dirs",0)} dossiers parcourus, {len(self._scan_res)} emplacement(s) trouvé(s).')
        if not info.get('done'): return
        self._scan_timer.stop(); self.place_scan.setEnabled(True); self.place_stop.setEnabled(False)
        known=set(self._all_paths())|set(self._ignored()); new=[p for p in self._scan_res if p not in known]
        self.paths.extend(new); self._save_places(); self._refresh_places()
        self.place_status.setText(f'Recherche terminée : {len(self._scan_res)} emplacement(s) contenant des bibliothèques, dont {len(new)} nouveau(x) ajouté(s). Vous pouvez en retirer avec « Retirer le lien ».')
        self.refresh_installed()
    def _refresh_cli_banner(self):
        ok=bool(self.cli_finder())
        self.cli_banner.setVisible(not ok); self.cli_install_btn.setVisible(not ok)
        if not ok: self.cli_banner.setText('⚠ <b>Arduino CLI est introuvable.</b> <a href="'+V23_CLI_PAGE+'">Ouvrir la page officielle d’installation</a>, ou cliquez sur le bouton ci-dessous pour l’installer automatiquement.')
    def _install_cli(self):
        if _v23_install_arduino_cli(self):
            self._refresh_cli_banner()
            try: self.refresh_installed()
            except Exception: pass
    def _cli(self):
        c=self.cli_finder()
        if not c: raise RuntimeError('Arduino CLI est introuvable. Utilisez le bouton « Installer Arduino CLI » en haut de cette fenêtre.')
        return c
    def _run(self,args,timeout=180):return subprocess.run([self._cli()]+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    def _clean(self,s):return re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',s or '').replace('\r','')
    def _all(self):
        w=QWidget(); l=QHBoxLayout(w); self.all_list=QListWidget(); self.all_list.itemSelectionChanged.connect(self._all_select); l.addWidget(self.all_list,2); r=QVBoxLayout(); self.details=QPlainTextEdit(); self.details.setReadOnly(True); r.addWidget(self.details,1); row=QHBoxLayout(); u=QPushButton('Mettre à jour'); d=QPushButton('Désinstaller'); d.setObjectName('danger'); u.clicked.connect(self.upgrade); d.clicked.connect(self.uninstall); row.addWidget(u); row.addWidget(d); r.addLayout(row); l.addLayout(r,3); self.up_btn=u; self.del_btn=d; return w
    def _updates(self):
        w=QWidget(); l=QVBoxLayout(w); self.updates=QListWidget(); l.addWidget(self.updates,1); row=QHBoxLayout(); chk=QPushButton('Vérifier maintenant'); chk.clicked.connect(self.refresh_updates); one=QPushButton('Mettre à jour la sélection'); one.clicked.connect(self.upgrade_selected); row.addWidget(chk); row.addStretch(); row.addWidget(one); l.addLayout(row); return w
    def _dups(self):
        w=QWidget(); l=QVBoxLayout(w); self.dups=QListWidget(); self.dups.itemSelectionChanged.connect(self.pick_dup); l.addWidget(self.dups,1); l.addWidget(QLabel('Priorité pour ce groupe :')); self.def_combo=QComboBox(); l.addWidget(self.def_combo); b=QPushButton('⭐ Définir par défaut'); b.setObjectName('primary'); b.clicked.connect(self.save_default); l.addWidget(b); return w
    def refresh_installed(self):
        try:
            r=self._run(['lib','list'],60); out=self._clean(r.stdout+'\n'+r.stderr); self.installed={}
            for line in out.splitlines():
                m=re.match(r'^\s*([^\s]+)\s+(\S+)',line.strip());
                if m and m.group(1).lower() not in ('name','library'):self.installed[m.group(1)]={'version':m.group(2),'raw':line.strip()}
            # Ajoute aussi les bibliothèques trouvées dans les emplacements locaux connus.
            for root in self._all_paths():
                try:
                    rp=Path(root)
                    if not rp.is_dir(): continue
                    for prop in rp.glob('*/library.properties'):
                        vals={}
                        for line in prop.read_text(encoding='utf-8',errors='ignore').splitlines():
                            if '=' in line:
                                k,v=line.split('=',1); vals[k.strip()]=v.strip()
                        name=vals.get('name') or prop.parent.name; ver=vals.get('version','local')
                        if name not in self.installed:self.installed[name]={'version':ver,'raw':f'{name} {ver} — local : {prop.parent}'}
                except Exception: pass
            self.last.setText('dernière vérification : '+datetime.datetime.now().strftime('%d/%m/%Y %H:%M')); self.all_list.clear()
            for n,v in sorted(self.installed.items(),key=lambda kv:kv[0].lower()):self.all_list.addItem(f'{n} — {v["version"]}')
            self.refresh_updates(); self.refresh_duplicates()
        except Exception as e:self.details.setPlainText('Impossible de lire les bibliothèques Arduino.\n\n'+str(e))
    def _all_select(self):
        it=self.all_list.currentItem(); self.current=it.text().split(' — ',1)[0] if it else ''; self.details.setPlainText(self.installed.get(self.current,{}).get('raw',self.current)); self.up_btn.setEnabled(bool(self.current)); self.del_btn.setEnabled(bool(self.current))
    def search_libs(self):
        q=self.search.text().strip()
        if not q:return
        try:
            r=self._run(['lib','search',q],90); out=self._clean(r.stdout+'\n'+r.stderr); self.details.setPlainText(out or 'Aucun résultat.'); self.all_list.addItem('--- Résultats ---')
            for line in out.splitlines():
                if line.strip():self.all_list.addItem('› '+line.strip())
        except Exception as e:self.details.setPlainText('Recherche impossible.\n\n'+str(e))
    def _act(self,cmd,name):
        if not name:return
        try:
            r=self._run(cmd+[name]); out=self._clean(r.stdout+'\n'+r.stderr); self.details.setPlainText(out or 'Opération terminée.');
            if r.returncode!=0:msg_warning(self,'Bibliothèque Arduino',out[-5000:] or 'Opération échouée.')
            self.refresh_installed()
        except Exception as e:msg_warning(self,'Bibliothèque Arduino',str(e))
    def upgrade(self):self._act(['lib','upgrade'],self.current)
    def uninstall(self):
        if self.current and msg_question(self,'Désinstaller',f'Désinstaller « {self.current} » ?')==QMessageBox.StandardButton.Yes:self._act(['lib','uninstall'],self.current)
    def refresh_updates(self):
        try:
            r=self._run(['lib','outdated'],90); out=self._clean(r.stdout+'\n'+r.stderr); self.updates.clear()
            for line in out.splitlines():
                if line.strip() and not line.lower().startswith(('name','library')):self.updates.addItem(line.strip())
            if not self.updates.count():self.updates.addItem('Aucune bibliothèque à mettre à jour.')
        except Exception as e:self.updates.clear();self.updates.addItem('Vérification impossible : '+str(e))
    def upgrade_selected(self):
        it=self.updates.currentItem();
        if not it:return
        name=re.split(r'\s{2,}|\s+\|',it.text().strip())[0]
        name in self.installed and self._act(['lib','upgrade'],name)
    def _key(self,s):return re.sub(r'[^a-z0-9]+','',s.lower())
    def refresh_duplicates(self):
        g={}
        for n in self.installed:g.setdefault(self._key(n),[]).append(n)
        self.dupe_groups={k:v for k,v in g.items() if len(v)>1};self.dups.clear()
        for vals in self.dupe_groups.values():self.dups.addItem(' / '.join(vals))
    def pick_dup(self):
        it=self.dups.currentItem();self.def_combo.clear();vals=self.dupe_groups.get(self._key(it.text().split(' / ')[0]),[]) if it else [];self.def_combo.addItems(vals)
    def save_default(self):
        it=self.dups.currentItem();val=self.def_combo.currentText().strip();
        if not it or not val:return
        key=self._key(it.text().split(' / ')[0]);self.defaults[key]=val;st=_v22_load_store();st['arduino_library_defaults']=self.defaults;st['arduino_library_paths']=self.paths;_v22_save_store(st);msg_information(self,'Bibliothèque prioritaire','Choix enregistré pour ce groupe.')
    def add_path(self):
        path=QFileDialog.getExistingDirectory(self,'Choisir le dossier des bibliothèques Arduino')
        if not path:return
        path=str(Path(path).resolve());
        if path not in self.paths:self.paths.append(path)
        st=_v22_load_store();st['arduino_library_paths']=self.paths;st['arduino_library_defaults']=self.defaults;_v22_save_store(st);self._refresh_places();self.refresh_installed();msg_information(self,'Emplacement ajouté','UNO Studio mémorisera cet emplacement sans déplacer les bibliothèques.')

class V22SerialPlotter(QWidget):
    def __init__(self,parent=None):super().__init__(parent);self.values=[];self.setMinimumHeight(260);self.setStyleSheet('background:#050b14;')
    def add_value(self,v):
        try:self.values=(self.values+[float(v)])[-240:];self.update()
        except Exception:pass
    def paintEvent(self,event):
        light=self.palette().window().color().lightness()>150;p=QPainter(self);p.fillRect(self.rect(),QColor('#f8fafc' if light else '#050b14'));r=self.rect().adjusted(30,18,12,28);p.setRenderHint(QPainter.RenderHint.Antialiasing,True);p.setPen(QPen(QColor('#cbd5e1' if light else '#26364d'),1))
        for i in range(6):y=r.top()+i*r.height()/5;p.drawLine(r.left(),int(y),r.right(),int(y))
        if len(self.values)>1:
            lo=min(self.values);hi=max(self.values);span=max(1e-9,hi-lo);path=QPainterPath()
            for i,v in enumerate(self.values):
                x=r.left()+i*r.width()/max(1,len(self.values)-1);y=r.bottom()-((v-lo)/span)*r.height();path.moveTo(x,y) if i==0 else path.lineTo(x,y)
            p.setPen(QPen(QColor('#2563eb' if light else '#60a5fa'),2));p.drawPath(path)
        p.setPen(QColor('#94a3b8'));p.drawText(8,16,'Traceur série');p.end()

class V22SerialDialog(QDialog):
    def __init__(self,parent):
        super().__init__(parent);self.main=parent;self.setWindowTitle('Moniteur série / Traceur série');self.resize(920,640);self.setStyleSheet(_dialog_style());self.timer=QTimer(self);self.timer.setInterval(60);self.timer.timeout.connect(self.poll);root=QVBoxLayout(self);top=QHBoxLayout();top.addWidget(QLabel('Port : '+str(parent.port.currentData() or 'Aucun')));top.addWidget(QLabel('Baud :'));self.baud=QComboBox();self.baud.addItems(['9600','19200','38400','57600','115200']);top.addWidget(self.baud);self.btn=QPushButton('Connecter');self.btn.clicked.connect(self.toggle);top.addWidget(self.btn);top.addStretch();root.addLayout(top);self.tabs=QTabWidget();self.console=QPlainTextEdit();self.console.setReadOnly(True);self.plot=V22SerialPlotter();self.tabs.addTab(self.console,'Moniteur série');self.tabs.addTab(self.plot,'Traceur série');root.addWidget(self.tabs,1);row=QHBoxLayout();self.input=QLineEdit();self.input.setPlaceholderText('Commande / texte à envoyer…');send=QPushButton('Envoyer');send.setObjectName('primary');send.clicked.connect(self.send);row.addWidget(self.input,1);row.addWidget(send);root.addLayout(row);self.timer.start()
    def toggle(self):
        try:
            import serial
            if self.main.serial:self.main.serial.close();self.main.serial=None;self.btn.setText('Connecter');return
            dev=self.main.port.currentData();
            if not dev:msg_warning(self,'Moniteur série','Aucun port COM sélectionné.');return
            self.main.serial=serial.Serial(dev,int(self.baud.currentText()),timeout=.02);self.btn.setText('Déconnecter');self.console.appendPlainText('Connecté à '+str(dev))
        except Exception as e:msg_warning(self,'Connexion série',self.main._v22_friendly_serial_error(e))
    def poll(self):
        ser=getattr(self.main,'serial',None)
        if not ser:return
        try:
            while ser.in_waiting:
                line=ser.readline().decode(errors='replace').rstrip();
                if line:self.console.appendPlainText(line);nums=re.findall(r'[-+]?(?:\d+\.\d+|\d+)',line);nums and self.plot.add_value(nums[-1])
        except Exception as e:
            try:ser.close()
            except Exception:pass
            self.main.serial=None;self.btn.setText('Connecter');self.console.appendPlainText('Connexion série perdue : '+str(e))
    def send(self):
        ser=getattr(self.main,'serial',None)
        if not ser:msg_warning(self,'Moniteur série','Connecte d’abord la carte Arduino.');return
        try:txt=self.input.text();ser.write((txt+'\n').encode());self.console.appendPlainText('→ '+txt);self.input.clear()
        except Exception as e:self.console.appendPlainText('Erreur : '+self.main._v22_friendly_serial_error(e))

class AIMessageWidget(QFrame):
    # Classe fusionnée (V23) : regroupe les couches AIMessageWidget, V18AIMessageWidget, V19CompleteAIMessageWidget, V19_2AIMessageWidget, V19_4AIMessageWidget, V19_5AIMessageWidget, V19_7AIMessageWidget, V20_3AIMessageWidget, V21AIMessageWidget, V21_1AIMessageWidget, V21_2AIMessageWidget, V22AIMessageWidget.
    # Bulle moderne pour un message utilisateur ou assistant, avec copie et lecture vocale.
    # Bulle V18 avec menu d'actions sans surcharger l'affichage.
    # Message V19 avec palette lisible en clair et en sombre.
    # Messages V19.2 : hauteur réellement ajustée au contenu, sans gros vide.
    # Message V19.4 : largeur responsive et hauteur compacte sans espace inutile.
    # Bulles responsives : réponse IA quasi pleine largeur, messages courts compacts.
    # Bulle responsive V19.7 : largeur liée au panneau et hauteur compacte.
    # Supprime tout fond parasite derrière les libellés Vous / IA.
    # ---- couche AIMessageWidget
    def _L0_init__(self, role, text, display_name, copy_callback, speak_callback=None, parent=None):
        super().__init__(parent); self.role=role; self.message_text=text or ''
        self.setObjectName('AIUserBubble' if role=='user' else 'AIAssistantBubble')
        self.setSizePolicy(QSizePolicy.Policy.Preferred if role=='user' else QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Maximum)
        self.setMaximumWidth(560 if role=='user' else 2000)
        self.setStyleSheet('#AIUserBubble{background:#173d6e;border:1px solid #356fae;border-radius:13px;} #AIAssistantBubble{background:#0c1727;border:1px solid #26364d;border-radius:13px;}')
        outer=QVBoxLayout(self); outer.setContentsMargins(12,9,12,8); outer.setSpacing(6)
        who=QLabel('Vous' if role=='user' else display_name); who.setStyleSheet('color:#9cc7ff;font-weight:700;font-size:8.5pt;'); outer.addWidget(who)
        if role=='assistant': self._add_assistant_content(outer,text,copy_callback)
        else:
            viewer=AIMessageText(text,False,self); viewer.setStyleSheet('QTextBrowser{background:transparent;border:none;padding:0;margin:0;color:#f8fafc;font-size:10pt;}'); outer.addWidget(viewer)
        actions=QHBoxLayout(); actions.setContentsMargins(0,0,0,0); actions.setSpacing(5); actions.addStretch()
        self.copy_btn=QPushButton('⧉  Copier'); self.copy_btn.setFixedHeight(28); self.copy_btn.setToolTip('Copier ce message'); self.copy_btn.clicked.connect(lambda:copy_callback(self.message_text,self.copy_btn)); actions.addWidget(self.copy_btn)
        self.read_btn=None
        if role=='assistant' and speak_callback:
            self.read_btn=QPushButton(); self.read_btn.setIcon(make_ai_icon('speaker','#f4c95d')); self.read_btn.setIconSize(QSize(17,17)); self.read_btn.setFixedSize(30,28); self.read_btn.setToolTip('Lire cette réponse')
            self.read_btn.setStyleSheet('QPushButton{background:#162238;border:1px solid #475569;border-radius:7px;padding:0;} QPushButton:hover{border-color:#f4c95d;background:#203555;}')
            self.read_btn.clicked.connect(lambda:speak_callback(self.message_text,self.read_btn)); actions.addWidget(self.read_btn)
        outer.addLayout(actions)
    def _add_assistant_content(self,outer,text,copy_callback):
        pos=0; pattern=re.compile(r'```(?:[^\n]*)\n?(.*?)```',re.S)
        for match in pattern.finditer(text or ''):
            prose=(text or '')[pos:match.start()]
            if prose.strip(): outer.addWidget(AIMessageText(prose,False,self))
            code=match.group(1).strip('\n'); block=QWidget(self); box=QVBoxLayout(block); box.setContentsMargins(0,0,0,0); box.setSpacing(4)
            box.addWidget(AIMessageText(code,True,block)); copy_code=QPushButton('⧉  Copier le code'); copy_code.setFixedHeight(28); copy_code.setToolTip('Copier uniquement ce code'); copy_code.clicked.connect(lambda checked=False,c=code,b=copy_code:copy_callback(c,b))
            rr=QHBoxLayout(); rr.addStretch(); rr.addWidget(copy_code); box.addLayout(rr); outer.addWidget(block); pos=match.end()
        rest=(text or '')[pos:]
        if rest.strip() or pos==0: outer.addWidget(AIMessageText(rest,False,self))
    # ---- couche V18AIMessageWidget
    def _L1_init__(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regenerate=None, continue_callback=None):
        self._L0_init__(role,text,display_name,copy_callback,speak_callback,parent)
        if role=='assistant':
            rows=self.findChildren(QHBoxLayout); row=rows[-1] if rows else None
            if row is not None:
                more=QPushButton('⋯'); more.setFixedSize(30,28); more.setToolTip('Autres actions sur cette réponse')
                more.setStyleSheet('QPushButton{background:#162238;border:1px solid #475569;border-radius:7px;color:#dbeafe;font-weight:700;font-size:13pt;} QPushButton:hover{border-color:#60a5fa;background:#203555;}')
                menu=QMenu(more); menu.setStyleSheet("QMenu{background:#0b1220;color:#f8fafc;border:1px solid #334155;} QMenu::item{padding:8px 14px;} QMenu::item:selected{background:#1d4ed8;}")
                cp=QAction('⧉  Copier',menu); cp.triggered.connect(lambda:copy_callback(text,more)); menu.addAction(cp)
                if regenerate:
                    rg=QAction('↻  Régénérer',menu); rg.triggered.connect(regenerate); menu.addAction(rg)
                if continue_callback:
                    ct=QAction('↳  Continuer la réponse',menu); ct.triggered.connect(continue_callback); menu.addAction(ct)
                more.setMenu(menu); row.addWidget(more)
    # ---- couche V19CompleteAIMessageWidget
    def _L2_init__(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regenerate=None, continue_callback=None):
        self._L1_init__(role, text, display_name, copy_callback, speak_callback, parent, regenerate, continue_callback)
        self.apply_theme()
    def _L2_apply_theme(self):
        light = _v19_is_light(self)
        if light:
            if self.role == 'user':
                self.setStyleSheet('#AIUserBubble{background:#e8f1ff;border:1px solid #c7dbf5;border-radius:13px;} QPushButton{background:#ffffff;color:#1f2937;border:1px solid #cbd5e1;border-radius:7px;padding:5px 9px;} QPushButton:hover{background:#eff6ff;border-color:#2563eb;}')
            else:
                self.setStyleSheet('#AIAssistantBubble{background:#ffffff;border:1px solid #d5dde8;border-radius:13px;} QPushButton{background:#f8fafc;color:#1f2937;border:1px solid #cbd5e1;border-radius:7px;padding:5px 9px;} QPushButton:hover{background:#eff6ff;border-color:#2563eb;}')
        else:
            self.setStyleSheet('#AIUserBubble{background:#173d6e;border:1px solid #356fae;border-radius:13px;} #AIAssistantBubble{background:#0c1727;border:1px solid #26364d;border-radius:13px;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:7px;padding:5px 9px;} QPushButton:hover{border-color:#60a5fa;background:#203555;}')
        for browser in self.findChildren(QTextBrowser):
            browser.setStyleSheet('QTextBrowser{background:transparent;border:none;padding:0;margin:0;color:%s;font-size:10pt;}' % ('#1f2937' if light else '#f1f5f9'))
    # ---- couche V19_2AIMessageWidget
    def _L3_init__(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regenerate=None, continue_callback=None):
        self._L2_init__(role, text, display_name, copy_callback, speak_callback, parent, regenerate, continue_callback)
        self._compact_message_height()
        QTimer.singleShot(0, self._compact_message_height)
        QTimer.singleShot(80, self._compact_message_height)
    # ---- couche V19_4AIMessageWidget
    # ---- couche V19_5AIMessageWidget
    def resizeEvent(self, event):
        # Pas de timer ici : le panneau parent gère les recalculs après le redimensionnement.
        QFrame.resizeEvent(self, event)
    # ---- couche V19_7AIMessageWidget
    def _v197_available_width(self):
        parent = self.parentWidget()
        try:
            return max(220, parent.width() - 22) if parent is not None else 700
        except Exception:
            return 700
    # ---- couche V20_3AIMessageWidget
    # ---- couche V21AIMessageWidget
    def _available_width(self):
        try:
            p = self.parentWidget()
            if p is None:
                return 760
            return max(140, p.width() - 18)
        except Exception:
            return 760
    def _compact_message_height(self):
        try:
            width = self._responsive_widths(); self.setMinimumWidth(0); self.setMaximumWidth(width); self.setFixedWidth(width); lay = self.layout()
            if lay: lay.setContentsMargins(12, 7, 12, 7); lay.setSpacing(4)
            for browser in self.findChildren(QTextBrowser):
                browser.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); browser.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth); browser.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere); browser.setMinimumWidth(0); browser.setMaximumWidth(max(140, width - 24)); browser.setFixedWidth(max(140, width - 24))
                try: browser.document().setTextWidth(max(110, width - 44)); dh = float(browser.document().documentLayout().documentSize().height())
                except Exception: dh = 28
                code = browser.objectName() == 'AICodeBlock'; cap = 430 if code else 600; minimum = 42 if code else 28; browser.setFixedHeight(max(minimum, min(cap, int(dh + (20 if code else 16)))))
            if lay: lay.activate()
            self.adjustSize()
        except Exception: pass
    # ---- couche V21_1AIMessageWidget
    def _chat_viewport_width(self):
        try:
            w=self.parentWidget()
            while w is not None and not isinstance(w,QScrollArea): w=w.parentWidget()
            if isinstance(w,QScrollArea): return max(180,w.viewport().width()-w.verticalScrollBar().width()-12)
        except Exception: pass
        return max(180,getattr(self.parentWidget(),'width',lambda:760)()-20)
    def _responsive_widths(self):
        a=self._chat_viewport_width()
        if self.role=='assistant': return max(180,min(1100,int(a*.94)))
        try:
            fm=QFontMetrics(self.font()); longest=max((fm.horizontalAdvance(x) for x in (self.message_text or 'Bonjour').splitlines()),default=0); return max(150,min(int(a*.84),max(210,longest+56)))
        except Exception: return max(150,int(a*.82))
    def refresh_responsive_size(self):
        try:
            width=min(self._responsive_widths(),self._chat_viewport_width()); self.setMinimumWidth(0); self.setMaximumWidth(width); self.setFixedWidth(width)
            lay=self.layout()
            if lay: lay.setContentsMargins(12,7,12,7); lay.setSpacing(4)
            for browser in self.findChildren(QTextBrowser):
                browser.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); browser.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth); browser.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
                bw=max(140,width-24); browser.setMinimumWidth(0); browser.setMaximumWidth(bw); browser.setFixedWidth(bw)
                try: browser.document().setTextWidth(max(110,bw-12)); dh=float(browser.document().documentLayout().documentSize().height())
                except Exception: dh=28
                code=browser.objectName()=='AICodeBlock'; browser.setFixedHeight(max(38 if code else 30,min(440 if code else 760,int(dh+(20 if code else 16)))))
            if lay: lay.activate()
            self.adjustSize()
        except Exception as e: _v21_log('Reflow bulle V21.1 : '+repr(e))
    # ---- couche V21_2AIMessageWidget
    def apply_theme(self):
        self._L2_apply_theme()
        try:
            light = _v211_exec_light(self)
        except Exception:
            try: light = _v19_is_light(self)
            except Exception: light = False
        for lab in self.findChildren(QLabel):
            color = '#2563eb' if (self.role=='user' and light) else ('#1d4ed8' if self.role=='user' else ('#2563eb' if light else '#9cc7ff'))
            lab.setStyleSheet(f'QLabel{{background:transparent;border:0;color:{color};font-weight:700;font-size:8.5pt;}}')
    # ---- couche V22AIMessageWidget
    def __init__(self,role,text,display_name,copy_callback,speak_callback=None,parent=None,regen_callback=None,cont_callback=None):
        self.v22_raw_text=text or '';clean=re.sub(r'\[UNO_PROPOSAL\].*?\[/UNO_PROPOSAL\]','',self.v22_raw_text,flags=re.S).strip();self._L3_init__(role,clean,display_name,copy_callback,speak_callback,parent,regen_callback,cont_callback);QTimer.singleShot(0,self.apply_v22_style)
    def _panel(self):return getattr(self.parentWidget(),'_v22_ai_panel',None) if self.parentWidget() else None
    def apply_v22_style(self):
        try:
            panel=self._panel();d=panel.get_ai_colors(panel.current) if panel else {'ai_bg':'#0b1628','ai_border':'#26364d','user_bg':'#173d6e','user_border':'#356fae'};bg=d['user_bg'] if self.role=='user' else d['ai_bg'];border=d['user_border'] if self.role=='user' else d['ai_border'];self.setStyleSheet(f'background:{bg};border:1px solid {border};border-radius:12px;')
            for br in self.findChildren(QTextBrowser):
                br.setStyleSheet('QTextBrowser{background:transparent;border:0;color:#e5e7eb;}')
                try:br.document().setDefaultStyleSheet('table{border-collapse:collapse;}th,td{border:1px solid #475569;padding:5px 8px;}th{background:#162238;color:white;}td{background:transparent;color:#e5e7eb;}')
                except Exception:pass
            if self.role=='assistant' and '[UNO_PROPOSAL]' in self.v22_raw_text:self._add_proposal_actions(panel)
        except Exception:pass
    def _add_proposal_actions(self,panel):
        if getattr(self,'_v22_proposal_added',False):return
        self._v22_proposal_added=True;payload={};m=re.search(r'\[UNO_PROPOSAL\](.*?)\[/UNO_PROPOSAL\]',self.v22_raw_text,re.S)
        if m:
            try:payload=json.loads(m.group(1).strip())
            except Exception:payload={}
        row=QHBoxLayout();row.addStretch();v=QPushButton('Voir la proposition');a=QPushButton('Appliquer');v.setFixedHeight(30);a.setFixedHeight(30);row.addWidget(v);row.addWidget(a);self.layout().addLayout(row);v.clicked.connect(lambda:panel.main.show_ai_proposal(payload));a.clicked.connect(lambda:panel.main.apply_ai_proposal(payload))

class AIPanel(QWidget):
    # Classe fusionnée (V23) : regroupe les couches AIPanel, V18AIPanel, V19AIPanel, V19CompleteAIPanel, V19_2AIPanel, V19_4AIPanel, V19_5AIPanel, V19_6AIPanel, V19_7AIPanel, V20_3AIPanel, V21AIPanel, V21_1AIPanel, V21_2AIPanel, V22AIPanel.
    # Panneau IA : discussion, profils, modèles, voix, historique et options d'assistance.
    # Panneau IA V19 : recherche historique, paramètres expliqués et voix Windows robuste.
    # V19 complète : navigation, états vides, logos adaptatifs et chat pratique.
    # V19.2 : corrections fiables pour voix, historique, défilement et saisie.
    # V19.4 : garde V19.2 et corrige l'accueil, le resize et les largeurs responsives.
    # V19.5 : corrige uniquement la saisie, les bulles, l'accueil et le resize.
    # V19.6 : correctifs ciblés sur les erreurs V19.5 et le confort d'affichage.
    # V19.7 : correctifs d'ergonomie sans changer le moteur IA.
    # ---- couche AIPanel
    voice_error = Signal(str)
    voice_result = Signal(str)
    _L0_DEFAULT_ASSISTANT_SETTINGS = {
        'level': 'Standard', 'style': 'Normal',
        'include_block': True, 'include_diagram': False, 'include_code': False,
        'include_libraries': False, 'include_board': False, 'include_port': False,
        'include_compile_errors': False, 'include_serial': False,
        'debug': False, 'voice_input': True, 'read_responses': True, 'auto_read': False,
    }
    def _L0_init__(self, main):
        super().__init__()
        self.main = main
        self.ai_data = self.load_ai_data()
        self.current = ''
        self.current_session = None
        self.last_failed_text = ''
        self.last_error = None
        self._api_request_provider = ''
        self.last_assistant_text = ''
        self._voice_stop = None
        self._voice_chunks = []
        self._voice_listening = False
        self._tts_process = None
        self._tts_paused = False
        self._tts_button = None
        self._tts_text = ''
        self._tts_watch = QTimer(self)
        self._tts_watch.setInterval(200)
        self._tts_watch.timeout.connect(self._check_tts_process)
        self.build()
        self.voice_error.connect(self._voice_error)
        self.voice_result.connect(self._voice_result)
        self.refresh_providers()
    def load_ai_data(self):
        try:
            d = json.loads(AI_FILE.read_text(encoding='utf-8'))
            if not isinstance(d, dict):
                raise ValueError
        except Exception:
            d = {}
        _v23_plain = isinstance(d, dict) and _v23_ai_has_plain(d)
        if isinstance(d, dict):
            d = _v23_ai_transform(d, v23_decrypt)
        d.setdefault('providers', {})
        d.setdefault('custom', {})
        d.setdefault('top', [])
        d.setdefault('conversations', {})
        for name, cfg in AI_BUILTINS.items():
            slot = d['providers'].get(cfg['key'])
            if isinstance(slot, dict):
                if 'api_key' not in slot:
                    old = slot.get('key', '')
                    slot['api_key'] = old if old and old != cfg['key'] else ''
                slot.pop('key', None)
                if name == 'Gemini':
                    saved_ep = str(slot.get('endpoint', '')).strip()
                    if (('generativelanguage.googleapis.com' in saved_ep) and
                        ('generateContent' in saved_ep or '/v1/interactions' in saved_ep or '/v1beta/interactions' not in saved_ep)) or not saved_ep:
                        slot['endpoint'] = cfg['endpoint']
                if not slot.get('api_key'):
                    slot['valid'] = False
        for name, slot in list(d['custom'].items()):
            if not isinstance(slot, dict):
                d['custom'].pop(name, None)
                continue
            if 'api_key' not in slot:
                slot['api_key'] = slot.get('key', '')
            slot.pop('key', None)
            if slot.get('base_provider') in AI_BUILTINS:
                base = AI_BUILTINS[slot['base_provider']]
                slot.setdefault('endpoint', base['endpoint'])
                slot.setdefault('model', base['model'])
                slot.setdefault('logo', slot['base_provider'])
                slot.setdefault('display_name', name)
            if not slot.get('api_key'):
                slot['valid'] = False
        if _v23_plain:
            try: AI_FILE.write_text(json.dumps(_v23_ai_transform(d, v23_encrypt), ensure_ascii=False, indent=2), encoding='utf-8')
            except Exception: pass
        return d
    def save_ai_data(self):
        AI_FILE.write_text(json.dumps(_v23_ai_transform(self.ai_data, v23_encrypt), ensure_ascii=False, indent=2), encoding='utf-8')
    def all_names(self):
        return list(AI_BUILTINS) + list(self.ai_data.get('custom', {}))
    def provider_base(self, name):
        if name in AI_BUILTINS:
            return name
        slot = self.ai_data.get('custom', {}).get(name, {})
        base = slot.get('base_provider') if isinstance(slot, dict) else None
        return base if base in AI_BUILTINS else None
    def display_name(self, name):
        if name in AI_BUILTINS:
            return name
        slot = self.ai_data.get('custom', {}).get(name, {})
        return str(slot.get('display_name') or name)
    def is_integrated_profile(self, name):
        return self.provider_base(name) in AI_BUILTINS
    def assistant_settings_for(self, name):
        defaults = dict(self.DEFAULT_ASSISTANT_SETTINGS)
        c = (self.ai_data.get('custom', {}).get(name, {}) if name not in AI_BUILTINS
             else self.ai_data.get('providers', {}).get(AI_BUILTINS[name]['key'], {}))
        saved = c.get('assistant_settings', {}) if isinstance(c, dict) else {}
        defaults.update(saved if isinstance(saved, dict) else {})
        return defaults
    def save_assistant_settings(self, name, settings):
        if not name:
            return
        if name in AI_BUILTINS:
            slot = self.ai_data.setdefault('providers', {}).setdefault(AI_BUILTINS[name]['key'], {})
        else:
            slot = self.ai_data.setdefault('custom', {}).setdefault(name, {})
        slot['assistant_settings'] = dict(settings)
        self.save_ai_data()
    def model_choices(self, name):
        base = self.provider_base(name) or name
        choices = list(AI_MODEL_PRESETS.get(base, []))
        if base in AI_BUILTINS and name == base:
            slot = self.ai_data.get('providers', {}).get(AI_BUILTINS[base]['key'], {})
        else:
            slot = self.ai_data.get('custom', {}).get(name, {})
        custom = slot.get('models', []) if isinstance(slot, dict) else []
        for value in custom:
            if isinstance(value, dict):
                label = str(value.get('label') or value.get('id') or '').strip()
                mid = str(value.get('id') or '').strip()
            else:
                label = str(value).strip()
                mid = label
            if mid and all(mid != existing_id for _, existing_id in choices):
                choices.append((label or mid, mid))
        current = self.cfg_for(name).get('model', '').strip() if name else ''
        if current and all(current != mid for _, mid in choices):
            choices.append((current, current))
        return choices
    def save_model_choice(self, name, label, model_id):
        model_id = str(model_id or '').strip()
        label = str(label or model_id).strip()
        if not model_id:
            return
        if name in AI_BUILTINS:
            slot = self.ai_data.setdefault('providers', {}).setdefault(AI_BUILTINS[name]['key'], {})
        else:
            slot = self.ai_data.setdefault('custom', {}).setdefault(name, {})
        models = slot.setdefault('models', [])
        if not any((m.get('id') if isinstance(m, dict) else str(m)) == model_id for m in models):
            models.append({'label': label, 'id': model_id})
        self.save_ai_data()
    def cfg_for(self, name):
        base = self.provider_base(name)
        if name in AI_BUILTINS:
            c = AI_BUILTINS[name].copy()
            d = self.ai_data.get('providers', {}).get(c['key'], {})
            c.update(d)
            c['api_key'] = d.get('api_key', '')
            c['provider_base'] = name
            return c
        d = self.ai_data.get('custom', {}).get(name, {})
        if base in AI_BUILTINS:
            c = AI_BUILTINS[base].copy()
            c.update(d)
            c['api_key'] = d.get('api_key', '')
            c['provider_base'] = base
            c['integrated'] = True
            return c
        return d
    def is_valid(self, name):
        c = self.cfg_for(name)
        return bool(c.get('api_key') and c.get('valid'))
    def status_symbol(self, name):
        c = self.cfg_for(name)
        if not c.get('api_key'):
            return ''
        if c.get('valid'):
            return '✅'
        if c.get('last_error_kind') in ('rate_limit', 'server', 'network'):
            return '⚠️'
        return '❌'
    def _L0_build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 8, 10, 8)
        outer.setSpacing(7)
        head = QHBoxLayout()
        head.setSpacing(5)
        self.info_btn = QPushButton('ⓘ')
        self.info_btn.setFixedSize(34, 34)
        self.info_btn.setToolTip('Afficher les informations du bloc')
        self.info_btn.clicked.connect(lambda: self.main.show_right_page(False))
        head.addWidget(self.info_btn)
        self.logo_row = QHBoxLayout()
        self.logo_row.setSpacing(5)
        head.addLayout(self.logo_row)
        self.arrow_btn = QPushButton('▾')
        self.arrow_btn.setFixedSize(34, 34)
        self.arrow_btn.setToolTip('Choisir une autre IA')
        self.arrow_btn.setAccessibleName('Choisir une autre IA')
        self.arrow_btn.setStyleSheet("QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:9px;font-size:13pt;font-weight:700;padding:0;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton:pressed{background:#1d4ed8;}")
        self.arrow_btn.clicked.connect(self.show_provider_menu)
        head.addWidget(self.arrow_btn)
        head.addStretch()
        self.discussion_btn = QPushButton('☰')
        self.discussion_btn.setFixedSize(34, 34)
        self.discussion_btn.setToolTip('Historique des discussions')
        self.discussion_btn.clicked.connect(self.open_history)
        head.addWidget(self.discussion_btn)
        self.settings_btn = QPushButton('⚙')
        self.settings_btn.setFixedSize(34, 34)
        self.settings_btn.setToolTip('Paramètres de l’IA')
        self.settings_btn.clicked.connect(self.open_settings)
        head.addWidget(self.settings_btn)
        outer.addLayout(head)
        title_row = QHBoxLayout()
        title_row.setSpacing(7)
        self.title_star = QLabel('✦')
        self.title_star.setStyleSheet('font-weight:700;color:#f8fafc;font-size:13pt;')
        title_row.addWidget(self.title_star)
        self.title_label = QLabel('ASSISTANT IA')
        self.title_label.setStyleSheet('font-weight:700;color:#e2e8f0;font-size:10pt;')
        title_row.addWidget(self.title_label)
        self.current_ai_label = QLabel('')
        self.current_ai_label.setStyleSheet('font-family:"Trebuchet MS";font-weight:700;font-style:italic;color:#f4c95d;font-size:10pt;padding-left:3px;')
        title_row.addWidget(self.current_ai_label)
        title_row.addStretch()
        outer.addLayout(title_row)
        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)

        self.chat_page = QWidget()
        cp = QVBoxLayout(self.chat_page)
        cp.setContentsMargins(0, 0, 0, 0)
        cp.setSpacing(7)
        self.context = QLabel('')
        self.context.setWordWrap(True)
        self.context.setStyleSheet('color:#94a3b8;background:#0b1220;border:1px solid #243247;border-radius:6px;padding:7px;')
        cp.addWidget(self.context)
        self.chat_scroll=QScrollArea(); self.chat_scroll.setWidgetResizable(True); self.chat_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.chat_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.chat_scroll.setStyleSheet('QScrollArea{background:#050b14;border:1px solid #1e293b;border-radius:7px;} QWidget#message_container{background:#050b14;}')
        self.message_container=QWidget(); self.message_container.setObjectName('message_container')
        self.message_layout=QVBoxLayout(self.message_container); self.message_layout.setContentsMargins(8,8,8,8); self.message_layout.setSpacing(9); self.message_layout.addStretch()
        self.chat_scroll.setWidget(self.message_container); cp.addWidget(self.chat_scroll,1)
        self.chat_error=QLabel(''); self.chat_error.setWordWrap(True); self.chat_error.setStyleSheet('QLabel{color:#fbbf24;background:#1f2937;border:1px solid #92400e;border-radius:6px;padding:7px;}'); self.chat_error.hide(); cp.addWidget(self.chat_error)
        erow=QHBoxLayout(); self.retry_btn=QPushButton('🔄 Réessayer'); self.retry_btn.clicked.connect(self.retry_last); self.retry_btn.hide(); erow.addWidget(self.retry_btn); self.error_settings_btn=QPushButton('⚙ Paramètres'); self.error_settings_btn.clicked.connect(self.open_settings); self.error_settings_btn.hide(); erow.addWidget(self.error_settings_btn); self.error_details_btn=QPushButton('▸ Détails techniques'); self.error_details_btn.clicked.connect(self.show_last_error_details); self.error_details_btn.hide(); erow.addWidget(self.error_details_btn); erow.addStretch(); cp.addLayout(erow)
        action_row=QHBoxLayout(); self.explain_btn=QPushButton('💡 Expliquer le bloc'); self.explain_btn.clicked.connect(self.explain_selected_block); action_row.addWidget(self.explain_btn); self.analyze_btn=QPushButton('🔍 Analyser le programme'); self.analyze_btn.clicked.connect(self.analyze_program); action_row.addWidget(self.analyze_btn); action_row.addStretch(); cp.insertLayout(0,action_row)
        input_row=QHBoxLayout(); input_row.setSpacing(7); self.input=GrowingTextEdit(); self.input.sendRequested.connect(self.send); self.input.textChanged.connect(self._sync_send_state); input_row.addWidget(self.input,1,Qt.AlignmentFlag.AlignBottom)
        action_stack=QVBoxLayout(); action_stack.setContentsMargins(0,0,0,0); action_stack.setSpacing(5)
        self.mic_btn=QPushButton(); self.mic_btn.setIcon(make_ai_icon('mic')); self.mic_btn.setIconSize(QSize(21,21)); self.mic_btn.setFixedSize(42,42); self.mic_btn.setToolTip('Parler au microphone'); self.mic_btn.setStyleSheet('QPushButton{background:#162238;border:1px solid #475569;border-radius:9px;} QPushButton:hover{border-color:#f4c95d;background:#203555;}'); self.mic_btn.clicked.connect(self.toggle_voice_input); action_stack.addWidget(self.mic_btn)
        self.send_btn=QPushButton('Envoyer'); self.send_btn.setFixedSize(86,42); self.send_btn.clicked.connect(self.send); action_stack.addWidget(self.send_btn)
        action_widget=QWidget(); action_widget.setLayout(action_stack); input_row.addWidget(action_widget,0,Qt.AlignmentFlag.AlignBottom); cp.addLayout(input_row)
        self._send_timer=QTimer(self); self._send_timer.setInterval(220); self._send_timer.timeout.connect(self._animate_send_button); self._send_anim_state=0
        self.stack.addWidget(self.chat_page)

        self.setup_page = QWidget()
        sp = QVBoxLayout(self.setup_page)
        sp.setContentsMargins(0, 10, 0, 0)
        sp.setSpacing(9)
        setup_title = QLabel('CONFIGURER L’ASSISTANT IA')
        setup_title.setStyleSheet('font-size:12pt;font-weight:700;color:#f8fafc;')
        sp.addWidget(setup_title)
        setup_text = QLabel('Aucune IA fonctionnelle n’est configurée. Choisis un fournisseur, entre ta clé API puis teste la connexion.')
        setup_text.setWordWrap(True)
        setup_text.setStyleSheet('color:#cbd5e1;')
        sp.addWidget(setup_text)
        self.setup_robot = AIRobotDecoration(self.setup_page)
        sp.addWidget(self.setup_robot, 0, Qt.AlignmentFlag.AlignHCenter)
        self.quick_provider = QComboBox()
        self.quick_provider.addItems(list(AI_BUILTINS))
        sp.addWidget(self.quick_provider)
        kr = QHBoxLayout()
        self.quick_key = QLineEdit()
        self.quick_key.setPlaceholderText('Clé API…')
        self.quick_key.setEchoMode(QLineEdit.EchoMode.Password)
        kr.addWidget(self.quick_key, 1)
        self.quick_eye = QPushButton('👁')
        self.quick_eye.setFixedWidth(34)
        self._bind_reveal(self.quick_key, self.quick_eye)
        kr.addWidget(self.quick_eye)
        sp.addLayout(kr)
        qr = QHBoxLayout()
        self.quick_test = QPushButton('Tester la connexion')
        self.quick_test.clicked.connect(self.quick_test_connection)
        qr.addWidget(self.quick_test, 1)
        self.quick_save = QPushButton('Enregistrer et commencer')
        self.quick_save.setObjectName('primary')
        self.quick_save.clicked.connect(self.save_quick)
        qr.addWidget(self.quick_save, 1)
        sp.addLayout(qr)
        self.quick_status = QLabel('')
        self.quick_status.setWordWrap(True)
        sp.addWidget(self.quick_status)
        self.quick_note = QLabel('Le test vérifie la clé et le modèle sans générer de réponse de chat lorsque le fournisseur intégré le permet.')
        self.quick_note.setWordWrap(True)
        self.quick_note.setStyleSheet('color:#64748b;font-size:9pt;')
        sp.addWidget(self.quick_note)
        self.quick_key.textChanged.connect(self.update_quick_state)
        self.update_quick_state()
        sp.addStretch()
        self.stack.addWidget(self.setup_page)
    def _sync_send_state(self):
        has = bool(self.input.toPlainText().strip())
        self.send_btn.setEnabled(has and bool(self.current))
        self.input.update_height()
    def update_quick_state(self):
        has = bool(self.quick_key.text().strip())
        saved = self.cfg_for(self.quick_provider.currentText())
        current_key = self.quick_key.text().strip()
        same_valid = bool(current_key and saved.get('api_key') == current_key and saved.get('valid'))
        if not has:
            self.quick_test.setText('Tester la connexion')
            self.quick_test.setObjectName('')
            self.quick_test.setEnabled(False)
            self.quick_status.setText('Ajoutez votre clé API pour configurer cette IA.')
            self.quick_status.setStyleSheet('color:#94a3b8;')
        elif same_valid:
            self.quick_test.setText('✓ Enregistré')
            self.quick_test.setObjectName('primary')
            self.quick_test.setEnabled(False)
            self.quick_status.setText('✓ Votre clé API est valide. Cette IA est maintenant fonctionnelle.')
            self.quick_status.setStyleSheet('color:#4ade80;font-weight:700;')
        else:
            self.quick_test.setText('Tester la connexion')
            self.quick_test.setObjectName('primary')
            self.quick_test.setEnabled(True)
            self.quick_status.setText('Testez la connexion de votre clé API pour vérifier qu’elle est valide.')
            self.quick_status.setStyleSheet('color:#cbd5e1;')
        self.quick_test.style().unpolish(self.quick_test)
        self.quick_test.style().polish(self.quick_test)
    def _bind_reveal(self, field, button):
        # V23 : la clé n'est visible que pendant que l'on maintient le clic sur l'œil.
        button.setToolTip('Maintenir le clic pour voir la clé (elle reste chiffrée sur le disque)')
        def show():
            field.setEchoMode(QLineEdit.EchoMode.Normal); button.setText('🙈')
        def hide():
            field.setEchoMode(QLineEdit.EchoMode.Password); button.setText('👁')
        button.pressed.connect(show); button.released.connect(hide)
    def toggle_password(self, field, button):
        visible = field.echoMode() == QLineEdit.EchoMode.Password
        field.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)
        button.setText('🙈' if visible else '👁')
    def valid_names(self): return [n for n in self.all_names() if self.is_valid(n)]
    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self.clear_layout(child_layout)
    def conversation_bucket(self, name=None): return self.ai_data.setdefault('conversations', {}).setdefault(name or self.current, [])
    def current_session_obj(self):
        for s in self.conversation_bucket():
            if s.get('id') == self.current_session: return s
        return None
    def _clear_message_widgets(self):
        while self.message_layout.count():
            item=self.message_layout.takeAt(0); w=item.widget()
            if w is not None: w.hide(); w.setParent(None); w.deleteLater()
        self.message_layout.addStretch()
    def _copy_message(self,text,button):
        QApplication.clipboard().setText(str(text or '')); original=button.text(); button.setText('✓ Copié')
        QTimer.singleShot(1200,lambda: button.setText(original) if button is not None else None)
    def _scroll_chat_bottom(self): self.chat_scroll.verticalScrollBar().setValue(self.chat_scroll.verticalScrollBar().maximum())
    def new_discussion(self):
        if not self.current: return
        sid = str(__import__('uuid').uuid4())
        self.conversation_bucket().append({'id': sid, 'title': 'Nouvelle discussion', 'messages': [], 'updated': time.time()})
        self.current_session = sid
        self.save_ai_data()
        self.load_conversation()
        self.input.setFocus()
    def append_message(self, role, text):
        s = self.current_session_obj()
        if not s:
            sid = str(__import__('uuid').uuid4())
            s = {'id': sid, 'title': text[:60] or 'Nouvelle discussion', 'messages': [], 'updated': time.time()}
            self.conversation_bucket().append(s)
            self.current_session = sid
        if s.get('title') in ('Nouvelle discussion', '') and role == 'user': s['title'] = text[:60]
        s['messages'].append({'role': role, 'text': text, 'time': time.time()})
        s['updated'] = time.time()
        if role == 'assistant':
            self.last_assistant_text = text
        self.save_ai_data()
        self.load_conversation()
    def _L0_build_context(self):
        settings = self.assistant_settings_for(self.current)
        chunks = []
        level = settings.get('level', 'Standard'); style = settings.get('style', 'Normal')
        level_text = {'Essentiel':'Réponds simplement et brièvement.','Standard':'Réponds de façon claire et pratique.','Avancé':'Donne des explications détaillées et tiens compte du contexte technique.','Expert Arduino':'Analyse comme un expert Arduino, signale les erreurs probables et propose des corrections expliquées, sans modifier le programme.'}.get(level, 'Réponds de façon claire et pratique.')
        style_text = {'Simple':'Utilise des mots simples et peu de jargon.','Normal':'Équilibre simplicité et précision.','Détaillé':'Développe les explications et les étapes.','Tutoriel':'Explique étape par étape comme dans un tutoriel.'}.get(style, 'Équilibre simplicité et précision.')
        chunks.append(f'Niveau d’assistance : {level}. {level_text}')
        chunks.append(f'Style : {style}. {style_text}')
        chunks.append('Ne promets jamais un nombre illimité de messages ni un quota précis : les limites dépendent du fournisseur, du modèle et de l’offre API de l’utilisateur.')
        if settings.get('debug'): chunks.append('Mode débogage activé : cherche en priorité les causes possibles d’erreur et les points de conflit.')
        if settings.get('include_block'): chunks.append(self._selected_block_text())
        if settings.get('include_diagram'):
            try:
                nodes = [f'- {getattr(n,"title",getattr(n,"kind","bloc"))} ({getattr(n,"kind","")})' for n in self.main.canvas.nodes()]
                chunks.append('Organigramme actuel :\n' + '\n'.join(nodes[:120]))
            except Exception: pass
        if settings.get('include_code'):
            try: chunks.append('Code Arduino généré :\n' + self.main.code.toPlainText()[-12000:])
            except Exception: pass
        if settings.get('include_libraries'):
            try: chunks.append('Bibliothèques nécessaires : ' + (', '.join(self.main._block_libraries()) or 'Aucune'))
            except Exception: pass
        if settings.get('include_board'): chunks.append('Carte cible actuelle : Arduino Uno (configuration de compilation visible dans UNO Studio).')
        if settings.get('include_port'):
            try: chunks.append('Port sélectionné : ' + str(self.main.port.currentData() or 'Aucun port sélectionné'))
            except Exception: pass
        if settings.get('include_compile_errors'):
            try: chunks.append('Derniers messages du moniteur/compilation :\n' + self.main.monitor.toPlainText()[-5000:])
            except Exception: pass
        if settings.get('include_serial'):
            try: chunks.append('Derniers messages du moniteur série :\n' + self.main.monitor.toPlainText()[-5000:])
            except Exception: pass
        return '\n\n'.join(chunks)
    def _selected_block_text(self):
        n = getattr(self.main, 'selected', None)
        if hasattr(n, 'node'): n = n.node
        if n is None: return 'Aucun bloc sélectionné.'
        if hasattr(n, 'title'):
            return f'Bloc sélectionné : {n.title}\nCatégorie : {getattr(n,"cat","")}\nParamètres : {json.dumps(getattr(n,"p",{}), ensure_ascii=False)}'
        return 'Aucun bloc sélectionné.'
    def selected_context(self): return self._selected_block_text()
    def update_context(self):
        if self.current:
            s = self.assistant_settings_for(self.current); enabled = []
            for key, label in [('include_block','bloc'),('include_diagram','organigramme'),('include_code','code'),('include_libraries','bibliothèques'),('include_board','carte'),('include_port','port'),('include_compile_errors','erreurs'),('include_serial','moniteur')]:
                if s.get(key): enabled.append(label)
            suffix = ' | contexte : ' + ', '.join(enabled) if enabled else ''
            self.context.setText('📎 Contexte : ' + self._selected_block_text() + suffix)
        else:
            self.context.setText('')
    def explain_selected_block(self):
        if not self.current: return
        if self._selected_block_text() == 'Aucun bloc sélectionné.':
            msg_information(self, 'Expliquer le bloc', 'Sélectionnez d’abord un bloc dans l’organigramme.')
            return
        self.send_prompt('Explique-moi clairement le bloc sélectionné : son rôle, ses paramètres, son utilisation dans ce programme et les erreurs fréquentes à éviter. Donne un exemple pratique.', True)
    def analyze_program(self):
        if not self.current: return
        self.send_prompt('Analyse mon programme UNO Studio. Identifie les problèmes possibles, les conflits de broches, les erreurs logiques, les bibliothèques nécessaires et les améliorations possibles. Ne modifie jamais directement le programme.', True)
    def _clear_chat_error(self):
        self.last_error = None; self.chat_error.clear(); self.chat_error.hide(); self.retry_btn.hide(); self.error_settings_btn.hide(); self.error_details_btn.hide()
    def _L0_show_chat_error(self, e):
        self.last_error = e; self.chat_error.setText(self._user_error_text(e)); self.chat_error.show(); self.retry_btn.setVisible(bool(getattr(e, 'retryable', False))); self.error_settings_btn.setVisible(isinstance(e, AIAPIError) and e.kind in ('auth','permission','request','not_found','billing','too_large','validation','unknown')); self.error_details_btn.show()
    def _user_error_text(self, e):
        if isinstance(e, AIAPIError):
            code = f'Code {e.http_status}' if e.http_status else 'Erreur réseau'
            if e.api_code: code += f' — {e.api_code}'
            mapping = {'request':'❌ La demande envoyée à l’IA est incorrecte. Vérifiez le modèle ou les paramètres.','auth':'🔐 Votre clé API est invalide, absente ou expirée. Vérifiez-la dans les paramètres.','permission':'🚫 Accès refusé par le fournisseur. Vérifiez les autorisations et le projet associé à votre clé API.','not_found':'❌ Le modèle ou la ressource demandée est introuvable. Vérifiez le modèle sélectionné.','rate_limit':'⏳ Limite d’utilisation atteinte. Attendez un moment puis réessayez.','server':'⚠️ Le service de l’IA rencontre actuellement un problème ou est temporairement surchargé. Votre clé API n’est pas nécessairement en cause.','too_large':'📦 La demande est trop volumineuse pour ce modèle.','billing':'💳 Le fournisseur indique un problème de facturation ou de paiement.','validation':'❌ Les paramètres envoyés ne sont pas valides.','cancelled':'ℹ️ La demande a été annulée avant sa fin.','network':'🌐 Impossible de joindre le service IA. Vérifiez votre connexion Internet puis réessayez.','unknown':'⚠️ L’IA a renvoyé une erreur inattendue.'}
            extra = f'\nRéessayez après environ {e.retry_after} seconde(s).' if e.kind == 'rate_limit' and e.retry_after else ''
            return f"{mapping.get(e.kind, mapping['unknown'])}{extra}\n\n{code}"
        return '🌐 Impossible de contacter le service IA. Vérifiez votre connexion Internet puis réessayez.'
    def show_last_error_details(self):
        e = self.last_error
        if e is None: return
        if isinstance(e, AIAPIError):
            detail = e.provider_message or e.body or 'Aucun détail supplémentaire fourni par le fournisseur.'
            raw = ('\n\nRéponse brute du fournisseur :\n' + e.body[-8000:]) if e.body and e.body != detail else ''
            retry = '\n\nUne nouvelle tentative peut être effectuée.' if e.retryable else ''
            profile = self.display_name(self.current) if self.current else '—'
            model = self.cfg_for(self.current).get('model', '—') if self.current else '—'
            text = f'Fournisseur : {e.provider or self.current}\nProfil : {profile}\nModèle : {model}\nCode HTTP : {e.http_status or "—"}\nCode fournisseur : {e.api_code or "—"}\n\n{detail}{retry}{raw}'
        else:
            text = str(e)
        msg_information(self, 'Détails de l’erreur IA', text)
    def call_provider(self, name, text):
        self._api_request_provider = name
        cfg = self.cfg_for(name); key = cfg.get('api_key', ''); model = cfg.get('model', '')
        if not key or not cfg.get('valid'): raise RuntimeError('Cette IA n’est pas configurée ou sa clé API n’est pas valide.')
        prompt = self.build_context() + '\n\nQuestion de l’utilisateur :\n' + text
        endpoint = cfg.get('endpoint', ''); headers = {'Content-Type': 'application/json'}; base = self.provider_base(name) or name
        if base == 'OpenAI' or cfg.get('type') == 'openai_compatible':
            headers['Authorization'] = 'Bearer ' + key; result = self.http_json(endpoint, headers, {'model': model, 'input': prompt})
            if result.get('output_text'): return result['output_text']
            parts = []
            for o in result.get('output', []):
                for c in o.get('content', []):
                    if isinstance(c, dict) and c.get('text'): parts.append(c['text'])
            return '\n'.join(parts) or json.dumps(result, ensure_ascii=False)
        if base == 'Gemini':
            result = self.http_json(endpoint, {'Content-Type': 'application/json', 'x-goog-api-key': key}, {'model': model, 'input': prompt, 'store': False})
            if result.get('output_text'): return result['output_text']
            parts = []
            for step in result.get('steps', []):
                for c in step.get('content', []) if isinstance(step, dict) else []:
                    if isinstance(c, dict) and c.get('text'): parts.append(c['text'])
            return '\n'.join(parts) or json.dumps(result, ensure_ascii=False)
        if base == 'Claude':
            headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'}); result = self.http_json(endpoint, headers, {'model': model, 'max_tokens': 1024, 'messages': [{'role': 'user', 'content': prompt}]}); return '\n'.join(x.get('text', '') for x in result.get('content', []))
        if base == 'Mistral AI':
            headers['Authorization'] = 'Bearer ' + key; result = self.http_json(endpoint, headers, {'model': model, 'messages': [{'role': 'user', 'content': prompt}]}); return result.get('choices', [{}])[0].get('message', {}).get('content', '')
        raise RuntimeError('Fournisseur IA inconnu.')
    def http_json(self, url, headers, data):
        provider = getattr(self, '_api_request_provider', self.current)
        for attempt in range(3):
            req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
            try:
                with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode('utf-8'))
            except urllib.error.HTTPError as e:
                body = e.read().decode('utf-8', errors='replace'); code, msg, _ = _json_error_details(body); kind, retryable = _classify_api_error(e.code, code, msg); retry_after = e.headers.get('Retry-After') if getattr(e, 'headers', None) else None
                if kind == 'server' and attempt < 2: time.sleep(1 if attempt == 0 else 2); continue
                raise AIAPIError(provider, e.code, code, msg, body, retryable, kind, retry_after)
            except urllib.error.URLError as e:
                if attempt < 2: time.sleep(1 if attempt == 0 else 2); continue
                raise AIAPIError(provider, None, '', f'Impossible de contacter le service : {e.reason}', '', True, 'network')
            except json.JSONDecodeError as e: raise AIAPIError(provider, None, 'invalid_response', 'La réponse du fournisseur n’est pas un JSON valide.', str(e), False, 'unknown')
    def http_get_json(self, url, headers=None):
        payload_headers = dict(headers or {}); provider = getattr(self, '_api_request_provider', self.current)
        for attempt in range(3):
            req = urllib.request.Request(url, headers=payload_headers, method='GET')
            try:
                with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode('utf-8'))
            except urllib.error.HTTPError as e:
                body = e.read().decode('utf-8', errors='replace'); code, msg, _ = _json_error_details(body); kind, retryable = _classify_api_error(e.code, code, msg); retry_after = e.headers.get('Retry-After') if getattr(e, 'headers', None) else None
                if kind == 'server' and attempt < 2: time.sleep(1 if attempt == 0 else 2); continue
                raise AIAPIError(provider, e.code, code, msg, body, retryable, kind, retry_after)
            except urllib.error.URLError as e:
                if attempt < 2: time.sleep(1 if attempt == 0 else 2); continue
                raise AIAPIError(provider, None, '', f'Impossible de contacter le service : {e.reason}', '', True, 'network')
            except json.JSONDecodeError as e: raise AIAPIError(provider, None, 'invalid_response', 'La réponse du fournisseur n’est pas un JSON valide.', str(e), False, 'unknown')
    def call_test(self, name, cfg):
        self._api_request_provider = name; key = cfg.get('api_key', ''); model = cfg.get('model', ''); endpoint = cfg.get('endpoint', ''); headers = {'Content-Type': 'application/json'}
        if not key: raise RuntimeError('Aucune clé API.')
        base = self.provider_base(name) or name
        quote = __import__('urllib.parse', fromlist=['quote']).quote
        if base == 'OpenAI':
            headers['Authorization'] = 'Bearer ' + key; return self.http_get_json(f'https://api.openai.com/v1/models/{quote(model, safe="")}', headers)
        if base == 'Gemini':
            headers['x-goog-api-key'] = key; return self.http_get_json(f'https://generativelanguage.googleapis.com/v1beta/models/{quote(model, safe="")}', headers)
        if base == 'Claude':
            headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'}); return self.http_get_json(f'https://api.anthropic.com/v1/models/{quote(model, safe="")}', headers)
        if base == 'Mistral AI':
            headers['Authorization'] = 'Bearer ' + key; return self.http_get_json(f'https://api.mistral.ai/v1/models/{quote(model, safe="")}', headers)
        if cfg.get('type') == 'openai_compatible':
            headers['Authorization'] = 'Bearer ' + key; r = self.http_json(endpoint, headers, {'model': model, 'input': 'OK'}); return r.get('output_text') or r.get('output')
        raise RuntimeError('Fournisseur inconnu.')
    def save_provider_result(self, name, key, model, endpoint, valid, error_kind='', error_code='', error_message=''):
        c = {'api_key': key, 'model': model, 'endpoint': endpoint, 'valid': bool(valid), 'last_error_kind': error_kind, 'last_error_code': error_code, 'last_error_message': error_message}
        if name in AI_BUILTINS:
            old = self.ai_data.setdefault('providers', {}).get(AI_BUILTINS[name]['key'], {}); merged = AI_BUILTINS[name].copy(); merged.update(old); merged.update(c); self.ai_data['providers'][AI_BUILTINS[name]['key']] = merged
        else:
            old = self.ai_data.setdefault('custom', {}).get(name, {}); merged = dict(old); merged.update(c)
            if self.provider_base(name) in AI_BUILTINS: merged['base_provider'] = self.provider_base(name); merged.setdefault('display_name', name)
            self.ai_data['custom'][name] = merged
        self.save_ai_data()
    def quick_test_connection(self):
        name = self.quick_provider.currentText(); key = self.quick_key.text().strip()
        if not key:
            self.quick_test.setEnabled(False); self.quick_status.setText('Ajoutez votre clé API pour configurer cette IA.'); self.quick_status.setStyleSheet('color:#94a3b8;'); return
        self.quick_test.setEnabled(False); self.quick_status.setText('Test de la clé API en cours…'); self.quick_status.setStyleSheet('color:#cbd5e1;'); QTimer.singleShot(0, lambda: self._finish_quick_test(name, key))
    def _finish_quick_test(self, name, key):
        cfg = self.cfg_for(name); cfg['api_key'] = key
        try:
            self.call_test(name, cfg); self.save_provider_result(name, key, cfg.get('model', ''), cfg.get('endpoint', ''), True, '', '', ''); self.quick_test.setText('✓ Enregistré'); self.quick_test.setObjectName('primary'); self.quick_test.setEnabled(False); self.quick_test.style().unpolish(self.quick_test); self.quick_test.style().polish(self.quick_test); self.quick_status.setText('✓ Votre clé API est valide. Cette IA est maintenant fonctionnelle.'); self.quick_status.setStyleSheet('color:#4ade80;font-weight:700;'); self.current = name; self.refresh_providers()
        except Exception as e:
            if isinstance(e, AIAPIError):
                old_cfg = self.cfg_for(name); old_valid = bool(old_cfg.get('valid') and old_cfg.get('api_key')); keep_valid = old_valid if e.kind in ('rate_limit', 'server', 'network') else False; self.save_provider_result(name, key, cfg.get('model', ''), cfg.get('endpoint', ''), keep_valid, e.kind, e.api_code, e.provider_message or e.body); self.quick_test.setText('Tester la connexion'); self.quick_test.setObjectName('primary'); self.quick_test.setEnabled(True); self.quick_test.style().unpolish(self.quick_test); self.quick_test.style().polish(self.quick_test); self.quick_status.setText(self._user_error_text(e)); self.quick_status.setStyleSheet('color:#fbbf24;font-weight:700;' if e.kind in ('rate_limit', 'server', 'network') else 'color:#f87171;font-weight:700;'); msg_warning(self, 'Test de connexion', self._user_error_text(e) + '\n\nDétail du fournisseur :\n\n' + (e.provider_message or e.body or str(e)))
            else:
                self.save_provider_result(name, key, cfg.get('model', ''), cfg.get('endpoint', ''), False, 'unknown', '', str(e)); self.quick_test.setText('Tester la connexion'); self.quick_test.setObjectName('primary'); self.quick_test.setEnabled(True); self.quick_test.style().unpolish(self.quick_test); self.quick_test.style().polish(self.quick_test); self.quick_status.setText('La connexion a échoué. Veuillez vérifier votre connexion Internet.'); self.quick_status.setStyleSheet('color:#fbbf24;font-weight:700;'); msg_warning(self, 'Test de connexion', 'La connexion a échoué.\n\nDétail du fournisseur :\n\n' + str(e))
    def save_quick(self): self.quick_test_connection()
    def _add_profile_dialog(self, parent):
        dlg = QDialog(parent); dlg.setWindowTitle('Ajouter une IA'); dlg.resize(460, 250); dlg.setStyleSheet(_dialog_style()); l = QVBoxLayout(dlg)
        l.addWidget(QLabel('Choisissez un fournisseur et donnez un nom à cette configuration.'))
        form = QFormLayout(); base = QComboBox(); base.addItems(list(AI_BUILTINS) + ['Autre fournisseur']); name = QLineEdit(); name.setPlaceholderText('Nom, par exemple « Gemini personnel »'); form.addRow('Fournisseur :', base); form.addRow('Nom de l’IA :', name); l.addLayout(form)
        hint = QLabel('Une seconde configuration peut avoir sa propre clé API, son propre modèle, ses options et son propre historique.'); hint.setWordWrap(True); hint.setStyleSheet('color:#94a3b8;'); l.addWidget(hint)
        row = QHBoxLayout(); row.addStretch(); cancel = QPushButton('Annuler'); ok = QPushButton('Créer'); ok.setObjectName('primary'); row.addWidget(cancel); row.addWidget(ok); l.addLayout(row); cancel.clicked.connect(dlg.reject)
        result = {'name': ''}
        def create():
            provider = base.currentText(); raw = name.text().strip()
            if not raw:
                count = sum(1 for n in self.ai_data.get('custom', {}) if self.provider_base(n) == provider); raw = f'{provider} {count + 2}' if provider != 'Autre fournisseur' else 'Nouvelle IA'
            if raw in self.all_names(): msg_warning(dlg, 'Ajouter une IA', 'Ce nom existe déjà. Choisissez un autre nom.'); return
            if provider == 'Autre fournisseur':
                self.ai_data.setdefault('custom', {})[raw] = {'display_name': raw, 'logo': raw[:1].upper(), 'type': 'openai_compatible', 'endpoint': '', 'model': '', 'api_key': '', 'valid': False, 'models': [], 'assistant_settings': dict(self.DEFAULT_ASSISTANT_SETTINGS)}
            else:
                b = AI_BUILTINS[provider]
                self.ai_data.setdefault('custom', {})[raw] = {'display_name': raw, 'base_provider': provider, 'logo': provider, 'endpoint': b['endpoint'], 'model': b['model'], 'api_key': '', 'valid': False, 'models': [], 'assistant_settings': dict(self.DEFAULT_ASSISTANT_SETTINGS)}
            self.save_ai_data(); result['name'] = raw; dlg.accept()
        ok.clicked.connect(create); dlg.exec(); return result['name']
    def _voice_result(self, text):
        if not text: return
        self._voice_chunks.append(text)
        self.input.setPlainText(' '.join(x for x in self._voice_chunks if x).strip())
        self.input.moveCursor(self.input.textCursor().MoveOperation.End)
        self._sync_send_state()
    def _finish_voice_input(self):
        proc = self._voice_stop
        if proc and proc.poll() is None:
            QTimer.singleShot(100, self._finish_voice_input)
            return
        self._voice_stop = None
        QTimer.singleShot(120, self._complete_voice_input)
    def _complete_voice_input(self):
        text = ' '.join(x for x in self._voice_chunks if x).strip()
        self._voice_chunks = []
        if text:
            self.input.setPlainText(text)
            self._sync_send_state()
            self.send_prompt(text, True)
        else:
            self._sync_send_state()
            msg_information(self, 'Entrée vocale', 'Aucun message vocal n’a été reconnu.')
    def _set_tts_button_state(self,button,state):
        if button is None:return
        try:
            if state=='playing': button.setIcon(make_ai_icon('pause','#f4c95d')); button.setToolTip('Mettre cette lecture en pause')
            elif state=='paused': button.setIcon(make_ai_icon('play','#f4c95d')); button.setToolTip('Reprendre cette lecture')
            else: button.setIcon(make_ai_icon('speaker','#f4c95d')); button.setToolTip('Lire cette réponse')
        except Exception: pass
    def _speech_plain_text(self,text):
        text=re.sub(r'```(?:[^\n]*)\n?(.*?)```', r'\1', text or '', flags=re.S)
        text=re.sub(r'`([^`]*)`', r'\1', text)
        text=re.sub(r'!\[([^]]*)\]\([^)]*\)', r'\1', text)
        text=re.sub(r'\[([^]]+)\]\([^)]*\)', r'\1', text)
        text=re.sub(r'(^|\n)#{1,6}\s*', r'\1', text)
        text=re.sub(r'[*_~]', '', text)
        text=re.sub(r'(^|\n)\s*[-•]\s*', r'\1', text)
        return text.strip()
    def speak_last_response(self):
        if not self.last_assistant_text:return
        if not self.assistant_settings_for(self.current).get('read_responses',True): msg_information(self,'Lecture vocale','La lecture vocale des réponses est désactivée dans les paramètres.'); return
        self.speak_text(self.last_assistant_text,None)
    def _L0_closeEvent(self, event):
        self._stop_tts_process()
        super().closeEvent(event)
    # ---- couche V18AIPanel
    response_ready=Signal(str,str)
    response_failed=Signal(object,str)
    def _L1_init__(self,main):
        self._request_busy=False; self._request_cancelled=False; self._request_text=''; self._request_name=''; self._native_voice_process=None
        self._L0_init__(main)
        self.voice_result.connect(self._on_native_voice_result)
        self.response_ready.connect(self._on_response_ready); self.response_failed.connect(self._on_response_failed)
        self._apply_v18_chat_layout()
    def _L1_build(self):
        # Appelle la construction de la classe AIPanel parente sans utiliser
        # le nom global AIPanel, qui est remplacé par V18AIPanel en fin de fichier.
        self._L0_build()
    def _apply_v18_chat_layout(self):
        old=self.input; parent=old.parentWidget(); layout=parent.layout() if parent else None
        if layout is not None:
            idx=layout.indexOf(old)
            if idx>=0:
                old.deleteLater(); self.input=V18GrowingTextEdit(parent); self.input.sendRequested.connect(self.send); self.input.textChanged.connect(self._sync_send_state); layout.insertWidget(idx,self.input,1,Qt.AlignmentFlag.AlignBottom)
        self.explain_btn.setText('💡 Expliquer le bloc'); self.analyze_btn.setText('🧪 Tester mon programme')
        self.send_btn.setFixedSize(46,46); self.send_btn.setText('➤'); self.send_btn.setToolTip('Envoyer le message')
        self.send_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:12px;font-size:16pt;font-weight:700;padding:0;} QPushButton:hover{background:#1d4ed8;} QPushButton:disabled{background:#1e293b;color:#64748b;}')
        self.mic_btn.setFixedSize(44,44)
        # Recherche dans la discussion, directement à côté des actions d'analyse.
        if not hasattr(self,'search_discussion_btn'):
            self.search_discussion_btn=QPushButton('🔎'); self.search_discussion_btn.setFixedSize(34,30); self.search_discussion_btn.setToolTip('Rechercher dans la discussion'); self.search_discussion_btn.clicked.connect(self.search_in_discussion)
            row=self.explain_btn.parentWidget().layout() if self.explain_btn.parentWidget() else None
            if row: row.addWidget(self.search_discussion_btn)
    def send(self):
        if self._request_busy:self._cancel_request(); return
        self.send_prompt(self.input.toPlainText(),True)
    def _start_send_animation(self):self._send_anim_state=0; self._send_timer.start(); self._animate_send_button()
    def _stop_send_animation(self):self._send_timer.stop(); self.send_btn.setText('➤'); self.send_btn.setEnabled(bool(self.input.toPlainText().strip()) and bool(self.current)); self.send_btn.setToolTip('Envoyer le message')
    def _animate_send_button(self):
        frames=['◴','◷','◶','◵']; self._send_anim_state=(self._send_anim_state+1)%4; self.send_btn.setText(frames[self._send_anim_state]); self.send_btn.setToolTip('Arrêter la réponse')
    def _L1_send_prompt(self,text,display_user=True):
        if self._request_busy or not self.current:return
        text=(text or '').strip()
        if not text:return
        name=self.current; self.input.clear(); self.last_failed_text=text; self._clear_chat_error();
        if display_user:self.append_message('user',text)
        self._request_busy=True; self._request_cancelled=False; self._request_text=text; self._request_name=name; self.send_btn.setEnabled(True); self._start_send_animation(); threading.Thread(target=self._request_worker,args=(name,text),daemon=True).start()
    def _request_worker(self,name,text):
        try:self.response_ready.emit(self.call_provider(name,text),name)
        except Exception as e:self.response_failed.emit(e,name)
    def _cancel_request(self):
        if not self._request_busy:return
        self._request_cancelled=True; self._request_busy=False; self.last_failed_text=''; self._stop_send_animation(); self.chat_error.setText('⏹ Réponse arrêtée.'); self.chat_error.show(); self._sync_send_state()
    def _on_response_failed(self,e,name):
        self._request_busy=False
        if not self._request_cancelled:self.last_failed_text=self._request_text; self._show_chat_error(e)
        self._stop_send_animation(); self._sync_send_state()
    def retry_last(self):
        if self.last_failed_text and self.current and not self._request_busy:
            text=self.last_failed_text; self.last_failed_text=''; self._clear_chat_error(); self.send_prompt(text,False)
    def regenerate_response(self,user_text):
        if not user_text or self._request_busy:return
        s=self.current_session_obj()
        if s:
            for i in range(len(s.get('messages',[]))-1,-1,-1):
                if s['messages'][i].get('role')=='assistant':s['messages'].pop(i);break
        self.save_ai_data(); self.load_conversation(); self.send_prompt(user_text,False)
    def continue_response(self):
        if self._request_busy or not self.last_assistant_text:return
        self.send_prompt('Continue la dernière réponse en poursuivant directement, sans répéter ce qui a déjà été expliqué.',True)
    def _wait_native_voice(self):
        p=self._native_voice_process
        if p is None:return
        try:out,_=p.communicate()
        except Exception as e:self.voice_error.emit('La reconnaissance vocale Windows a rencontré une erreur : '+str(e));return
        self._native_voice_process=None; self._voice_listening=False; self.voice_result.emit('\n'.join(x.strip() for x in out.splitlines() if x.strip()))
    def _on_native_voice_result(self,raw):
        self.mic_btn.setIcon(make_ai_icon('mic','#f4c95d')); self.mic_btn.setToolTip('Parler au microphone')
        if raw.startswith('__UNO_TEXT__'):
            text=raw[len('__UNO_TEXT__'):].strip()
            if text:self.input.setPlainText(text); self._sync_send_state(); self.send_prompt(text,True); return
        if '__UNO_NO_FR__' in raw:msg_warning(self,'Entrée vocale Windows','La reconnaissance vocale française de Windows n’est pas installée sur cet ordinateur. Installez la langue/reconnaissance vocale française dans Windows puis réessayez.');return
        if '__UNO_ERR__' in raw:msg_warning(self,'Entrée vocale Windows','Windows n’a pas pu accéder au moteur de reconnaissance vocale.\n\n'+raw.split('__UNO_ERR__',1)[1]);return
        msg_information(self,'Entrée vocale','Aucun texte vocal n’a été reconnu. Parlez puis réessayez.')
    def _L1_closeEvent(self,event):
        try:
            if self._native_voice_process and self._native_voice_process.poll() is None:self._native_voice_process.terminate()
        except Exception:pass
        self._L0_closeEvent(event)
    # ---- couche V19AIPanel
    _L2_DEFAULT_ASSISTANT_SETTINGS = dict(_L0_DEFAULT_ASSISTANT_SETTINGS)
    _L2_DEFAULT_ASSISTANT_SETTINGS.update({
        'include_block': True,
        'include_diagram': True,
        'include_code': True,
        'include_libraries': True,
        'include_board': True,
        'include_port': False,
        'include_compile_errors': True,
        'include_serial': True,
        'debug': False,
        'voice_input': True,
        'read_responses': True,
        'auto_read': False,
    })
    def _L2_init__(self, main):
        self._v19_voice_proc = None
        self._v19_voice_results = []
        self._v19_tts_dir = None
        self._v19_tts_control = None
        self._L1_init__(main)
        self._migrate_v19_assistant_defaults()
        self._configure_v19_ui()
    def _migrate_v19_assistant_defaults(self):
        changed=False
        marker='v19_defaults_applied'
        for name in self.all_names():
            cfg=self.ai_data.get('custom',{}).get(name,{}) if name not in AI_BUILTINS else self.ai_data.get('providers',{}).get(AI_BUILTINS[name]['key'],{})
            if not isinstance(cfg,dict):
                continue
            if cfg.get(marker):
                continue
            for k,v in self.DEFAULT_ASSISTANT_SETTINGS.items():
                if k not in cfg and k in ('include_block','include_diagram','include_code','include_libraries','include_board','include_compile_errors','include_serial'):
                    cfg[k]=v
                    changed=True
            cfg[marker]=True
            changed=True
        if changed:self.save_ai_data()
    def build(self):
        # V18AIPanel.build() appelle correctement AIPanel.build() via super().
        self._L1_build()
    def _configure_v19_ui(self):
        old = getattr(self, 'search_discussion_btn', None)
        if old is not None:
            old.deleteLater()
            self.search_discussion_btn = None
        self.explain_btn.setText('💡 Expliquer le bloc')
        self.analyze_btn.setText('🧪 Tester mon programme')
        self.send_btn.setFixedSize(48,48)
        self.send_btn.setText('➤')
        self.send_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:12px;font-size:17pt;font-weight:700;padding:0;} QPushButton:hover{background:#1d4ed8;} QPushButton:disabled{background:#1e293b;color:#64748b;}')
        self.mic_btn.setFixedSize(48,48)
        self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;border:0;border-radius:12px;} QPushButton:hover{background:#1d4ed8;}')
        if not hasattr(self,'v19_bottom_btn'):
            self.v19_bottom_btn=QPushButton('⌄'); self.v19_bottom_btn.setFixedSize(36,28); self.v19_bottom_btn.setToolTip('Revenir au dernier message')
            self.v19_bottom_btn.setStyleSheet('QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:9px;font-size:13pt;font-weight:700;padding:0;} QPushButton:hover{background:#203555;border-color:#60a5fa;}')
            self.v19_bottom_btn.clicked.connect(self._scroll_chat_bottom_v19)
            cp=self.chat_page.layout()
            if cp is not None: cp.insertWidget(max(0,cp.count()-1),self.v19_bottom_btn,0,Qt.AlignmentFlag.AlignHCenter)
        self.v19_bottom_btn.hide()
        try:self.chat_scroll.verticalScrollBar().valueChanged.connect(self._update_last_message_button)
        except Exception:pass
        self._apply_v19_scrollbars()
        self._update_current_name_label()
    def _update_current_name_label(self):
        """Met à jour le nom du profil IA affiché dans l'en-tête."""
        try:
            name = getattr(self, 'current', '')
            if name:
                self.current_ai_label.setText('— ' + self.display_name(name))
                self.current_ai_label.setVisible(True)
            else:
                self.current_ai_label.setText('')
                self.current_ai_label.setVisible(False)
        except Exception:
            pass
    def _apply_v19_scrollbars(self):
        app=QApplication.instance()
        if app is None:return
        marker='/* UNO_V19_SCROLLBARS */'; existing=app.styleSheet() or ''
        if marker not in existing:app.setStyleSheet(existing+'\n'+marker+'\n'+V19ScrollAssets.stylesheet())
    def _update_last_message_button(self,*_):
        if not hasattr(self,'v19_bottom_btn'):return
        try:
            bar=self.chat_scroll.verticalScrollBar(); self.v19_bottom_btn.setVisible(bool(bar.maximum()-bar.value()>45 and self.current))
        except Exception:self.v19_bottom_btn.hide()
    # ================= V25 : volet IA « fil de discussion » + menu Options =================
    def _v25_thread_layout(self):
        """Ne garde que le fil de discussion : l'en-tête est compact et toutes les options sont dans le menu Options."""
        try:
            if getattr(self,'_v25_ready',False):
                self._v25_enforce(); return
            outer=self.layout()
            if outer is None: return
            hdr=QFrame(); hdr.setObjectName('v25AiHeader'); hl=QHBoxLayout(hdr); hl.setContentsMargins(2,2,2,4); hl.setSpacing(7)
            star=QLabel(); pm=_v24_pixmap('sparkle','#f6b93b',22)
            if pm is not None: star.setPixmap(pm)
            title=QLabel('Assistant IA'); title.setStyleSheet('font-weight:700;font-size:11pt;')
            chip=QPushButton('—'); chip.setCursor(Qt.CursorShape.PointingHandCursor); chip.setToolTip('Changer d’IA'); chip.clicked.connect(self.show_provider_menu)
            chip.setStyleSheet('QPushButton{background:#162238;border:1px solid #3b4b63;border-radius:13px;padding:3px 14px;color:#f4c95d;font-weight:700;min-width:0;}QPushButton:hover{border-color:#60a5fa;}')
            def tool(icon,tip,fn):
                b=QPushButton(); b.setIcon(_v24_icon(icon,None,18)); b.setIconSize(QSize(18,18)); b.setFixedSize(36,34); b.setToolTip(tip); b.clicked.connect(fn); return b
            newb=tool('plus','Nouvelle discussion',self.new_discussion); histb=tool('history','Historique des discussions',self.open_history)
            optb=QPushButton('Options'); optb.setIcon(_v24_icon('sliders',None,18)); optb.setIconSize(QSize(18,18)); optb.setFixedHeight(34); optb.setToolTip('Actions rapides, contexte envoyé à l’IA, style des réponses, voix, export…'); optb.clicked.connect(self.show_options_menu)
            hl.addWidget(star); hl.addWidget(title); hl.addWidget(chip); hl.addStretch(); hl.addWidget(newb); hl.addWidget(histb); hl.addWidget(optb)
            outer.insertWidget(0,hdr); self._v25_hdr=hdr; self._v25_chip=chip; self._v25_ready=True
            self._v25_timer=QTimer(self); self._v25_timer.setInterval(500); self._v25_timer.timeout.connect(self._v25_enforce); self._v25_timer.start()
        except Exception as e:
            _v21_log('Volet IA V25 : '+repr(e))
        self._v25_enforce()
    def _v25_enforce(self):
        try:
            names=('info_btn','arrow_btn','discussion_btn','settings_btn','title_star','title_label','current_ai_label','context','explain_btn','analyze_btn')
            ws=[getattr(self,n,None) for n in names]
            lr=getattr(self,'logo_row',None)
            if lr is not None:
                for i in range(lr.count()):
                    it=lr.itemAt(i); ws.append(it.widget() if it else None)
            for w in ws:
                if w is not None and not w.isHidden(): w.hide()
            chip=getattr(self,'_v25_chip',None)
            if chip is not None:
                name=self.display_name(self.current) if self.current else 'Choisir une IA'
                txt=QFontMetrics(chip.font()).elidedText(str(name),Qt.TextElideMode.ElideRight,150)
                if chip.text()!=txt: chip.setText(txt)
        except RuntimeError:
            pass
        except Exception:
            pass
    def _v25_current_session(self):
        try:
            for s in self.conversation_bucket():
                if s.get('id')==self.current_session: return s
        except Exception: pass
        return None
    def export_discussion(self):
        s=self._v25_current_session()
        if not s or not s.get('messages'):
            msg_information(self,'Exporter la discussion','La discussion en cours est vide.'); return
        base=re.sub(r'[\\\\/:*?"<>|]+','_',str(s.get('title','discussion'))).strip() or 'discussion'
        path,_=QFileDialog.getSaveFileName(self,'Exporter la discussion',base+'.txt','Texte (*.txt)')
        if not path: return
        lines=[str(s.get('title','Discussion')),'='*44,'']
        for m in s['messages']:
            lines.append(('Vous' if m.get('role')=='user' else 'Assistant')+' :'); lines.append(str(m.get('text',''))); lines.append('')
        try: Path(path).write_text('\n'.join(lines),encoding='utf-8'); msg_information(self,'Exporter la discussion','Discussion enregistrée :\n'+path)
        except Exception as e: msg_warning(self,'Exporter la discussion',str(e))
    def clear_discussion(self):
        s=self._v25_current_session()
        if not s: return
        if msg_question(self,'Effacer la discussion','Effacer tous les messages de la discussion en cours ?')==QMessageBox.StandardButton.Yes:
            s['messages']=[]; s['title']='Nouvelle discussion'; self.save_ai_data(); self.load_conversation()
    def show_options_menu(self):
        menu=QMenu(self); menu.setStyleSheet(_dialog_style()+'QMenu{padding:6px;}QMenu::item{padding:8px 24px 8px 12px;}QMenu::separator{height:1px;background:#334155;margin:6px 8px;}QMenu::item:disabled{color:#94a3b8;font-weight:700;}')
        cur=self.current
        def head(parent,text):
            a=QAction(text,parent); a.setEnabled(False); parent.addAction(a)
        def act(parent,text,fn,icon=None,checked=None):
            a=QAction(text,parent)
            if icon: a.setIcon(_v24_icon(icon,None,16))
            if checked is not None: a.setCheckable(True); a.setChecked(bool(checked))
            a.triggered.connect(lambda _=False,f=fn:f()); parent.addAction(a); return a
        def sett(): return self.assistant_settings_for(cur) if cur else dict(self.DEFAULT_ASSISTANT_SETTINGS)
        def toggle(key):
            if not cur: return
            t=self.assistant_settings_for(cur); t[key]=not t.get(key,False); self.save_assistant_settings(cur,t); self.update_context()
        def setv(key,val):
            if not cur: return
            t=self.assistant_settings_for(cur); t[key]=val; self.save_assistant_settings(cur,t)
        s=sett()
        head(menu,'ACTIONS RAPIDES')
        act(menu,'Expliquer le bloc sélectionné',self.explain_selected_block,'bulb')
        act(menu,'Analyser mon programme',self.analyze_program,'search')
        act(menu,'Corriger la dernière erreur de compilation',lambda:self.send_prompt('Corrige la dernière erreur de compilation de mon programme : explique la cause simplement, puis indique précisément quels blocs ou quels paramètres modifier. Ne modifie jamais directement le programme.',True),'wrench')
        act(menu,'Proposer des améliorations',lambda:self.send_prompt('Propose 3 améliorations simples et utiles pour mon programme actuel (fiabilité, lisibilité, comportement), avec les blocs à ajouter ou modifier.',True),'sparkle')
        menu.addSeparator(); head(menu,'RÉGLAGES DE L’ASSISTANT')
        ctx=menu.addMenu(_v24_icon('palette',None,16),'Ce que l’IA voit')
        for key,label in [('include_block','Le bloc sélectionné'),('include_diagram','Le logigramme'),('include_code','Le code généré'),('include_libraries','Les bibliothèques'),('include_board','La carte Arduino'),('include_compile_errors','Les erreurs de compilation'),('include_serial','Le moniteur série')]:
            act(ctx,label,lambda k=key:toggle(k),None,s.get(key))
        lv=menu.addMenu(_v24_icon('brain',None,16),'Niveau des réponses')
        for v in ['Essentiel','Standard','Avancé','Expert Arduino']: act(lv,v,lambda x=v:setv('level',x),None,s.get('level','Standard')==v)
        st=menu.addMenu(_v24_icon('pencil',None,16),'Style des réponses')
        for v in ['Simple','Normal','Détaillé','Tutoriel']: act(st,v,lambda x=v:setv('style',x),None,s.get('style','Normal')==v)
        act(menu,'Lire les réponses à voix haute automatiquement',lambda:toggle('auto_read'),'volume',s.get('auto_read'))
        act(menu,'Relire la dernière réponse',self.speak_last_response,'volume')
        menu.addSeparator(); head(menu,'DISCUSSION')
        act(menu,'Nouvelle discussion',self.new_discussion,'plus')
        act(menu,'Historique et recherche…',self.open_history,'history')
        act(menu,'Exporter la discussion en texte…',self.export_discussion,'download')
        act(menu,'Effacer la discussion en cours…',self.clear_discussion,'trash')
        menu.addSeparator()
        act(menu,'Changer d’IA…',self.show_provider_menu,'bot')
        act(menu,'Profils, clés et modèles…',self.open_settings,'gear')
        anchor=getattr(self,'_v25_hdr',None) or self
        menu.exec(anchor.mapToGlobal(anchor.rect().bottomRight()-QPoint(260,0)))
    def show_provider_menu(self):
        menu=QMenu(self)
        menu.setStyleSheet("QMenu{background:#0b1220;color:#f8fafc;border:1px solid #334155;padding:5px;} QMenu::item{padding:8px 12px;} QMenu::item:selected{background:#1d4ed8;} QLineEdit{background:#111a2b;color:#f8fafc;border:1px solid #475569;border-radius:6px;padding:6px;}")
        wa=QWidgetAction(menu); search=QLineEdit(); search.setPlaceholderText('Rechercher une IA…'); wa.setDefaultWidget(search); menu.addAction(wa); menu.addSeparator()
        rows=[]
        for name in self.all_names():
            sym=self.status_symbol(name) or '—'
            label=f'{sym}  {self.display_name(name)}'
            act=QAction(label,menu); act.setEnabled(self.is_valid(name)); act.triggered.connect(lambda checked=False,n=name:self.select_provider(n)); menu.addAction(act); rows.append((name,act))
        menu.addSeparator()
        pin_name=self.current
        if pin_name:
            pinned=set(self.ai_data.get('top_pinned',[])); text=('📌 Désépingler' if pin_name in pinned else '📌 Épingler')+' « '+self.display_name(pin_name)+' »'
            pin=QAction(text,menu)
            def toggle_pin():
                pins=list(self.ai_data.get('top_pinned',[]))
                if pin_name in pins:pins=[x for x in pins if x!=pin_name]
                else:pins.append(pin_name)
                self.ai_data['top_pinned']=pins;self.save_ai_data();self.refresh_providers()
            pin.triggered.connect(toggle_pin);menu.addAction(pin)
        settings=QAction('⚙  Paramètres de l’IA',menu);settings.triggered.connect(self.open_settings);menu.addAction(settings)
        def filt(q):
            q=q.strip().lower()
            for name,act in rows:act.setVisible(not q or q in self.display_name(name).lower() or q in name.lower())
        search.textChanged.connect(filt)
        _anchor=getattr(self,'_v25_chip',None) or self.arrow_btn; menu.exec(_anchor.mapToGlobal(_anchor.rect().bottomLeft()))
    def search_in_discussion(self):self.open_history()
    def _L2_open_settings(self):
        dlg=QDialog(self); dlg.setWindowTitle('Paramètres de l’IA'); dlg.resize(880,820); dlg.setStyleSheet(_dialog_style()+_v19_dialog_theme_css(self)); root=QVBoxLayout(dlg); title=QLabel('PARAMÈTRES DE L’ASSISTANT IA'); title.setStyleSheet('font-size:13pt;font-weight:700;color:#f8fafc;'); root.addWidget(title)
        tabs=QTabWidget(); root.addWidget(tabs,1); key_tab=QWidget(); opt_tab=QWidget(); tabs.addTab(key_tab,'🔑  Clé API'); tabs.addTab(opt_tab,'⚙  Assistant & options')
        provider=QComboBox(); [provider.addItem(self.display_name(n),n) for n in self.all_names()]
        form=QFormLayout();
        prow=QHBoxLayout(); prow.addWidget(provider,1); prow.addWidget(V19InfoButton('Fournisseur IA','Sélectionnez le profil à configurer. Deux profils Gemini peuvent avoir deux clés et deux historiques différents.',dlg)); form.addRow('IA :',prow)
        name_row=QHBoxLayout(); name_edit=QLineEdit(); name_edit.setReadOnly(True); rename=QPushButton('✎ Renommer'); name_row.addWidget(name_edit,1); name_row.addWidget(rename); name_row.addWidget(V19InfoButton('Nom du profil','Le nom permet de différencier plusieurs configurations du même fournisseur.',dlg)); form.addRow('Nom :',name_row)
        model=QComboBox(); model.setMinimumWidth(390); mr=QHBoxLayout(); mr.addWidget(model,1); mr.addWidget(V19InfoButton('Modèle','Le modèle choisi détermine les capacités et les limites du fournisseur.',dlg)); form.addRow('Modèle :',mr)
        endpoint=QLineEdit(); er=QHBoxLayout(); er.addWidget(endpoint,1); er.addWidget(V19InfoButton('URL API','Adresse utilisée pour contacter ce fournisseur. Les fournisseurs intégrés utilisent leur endpoint officiel.',dlg)); form.addRow('URL API :',er)
        key=QLineEdit(); key.setEchoMode(QLineEdit.EchoMode.Password); eye=QPushButton('👁'); eye.setFixedWidth(34); self._bind_reveal(key,eye); kr=QHBoxLayout(); kr.addWidget(key,1); kr.addWidget(eye); form.addRow('Clé API :',kr)
        kl=QVBoxLayout(key_tab); kl.addLayout(form); sr=QHBoxLayout(); si=QLabel(''); st=QLabel(''); sr.addWidget(si); sr.addWidget(st); sr.addStretch(); kl.addLayout(sr)
        br=QHBoxLayout(); test=QPushButton('Tester la connexion'); madd=QPushButton('＋ Ajouter un modèle'); add=QPushButton('＋ Ajouter une IA'); delete=QPushButton('🗑 Supprimer'); delete.setObjectName('danger'); br.addWidget(test); br.addWidget(madd); br.addWidget(add); br.addWidget(delete); kl.addLayout(br)
        guide=QLabel(''); guide.setWordWrap(True); kl.addWidget(guide); inf=QLabel('Les clés API sont chiffrées dans donnees/uno_studio_ai.json (visibles seulement en maintenant le clic sur l’œil) et ne sont jamais intégrées au code Arduino généré.'); inf.setWordWrap(True); inf.setStyleSheet('color:#94a3b8;'); kl.addWidget(inf); kl.addStretch()
        opt=QVBoxLayout(opt_tab); level=QComboBox(); level.addItems(['Essentiel','Standard','Avancé','Expert Arduino']); style=QComboBox(); style.addItems(['Simple','Normal','Détaillé','Tutoriel'])
        def ir(control,title,text):r=QHBoxLayout();r.addWidget(control,1);r.addWidget(V19InfoButton(title,text,dlg));return r
        opt.addLayout(ir(level,'Niveau d’assistance','Essentiel : court. Standard : pratique. Avancé : plus détaillé. Expert Arduino : analyse approfondie sans modifier le programme.'))
        opt.addLayout(ir(style,'Style des réponses','Choisissez des mots simples, une réponse normale, détaillée ou un tutoriel étape par étape.'))
        ctx=QGroupBox('Ce que l’assistant peut voir'); cg=QVBoxLayout(ctx); checks={}; labels=[('include_block','Bloc sélectionné','Donne à l’assistant le bloc sélectionné et ses paramètres.'),('include_diagram','Organigramme complet','Donne à l’assistant la structure générale du projet.'),('include_code','Code Arduino généré','Permet l’analyse du code produit par UNO Studio.'),('include_libraries','Bibliothèques utilisées','Donne les bibliothèques nécessaires au projet.'),('include_board','Carte Arduino','Indique la carte cible de compilation.'),('include_port','Port sélectionné','Transmet le port COM actuel ; souvent inutile pour une question générale.'),('include_compile_errors','Dernières erreurs de compilation','Permet de diagnostiquer les erreurs de compilation.'),('include_serial','Derniers messages du moniteur série','Permet d’analyser les dernières données série.')]
        for k,label,desc in labels:
            cb=QCheckBox(label); checks[k]=cb; cg.addLayout(ir(cb,label,desc))
        opt.addWidget(ctx)
        debug=QCheckBox('Aide au diagnostic approfondi'); voice=QCheckBox('Autoriser l’entrée vocale'); read_resp=QCheckBox('Autoriser la lecture vocale'); auto_read=QCheckBox('Lire automatiquement les réponses')
        opt.addLayout(ir(debug,'Aide au diagnostic approfondi','Utilise davantage d’informations techniques pour rechercher les causes d’une erreur. Ne modifie jamais automatiquement le programme.'))
        opt.addLayout(ir(voice,'Entrée vocale','Permet d’utiliser la reconnaissance vocale native de Windows.'))
        opt.addLayout(ir(read_resp,'Lecture vocale','Autorise le bouton haut-parleur de chaque réponse.'))
        opt.addLayout(ir(auto_read,'Lecture automatique','Lit automatiquement chaque réponse quand elle est terminée.'))
        tv=QHBoxLayout(); bmic=QPushButton('🎤 Tester le microphone'); bs=QPushButton('🔊 Tester la voix'); bmic.clicked.connect(self.toggle_voice_input); bs.clicked.connect(lambda:self.speak_text('Ceci est un test de lecture vocale Windows.')); tv.addWidget(bmic);tv.addWidget(bs);opt.addLayout(tv)
        note=QLabel('Chaque profil conserve ses réglages séparément. Les informations ⓘ expliquent les options sans transformer la page en long texte.'); note.setWordWrap(True); note.setStyleSheet('color:#94a3b8;'); opt.addWidget(note);opt.addStretch()
        state={'saved_key':'','saved_model':'','saved_endpoint':'','valid':False}
        def current_name():return str(provider.currentData() or provider.currentText())
        def style_primary(btn,on):btn.setObjectName('primary' if on else '');btn.style().unpolish(btn);btn.style().polish(btn)
        def populate_models(keep=''):
            model.blockSignals(True);model.clear();n=current_name()
            for label,mid in self.model_choices(n):model.addItem(label,mid)
            model.addItem('Ajouter un modèle…','__ADD_MODEL__');idx=model.findData(keep) if keep else -1
            if idx<0 and model.count()>1:idx=0
            if idx>=0:model.setCurrentIndex(idx)
            model.blockSignals(False)
        def status(c,pending=False):
            has=bool(c.get('api_key'));ok=bool(c.get('valid')) and not pending;sym='✅' if ok else ('❌' if has and not pending else '')
            if c.get('last_error_kind') in ('rate_limit','server','network') and has and not ok and not pending:sym='⚠️'
            si.setText(sym);st.setText('Clé API valide — IA fonctionnelle' if ok else ('Clé API non validée' if has and not pending else ''));st.setStyleSheet('color:#4ade80;font-weight:700;' if ok else ('color:#fbbf24;font-weight:700;' if sym=='⚠️' else 'color:#f87171;font-weight:700;'))
        def guide_text(c,pending=False,testing=False):
            if testing:guide.setText('Test de connexion en cours…')
            elif not key.text().strip():guide.setText('Ajoutez votre clé API pour configurer cette IA.')
            elif pending:guide.setText('Testez la connexion de votre clé API pour vérifier qu’elle est valide.')
            elif c.get('valid'):guide.setText('✓ Connexion réussie. Cette IA est fonctionnelle.')
            else:guide.setText('La clé n’est pas validée. Consultez le détail du fournisseur si le test échoue.')
        def update(*_):
            n=current_name();c=self.cfg_for(n);cur=(key.text().strip(),str(model.currentData() or model.currentText()).strip(),endpoint.text().strip());saved=(state['saved_key'],state['saved_model'],state['saved_endpoint']);pending=cur!=saved;has=bool(cur[0]);style_primary(test,has);test.setEnabled(bool(has and (pending or not state['valid'])));status({'api_key':cur[0],'valid':state['valid'],'last_error_kind':c.get('last_error_kind')},pending);guide_text({'valid':state['valid']},pending);name_edit.setText(self.display_name(n));rename.setEnabled(n not in AI_BUILTINS)
        def load():
            n=current_name();c=self.cfg_for(n);key.setText(c.get('api_key',''));endpoint.setText(c.get('endpoint',''));populate_models(c.get('model',''));state.update(saved_key=c.get('api_key',''),saved_model=c.get('model',''),saved_endpoint=c.get('endpoint',''),valid=bool(c.get('valid') and c.get('api_key')));a=self.assistant_settings_for(n);level.setCurrentText(a.get('level','Standard'));style.setCurrentText(a.get('style','Normal'))
            for k in checks:checks[k].setChecked(bool(a.get(k)))
            debug.setChecked(bool(a.get('debug')));voice.setChecked(bool(a.get('voice_input')));read_resp.setChecked(bool(a.get('read_responses')));auto_read.setChecked(bool(a.get('auto_read')));update();self.update_context()
        def add_model():
            val,ok=_text_input(dlg,'Ajouter un modèle','Identifiant du modèle API :')
            if ok and val.strip():self.save_model_choice(current_name(),val.strip(),val.strip());populate_models(val.strip());update()
        def do_test():
            n=current_name();k=key.text().strip();m=str(model.currentData() or model.currentText()).strip();ep=endpoint.text().strip()
            if not k or m=='__ADD_MODEL__':return
            test.setEnabled(False);test.setText('Vérification…');guide_text({},False,True);QApplication.processEvents()
            try:
                self.call_test(n,{'api_key':k,'model':m,'endpoint':ep,'type':self.cfg_for(n).get('type','')});self.save_provider_result(n,k,m,ep,True,'','','');state.update(saved_key=k,saved_model=m,saved_endpoint=ep,valid=True);self.refresh_providers();update();msg_information(dlg,'Test de connexion','Connexion réussie. L’IA est maintenant fonctionnelle.')
            except Exception as e:
                if isinstance(e,AIAPIError):
                    old=self.cfg_for(n);keep=bool(old.get('api_key') and old.get('valid')) if e.kind in ('rate_limit','server','network') else False;self.save_provider_result(n,k,m,ep,keep,e.kind,e.api_code,e.provider_message or e.body);state.update(saved_key=k,saved_model=m,saved_endpoint=ep,valid=keep);update();guide.setText(self._user_error_text(e));guide.setStyleSheet('color:#fbbf24;font-weight:700;' if e.kind in ('rate_limit','server','network') else 'color:#f87171;font-weight:700;');msg_warning(dlg,'Test de connexion',self._user_error_text(e)+'\n\nDétail du fournisseur :\n\n'+(e.provider_message or e.body or str(e)))
                else:msg_warning(dlg,'Test de connexion','La connexion a échoué.\n\nDétail du fournisseur :\n\n'+str(e))
        provider.currentIndexChanged.connect(load);key.textChanged.connect(update);endpoint.textChanged.connect(update);model.currentTextChanged.connect(update);test.clicked.connect(do_test);madd.clicked.connect(add_model);model.activated.connect(lambda _:add_model() if model.currentData()=='__ADD_MODEL__' else None)
        def add_ai():
            created=self._add_profile_dialog(dlg)
            if created:provider.addItem(self.display_name(created),created);provider.setCurrentIndex(provider.findData(created));load()
        add.clicked.connect(add_ai)
        def rename_ai():
            old=current_name()
            if old in AI_BUILTINS:return
            new,ok=_text_input(dlg,'Renommer l’IA','Nouveau nom :',self.display_name(old));new=new.strip()
            if not ok or not new or new==old:return
            if new in self.all_names():msg_warning(dlg,'Renommer','Ce nom existe déjà.');return
            slot=self.ai_data.get('custom',{}).pop(old);slot['display_name']=new;self.ai_data['custom'][new]=slot;self.ai_data['conversations'][new]=self.ai_data.get('conversations',{}).pop(old,[]);self.ai_data['top']=[new if x==old else x for x in self.ai_data.get('top',[])];
            if self.current==old:self.current=new
            self.save_ai_data();load();self.refresh_providers()
        rename.clicked.connect(rename_ai)
        def delete_ai():
            n=current_name()
            if self.is_integrated_profile(n):
                if msg_question(dlg,'Supprimer la clé API',f'Voulez-vous vraiment supprimer la clé API de {self.display_name(n)} ?')!=QMessageBox.StandardButton.Yes:return
                if n in AI_BUILTINS:self.ai_data.get('providers',{}).pop(AI_BUILTINS[n]['key'],None)
                else:
                    slot=self.ai_data.get('custom',{}).get(n,{})
                    for kk in ('api_key','valid','last_error_kind','last_error_code','last_error_message'):slot.pop(kk,None)
            else:
                if msg_question(dlg,'Supprimer l’IA',f'Voulez-vous vraiment supprimer l’IA « {self.display_name(n)} » ?')!=QMessageBox.StandardButton.Yes:return
                self.ai_data.get('custom',{}).pop(n,None);self.ai_data.get('conversations',{}).pop(n,None);self.ai_data['top']=[x for x in self.ai_data.get('top',[]) if x!=n]
                if provider.currentIndex()>=0:provider.removeItem(provider.currentIndex())
            self.save_ai_data();load() if provider.count() else None;self.refresh_providers()
        delete.clicked.connect(delete_ai)
        def collect():
            s={'level':level.currentText(),'style':style.currentText()};s.update({k:checks[k].isChecked() for k in checks});s.update({'debug':debug.isChecked(),'voice_input':voice.isChecked(),'read_responses':read_resp.isChecked(),'auto_read':auto_read.isChecked()});return s
        dlg.finished.connect(lambda _:self.save_assistant_settings(current_name(),collect()) if current_name() else None)
        load();dlg.exec()
    def _v19_voice_reader(self,p):
        results=[]; had_error=False
        try:
            for raw in p.stdout:
                line=raw.strip()
                if not line:continue
                if line=='__UNO_READY__':self.voice_error.emit('Prêt à écouter. Parlez maintenant.')
                elif line.startswith('__UNO_TEXT__'):results.append(line[len('__UNO_TEXT__'):].strip())
                elif line=='__UNO_NO_FR__':had_error=True;self.voice_error.emit('La reconnaissance vocale française de Windows n’est pas installée ou n’est pas disponible pour ce compte Windows.')
                elif line.startswith('__UNO_ERR__'):had_error=True;self.voice_error.emit('Erreur de reconnaissance vocale Windows : '+line[len('__UNO_ERR__'):].strip())
        except Exception as e:
            if self._voice_listening:self.voice_error.emit('Erreur de lecture du moteur vocal Windows : '+str(e))
        finally:
            try:p.wait(timeout=2)
            except Exception:pass
            if self._v19_voice_proc is p:self._v19_voice_proc=None
            if self._voice_listening:
                self._voice_listening=False
                text=' '.join(x for x in results if x).strip()
                if not had_error:self.voice_result.emit(text)
            self._v19_voice_results=[];self.mic_btn.setIcon(make_ai_icon('mic','#ffffff'));self.mic_btn.setToolTip('Parler au microphone');self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;border:0;border-radius:12px;} QPushButton:hover{background:#1d4ed8;}')
    def _stop_tts_process(self,reset_button=True):
        p=getattr(self,'_tts_process',None)
        if p is not None and p.poll() is None:
            try:
                if self._v19_tts_control:Path(self._v19_tts_control).write_text('STOP',encoding='utf-8')
            except Exception:pass
            try:p.terminate()
            except Exception:pass
        old=getattr(self,'_tts_button',None);self._tts_process=None;self._tts_paused=False;self._tts_button=None;self._tts_text=''
        try:self._tts_watch.stop()
        except Exception:pass
        if reset_button:self._set_tts_button_state(old,'stopped')
        self._tts_cleanup_files()
    def toggle_tts_for_button(self,text,button):
        if self._tts_process and self._tts_process.poll() is None and button is self._tts_button:
            try:
                if self._tts_paused:Path(self._v19_tts_control).write_text('RESUME',encoding='utf-8');self._tts_paused=False;self._set_tts_button_state(button,'playing')
                else:Path(self._v19_tts_control).write_text('PAUSE',encoding='utf-8');self._tts_paused=True;self._set_tts_button_state(button,'paused')
                return
            except Exception:self._stop_tts_process()
        self.speak_text(text,button)
    def _check_tts_process(self):
        p=self._tts_process
        if p is not None and p.poll() is not None:
            old=self._tts_button;self._tts_process=None;self._tts_paused=False;self._tts_button=None;self._tts_text='';
            try:self._tts_watch.stop()
            except Exception:pass
            self._set_tts_button_state(old,'stopped');self._tts_cleanup_files()
    def _L2_closeEvent(self,event):
        try:
            if self._v19_voice_proc and self._v19_voice_proc.poll() is None:self._v19_voice_proc.terminate()
        except Exception:pass
        self._stop_tts_process();self._L1_closeEvent(event)
    # ---- couche V19CompleteAIPanel
    def _L3_init__(self, main):
        self._L2_init__(main)
        self._enhance_v19_complete()
    def visible_logo_capacity(self):
        valid = self.valid_names()
        if not valid:
            return 1
        available = max(46, self.width() - 220)
        return max(1, min(len(valid), available // 48))
    def _ordered_names(self):
        valid = self.valid_names()
        pinned = list(dict.fromkeys([n for n in self.ai_data.get('top_pinned', []) if n in valid]))
        rest = [n for n in self.ai_data.get('top', []) if n in valid and n not in pinned]
        rest = list(dict.fromkeys(rest))
        rest.sort(key=lambda n: (self.cfg_for(n).get('use_count', 0), self.cfg_for(n).get('last_used', 0)), reverse=True)
        others = [n for n in valid if n not in pinned and n not in rest]
        others.sort(key=lambda n: (self.cfg_for(n).get('use_count', 0), self.cfg_for(n).get('last_used', 0)), reverse=True)
        return pinned + rest + others
    def refresh_providers(self):
        self.clear_layout(self.logo_row)
        valid = self.valid_names()
        if not valid:
            self.current = ''
            self.current_session = None
            self.current_ai_label.clear()
            self.current_ai_label.hide()
            self.stack.setCurrentWidget(self.setup_page)
            self.discussion_btn.setEnabled(False)
            self.explain_btn.setEnabled(False)
            self.analyze_btn.setEnabled(False)
            self._clear_message_widgets()
            self._sync_send_state()
            self._enhance_setup_page()
            return
        order = self._ordered_names()
        visible = order[:self.visible_logo_capacity()]
        if self.current not in valid:
            self.current = visible[0] if visible else valid[0]
        self.current_ai_label.setText('— ' + self.display_name(self.current))
        self.current_ai_label.show()
        for name in visible:
            b = AILogoButton(self.provider_base(name) or name)
            b.set_active(name == self.current)
            b.setToolTip(self.display_name(name))
            b.clicked.connect(lambda checked=False, n=name: self.select_provider(n))
            self.logo_row.addWidget(b)
        self.stack.setCurrentWidget(self.chat_page)
        self.load_conversation()
        self.discussion_btn.setEnabled(True)
        self.explain_btn.setEnabled(bool(getattr(self.main, 'selected', None)))
        self.analyze_btn.setEnabled(True)
        self._sync_send_state()
        self.update_context()
    def usage_touch(self, name):
        # Met à jour l'utilisation sans réordonner le bandeau au clic.
        now = time.time()
        if name in AI_BUILTINS:
            slot = self.ai_data.setdefault('providers', {}).setdefault(AI_BUILTINS[name]['key'], {})
        else:
            slot = self.ai_data.setdefault('custom', {}).setdefault(name, {})
        slot['use_count'] = int(slot.get('use_count', 0)) + 1
        slot['last_used'] = now
        if name not in self.ai_data.setdefault('top', []):
            self.ai_data['top'].append(name)
        self.save_ai_data()
    def _refresh_active_logo_only(self):
        for b in self.findChildren(AILogoButton):
            try:
                b.set_active(b.toolTip() == self.display_name(self.current))
            except Exception:
                pass
        self.current_ai_label.setText('— ' + self.display_name(self.current))
        self.current_ai_label.show()
    def _enhance_v19_complete(self):
        # La recherche de discussion est dans Historique; pas de loupe dans la zone de saisie.
        old = getattr(self, 'search_discussion_btn', None)
        if old is not None:
            old.deleteLater()
            self.search_discussion_btn = None
        try:
            self.input.setMinimumHeight(86)
            self.input.setMaximumHeight(340)
        except Exception:
            pass
        self.explain_btn.setText('💡 Expliquer le bloc')
        self.analyze_btn.setText('🧪 Tester mon programme')
        self.analyze_btn.setToolTip('Recherche des problèmes et améliorations du programme sans le modifier automatiquement.')
        self.mic_btn.setFixedSize(48,48)
        self.mic_btn.setIcon(make_ai_icon('mic','#ffffff'))
        self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;color:white;border:0;border-radius:12px;} QPushButton:hover{background:#1d4ed8;}')
        self.send_btn.setFixedSize(48,48)
        self.send_btn.setText('➤')
        if not hasattr(self, 'v19_bottom_btn'):
            self.v19_bottom_btn=QPushButton('⌄')
            self.v19_bottom_btn.setFixedSize(34,28)
            self.v19_bottom_btn.setToolTip('Revenir au dernier message')
            self.v19_bottom_btn.setStyleSheet('QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:8px;font-size:13pt;font-weight:700;padding:0;} QPushButton:hover{background:#203555;border-color:#60a5fa;}')
            self.v19_bottom_btn.clicked.connect(self._scroll_chat_bottom_v19)
            cp=self.chat_page.layout()
            if cp is not None:
                cp.insertWidget(max(0,cp.count()-1),self.v19_bottom_btn,0,Qt.AlignmentFlag.AlignHCenter)
        self.v19_bottom_btn.hide()
        try:self.chat_scroll.verticalScrollBar().valueChanged.connect(self._update_last_message_button)
        except Exception:pass
        self._apply_v19_scrollbars_complete()
        self._enhance_setup_page()
    def _enhance_setup_page(self):
        if hasattr(self,'setup_settings_btn'):
            return
        try:
            layout=self.setup_page.layout()
            self.setup_settings_btn=QPushButton('⚙ Ouvrir les paramètres de l’Assistant IA');self.setup_settings_btn.setObjectName('primary');self.setup_settings_btn.clicked.connect(self.open_settings)
            self.setup_help_btn=QPushButton('❓ Comment configurer une IA ?');self.setup_help_btn.clicked.connect(self.main.open_guide)
            idx=max(0,layout.count()-1);layout.insertWidget(idx,self.setup_settings_btn);layout.insertWidget(idx+1,self.setup_help_btn)
        except Exception:pass
    def _update_setup_actions(self):
        for name in ('setup_settings_btn','setup_help_btn'):
            try:getattr(self,name).setEnabled(True)
            except Exception:pass
    def _update_v19_complete_status(self):
        try:
            if hasattr(self.main,'v19_activity'):
                self.main.v19_activity.setText('IA active : '+(self.display_name(self.current) if self.current else 'Aucune IA'))
            if hasattr(self.main,'_update_v18_state'):self.main._update_v18_state()
        except Exception:pass
    def _read_complete_voice(self,p):
        results=[];had_error=False
        try:
            for raw in p.stdout:
                line=raw.strip()
                if not line:continue
                if line=='__UNO_READY__':self.voice_error.emit('Microphone prêt : parlez maintenant.')
                elif line.startswith('__UNO_TEXT__'):results.append(line[len('__UNO_TEXT__'):].strip())
                elif line=='__UNO_NO_FR__':had_error=True;self.voice_error.emit('La reconnaissance vocale française de Windows n’est pas installée. Activez la langue française et sa reconnaissance vocale dans Windows.')
                elif line.startswith('__UNO_ERR__'):had_error=True;self.voice_error.emit('La reconnaissance vocale Windows a rencontré une erreur : '+line[len('__UNO_ERR__'):].strip())
        except Exception as e:
            had_error=True
            if self._voice_listening:self.voice_error.emit('Erreur de communication avec Windows : '+str(e))
        finally:
            try:p.wait(timeout=3)
            except Exception:pass
            if getattr(self,'_v19_voice_complete_proc',None) is p:self._v19_voice_complete_proc=None
            was_listening=self._voice_listening;self._voice_listening=False
            self._v19_voice_results=[]
            self.mic_btn.setIcon(make_ai_icon('mic','#ffffff'));self.mic_btn.setToolTip('Parler au microphone');self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;color:white;border:0;border-radius:12px;} QPushButton:hover{background:#1d4ed8;}')
            text=' '.join(x for x in results if x).strip()
            if was_listening and not had_error:
                if text:self.input.setPlainText(text);self._sync_send_state();self.send_prompt(text,True)
                else:self.voice_error.emit('Aucun texte reconnu. Parlez clairement puis réessayez.')
    def _L3_voice_error(self,text):
        if not text:return
        self.chat_error.setText('🎤 '+text);self.chat_error.setStyleSheet('QLabel{color:#fecaca;background:#3b1720;border:1px solid #ef4444;border-radius:6px;padding:7px;}');self.chat_error.show()
        QTimer.singleShot(2500,self._clear_chat_error)
    def _watch_tts_output(self,proc):
        try:
            for raw in proc.stdout:
                line=raw.strip()
                if line.startswith('__UNO_TTS_ERR__'):
                    self.voice_error.emit('La lecture vocale Windows n’a pas pu démarrer : '+line[len('__UNO_TTS_ERR__'):].strip())
                elif line=='__UNO_TTS_DONE__':
                    QTimer.singleShot(0, self._check_tts_process)
        except Exception as e:
            self.voice_error.emit('Erreur de lecture vocale Windows : '+str(e))
    # ---- couche V19_2AIPanel
    def _L4_init__(self, main):
        self._L3_init__(main)
        self._v192_voice_script_dir=None
        self._v192_tts_script_dir=None
        self._v192_voice_process=None
        self._v192_move_bottom_button_above_mic()
        self._v192_apply_scrollbar_triangles()
        self._v192_refresh_input_state()
    def _v192_move_bottom_button_above_mic(self):
        btn=getattr(self,'v19_bottom_btn',None); mic=getattr(self,'mic_btn',None)
        if btn is None or mic is None:return
        try:
            old_parent=btn.parentWidget(); old_layout=old_parent.layout() if old_parent else None
            if old_layout is not None:
                idx=old_layout.indexOf(btn)
                if idx>=0:old_layout.takeAt(idx)
            action_widget=mic.parentWidget(); stack=action_widget.layout() if action_widget else None
            if stack is not None:
                btn.setParent(action_widget);btn.setText('▼');btn.setFixedSize(42,28);btn.setToolTip('Revenir au dernier message')
                stack.insertWidget(0,btn,0,Qt.AlignmentFlag.AlignHCenter);btn.hide()
        except Exception:pass
    def _v192_refresh_input_state(self):
        try:self.input.setMinimumHeight(82);self.input.setMaximumHeight(340);self.input.update_height()
        except Exception:pass
    def _v192_apply_scrollbar_triangles(self):
        try:
            app=QApplication.instance()
            if app is None:return
            marker='/* UNO_V19_2_TRIANGLE_SCROLLBARS */';css=app.styleSheet() or ''
            if marker in css:css=css.split(marker)[0]
            app.setStyleSheet(css+'\n'+marker+'\n'+_v192_triangle_scrollbar_stylesheet())
        except Exception:pass
    def _apply_v19_scrollbars_complete(self):self._v192_apply_scrollbar_triangles()
    def _v192_focus_current_discussion(self):
        try:self.load_conversation();QTimer.singleShot(100,self._scroll_chat_bottom_v19);self.input.setFocus();self.input.ensureCursorVisible()
        except Exception:pass
    def _voice_process_script(self):
        return r'''Add-Type -AssemblyName System.Speech
$ErrorActionPreference='Stop'
try{[Console]::OutputEncoding=[System.Text.Encoding]::UTF8}catch{}
$rec=$null;$ps=$null
try{
  $infos=[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers()
  $info=$infos | Where-Object {$_.Culture.Name -eq 'fr-FR'} | Select-Object -First 1
  if($null -eq $info){$info=$infos | Where-Object {$_.Culture.TwoLetterISOLanguageName -eq 'fr'} | Select-Object -First 1}
  if($null -eq $info){Write-Output '__UNO_NO_FR__';[Console]::Out.Flush();exit 3}
  $rec=New-Object System.Speech.Recognition.SpeechRecognitionEngine($info)
  $grammar=New-Object System.Speech.Recognition.DictationGrammar
  $grammar.Enabled=$true
  $rec.LoadGrammar($grammar)
  if($rec.Grammars.Count -lt 1){throw 'Aucune grammaire de dictee n a pu etre chargee par Windows.'}
  $rec.InitialSilenceTimeout=[TimeSpan]::FromSeconds(8)
  $rec.BabbleTimeout=[TimeSpan]::FromSeconds(5)
  $rec.EndSilenceTimeout=[TimeSpan]::FromMilliseconds(1000)
  $rec.SetInputToDefaultAudioDevice()
  $ps=[PowerShell]::Create()
  [void]$ps.AddScript({ while($true){ $l=[Console]::In.ReadLine(); if($null -eq $l -or $l.Trim().ToUpper() -eq 'STOP'){break} } })
  $ar=$ps.BeginInvoke()
  [Console]::WriteLine('__UNO_READY__');[Console]::Out.Flush()
  while(-not $ar.IsCompleted){
    $r=$null
    try{$r=$rec.Recognize([TimeSpan]::FromSeconds(1))}catch{ if($_.Exception.Message -match 'audio|Audio'){throw}else{$r=$null} }
    if($r -and $r.Text){[Console]::WriteLine(('__UNO_TEXT__'+$r.Text));[Console]::Out.Flush()}
  }
}catch{[Console]::WriteLine(('__UNO_ERR__'+$_.Exception.Message));[Console]::Out.Flush()}
finally{try{if($ps){$ps.Stop();$ps.Dispose()}}catch{};try{if($rec){$rec.Dispose()}}catch{}}
'''
    def _L4_toggle_voice_input(self):
        if not self.current:
            msg_information(self,'Entrée vocale','Configurez puis validez au moins une IA avant d’utiliser le microphone.');return
        if not self.assistant_settings_for(self.current).get('voice_input',True):
            _v19_info(self,'Entrée vocale','La saisie vocale est désactivée pour ce profil. Activez « Entrée vocale » dans les paramètres.');return
        if _os_v19.name!='nt':
            msg_warning(self,'Entrée vocale','La reconnaissance vocale native est disponible uniquement sous Windows.');return
        proc=self._v192_voice_process
        if proc is not None and proc.poll() is None:
            try:proc.stdin.write('STOP\n');proc.stdin.flush()
            except Exception:
                try:proc.terminate()
                except Exception:pass
            self.mic_btn.setToolTip('Fin de la dictée…');return
        try:
            d=Path(_tempfile_v192.mkdtemp(prefix='uno_voice_v192_'));sp=d/'voice.ps1';sp.write_text(self._voice_process_script(),encoding='utf-8-sig');self._v192_voice_script_dir=str(d)
            self._v192_voice_results=[];self._voice_listening=True;self.mic_btn.setIcon(make_ai_icon('mic','#ffffff'));self.mic_btn.setToolTip('Arrêter l’écoute et envoyer');self.mic_btn.setStyleSheet('QPushButton{background:#1d4ed8;color:#ffffff;border:2px solid #ffffff;border-radius:12px;}')
            p=subprocess.Popen(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(sp)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',bufsize=1,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));self._v192_voice_process=p
            threading.Thread(target=self._v192_read_voice,args=(p,),daemon=True).start()
        except Exception as e:
            self._voice_listening=False;self._v192_voice_process=None;shutil.rmtree(self._v192_voice_script_dir or '',ignore_errors=True);self._v192_voice_script_dir=None;msg_warning(self,'Entrée vocale Windows','Impossible de démarrer la reconnaissance vocale Windows.\n\n'+str(e))
    def _v192_read_voice(self,p):
        results=[];had_error=False
        try:
            for raw in p.stdout:
                line=raw.strip()
                if not line:continue
                if line=='__UNO_READY__':self.voice_error.emit('Microphone prêt : parlez maintenant.')
                elif line.startswith('__UNO_TEXT__'):results.append(line[len('__UNO_TEXT__'):].strip())
                elif line=='__UNO_NO_FR__':had_error=True;self.voice_error.emit('La reconnaissance vocale française de Windows n’est pas disponible. Activez la reconnaissance vocale française dans Windows.')
                elif line.startswith('__UNO_ERR__'):had_error=True;self.voice_error.emit('Erreur de reconnaissance vocale Windows : '+line[len('__UNO_ERR__'):].strip())
        except Exception as e:
            had_error=True
            if self._voice_listening:self.voice_error.emit('Erreur de communication avec Windows : '+str(e))
        finally:
            try:p.wait(timeout=3)
            except Exception:pass
            if self._v192_voice_process is p:self._v192_voice_process=None
            was_listening=self._voice_listening;self._voice_listening=False;self.mic_btn.setIcon(make_ai_icon('mic','#ffffff'));self.mic_btn.setToolTip('Parler au microphone');self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;color:white;border:0;border-radius:12px;} QPushButton:hover{background:#1d4ed8;}')
            text=' '.join(x for x in results if x).strip()
            if was_listening and not had_error:
                if text:self.input.setPlainText(text);self._sync_send_state();self.send_prompt(text,True)
                else:self.voice_error.emit('Aucun texte reconnu. Parlez clairement puis réessayez.')
            shutil.rmtree(self._v192_voice_script_dir or '',ignore_errors=True);self._v192_voice_script_dir=None
    def _v192_watch_tts(self,p):
        try:
            for raw in p.stdout:
                line=raw.strip()
                if line.startswith('__UNO_TTS_ERR__'):self.voice_error.emit('La lecture vocale Windows n’a pas pu démarrer : '+line[len('__UNO_TTS_ERR__'):].strip())
                elif line=='__UNO_TTS_DONE__':QTimer.singleShot(0,self._check_tts_process)
        except Exception as e:self.voice_error.emit('Erreur de lecture vocale Windows : '+str(e))
        finally:
            try:p.wait(timeout=3)
            except Exception:pass
            if p.poll() is not None:QTimer.singleShot(0,self._check_tts_process)
    def _tts_cleanup_files(self):
        shutil.rmtree(getattr(self,'_v192_tts_script_dir',None) or '',ignore_errors=True);self._v192_tts_script_dir=None;self._v19_tts_dir=None;self._v19_tts_control=None
    def closeEvent(self,event):
        try:
            p=getattr(self,'_v192_voice_process',None)
            if p is not None and p.poll() is None:
                try:p.stdin.write('STOP\n');p.stdin.flush()
                except Exception:
                    try:p.terminate()
                    except Exception:pass
        except Exception:pass
        try:self._stop_tts_process()
        except Exception:pass
        self._L2_closeEvent(event)
    # ---- couche V19_4AIPanel
    def _L5_init__(self, main):
        self._v194_resize_timer = None
        self._L4_init__(main)
        self._v194_adapt_empty_card()
        self._v194_refresh_message_widths()
    def _L5_add_empty_state(self):
        # Carte d'accueil responsive : 2 colonnes quand possible, une colonne sur petit panneau.
        light = _v19_is_light(self)
        card = QFrame(self.message_container)
        card.setObjectName('V194EmptyCard')
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        card.setStyleSheet(
            'QFrame#V194EmptyCard{background:#ffffff;border:1px solid #d5dde8;border-radius:12px;}'
            'QFrame#V194EmptyCard QLabel{color:#111827;}'
            'QFrame#V194EmptyCard QPushButton{background:#f8fafc;color:#111827;border:1px solid #cbd5e1;border-radius:9px;padding:9px 10px;font-weight:600;}'
            'QFrame#V194EmptyCard QPushButton:hover{background:#eff6ff;border-color:#2563eb;}'
            if light else
            'QFrame#V194EmptyCard{background:#0b1628;border:1px solid #26364d;border-radius:12px;}'
            'QFrame#V194EmptyCard QLabel{color:#e5e7eb;}'
            'QFrame#V194EmptyCard QPushButton{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:9px;padding:9px 10px;font-weight:600;}'
            'QFrame#V194EmptyCard QPushButton:hover{background:#203555;border-color:#60a5fa;}'
        )
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16,14,16,14)
        lay.setSpacing(8)
        h = QLabel('Que voulez-vous faire ?')
        h.setStyleSheet('font-weight:700;font-size:11.5pt;')
        lay.addWidget(h)
        s = QLabel('Commencez une discussion ou utilisez directement une fonction de l’assistant.')
        s.setWordWrap(True)
        s.setStyleSheet('color:#64748b;' if light else 'color:#94a3b8;')
        lay.addWidget(s)

        grid = QGridLayout()
        grid.setHorizontalSpacing(7); grid.setVerticalSpacing(7)
        buttons = []
        start = QPushButton('＋ Commencer une discussion')
        start.clicked.connect(self.new_discussion); buttons.append(start)
        explain = QPushButton('💡 Expliquer mon bloc')
        explain.setEnabled(bool(getattr(self.main,'selected',None)))
        explain.clicked.connect(self.explain_btn.click); buttons.append(explain)
        test = QPushButton('🧪 Tester mon programme')
        test.clicked.connect(self.analyze_btn.click); buttons.append(test)
        help_btn = QPushButton('❓ Aide')
        try: help_btn.clicked.connect(self.main.open_guide)
        except Exception: pass
        buttons.append(help_btn)
        settings = QPushButton('⚙ Paramètres')
        settings.clicked.connect(self.open_settings); buttons.append(settings)
        self._v194_empty_buttons = buttons
        self._v194_empty_grid = grid
        for b in buttons:
            grid.addWidget(b, 0, 0)
        lay.addLayout(grid)
        self.message_layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter)
        self._v194_empty_card = card
        self._v194_layout_empty_buttons()
    def _L5_v194_layout_empty_buttons(self):
        card = getattr(self, '_v194_empty_card', None)
        grid = getattr(self, '_v194_empty_grid', None)
        buttons = getattr(self, '_v194_empty_buttons', [])
        if card is None or grid is None or not buttons:
            return
        try:
            # Nettoie la grille puis choisit 2 colonnes si le contenu le permet.
            while grid.count():
                item = grid.takeAt(0)
                if item.widget():
                    item.widget().setParent(card)
            width = card.width()
            two_cols = width >= 540
            for i, b in enumerate(buttons):
                if two_cols:
                    r, c = divmod(i, 2)
                    grid.addWidget(b, r, c)
                else:
                    grid.addWidget(b, i, 0)
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            grid.setColumnStretch(0, 1)
            grid.setColumnStretch(1, 1 if two_cols else 0)
            card.setMinimumWidth(min(320, max(220, self.message_container.width() - 24)))
            card.setMaximumWidth(min(780, max(260, self.message_container.width() - 24)))
            card.adjustSize()
        except Exception:
            pass
    def _v194_adapt_empty_card(self):
        try:
            self._v194_layout_empty_buttons()
        except Exception:
            pass
    def _v194_refresh_message_widths(self):
        for w in self.message_container.findChildren(AIMessageWidget):
            try: w.refresh_responsive_size()
            except Exception: pass
        self._v194_layout_empty_buttons()
    def _v194_apply_resize(self):
        self._v194_layout_empty_buttons()
        self._v194_refresh_message_widths()
        # Recalcule uniquement les logos si la capacité change réellement.
        if not self.current:
            return
        try:
            cap = self.visible_logo_capacity()
            names = self._ordered_names()[:cap]
            existing = [b.toolTip() for b in self.findChildren(AILogoButton)]
            wanted = [self.display_name(n) for n in names]
            if existing != wanted:
                self._v194_rebuild_logo_row(names)
            else:
                self._refresh_active_logo_only()
        except Exception:
            pass
    def _v194_rebuild_logo_row(self, names=None):
        names = self._ordered_names()[:self.visible_logo_capacity()] if names is None else list(names)
        self.clear_layout(self.logo_row)
        for name in names:
            b = AILogoButton(self.provider_base(name) or name)
            b.set_active(name == self.current)
            b.setToolTip(self.display_name(name))
            b.clicked.connect(lambda checked=False, n=name: self.select_provider(n))
            self.logo_row.addWidget(b)
    def _v194_focus_current_discussion(self):
        try:
            self.load_conversation()
            QTimer.singleShot(60, self._scroll_chat_bottom_v19)
            self.input.setFocus()
            self.input.ensureCursorVisible()
        except Exception:
            pass
    def _L5_select_provider(self, name):
        # Garde la position du profil dans le bandeau : le clic change uniquement l'état actif.
        if not self.is_valid(name):
            return
        self.current = name
        self.current_session = None
        self.usage_touch(name)
        self._refresh_active_logo_only()
        self.load_conversation()
        QTimer.singleShot(60, self._scroll_chat_bottom_v19)
        self.update_context(); self._sync_send_state(); self._update_v19_complete_status()
    # ---- couche V19_5AIPanel
    def _L6_init__(self, main):
        self._v195_resize_timer = None
        self._L5_init__(main)
        self._replace_v195_input()
        # V19.4 appliquait ensuite ses styles de flèches/chevrons : on remet
        # explicitement les triangles simples demandés.
        self._v192_apply_scrollbar_triangles()
        QTimer.singleShot(0, self._v195_refresh_message_layout)
    def _replace_v195_input(self):
        old = getattr(self, 'input', None)
        if old is None:
            return
        parent = old.parentWidget()
        layout = parent.layout() if parent else None
        if layout is None:
            return
        idx = layout.indexOf(old)
        if idx < 0:
            return
        try:
            layout.takeAt(idx)
            old.deleteLater()
            self.input = V19_5GrowingTextEdit(parent)
            self.input.sendRequested.connect(self.send)
            self.input.textChanged.connect(self._sync_send_state)
            layout.insertWidget(idx, self.input, 1, Qt.AlignmentFlag.AlignBottom)
            self.input.update_height()
        except Exception:
            pass
    def _L6_load_conversation(self):
        """Charge la conversation et affiche aussi l'accueil lorsqu'aucune session n'existe."""
        s = self.current_session_obj()
        if not s:
            sessions = self.conversation_bucket()
            if sessions:
                s = max(sessions, key=lambda x: x.get('updated', 0))
                self.current_session = s.get('id')
        s = self.current_session_obj()
        if not s:
            self.last_assistant_text = ''
            if getattr(self, 'current', None):
                self._format_message_widgets([])
            else:
                self._clear_message_widgets()
            return
        msgs = s.get('messages', [])
        self.last_assistant_text = ''
        for m in msgs:
            if m.get('role') == 'assistant':
                self.last_assistant_text = m.get('text', '')
        self._format_message_widgets(msgs)
        QTimer.singleShot(80, self._scroll_chat_bottom_v19)
    def _v195_refresh_message_layout(self):
        try:
            for w in self.message_container.findChildren(AIMessageWidget):
                w.refresh_responsive_size()
            if hasattr(self, '_v194_adapt_empty_card'):
                self._v194_adapt_empty_card()
        except Exception:
            pass
    def _v194_layout_empty_buttons(self):
        # Même accueil V19.4, mais sans débordement : la carte bascule
        # automatiquement en colonne si deux boutons ne tiennent pas.
        self._L5_v194_layout_empty_buttons()
        try:
            grid = getattr(self, '_v194_empty_grid', None)
            card = getattr(self, '_v194_empty_card', None)
            buttons = getattr(self, '_v194_empty_buttons', [])
            if grid is None or card is None or not buttons:
                return
            while grid.count():
                item = grid.takeAt(0)
                if item.widget():
                    item.widget().setParent(card)
            available = max(240, card.width() - 32)
            needed = max((b.sizeHint().width() for b in buttons), default=180)
            two_cols = available >= needed * 2 + 8
            for i, b in enumerate(buttons):
                if two_cols:
                    r, c = divmod(i, 2)
                else:
                    r, c = i, 0
                grid.addWidget(b, r, c)
                b.setMinimumWidth(0)
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            grid.setColumnStretch(0, 1)
            grid.setColumnStretch(1, 1 if two_cols else 0)
            card.setMinimumWidth(max(220, min(820, self.message_container.width() - 20)))
            card.setMaximumWidth(max(240, min(900, self.message_container.width() - 20)))
            card.adjustSize()
        except Exception:
            pass
    # ---- couche V19_6AIPanel
    def _L7_init__(self, main):
        self._L6_init__(main)
        QTimer.singleShot(0, self._v196_finalize_layout)
    def _v196_finalize_layout(self):
        try:
            self.input.setMinimumHeight(96)
            self.input.setMaximumHeight(176)
            self.input.update_height()
        except Exception:
            pass
        try:
            self._v194_apply_resize()
        except Exception:
            try:
                self._v195_refresh_message_layout()
            except Exception:
                pass
    def _refresh_logos_for_width(self):
        # Redessine uniquement si la capacité change, sans toucher à la conversation.
        if not self.current:
            return
        try:
            cap = self.visible_logo_capacity()
            wanted = [self.display_name(n) for n in self._ordered_names()[:cap]]
            existing = [b.toolTip() for b in self.findChildren(AILogoButton)]
            if existing != wanted:
                self._v194_rebuild_logo_row(self._ordered_names()[:cap])
            else:
                self._refresh_active_logo_only()
        except Exception:
            pass
    # ---- couche V19_7AIPanel
    DEFAULT_ASSISTANT_SETTINGS = dict(_L2_DEFAULT_ASSISTANT_SETTINGS)
    DEFAULT_ASSISTANT_SETTINGS.update({'include_app_settings': True})
    def _L8_init__(self, main):
        self._v197_scroll_positions = {}
        self._v197_initial_open = True
        self._v197_resize_timer = None
        self._L7_init__(main)
        QTimer.singleShot(0, self._v197_finalize_ui)
    def _v197_finalize_ui(self):
        try:
            self.setMinimumWidth(0)
            self.chat_page.setMinimumWidth(0)
            self.chat_scroll.setMinimumWidth(0)
            self.message_container.setMinimumWidth(0)
            self.input.setMinimumHeight(102)
            self.input.setMaximumHeight(340)
            self.input.update_height()
            self._v197_apply_triangles()
            self._v197_compact_messages()
            self._v197_layout_empty_card()
        except Exception:
            pass
    def _v197_apply_triangles(self):
        try:
            app = QApplication.instance()
            if app is None:
                return
            marker = '/* UNO_V19_7_TRIANGLES */'
            css = app.styleSheet() or ''
            if marker in css:
                css = css.split(marker)[0]
            app.setStyleSheet(css + '\n' + marker + '\n' + _v197_triangle_scrollbar_stylesheet())
        except Exception:
            pass
    def _migrate_v19_7_settings(self):
        changed = False
        for name in self.all_names():
            cfg = self.ai_data.get('custom', {}).get(name, {}) if name not in AI_BUILTINS else self.ai_data.get('providers', {}).get(AI_BUILTINS[name]['key'], {})
            if isinstance(cfg, dict) and 'include_app_settings' not in cfg:
                cfg['include_app_settings'] = True
                changed = True
        if changed:
            self.save_ai_data()
    def _L8_build_context(self):
        base = self._L0_build_context()
        extra = ''
        try:
            if self.assistant_settings_for(self.current).get('include_app_settings', True):
                prefs = getattr(self.main, '_v18_prefs', {}) or {}
                extra = (
                    'Paramètres actuels de UNO Studio (lecture seule, aucune clé API ni donnée secrète) :\n'
                    f'- Apparence : {prefs.get("appearance", "Sombre")}\n'
                    f'- Couleur d’accent : {prefs.get("accent", "#2563eb")}\n'
                    f'- Grille de l’organigramme : {"activée" if prefs.get("show_grid", True) else "désactivée"}\n'
                    f'- Ouvrir le dernier projet au démarrage : {"activé" if prefs.get("open_last_project", False) else "désactivé"}\n'
                    f'- Confirmations de suppression : {"activées" if prefs.get("confirm_delete", True) else "désactivées"}\n'
                    f'- Conseils : {"activés" if prefs.get("tips", True) else "désactivés"}\n'
                    'Rubriques : Général, Apparence, Éditeur, Assistant IA, Voix, Données, Arduino, Développeur, À propos. '
                    'Si l’utilisateur demande où trouver un réglage, indique clairement la rubrique et le nom du réglage. '
                    'Les paramètres sont fournis en lecture seule : ne prétends jamais les modifier.'
                )
        except Exception:
            pass
        return '\n\n'.join(x for x in (base, extra) if x)
    def _v197_compact_messages(self):
        try:
            for w in self.message_container.findChildren(AIMessageWidget):
                w.refresh_responsive_size()
        except Exception:
            pass
    def _save_current_scroll(self):
        try:
            sid = self.current_session
            if sid and hasattr(self, 'chat_scroll'):
                self._v197_scroll_positions[sid] = self.chat_scroll.verticalScrollBar().value()
        except Exception:
            pass
    def _restore_scroll_or_bottom(self):
        def apply():
            try:
                sid = self.current_session
                bar = self.chat_scroll.verticalScrollBar()
                if sid in self._v197_scroll_positions and not self._v197_initial_open:
                    bar.setValue(max(0, min(bar.maximum(), self._v197_scroll_positions[sid])))
                else:
                    bar.setValue(bar.maximum())
                    if sid and sid not in self._v197_scroll_positions:
                        self._v197_scroll_positions[sid] = bar.value()
                self._v197_initial_open = False
                self._update_last_message_button()
            except Exception:
                pass
        QTimer.singleShot(150, apply)
        QTimer.singleShot(300, apply)
    def _L8_load_conversation(self):
        self._migrate_v19_7_settings()
        self._save_current_scroll()
        try:
            self._L6_load_conversation()
        finally:
            QTimer.singleShot(0, self._v197_compact_messages)
            self._restore_scroll_or_bottom()
    def _L8_select_provider(self, name):
        self._save_current_scroll()
        old_positions = dict(self._v197_scroll_positions)
        self._L5_select_provider(name)
        self._v197_initial_open = False
        self._v197_scroll_positions.update(old_positions)
        self._restore_scroll_or_bottom()
    def _v197_after_resize(self):
        self._v197_compact_messages()
        self._v197_layout_empty_card()
        self._v197_apply_triangles()
    # ---- couche V20_3AIPanel
    def _L9_init__(self,main):
        self._v203_resize_timer=None; self._L8_init__(main)
        try:
            for w in (self,getattr(self,'chat_page',None),getattr(self,'chat_scroll',None),getattr(self,'message_container',None)):
                if w is not None:w.setMinimumWidth(0)
            self.message_container.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
            self.input.setMinimumHeight(128); self.input.setMaximumHeight(220); self.input._min_height=128; self.input._max_height=220; self.input.update_height()
            if hasattr(main,'right_panel'): main.right_panel.setMinimumWidth(0)
        except Exception: pass
        QTimer.singleShot(0,self._v203_after_resize)
    def _v203_compact_messages(self):
        try:
            for w in self.message_container.findChildren(AIMessageWidget): w.refresh_responsive_size()
            self.input.update_height()
        except Exception: pass
    def _v203_after_resize(self):
        try:self._v203_fix_widths()
        except Exception:pass
    def _v203_fix_widths(self):
        for w in (self,getattr(self,'chat_page',None),getattr(self,'chat_scroll',None),getattr(self,'message_container',None)):
            if w is not None:w.setMinimumWidth(0)
        self._v203_layout_empty_card(); self._v203_compact_messages()
        try:self._v197_apply_triangles()
        except Exception:pass
    # ---- couche V21AIPanel
    def _L10_init__(self, main):
        self._v21_resize_timer = None; self._v21_bottom_btn = None
        self._L9_init__(main)
        self._v21_replace_input(); self._v21_move_bottom_button(); self._v21_bind_scroll(); self._v21_apply_narrow_safe()
        QTimer.singleShot(0, self._v21_reflow); QTimer.singleShot(160, self._v21_reflow); QTimer.singleShot(320, self._v21_reflow)
    def _v21_replace_input(self):
        old = getattr(self, 'input', None); parent = old.parentWidget() if old else None; layout = parent.layout() if parent else None
        if old is None or layout is None: return
        idx = layout.indexOf(old)
        if idx < 0: return
        try:
            layout.takeAt(idx); old.deleteLater(); self.input = V19_5GrowingTextEdit(parent); self.input._min_height = 104; self.input._max_height = 136; self.input.setMinimumHeight(104); self.input.setMaximumHeight(136); self.input.sendRequested.connect(self.send); self.input.textChanged.connect(self._sync_send_state); self.input.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); self.input.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth); self.input.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere); layout.insertWidget(idx, self.input, 1, Qt.AlignmentFlag.AlignBottom); self._v21_sync_input_height(); self.input.update_height()
        except Exception as e: _v21_log('Zone de saisie : ' + str(e))
    def _v21_sync_input_height(self):
        try:
            mic = getattr(self, 'mic_btn', None)
            stack = mic.parentWidget() if mic else None
            measured = stack.sizeHint().height() if stack is not None else 96
            if stack is not None and stack.height() > 0:
                measured = stack.height()
            target = max(88, min(118, int(measured)))
            self.input._min_height = target
            self.input._max_height = target
            self.input.setMinimumHeight(target)
            self.input.setMaximumHeight(target)
            self.input.update_height()
        except Exception:
            pass
    def _v21_move_bottom_button(self):
        old = getattr(self, 'v19_bottom_btn', None)
        if old is not None:
            try: old.hide(); old.setParent(None); old.deleteLater()
            except Exception: pass
        try:
            self._v21_bottom_btn = QPushButton('▼', self.chat_scroll); self._v21_bottom_btn.setFixedSize(30, 28); self._v21_bottom_btn.setToolTip('Revenir au dernier message'); self._v21_bottom_btn.clicked.connect(self._scroll_chat_bottom_v21); self._v21_bottom_btn.hide(); self._v21_position_bottom_button()
        except Exception as e: _v21_log('Bouton dernier message : ' + str(e))
    def _v21_bind_scroll(self):
        try: self.chat_scroll.verticalScrollBar().valueChanged.connect(self._update_bottom_btn_v21)
        except Exception: pass
        try: self.chat_scroll.viewport().installEventFilter(self)
        except Exception: pass
    def eventFilter(self, obj, event):
        if obj is getattr(self, 'chat_scroll', None) or obj is getattr(self, 'message_container', None):
            if event.type() == QEvent.Type.Resize:
                QTimer.singleShot(0, self._v21_position_bottom_button); QTimer.singleShot(0, self._v21_reflow)
        return super().eventFilter(obj, event)
    def _v21_position_bottom_button(self):
        b = self._v21_bottom_btn; scroll = getattr(self, 'chat_scroll', None)
        if b is None or scroll is None: return
        try:
            bar = scroll.verticalScrollBar(); bw = max(12, bar.sizeHint().width()); x = max(4, scroll.width() - bw - b.width() - 4); y = max(4, scroll.height() - b.height() - 4); b.setGeometry(x, y, b.width(), b.height()); b.raise_()
        except Exception: pass
    def _update_bottom_btn_v21(self, *_):
        b = self._v21_bottom_btn
        if b is None: return
        try:
            bar = self.chat_scroll.verticalScrollBar(); b.setVisible(bool(self.current and bar.maximum() - bar.value() > 40)); self._v21_position_bottom_button()
        except Exception: b.hide()
    def _scroll_chat_bottom_v21(self):
        try: self.chat_scroll.verticalScrollBar().setValue(self.chat_scroll.verticalScrollBar().maximum())
        except Exception: pass
        self._update_bottom_btn_v21()
    def _scroll_chat_bottom_v19(self): self._scroll_chat_bottom_v21()
    def _v21_apply_narrow_safe(self):
        try:
            self._v203_layout_empty_card()
            card = getattr(self, '_v194_empty_card', None); grid = getattr(self, '_v194_empty_grid', None); buttons = getattr(self, '_v194_empty_buttons', [])
            if card is None or grid is None or not buttons: return
            available = max(140, self.message_container.width() - 18)
            two = available >= 520
            while grid.count():
                it = grid.takeAt(0)
                if it.widget(): it.widget().setParent(card)
            long_names = ['＋ Commencer une discussion','💡 Expliquer mon bloc','🧪 Tester mon programme','❓ Aide','⚙ Paramètres']
            short_names = ['＋ Commencer','💡 Expliquer','🧪 Tester','❓ Aide','⚙ Paramètres']
            for i, b in enumerate(buttons):
                b.setMinimumWidth(0)
                b.setMaximumWidth(max(1, available - (14 if not two else 8)))
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                b.setText((long_names if two else short_names)[i])
                if not two:
                    b.setMinimumHeight(40)
                r, c = divmod(i, 2) if two else (i, 0)
                grid.addWidget(b, r, c)
            grid.setColumnStretch(0, 1)
            grid.setColumnStretch(1, 1 if two else 0)
            card.setMinimumWidth(0)
            card.setMaximumWidth(available)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
            card.adjustSize()
        except Exception: pass
    def _v203_layout_empty_card(self): self._v21_apply_narrow_safe()
    def _v197_layout_empty_card(self): self._v21_apply_narrow_safe()
    def _v21_compact_messages(self):
        try:
            for w in self.message_container.findChildren(AIMessageWidget): w.refresh_responsive_size()
            self._v21_sync_input_height(); self.input.update_height(); self._v21_apply_narrow_safe(); self._v21_position_bottom_button()
        except Exception: pass
    def _v21_reflow(self): self._v21_compact_messages()
    def load_conversation(self):
        self._save_current_scroll(); self._L8_load_conversation(); QTimer.singleShot(80, self._v21_reflow); QTimer.singleShot(180, self._v21_reflow)
    def select_provider(self, name): self._save_current_scroll(); self._L8_select_provider(name); QTimer.singleShot(100, self._v21_reflow)
    def _voice_error(self, text):
        if text: _v21_log('Erreur vocale : ' + str(text))
        return self._L3_voice_error(text)
    def toggle_voice_input(self):
        try:
            if not getattr(self.main, '_v18_prefs', {}).get('voice_input', True):
                _v21_log('Entrée vocale refusée : option désactivée dans les paramètres.')
                _v19_info(self, 'Entrée vocale', 'L’entrée vocale est désactivée dans Paramètres → Voix.')
                return
            return self._L4_toggle_voice_input()
        except Exception as e:
            _v21_log('Exception microphone : ' + repr(e))
            try:
                self._voice_error(str(e))
            except Exception:
                pass
    def _show_chat_error(self, e):
        try: _v21_log('Erreur IA : ' + str(getattr(e, 'provider_message', None) or getattr(e, 'body', None) or e))
        except Exception: pass
        return self._L0_show_chat_error(e)
    def speak_text(self, text, button=None):
        if not text: return
        try:
            if not getattr(self.main, '_v18_prefs', {}).get('read_responses', True): _v19_info(self, 'Lecture vocale', 'La lecture vocale est désactivée dans Paramètres → Voix.'); return
        except Exception: pass
        text = self._speech_plain_text(text)
        if not text: return
        self._stop_tts_process()
        if _os_v19.name != 'nt': _v19_info(self, 'Lecture vocale', 'La lecture vocale Windows est disponible uniquement sous Windows.'); return
        try:
            d = Path(_tempfile_v192.mkdtemp(prefix='uno_tts_v21_')); tp = d / 'text.txt'; cp = d / 'control.txt'; sp = d / 'tts.ps1'; tp.write_text(text, encoding='utf-8'); self._v192_tts_script_dir = str(d); self._v19_tts_dir = str(d); self._v19_tts_control = str(cp)
            speed = float(getattr(self.main, '_v18_prefs', {}).get('voice_speed', 1.0) or 1.0); rate = max(-10, min(10, round((speed - 1.0) * 8)))
            sp.write_text(r'''param([string]$TextPath,[string]$ControlPath,[int]$Rate)
Add-Type -AssemblyName System.Speech
$ErrorActionPreference='Stop'
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try{
$voices=$s.GetInstalledVoices() | Where-Object {$_.Enabled};$fr=$voices | Where-Object {$_.VoiceInfo.Culture.Name -eq 'fr-FR'} | Select-Object -First 1;if($null -eq $fr){$fr=$voices | Where-Object {$_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'fr'} | Select-Object -First 1};if($null -ne $fr){$s.SelectVoice($fr.VoiceInfo.Name)}
$s.SetOutputToDefaultAudioDevice();$s.Rate=$Rate;$s.Volume=100;$t=Get-Content -Raw -LiteralPath $TextPath;if([string]::IsNullOrWhiteSpace($t)){throw 'Le texte à lire est vide.'};$s.SpeakAsync($t)|Out-Null
while($s.State.ToString() -ne 'Ready'){
 if(Test-Path -LiteralPath $ControlPath){$cmd=(Get-Content -Raw -LiteralPath $ControlPath).Trim().ToUpperInvariant();Remove-Item -LiteralPath $ControlPath -Force -ErrorAction SilentlyContinue;switch($cmd){'PAUSE'{try{$s.Pause()}catch{}};'RESUME'{try{$s.Resume()}catch{}};'STOP'{try{$s.SpeakAsyncCancelAll()}catch{}}}}
 Start-Sleep -Milliseconds 100
}
[Console]::Out.WriteLine('__UNO_TTS_DONE__');[Console]::Out.Flush()
}catch{[Console]::Out.WriteLine(('__UNO_TTS_ERR__'+$_.Exception.Message));[Console]::Out.Flush()}
finally{try{$s.Dispose()}catch{}}''', encoding='utf-8')
            self._tts_text = text; self._tts_button = button; self._tts_paused = False
            p = subprocess.Popen(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(sp),'-TextPath',str(tp),'-ControlPath',str(cp),'-Rate',str(rate)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)); self._tts_process = p; self._tts_watch.start(); self._set_tts_button_state(button,'playing'); threading.Thread(target=self._v192_watch_tts, args=(p,), daemon=True).start()
        except Exception as e:
            _v21_log('Erreur TTS : ' + str(e)); self._tts_process = None; self._tts_button = None; self._tts_text = ''; self._tts_cleanup_files(); msg_warning(self, 'Lecture vocale Windows', 'La lecture vocale n’a pas pu démarrer.\n\n' + str(e))
    def _on_response_ready(self, answer, name):
        cancelled = self._request_cancelled; self._request_busy = False
        if cancelled: return
        if name == self.current:
            self.append_message('assistant', answer); self.last_failed_text = ''
            try:
                profile = self.assistant_settings_for(self.current); prefs = getattr(self.main, '_v18_prefs', {})
                if prefs.get('auto_read', False) and profile.get('read_responses', True): self.speak_text(answer, None)
            except Exception as e: _v21_log('Lecture automatique : ' + str(e))
        self._stop_send_animation(); self._scroll_chat_bottom_v21(); self._sync_send_state()
    def open_history(self):
        if not self.current: return
        dlg = QDialog(self); dlg.setWindowTitle('Historique des discussions — ' + self.display_name(self.current)); dlg.resize(1000, 660)
        root = QVBoxLayout(dlg); top = QHBoxLayout(); title = QLabel('☰  HISTORIQUE DES DISCUSSIONS'); title.setStyleSheet('font-size:13pt;font-weight:700;'); top.addWidget(title); top.addStretch(); root.addLayout(top)
        search = QLineEdit(); search.setPlaceholderText('Rechercher dans les titres et messages…'); root.addWidget(search)
        body = QHBoxLayout(); lst = QListWidget(); lst.setMinimumWidth(320); preview = QTextBrowser(); body.addWidget(lst,1); body.addWidget(preview,2); root.addLayout(body,1)
        nav = QHBoxLayout(); count = QLabel(''); prevb = QPushButton('▲'); nextb = QPushButton('▼'); prevb.setToolTip('Résultat précédent'); nextb.setToolTip('Résultat suivant'); nav.addWidget(QLabel('Résultats :')); nav.addWidget(count); nav.addStretch(); nav.addWidget(prevb); nav.addWidget(nextb); root.addLayout(nav)
        sessions = list(self.conversation_bucket())
        def filtered():
            q = search.text().strip().lower(); return [s for s in sorted(sessions, key=lambda x:x.get('updated',0), reverse=True) if not q or q in (s.get('title','') + ' ' + ' '.join(m.get('text','') for m in s.get('messages',[]))).lower()]
        def render():
            lst.clear()
            for s in filtered():
                stamp = datetime.datetime.fromtimestamp(s.get('updated',time.time())).strftime('%d/%m/%Y %H:%M'); it = QListWidgetItem(f"{s.get('title','Discussion')} — {stamp}"); it.setData(Qt.ItemDataRole.UserRole, s.get('id')); lst.addItem(it)
            if lst.count(): lst.setCurrentRow(0)
        def show_item():
            it = lst.currentItem(); sid = it.data(Qt.ItemDataRole.UserRole) if it else None; s = next((x for x in sessions if x.get('id') == sid), None)
            if not s: preview.clear(); return
            parts = ['<style>body{font-family:"Segoe UI";} .msg{margin-bottom:14px;} hr{border:0;border-top:1px solid #334155;}</style>', '<h2>' + _html.escape(s.get('title','Discussion')) + '</h2>']
            for m in s.get('messages',[]): parts.append('<div class="msg"><b>' + _html.escape('Vous' if m.get('role')=='user' else self.display_name(self.current)) + '</b><br>' + AIMessageText._to_html(m.get('text','')) + '</div><hr>')
            preview.setHtml(''.join(parts)); QTimer.singleShot(30, update_count)
        def update_count():
            q = search.text().strip();
            if not q: count.setText(''); return
            doc = preview.document(); cur = QTextCursor(doc); cur.movePosition(QTextCursor.MoveOperation.Start); n = 0
            while True:
                nxt = doc.find(q, cur)
                if nxt.isNull(): break
                n += 1; cur = nxt
            count.setText(str(n))
        def jump(back=False):
            q = search.text().strip();
            if not q:return
            flag = QTextDocument.FindFlag.FindBackward if back else QTextDocument.FindFlag(0)
            if not preview.find(q, flag): preview.moveCursor(QTextCursor.MoveOperation.End if back else QTextCursor.MoveOperation.Start); preview.find(q, flag)
        search.textChanged.connect(lambda _:(render(), update_count())); lst.currentRowChanged.connect(lambda _ : show_item()); prevb.clicked.connect(lambda:jump(True)); nextb.clicked.connect(lambda:jump(False))
        row = QHBoxLayout(); new = QPushButton('＋ Nouvelle discussion'); new.setObjectName('primary'); op = QPushButton('Ouvrir la discussion'); delete = QPushButton('🗑 Supprimer'); delete.setObjectName('danger'); close = QPushButton('Fermer'); row.addWidget(new); row.addWidget(op); row.addWidget(delete); row.addStretch(); row.addWidget(close); root.addLayout(row)
        def selected(): it = lst.currentItem(); return it.data(Qt.ItemDataRole.UserRole) if it else None
        def open_sel():
            sid = selected();
            if not sid:return
            self._save_current_scroll(); self.current_session = sid; self.save_ai_data(); self.load_conversation(); QTimer.singleShot(220, self._scroll_chat_bottom_v21); dlg.accept()
        def new_disc(): dlg.accept(); QTimer.singleShot(0, self.new_discussion)
        def delete_sel():
            sid = selected();
            if not sid:return
            if msg_question(dlg, 'Supprimer la discussion', 'Voulez-vous vraiment supprimer cette discussion ?') != QMessageBox.StandardButton.Yes:return
            self.ai_data['conversations'][self.current] = [s for s in self.conversation_bucket() if s.get('id') != sid]; self.save_ai_data(); sessions[:] = [s for s in sessions if s.get('id') != sid]; render(); self.load_conversation()
        op.clicked.connect(open_sel); new.clicked.connect(new_disc); delete.clicked.connect(delete_sel); close.clicked.connect(dlg.reject); lst.itemDoubleClicked.connect(lambda _:open_sel()); render(); dlg.exec()
    # ---- couche V21_1AIPanel
    def _L11_init__(self,main):
        self._v211_reflow_timer=None; self._L10_init__(main); QTimer.singleShot(0,self._v211_reflow_now); QTimer.singleShot(120,self._v211_reflow_now)
    def _v211_reflow_now(self):
        try:
            self.message_container.layout().invalidate(); self.message_container.layout().activate()
            for w in self.message_container.findChildren(AIMessageWidget): w.refresh_responsive_size()
            self._v21_apply_narrow_safe(); self._v21_position_bottom_button()
        except Exception as e: _v21_log('Reflow AI V21.1 : '+repr(e))
    def _add_empty_state(self):
        self._L5_add_empty_state(); self._v211_layout_empty()
    def _v211_layout_empty(self):
        try:
            grid=getattr(self,'_v194_empty_grid',None); card=getattr(self,'_v194_empty_card',None); buttons=getattr(self,'_v194_empty_buttons',[])
            if not grid or not card or not buttons:return
            viewport=self.chat_scroll.viewport().width(); available=max(180,viewport-24); two=available>=500
            while grid.count():
                it=grid.takeAt(0)
                if it.widget(): it.widget().setParent(card)
            labels=['＋ Commencer une discussion','💡 Expliquer mon bloc','🧪 Tester mon programme','❓ Aide','⚙ Paramètres']
            for i,b in enumerate(buttons):
                b.setText(labels[i]); b.setMinimumWidth(0); b.setMaximumWidth(max(120,available-10)); b.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed); r,c=divmod(i,2) if two else (i,0); grid.addWidget(b,r,c)
            grid.setColumnStretch(0,1); grid.setColumnStretch(1,1 if two else 0); card.setMinimumWidth(0); card.setMaximumWidth(available); card.adjustSize()
        except Exception as e: _v21_log('Accueil IA V21.1 : '+repr(e))
    def resizeEvent(self,event):
        QWidget.resizeEvent(self,event)
        if self._v211_reflow_timer is None:
            self._v211_reflow_timer=QTimer(self); self._v211_reflow_timer.setSingleShot(True); self._v211_reflow_timer.timeout.connect(self._v211_reflow_now)
        self._v211_reflow_timer.start(45)
    # ---- couche V21_2AIPanel
    # ---- couche V22AIPanel
    def __init__(self,main):self._v22_ai_panel=self;self._L11_init__(main);self.message_container._v22_ai_panel=self;QTimer.singleShot(0,self._v22_refresh_colors);QTimer.singleShot(80,self._v25_thread_layout)
    def _replace_message_widget(self,role,text,last_user=''):
        return AIMessageWidget(role,text,self.display_name(self.current),self._copy_message,self.toggle_tts_for_button if role=='assistant' else None,self.message_container,(lambda q=last_user:self.regenerate_response(q)) if role=='assistant' and last_user else None,(lambda:self.continue_response()) if role=='assistant' else None)
    def _format_message_widgets(self,messages):
        self._clear_message_widgets();
        if self.message_layout.count():it=self.message_layout.takeAt(self.message_layout.count()-1);it.widget() and it.widget().deleteLater()
        last=''
        for m in messages:
            role=m.get('role');text=m.get('text','');last=text if role=='user' else last;w=self._replace_message_widget(role,text,last);w.set_time(m.get('time'));self.message_layout.addWidget(w,0,Qt.AlignmentFlag.AlignRight if role=='user' else Qt.AlignmentFlag.AlignLeft)
        if not messages and getattr(self,'current',None):self._add_empty_state()
        self.message_layout.addStretch();QTimer.singleShot(0,self._v22_scroll)
    def _v22_scroll(self):
        try:self.chat_scroll.verticalScrollBar().setValue(self.chat_scroll.verticalScrollBar().maximum())
        except Exception:pass
    def send_prompt(self,text,display_user=True):
        try:b=self.chat_scroll.verticalScrollBar();follow=(b.maximum()-b.value())<=55
        except Exception:follow=True
        self._L1_send_prompt(text,display_user)
        if follow:QTimer.singleShot(0,self._v22_scroll);QTimer.singleShot(110,self._v22_scroll)
    def get_ai_colors(self,name):
        d={'ai_bg':'#0b1628','ai_border':'#26364d','user_bg':'#173d6e','user_border':'#356fae'}
        try:
            c=self.cfg_for(name);saved=c.get('bubble_colors',{});isinstance(saved,dict) and d.update(saved)
        except Exception:pass
        return d
    def _save_colors(self,name,d):
        self.cfg_for(name)['bubble_colors']=dict(d);self.save_ai_data()
    def _v22_refresh_colors(self):
        try:
            for w in self.message_container.findChildren(AIMessageWidget):w.apply_v22_style()
        except Exception:pass
    def open_settings(self):
        def inject():
            try:
                for dlg in QApplication.topLevelWidgets():
                    if not isinstance(dlg,QDialog) or not dlg.isVisible() or 'Paramètres de l’IA' not in dlg.windowTitle(): continue
                    if getattr(dlg,'_v22_color_group',None) is not None: return
                    tabs=dlg.findChild(QTabWidget)
                    page=tabs.widget(0) if tabs and tabs.count() else dlg
                    root=page.layout()
                    if root is None: return
                    group=QGroupBox('🎨 Couleurs des bulles — profil IA'); form=QFormLayout(group); provider=None
                    for cb in dlg.findChildren(QComboBox):
                        if cb.count()>0 and any(cb.itemData(i) in self.all_names() for i in range(min(cb.count(),len(self.all_names())))):
                            provider=cb; break
                    if provider is None: provider=QComboBox(); [provider.addItem(self.display_name(n),n) for n in self.all_names()]
                    ai=QPushButton(); user=QPushButton()
                    def paint(btn,color): btn.setText(color); btn.setStyleSheet(f'QPushButton{{background:{color};color:white;border:1px solid #cbd5e1;border-radius:6px;padding:7px;}}')
                    def refresh(*_):
                        n=str(provider.currentData() or provider.currentText()); d=self.get_ai_colors(n); paint(ai,d['ai_bg']); paint(user,d['user_bg'])
                    def choose(kind):
                        n=str(provider.currentData() or provider.currentText()); d=self.get_ai_colors(n); c=QColorDialog.getColor(QColor(d[kind]),dlg,'Choisir la couleur')
                        if c.isValid(): d[kind]=c.name(); self._save_colors(n,d); refresh(); self._v22_refresh_colors()
                    form.addRow('IA :',provider); form.addRow('Couleur réponse IA :',ai); form.addRow('Couleur utilisateur :',user); ai.clicked.connect(lambda:choose('ai_bg')); user.clicked.connect(lambda:choose('user_bg')); provider.currentIndexChanged.connect(refresh); root.addWidget(group); dlg._v22_color_group=group; refresh(); return
            except Exception as e:
                _v21_log('Injection couleurs IA V22 : '+repr(e))
        QTimer.singleShot(0,inject); QTimer.singleShot(80,inject); return self._L2_open_settings()
    def build_context(self):
        base=self._L8_build_context();m=self.main;items=[]
        try:
            nodes=[{'title':n.title,'kind':n.kind,'category':n.cat,'params':n.p,'x':n.x(),'y':n.y()} for n in m.canvas.nodes()];items.append('CONTEXTE '+APP.upper()+' — LECTURE SEULE\nProjet : '+m.project_name.text().strip()+'\nBlocs : '+json.dumps(nodes,ensure_ascii=False)[:22000]);items.append('Code généré :\n'+m.code.toPlainText()[-16000:]);items.append('Code PERSO :\n'+str(m.v22_perso_code)[-16000:]);items.append('Moniteur série :\n'+m.monitor.toPlainText()[-7000:]);items.append('Pour proposer une correction du logigramme, ajoute [UNO_PROPOSAL]{"message":"...","operations":[]}[/UNO_PROPOSAL]. Ne modifie jamais directement.')
        except Exception:pass
        return base+'\n\n'+'\n\n'.join(items)

class V22TopPlainButton(QPushButton):
    """Bouton de navigation supérieur sans cadre natif, avec survol conservé."""
    def __init__(self, text='', parent=None):
        super().__init__(text, parent)
        self.setFlat(True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setStyleSheet('QPushButton{background:transparent;border:0px;padding:0px;margin:0px;}')
    def enterEvent(self, event):
        self.update()
        super().enterEvent(event)
    def leaveEvent(self, event):
        self.update()
        super().leaveEvent(event)
    def paintEvent(self, event):
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect=self.rect().adjusted(1,1,-1,-1)
        if self.underMouse():
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(QColor('#162238')))
            p.drawRoundedRect(rect,6,6)
        text=self.text() or ''
        lines=text.split('\n')
        p.setPen(QColor('#ffffff' if self.underMouse() else '#cbd5e1'))
        # Icône légèrement agrandie, texte remonté pour aligner les cinq premiers
        # boutons sur Bibliothèques / Historique / Projets / Aide.
        if len(lines)>1:
            icon_font=self.font(); icon_font.setPointSize(13); icon_font.setWeight(QFont.Weight.Normal); p.setFont(icon_font)
            p.drawText(rect.adjusted(2,5,-2,-31), Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignTop, lines[0])
            text_font=self.font(); text_font.setPointSize(9); text_font.setWeight(QFont.Weight.Normal); p.setFont(text_font)
            p.drawText(rect.adjusted(2,27,-2,-3), Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignVCenter, '\n'.join(lines[1:]))
        else:
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        p.end()

class ToggleSwitch(QCheckBox):
    # Classe fusionnée (V23) : regroupe les couches V21Switch, V22Switch.
    # Interrupteur V22 : clic fiable, déplacement visuel immédiat du bouton.
    # ---- couche V21Switch
    def __init__(self, checked=False, parent=None, parent_main=None):
        super().__init__(parent)
        self.parent_main = parent_main
        self.setText('')
        self.setChecked(bool(checked))
        self.setFixedSize(50, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
    def sizeHint(self):
        return self.size()
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        try:
            light = _v19_is_light(self.parent_main) if self.parent_main is not None else False
        except Exception:
            light = False
        on = self.isChecked()
        if self.isEnabled():
            bg = QColor('#2563eb' if on else ('#cbd5e1' if light else '#475569'))
        else:
            bg = QColor('#aeb8c5' if light else '#334155')
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(bg))
        p.drawRoundedRect(QRectF(1, 3, 48, 22), 11, 11)
        knob_x = 31 if on else 4
        p.setBrush(QBrush(QColor('#ffffff')))
        p.drawEllipse(QRectF(knob_x, 6, 16, 16))
        p.end()
    # ---- couche V22Switch
    def mousePressEvent(self,event):
        if event.button()==Qt.MouseButton.LeftButton and self.isEnabled():
            self.setChecked(not self.isChecked())
            self.stateChanged.emit(2 if self.isChecked() else 0)
            self.update()
            event.accept(); return
        super().mousePressEvent(event)

class SettingsDialog(QDialog):
    # Classe fusionnée (V23) : regroupe les couches V21SettingsDialog, V21_1SettingsDialog, V22SettingsDialog.
    # ---- couche V21SettingsDialog
    def _L0_init__(self, parent):
        super().__init__(parent)
        self.parent_main = parent
        self.setWindowTitle('Paramètres — '+APP)
        self.resize(1080, 760)
        self._restart_pending = False
        self._pages_for_reset = {}
        self._build()
        self._apply_theme()
    def _page(self, name, keywords=''):
        w = QWidget(); w.setMinimumWidth(0)
        l = QVBoxLayout(w); l.setContentsMargins(8, 8, 8, 8); l.setSpacing(10)
        h = QLabel(name); h.setStyleSheet('font-size:12pt;font-weight:700;'); l.addWidget(h)
        idx = self.nav.count(); self.nav.addItem(name); self.pages.addWidget(w)
        self.entries.append((name + ' ' + keywords).lower())
        self._pages_for_reset[idx] = name
        return w, l
    def _info_row(self, label, control, title, text):
        row = QHBoxLayout(); row.setSpacing(8)
        lab = QLabel(label); lab.setWordWrap(True); row.addWidget(lab, 1)
        info = V19InfoButton(title, text, self)
        row.addWidget(info, 0, Qt.AlignmentFlag.AlignRight)
        row.addWidget(control, 0, Qt.AlignmentFlag.AlignRight)
        return row
    def _button_row(self, label, button, title, text):
        row = QHBoxLayout(); row.setSpacing(8)
        lab = QLabel(label); lab.setWordWrap(True); row.addWidget(lab, 1)
        info = V19InfoButton(title, text, self)
        row.addWidget(info, 0, Qt.AlignmentFlag.AlignRight)
        row.addWidget(button, 0, Qt.AlignmentFlag.AlignRight)
        return row
    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(14, 12, 14, 12); root.setSpacing(10)
        title = QLabel('⚙  PARAMÈTRES DE UNO STUDIO'); title.setStyleSheet('font-size:15pt;font-weight:700;'); root.addWidget(title)
        self.search = QLineEdit(); self.search.setPlaceholderText('Rechercher un paramètre…'); root.addWidget(self.search)
        body = QHBoxLayout(); body.setSpacing(12)
        self.nav = QListWidget(); self.nav.setFixedWidth(250)
        self.pages = QStackedWidget(); self.pages.setMinimumWidth(0)
        body.addWidget(self.nav); body.addWidget(self.pages, 1); root.addLayout(body, 1)
        self.entries = []
        self._make_general(); self._make_appearance(); self._make_editor(); self._make_ai(); self._make_voice(); self._make_data(); self._make_arduino(); self._make_developer(); self._make_help_options(); self._make_about()
        self.nav.currentRowChanged.connect(self.pages.setCurrentIndex); self.search.textChanged.connect(self._filter); self.nav.setCurrentRow(0)
        foot = QHBoxLayout(); self.reset_btn = QPushButton('↺ Réinitialiser cette catégorie'); self.close_btn = QPushButton('Fermer'); self.save_btn = QPushButton('Enregistrer'); self.save_btn.setObjectName('primary')
        foot.addWidget(self.reset_btn); foot.addStretch(); foot.addWidget(self.close_btn); foot.addWidget(self.save_btn); root.addLayout(foot)
        self.close_btn.clicked.connect(self.reject); self.reset_btn.clicked.connect(self._reset_current_page); self.save_btn.clicked.connect(self._save)
    def _make_general(self):
        _, l = self._page('🏠 Général', 'démarrage projet confirmations conseils')
        self.open_last = ToggleSwitch(bool(self.parent_main._v18_prefs.get('open_last_project', False)), self, self.parent_main)
        self.confirm_delete = ToggleSwitch(bool(self.parent_main._v18_prefs.get('confirm_delete', True)), self, self.parent_main)
        l.addLayout(self._info_row('Ouvrir le dernier projet au démarrage', self.open_last, 'Ouvrir le dernier projet', 'Recharge le dernier projet enregistré au démarrage lorsque son fichier existe encore.'))
        l.addLayout(self._info_row('Demander confirmation avant une suppression', self.confirm_delete, 'Confirmation de suppression', 'Affiche une demande de confirmation avant les suppressions importantes.'))
        _pr = self.parent_main._v18_prefs
        self.autosave = ToggleSwitch(bool(_pr.get('autosave', True)), self, self.parent_main)
        l.addLayout(self._info_row('Enregistrement automatique du projet', self.autosave, 'Enregistrement automatique', 'Enregistre régulièrement le projet en cours sans rien demander. Un projet jamais enregistré est créé dans donnees/projets ; sinon son fichier est mis à jour. À la fermeture, les dernières modifications sont aussi enregistrées.'))
        _row = QHBoxLayout(); _row.addWidget(QLabel('Fréquence de l’enregistrement automatique'), 1); self.autosave_every = QComboBox()
        self._autosave_opts = [('15 secondes', 15), ('30 secondes', 30), ('1 minute', 60), ('2 minutes', 120), ('5 minutes', 300)]
        self.autosave_every.addItems([a for a, _b in self._autosave_opts]); cur_s = int(_pr.get('autosave_seconds', 30) or 30)
        self.autosave_every.setCurrentIndex(next((i for i, (_a, b) in enumerate(self._autosave_opts) if b == cur_s), 1)); _row.addWidget(self.autosave_every); l.addLayout(_row)
        tip = QLabel('Les réglages sont enregistrés localement dans le dossier donnees.'); tip.setWordWrap(True); l.addWidget(tip); l.addStretch()
    def _make_appearance(self):
        _, l = self._page('🎨 Apparence', 'clair sombre système thème couleur redémarrer')
        prefs = self.parent_main._v18_prefs
        row = QHBoxLayout(); row.addWidget(QLabel('Mode d’affichage'), 1); self.mode = QComboBox(); self.mode.addItems(['Sombre', 'Clair', 'Système']); self.mode.setCurrentText(prefs.get('appearance', 'Sombre')); row.addWidget(self.mode); row.addWidget(V19InfoButton('Mode d’affichage', 'Sombre : fond sombre et texte clair. Clair : fond clair et texte sombre. Système : suit le mode choisi dans Windows.', self)); l.addLayout(row)
        row = QHBoxLayout(); row.addWidget(QLabel('Couleur d’accent'), 1); self.accent = QPushButton(prefs.get('accent', '#2563eb')); row.addWidget(self.accent); row.addWidget(V19InfoButton('Couleur d’accent', 'Couleur utilisée pour les actions principales et la mise en évidence.', self)); l.addLayout(row)
        self.theme_preview = QLabel('Le thème est appliqué immédiatement. Certaines fenêtres déjà ouvertes peuvent nécessiter un redémarrage.'); self.theme_preview.setWordWrap(True); l.addWidget(self.theme_preview)
        rr = QHBoxLayout(); self.restart_notice = QLabel(''); self.restart_notice.setWordWrap(True); self.restart_btn = QPushButton('↻ Redémarrer UNO Studio'); self.restart_btn.hide(); rr.addWidget(self.restart_notice, 1); rr.addWidget(self.restart_btn); l.addLayout(rr)
        reset = QPushButton('↺ Réinitialiser les couleurs'); l.addWidget(reset); self.accent.clicked.connect(self._pick_accent); self.mode.currentTextChanged.connect(self._appearance_changed); reset.clicked.connect(self._set_default_appearance); self.restart_btn.clicked.connect(self._restart); l.addStretch()
    def _make_editor(self):
        _, l = self._page('🧩 Éditeur', 'organigramme grille zoom blocs')
        self.show_grid = ToggleSwitch(bool(self.parent_main._v18_prefs.get('show_grid', True)), self, self.parent_main); l.addLayout(self._info_row('Afficher la grille de l’organigramme', self.show_grid, 'Grille', 'Affiche ou masque la grille de fond derrière les blocs.'))
        self.repeat_frames = ToggleSwitch(bool(self.parent_main._v18_prefs.get('repeat_frames_always', False)), self, self.parent_main)
        l.addLayout(self._info_row('Toujours afficher le cadre des blocs répétés', self.repeat_frames, 'Cadre des blocs répétés', 'Garde en permanence le rectangle transparent autour des blocs répétés par chaque bloc RÉPÉTER, pour voir d’un coup d’œil ce qui est répété. Sinon il n’apparaît que lorsque le bloc RÉPÉTER est sélectionné.'))
        b = QPushButton('Recentrer l’organigramme'); b.clicked.connect(lambda: self.parent_main.canvas.fit_all() if hasattr(self.parent_main, 'canvas') else None); l.addLayout(self._button_row('Vue', b, 'Recentrer l’organigramme', 'Replace la vue pour montrer tous les blocs du projet.')); l.addStretch()
    def _make_ai(self):
        _, l = self._page('🤖 Assistant IA', 'profils modèles clés api contexte comportement paramètres')
        b = QPushButton('🤖 Ouvrir les paramètres de l’Assistant IA'); b.clicked.connect(self.parent_main.ai_panel.open_settings); l.addLayout(self._button_row('Profils IA', b, 'Profils IA', 'Chaque profil possède sa propre clé API, son modèle, son nom, son historique et ses réglages de contexte.'))
        t = QLabel('L’assistant peut lire certains réglages de UNO Studio en lecture seule afin de vous expliquer où se trouve une option. Il ne peut pas modifier les paramètres à votre place.'); t.setWordWrap(True); l.addWidget(t); l.addStretch()
    def _make_voice(self):
        _, l = self._page('🎤 Voix', 'microphone lecture vitesse voix reconnaissance')
        prefs = self.parent_main._v18_prefs
        self.voice_input = ToggleSwitch(bool(prefs.get('voice_input', True)), self, self.parent_main); self.read_voice = ToggleSwitch(bool(prefs.get('read_responses', True)), self, self.parent_main); self.auto_read = ToggleSwitch(bool(prefs.get('auto_read', False)), self, self.parent_main)
        self.voice_speed = QComboBox(); self.voice_speed.addItems(['0,75×', '1,00×', '1,25×', '1,50×', '1,75×', '2,00×']); saved = float(prefs.get('voice_speed', 1.0) or 1.0); self.voice_speed.setCurrentIndex(min(5, max(0, round((saved-.75)/.25))))
        l.addLayout(self._info_row('Utiliser l’entrée vocale', self.voice_input, 'Entrée vocale', 'Autorise le microphone et la reconnaissance vocale native de Windows.')); l.addLayout(self._info_row('Autoriser la lecture des réponses', self.read_voice, 'Lecture vocale', 'Active le bouton haut-parleur sur les réponses de l’assistant.')); l.addLayout(self._info_row('Lire automatiquement les réponses', self.auto_read, 'Lecture automatique', 'Lance la lecture vocale dès qu’une réponse est terminée.'))
        row = QHBoxLayout(); row.addWidget(QLabel('Vitesse de lecture'), 1); row.addWidget(V19InfoButton('Vitesse de lecture', 'Règle la vitesse de la synthèse vocale Windows. 1,00× est la vitesse normale.', self)); row.addWidget(self.voice_speed); l.addLayout(row)
        tv = QHBoxLayout(); bm = QPushButton('🎤 Tester le microphone'); bs = QPushButton('🔊 Tester la voix'); bm.clicked.connect(self.parent_main.ai_panel.toggle_voice_input); bs.clicked.connect(lambda: self.parent_main.ai_panel.speak_text('Ceci est un test de lecture vocale Windows.')); tv.addWidget(bm); tv.addWidget(bs); l.addLayout(tv); l.addStretch()
    def _make_data(self):
        _, l = self._page('📁 Données', 'json historique sauvegarde donnees local'); b = QPushButton('📁 Ouvrir le dossier donnees'); b.clicked.connect(self.parent_main.open_data_folder_v19); l.addLayout(self._button_row('Données locales', b, 'Données locales', 'Contient les profils IA, préférences, historiques et autres données de UNO Studio.')); l.addWidget(QLabel('Les clés API sont conservées localement et ne sont jamais ajoutées au code Arduino généré.')); l.addStretch()
    def _L0_make_arduino(self):
        _, l = self._page('🔧 Arduino', 'carte port cli compilation bibliothèques téléversement')
        b = QPushButton('↻ Actualiser les ports'); b.clicked.connect(self.parent_main.refresh_ports); l.addLayout(self._button_row('Ports série', b, 'Ports Arduino', 'Actualise les ports COM disponibles pour connecter une carte.'))
        b2 = QPushButton('🔎 Vérifier Arduino CLI')
        def check_cli():
            try:
                cli = self.parent_main._find_arduino_cli(); msg_information(self, 'Arduino CLI', ('Arduino CLI détecté :\n' + str(cli)) if cli else 'Arduino CLI n’est pas détecté. La génération de code reste disponible.')
            except Exception as e: msg_warning(self, 'Arduino CLI', 'Vérification impossible :\n' + str(e))
        b2.clicked.connect(check_cli); l.addLayout(self._button_row('Outil de compilation', b2, 'Arduino CLI', 'Programme utilisé pour compiler et téléverser les programmes Arduino.'))
        b3 = QPushButton('⚙ Compiler'); b3.clicked.connect(self.parent_main.compile); l.addLayout(self._button_row('Compilation', b3, 'Compiler', 'Génère puis compile le code Arduino du projet.'))
        b4 = QPushButton('⬆ Téléverser'); b4.clicked.connect(self.parent_main.upload); l.addLayout(self._button_row('Téléversement', b4, 'Téléverser', 'Envoie le programme compilé vers la carte et le port sélectionné.')); l.addWidget(QLabel('Cette rubrique regroupe les outils liés à la carte Arduino, aux ports, aux bibliothèques et au téléversement.')); l.addStretch()
    def _make_developer(self):
        _, l = self._page('🛠 Développeur', 'développeur diagnostic journal erreurs pannes debug'); d = QPushButton('🛠 Ouvrir les outils développeur'); d.clicked.connect(self.parent_main.open_developer); l.addLayout(self._button_row('Outils avancés', d, 'Mode développeur', 'Outils techniques destinés au diagnostic et au développement de UNO Studio.')); e = QPushButton('🛠 Journal des erreurs'); e.clicked.connect(self.parent_main.open_v21_error_log); l.addLayout(self._button_row('Historique des pannes', e, 'Journal des erreurs', 'Conserve les exceptions, messages Qt et erreurs traitées par UNO Studio, y compris certaines erreurs vocales et IA.')); l.addStretch()
    def _make_help_options(self):
        _, l = self._page('❓ Comprendre les options', 'informations explications aide options'); t = QLabel('Niveau d’assistance : quantité de détails demandés à l’IA.\n\nContexte transmis : informations du projet envoyées à l’IA.\n\nAide au diagnostic : utilise davantage de contexte utile pour rechercher la cause d’un problème.\n\nEntrée vocale : transforme votre voix en texte.\n\nLecture vocale : lit les réponses à voix haute.\n\nLecture automatique : lance cette lecture automatiquement.'); t.setWordWrap(True); l.addWidget(t); l.addStretch()
    def _make_about(self):
        _, l = self._page('ℹ À propos', 'version uno studio informations'); l.addWidget(QLabel(APP)); l.addWidget(QLabel('Environnement de programmation visuelle Arduino avec assistant IA intégré.')); l.addStretch()
    def _reset_current_page(self):
        name = self._pages_for_reset.get(self.nav.currentRow(), '')
        if 'Apparence' in name: self._set_default_appearance()
        elif 'Éditeur' in name: self.show_grid.setChecked(True)
        elif 'Voix' in name: self.voice_input.setChecked(True); self.read_voice.setChecked(True); self.auto_read.setChecked(False); self.voice_speed.setCurrentText('1,00×')
    def _filter(self, q):
        q = q.strip().lower()
        for i, hay in enumerate(self.entries): self.nav.item(i).setHidden(bool(q and q not in hay))
        for i in range(self.nav.count()):
            if not self.nav.item(i).isHidden(): self.nav.setCurrentRow(i); break
    def _apply_theme(self):
        try: mode = self.mode.currentText(); light = mode == 'Clair' or (mode == 'Système' and QApplication.instance().styleHints().colorScheme() == Qt.ColorScheme.Light)
        except Exception: light = False
        accent = self.accent.text().strip() or '#2563eb'
        if light:
            self.setStyleSheet(f'''QDialog{{background:#f4f7fb;color:#111827;}}QLabel{{color:#111827;background:transparent;}}QListWidget{{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:8px;}}QListWidget::item{{color:#111827;padding:7px;border-radius:5px;}}QListWidget::item:selected{{background:{accent};color:#ffffff;}}QLineEdit,QComboBox,QTextBrowser,QPlainTextEdit{{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:7px;padding:6px;}}QComboBox QAbstractItemView{{background:#ffffff;color:#111827;selection-background-color:{accent};selection-color:#ffffff;}}QPushButton{{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:8px;padding:7px 11px;}}QPushButton:hover{{background:#eff6ff;color:#111827;border-color:{accent};}}QPushButton:pressed{{background:{accent};color:#ffffff;}}QPushButton#primary{{background:{accent};color:#ffffff;border-color:{accent};}}QToolTip{{background:#ffffff;color:#111827;border:1px solid #94a3b8;}}''')
        else:
            self.setStyleSheet(f'''QDialog{{background:#0b1220;color:#f8fafc;}}QLabel{{color:#f8fafc;background:transparent;}}QListWidget{{background:#0b1628;color:#e5e7eb;border:1px solid #334155;border-radius:8px;}}QListWidget::item{{color:#e5e7eb;padding:7px;border-radius:5px;}}QListWidget::item:selected{{background:{accent};color:#ffffff;}}QLineEdit,QComboBox,QTextBrowser,QPlainTextEdit{{background:#0b1628;color:#e5e7eb;border:1px solid #334155;border-radius:7px;padding:6px;}}QComboBox QAbstractItemView{{background:#0b1628;color:#e5e7eb;selection-background-color:{accent};selection-color:#ffffff;}}QPushButton{{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:7px 11px;}}QPushButton:hover{{background:#203555;color:#ffffff;border-color:#60a5fa;}}QPushButton:pressed{{background:{accent};color:#ffffff;}}QPushButton#primary{{background:{accent};color:#ffffff;border-color:{accent};}}QToolTip{{background:#111827;color:#f8fafc;border:1px solid #334155;}}''')
    # ---- couche V21_1SettingsDialog
    def _L1_init__(self,parent):
        self._v211_original_prefs=_v211_copy.deepcopy(getattr(parent,'_v18_prefs',{}))
        self._v211_saved_once=False
        self._L0_init__(parent)
        self.setWindowTitle('Paramètres — '+APP)
        self._v211_add_show_button(); self._v211_add_compiler_settings(); self._apply_dialog_theme()
    def _appearance_changed(self,_):
        self._restart_pending=True
        try:
            self.restart_notice.setText('⚠ Le thème choisi sera enregistré. Redémarrez UNO Studio pour l’appliquer complètement.')
            self.restart_btn.show(); self._apply_dialog_theme()
        except Exception as e: _v21_log('Paramètres / thème : '+repr(e))
    def _pick_accent(self):
        try:
            c=QColorDialog.getColor(QColor(self.accent.text()),self,'Choisir la couleur d’accent')
            if c.isValid(): self.accent.setText(c.name()); self._apply_dialog_theme()
        except Exception as e: _v21_log('Paramètres / accent : '+repr(e))
    def _set_default_appearance(self):
        self.mode.setCurrentText('Sombre'); self.accent.setText('#2563eb'); self._appearance_changed('Sombre')
    def _v211_add_show_button(self):
        try:
            if hasattr(self,'_v211_show_btn'): return
            foot=self.save_btn.parentWidget().layout()
            self._v211_show_btn=QPushButton('📍 Montrer'); self._v211_show_btn.setToolTip('Montrer la rubrique de paramètres sélectionnée.')
            foot.insertWidget(1,self._v211_show_btn); self._v211_show_btn.clicked.connect(self._v211_show_selected)
        except Exception as e: _v21_log('Bouton Montrer : '+repr(e))
    def _v211_show_selected(self):
        try:
            row=self.nav.currentRow(); page=self.pages.currentWidget(); target=None
            for w in page.findChildren(QWidget):
                if isinstance(w,(QLineEdit,QComboBox,QCheckBox,QPushButton)) and w.isVisible() and w.isEnabled(): target=w; break
            if target: target.setFocus(Qt.FocusReason.OtherFocusReason)
            msg_information(self,'Paramètre sélectionné',f'Rubrique : {self.nav.item(row).text() if row>=0 else "Paramètres"}.\n\nLe réglage sélectionné est affiché dans cette rubrique.')
        except Exception as e: _v21_log('Montrer paramètre : '+repr(e))
    def _make_arduino(self):
        self._L0_make_arduino()
    def _v211_add_compiler_settings(self):
        try:
            idx=next((i for i in range(self.nav.count()) if 'Arduino' in self.nav.item(i).text()),-1)
            if idx<0 or hasattr(self,'_v211_compiler_combo'): return
            page=self.pages.widget(idx); lay=page.layout()
            if lay is None: return
            self._v211_compiler_combo=QComboBox(); self._v211_refresh_compilers()
            saved=str(self.parent_main._v18_prefs.get('arduino_cli_path','') or '')
            if saved and self._v211_compiler_combo.findData(saved)>=0: self._v211_compiler_combo.setCurrentIndex(self._v211_compiler_combo.findData(saved))
            browse=QPushButton('Parcourir…'); browse.clicked.connect(self._v211_browse_compiler)
            test=QPushButton('Tester'); test.clicked.connect(self._v211_test_compiler)
            row=QHBoxLayout(); row.addWidget(QLabel('Compilateur Arduino'),1); row.addWidget(self._v211_compiler_combo,2); row.addWidget(browse); row.addWidget(test); row.addWidget(V19InfoButton('Choix du compilateur','Si plusieurs Arduino CLI sont présents sur votre ordinateur, choisissez ici celui qui sera utilisé pour Compiler et Téléverser. Automatique utilise la détection standard.',self))
            lay.insertLayout(max(0,lay.count()-1),row)
            note=QLabel('Le choix est utilisé par « Compiler » et « Téléverser ». Vous pouvez laisser « Automatique » pour le comportement habituel.')
            note.setWordWrap(True); lay.insertWidget(max(0,lay.count()-1),note)
        except Exception as e: _v21_log('Compilateur paramètres : '+repr(e))
    def _v211_compiler_candidates(self):
        vals=[]
        def add(p):
            if p:
                s=str(p)
                if s not in vals and Path(s).is_file(): vals.append(s)
        add(shutil.which('arduino-cli')); add(Path(BASE)/'arduino-cli.exe'); add(Path(BASE)/'arduino-cli')
        for base in [Path(os.environ.get('LOCALAPPDATA',''))/'Programs'/'Arduino IDE'/'resources'/'app'/'lib'/'backend'/'resources'/'arduino-cli.exe', Path(os.environ.get('PROGRAMFILES',''))/'Arduino IDE'/'resources'/'app'/'lib'/'backend'/'resources'/'arduino-cli.exe']:
            add(base)
        return vals
    def _v211_refresh_compilers(self):
        c=getattr(self,'_v211_compiler_combo',None)
        if c is None: return
        c.clear(); c.addItem('Automatique','')
        for p in self._v211_compiler_candidates(): c.addItem(p,p)
    def _v211_browse_compiler(self):
        path,_=QFileDialog.getOpenFileName(self,'Choisir Arduino CLI',str(BASE),'Exécutable (*.exe);;Tous les fichiers (*)')
        if path:
            c=self._v211_compiler_combo; ix=c.findData(path)
            if ix<0: c.addItem(path,path); ix=c.findData(path)
            c.setCurrentIndex(ix)
    def _v211_test_compiler(self):
        p=(self._v211_compiler_combo.currentData() or '') if hasattr(self,'_v211_compiler_combo') else ''
        try:
            cmd=str(p) if p else self.parent_main._find_arduino_cli()
            if not cmd: msg_warning(self,'Arduino CLI','Aucun Arduino CLI n’a été trouvé.'); return
            r=subprocess.run([cmd,'version'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=8); out=(r.stdout+'\n'+r.stderr).strip()
            (msg_information if r.returncode==0 else msg_warning)(self,'Arduino CLI',('Outil fonctionnel :\n\n' if r.returncode==0 else 'Erreur :\n\n')+(out[:2000] or 'Aucune réponse.'))
        except Exception as e: _v21_log('Test Arduino CLI : '+repr(e)); msg_warning(self,'Arduino CLI',str(e))
    def _collect(self):
        return {
            'appearance':self.mode.currentText(),'accent':self.accent.text().strip() or '#2563eb',
            'open_last_project':self.open_last.isChecked(),'confirm_delete':self.confirm_delete.isChecked(),'autosave':self.autosave.isChecked(),'autosave_seconds':self._autosave_opts[max(0,self.autosave_every.currentIndex())][1],'repeat_frames_always':self.repeat_frames.isChecked(),
            'show_grid':self.show_grid.isChecked(),'voice_speed':float(self.voice_speed.currentText().replace(',','.').replace('×','')),
            'voice_input':self.voice_input.isChecked(),'read_responses':self.read_voice.isChecked(),'auto_read':self.auto_read.isChecked(),
            'arduino_cli_path':(self._v211_compiler_combo.currentData() if hasattr(self,'_v211_compiler_combo') else '') or ''}
    def _save(self):
        try:
            old_theme=str(self.parent_main._v18_prefs.get('appearance','Sombre')); data=self._collect(); self.parent_main._v18_prefs.update(data); self.parent_main.save_settings(); self.parent_main.apply_v18_theme(); self.parent_main._v25_apply_prefs(); self._v211_saved_once=True
            if old_theme!=data['appearance']:
                self._restart_pending=True; self.restart_notice.setText('✓ Réglages enregistrés. Redémarrez UNO Studio pour appliquer complètement le nouveau thème.'); self.restart_btn.show(); self._apply_dialog_theme(); return
            self.accept()
        except Exception as e: _v21_log('Sauvegarde paramètres : '+repr(e)); msg_warning(self,'Paramètres','Impossible d’enregistrer les paramètres.\n\n'+str(e))
    def _restart(self):
        try:
            data=self._collect(); self.parent_main._v18_prefs.update(data); self.parent_main.save_settings(); self.parent_main.apply_v18_theme(); self.parent_main._restart_application()
        except Exception as e: _v21_log('Redémarrage paramètres : '+repr(e)); msg_warning(self,'Redémarrage','Impossible d’enregistrer avant redémarrage.\n\n'+str(e))
    def reject(self):
        # Tant que l'utilisateur n'a pas enregistré, rien n'est copié vers l'application.
        super().reject()
    def _apply_dialog_theme(self):
        try: mode=self.mode.currentText(); light=mode=='Clair' or (mode=='Système' and QApplication.instance().styleHints().colorScheme()==Qt.ColorScheme.Light); accent=self.accent.text().strip() or '#2563eb'
        except Exception: light=False; accent='#2563eb'
        if light:
            self.setStyleSheet(f'''QDialog{{background:#f4f7fb;color:#111827;}} QWidget{{color:#111827;}} QLabel{{color:#111827;background:transparent;}} QListWidget,QLineEdit,QComboBox,QTextBrowser,QPlainTextEdit{{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:7px;}} QListWidget::item{{color:#111827;padding:7px;}} QListWidget::item:selected{{background:{accent};color:#ffffff;}} QComboBox QAbstractItemView{{background:#ffffff;color:#111827;selection-background-color:{accent};selection-color:#ffffff;}} QPushButton{{background:#ffffff;color:#111827;border:1px solid #cbd5e1;border-radius:8px;padding:7px 11px;}} QPushButton:hover{{background:#eff6ff;color:#111827;border-color:{accent};}} QPushButton:pressed{{background:{accent};color:#ffffff;}} QPushButton#primary{{background:{accent};color:#ffffff;border-color:{accent};}}''')
        else:
            self.setStyleSheet(f'''QDialog{{background:#0b1220;color:#f8fafc;}} QWidget{{color:#f8fafc;}} QLabel{{color:#f8fafc;background:transparent;}} QListWidget,QLineEdit,QComboBox,QTextBrowser,QPlainTextEdit{{background:#0b1628;color:#e5e7eb;border:1px solid #334155;border-radius:7px;}} QListWidget::item{{color:#e5e7eb;padding:7px;}} QListWidget::item:selected{{background:{accent};color:#ffffff;}} QComboBox QAbstractItemView{{background:#0b1628;color:#e5e7eb;selection-background-color:{accent};selection-color:#ffffff;}} QPushButton{{background:#162238;color:#f8fafc;border:1px solid #475569;border-radius:8px;padding:7px 11px;}} QPushButton:hover{{background:#203555;color:#ffffff;border-color:#60a5fa;}} QPushButton:pressed{{background:{accent};color:#ffffff;}} QPushButton#primary{{background:{accent};color:#ffffff;border-color:{accent};}}''')
    # ---- couche V22SettingsDialog
    def __init__(self,parent):
        global V21Switch
        old_switch=ToggleSwitch; V21Switch=ToggleSwitch
        try:
            self._L1_init__(parent)
            if hasattr(self,'_v211_show_btn'):
                self._v211_show_btn.hide()
            # V22.1 : évite que le bas de la fenêtre passe derrière la barre des tâches.
            self.setMinimumHeight(0)
            self.resize(min(self.width(), 1040), 650)
        finally:
            V21Switch=old_switch

class Main(QMainWindow):
    # Classe fusionnée (V23) : regroupe les couches Main, MainV18, MainV19, MainV19Complete, MainV19_2, MainV19_4, MainV19_5, MainV19_6, MainV19_7, MainV19_8, MainV20_2, V20_3Main, MainV21, MainV21_1, MainV21_2, V22Main.
    # Fenêtre principale V18 : paramètres globaux et barre d’état enrichie.
    # Fenêtre V19 : barre d’état V18 conservée, paramètres réellement appliqués.
    # Fenêtre principale V19 complète avec aide et paramètres fiables.
    # UNO Studio V19.2 : base V19 + duplication réelle des groupes de blocs.
    # UNO Studio V19.4 : extension de la V19.2, sans remplacement de sa base.
    # V19.7 : garde toute la V19.6 et ajoute uniquement les correctifs ciblés.
    # V20.1 : même application que V19.7 + écran de démarrage léger et animé.
    # V20.2 : V20.1 conservée, avec uniquement les ajustements demandés.
    # Bouton du volet compact + navigation haute sans cadre parasite.
    # ---- couche Main
    def _L0_init__(self):
        super().__init__(); self.setWindowTitle(APP); self.resize(1500,900); self.custom=self.load_custom(); self.integrated=self.load_integrated(); self.program_history=self.load_program_history(); self.history_retention=self.load_settings().get('history_retention','30 jours'); self.history=[]; self.future=[]; self.restoring=False; self.serial=None; self.selected=None; self.project_image=''; self.build(); self.populate(); self.demo(); self.save_history(); self.refresh_cli()
    def _L0_build(self):
        self.setStyleSheet("""
        QMainWindow { background:#070d18; color:#e5e7eb; }
        QWidget { color:#e5e7eb; font-family:'Segoe UI'; font-size:9pt; }
        /* Les boîtes système étaient illisibles : fond clair + texte clair. */
        QMessageBox { background:#ffffff; color:#111827; }
        QMessageBox QLabel { color:#111827; background:#ffffff; }
        QMessageBox QPushButton { background:#f3f4f6; color:#111827; border:1px solid #9ca3af; border-radius:5px; padding:7px 16px; min-width:80px; }
        QMessageBox QPushButton:hover { background:#e5e7eb; border-color:#2563eb; }
        QToolTip { background:#111827; color:#f8fafc; border:1px solid #334155; padding:5px; }
        QLineEdit,QComboBox,QPlainTextEdit,QListWidget,QGroupBox {
            background:#0b1220; color:#dbe4ef; border:1px solid #243247; border-radius:5px;
        }
        QLineEdit,QComboBox { padding:6px; }
        QComboBox QAbstractItemView { background:#0b1220; color:#f8fafc; selection-background-color:#2563eb; selection-color:white; border:1px solid #334155; }
        QListWidget { padding:6px; outline:0; }
        QListWidget::item { padding:7px 8px; border-radius:5px; margin:1px 0; }
        QListWidget::item:hover { background:#162238; }
        QPushButton {
            background:#111a2b; color:#dbe4ef; border:1px solid #26364d;
            border-radius:5px; padding:6px 10px;
        }
        QPushButton:hover { background:#1a2940; border-color:#3b82f6; }
        QPushButton#deleteTool { background:#7f1d1d; color:white; border:1px solid #ef4444; font-weight:600; }
        QPushButton#deleteTool:hover { background:#991b1b; border-color:#f87171; }
        QSplitter::handle { background:#172235; }
        QStatusBar { background:#080f1c; color:#94a3b8; border-top:1px solid #1e293b; }
        QGroupBox { border:1px solid #243247; margin-top:10px; padding-top:10px; }
        QGroupBox::title { subcontrol-origin:margin; left:10px; padding:0 5px; color:#94a3b8; }
        """)

        root=QWidget(); rl=QVBoxLayout(root); rl.setContentsMargins(0,0,0,0); rl.setSpacing(0)

        # Top navigation bar
        top=QWidget(); top.setFixedHeight(72); top.setStyleSheet("background:#090f1b;border-bottom:1px solid #1e293b;")
        tl=QHBoxLayout(top); tl.setContentsMargins(10,6,10,6); tl.setSpacing(2)

        self.nav_buttons={}

        def nav(text,slot=None,accent=False,width=76,key=None):
            plain_top = text and any(text.startswith(x) for x in ('📄\nNouveau','📂\nOuvrir','💾\nEnregistrer','↶\nAnnuler','↷\nRétablir'))
            b=_V24NavButton(text); b.setFixedHeight(58); b.setMinimumWidth(46)
            b.setStyleSheet(
                "QPushButton{background:transparent;border:0;border-radius:6px;color:#cbd5e1;font-size:9pt;}"
                "QPushButton:hover{background:#162238;color:white;}"
                + ("QPushButton{color:#60a5fa;}" if accent else "")
            )
            if slot: b.clicked.connect(slot)
            if key: self.nav_buttons[key]=b
            if text and any(text.startswith(x) for x in ('📄\nNouveau','📂\nOuvrir','💾\nEnregistrer','↶\nAnnuler','↷\nRétablir')):
                b.setFlat(True); b.setAutoDefault(False); b.setDefault(False); b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.setStyleSheet(
                'QPushButton{background:transparent;border:0;outline:0;border-radius:6px;color:#cbd5e1;padding:0;margin:0;}'
                'QPushButton:hover{background:#162238;border:0;outline:0;}'
                'QPushButton:pressed{background:#162238;border:0;outline:0;}'
                'QPushButton:focus{background:transparent;border:0;outline:0;}'
            )
            if text and any(text.startswith(x) for x in ('📄\nNouveau','📂\nOuvrir','💾\nEnregistrer','↶\nAnnuler','↷\nRétablir')):
                b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            tl.addWidget(b); return b

        nav("📄\nNouveau",self.new_project)
        nav("📂\nOuvrir",self.open_project)
        nav("💾\nEnregistrer",self.save_project)
        nav("↶\nAnnuler",self.undo)
        nav("↷\nRétablir",self.redo)
        nav("📚\nBibliothèques",self.open_library_manager,width=78,key='bibliotheques')
        nav("🕘\nHistorique",self.open_history,width=78,key='historique')
        nav("📁\nProjets",self.open_projects,width=70,key='projets')
        nav("❓\nAide",self.open_guide,width=68,key='aide')
        tl.addSpacing(2)

        title=QLabel("Projet courant :")
        title.setStyleSheet("color:#94a3b8;")
        tl.addWidget(title)
        self.project_name=QLineEdit('Mon projet'); self.project_name.setFixedWidth(150); tl.addWidget(self.project_name)
        tl.addSpacing(2)
        tl.addStretch()

        tl.addWidget(QLabel("Port :"))
        self.port=_V24PortCombo(); self.port.setMinimumWidth(112); self.port.setMaximumWidth(210); self.port.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Fixed); self.port.setToolTip('Port de la carte Arduino, ou carte SD pour y copier le programme'); self.port.aboutToOpen=lambda: self.refresh_ports(); tl.addWidget(self.port)
        conn=QPushButton("●  Déconnecté"); conn.setFixedHeight(38); conn.setMinimumWidth(100)
        conn.clicked.connect(self.toggle_serial); self.connect_btn=conn; tl.addWidget(conn)
        comp=QPushButton("⚙  Compiler"); comp.setFixedHeight(38); comp.setMinimumWidth(84); self.compile_btn=comp
        comp.setStyleSheet("QPushButton{background:#2563eb;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#1d4ed8;}")
        comp.clicked.connect(self.compile); tl.addWidget(comp)
        perso=QPushButton("⚡  PERSO"); perso.setFixedHeight(38); perso.setMinimumWidth(76); self.perso_btn=perso
        perso.setToolTip("Compiler ou téléverser un code Arduino personnalisé, sans utiliser le logigramme")
        perso.setStyleSheet("QPushButton{background:#7c3aed;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#6d28d9;}")
        perso.clicked.connect(self.perso); tl.addWidget(perso)
        up=QPushButton("⬆  Téléverser"); up.setFixedHeight(38); up.setMinimumWidth(96); self.upload_btn=up
        up.setStyleSheet("QPushButton{background:#16a34a;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#15803d;}")
        up.clicked.connect(self.upload); tl.addWidget(up)
        rl.addWidget(top)

        # Main three-column workspace
        split=QSplitter(Qt.Orientation.Horizontal); split.setHandleWidth(2)

        # Library
        left=QWidget(); self.left_panel=left; ll=QVBoxLayout(left); ll.setContentsMargins(10,10,8,10)
        library_header=QHBoxLayout(); library_header.setSpacing(5)
        h=QLabel("BIBLIOTHÈQUE DE BLOCS"); h.setStyleSheet("font-weight:bold;color:#cbd5e1;font-size:10pt;"); library_header.addSpacing(34); library_header.addWidget(h); library_header.addStretch()
        ll.addLayout(library_header)
        search_row=QHBoxLayout(); search_row.setContentsMargins(34,0,0,0); search_row.setSpacing(5); self.search=QLineEdit(); self.library_search=self.search; self.search.setPlaceholderText("Rechercher un bloc…"); self.search.textChanged.connect(self.filter_library); search_row.addWidget(self.search); ll.addLayout(search_row)
        self.lib=BlockList(); self.lib.setItemDelegate(ColorLibraryDelegate(self.lib))
        self.lib.itemDoubleClicked.connect(self.add_from_library)
        self.lib.itemClicked.connect(self.select_library_item)
        ll.addWidget(self.lib,1)
        lib_actions=QHBoxLayout(); b=QPushButton("＋  Créer un bloc personnalisé"); b.clicked.connect(self.create_custom); self.custom_create_btn=b; lib_actions.addWidget(b,1); dev=QPushButton("⚙"); dev.setFixedSize(34,34); dev.setToolTip("Paramètres développeur"); dev.clicked.connect(self.open_developer); self.developer_btn=dev; lib_actions.addWidget(dev); ll.addLayout(lib_actions)
        split.addWidget(left)
        self.main_split=split
        self._library_hidden=False
        self._library_width=245

        # Center
        center=QWidget(); cl=QVBoxLayout(center); cl.setContentsMargins(6,8,6,6); cl.setSpacing(5)
        hdr=QHBoxLayout()
        lab=QLabel("⌗  ORGANIGRAMME"); lab.setStyleSheet("font-weight:bold;color:#e2e8f0;font-size:10pt;"); hdr.addWidget(lab)
        hdr.addStretch()
        self.select_btn=QPushButton("Sélection"); self.select_btn.setCheckable(True); self.select_btn.setChecked(True); self.select_btn.setToolTip("Sélection : sélectionner un ou plusieurs blocs dans l’organigramme. Cliquez à nouveau pour passer en mode déplacement."); self.select_btn.clicked.connect(self.toggle_select_mode); hdr.addWidget(self.select_btn)
        for t,s in [("⧉ Dupliquer",self.duplicate_selected),("🗑 Supprimer",self.delete_selected),("＋ Bloc",self.add_center),("↔ Aligner",self.align),("⌕ Adapter",self.fit)]:
            b=QPushButton(t); b.clicked.connect(s)
            if t.startswith("🗑"): b.setObjectName("deleteTool")
            hdr.addWidget(b)
        # V23 : le bouton du volet droit est créé ici, directement à droite de « Adapter ».
        hdr.setSpacing(4); self._toolbar_hdr=hdr
        self.right_toolbar_btn=QPushButton('◧'); self.right_toolbar_btn.setToolTip('Afficher / masquer le volet droit (Ctrl+B)'); self.right_toolbar_btn.clicked.connect(self.toggle_right_panel); hdr.addWidget(self.right_toolbar_btn)
        cl.addLayout(hdr)

        self.canvas=Canvas()
        self.canvas.move_mode=False
        self.canvas.selected.connect(self.show_properties); self.canvas.changed.connect(self.on_canvas_changed); self.canvas.message.connect(self.status); self.canvas.repeatEditRequested.connect(self.toggle_repeat_edit)
        self.canvas.setAcceptDrops(True)
        self.canvas.placeRequested.connect(self.place_from_library)
        # V24 : la hauteur du code généré se règle en tirant sur la jonction avec le quadrillage.
        self.center_split=QSplitter(Qt.Orientation.Vertical); self.center_split.setHandleWidth(9); self.center_split.setChildrenCollapsible(False)
        self.center_split.addWidget(self.canvas)
        code_box=QWidget(); cbl=QVBoxLayout(code_box); cbl.setContentsMargins(0,4,0,0); cbl.setSpacing(4)
        code_hdr=QHBoxLayout()
        lab=QLabel("▣  CODE ARDUINO GÉNÉRÉ"); lab.setStyleSheet("font-weight:bold;color:#cbd5e1;"); code_hdr.addWidget(lab); code_hdr.addStretch()
        cb=QPushButton("Copier le code"); cb.clicked.connect(self.copy_code); code_hdr.addWidget(cb)
        cbl.addLayout(code_hdr)
        self.code=QPlainTextEdit(); self.code.setReadOnly(True)
        self.code.setStyleSheet("QPlainTextEdit{font-family:Consolas;font-size:10pt;background:#050b14;color:#dbeafe;border:1px solid #1e293b;border-radius:4px;}")
        cbl.addWidget(self.code,1)
        self.center_split.addWidget(code_box); self.center_split.setStretchFactor(0,3); self.center_split.setStretchFactor(1,2)
        self.center_split.setToolTip('Tirez ici pour régler la hauteur du code généré')
        self.center_split.splitterMoved.connect(lambda *_:self._v24_save_split())
        cl.addWidget(self.center_split,1)
        split.addWidget(center)

        # Right panel — le panneau Informations existant et le nouveau panneau IA partagent la même zone.
        right=QWidget(); right.setMinimumWidth(0); right_outer=QVBoxLayout(right); right_outer.setContentsMargins(0,0,0,0); right_outer.setSpacing(0)
        self.right_stack=QStackedWidget(); self.right_stack.setMinimumWidth(0); right_outer.addWidget(self.right_stack)
        info_page=QWidget(); rr=QVBoxLayout(info_page); rr.setContentsMargins(8,8,10,8)
        info_head=QHBoxLayout(); ph=QLabel("⚙  PROPRIÉTÉS"); ph.setStyleSheet("font-weight:bold;color:#e2e8f0;font-size:10pt;"); ph.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.ai_switch_btn=QPushButton('✦'); self.ai_switch_btn.setFixedSize(34,34); self.ai_switch_btn.setToolTip('Ouvrir l’assistant IA'); self.ai_switch_btn.clicked.connect(lambda:self.show_right_page(True)); info_head.addWidget(self.ai_switch_btn); info_head.addStretch(); info_head.addWidget(ph); rr.addLayout(info_head)
        self.props=QGroupBox('Aucun bloc sélectionné'); pl=QVBoxLayout(self.props)
        self.prop_label=QLabel('Sélectionne un bloc.'); self.prop_label.setWordWrap(True); pl.addWidget(self.prop_label)
        self.edit_btn=QPushButton('🔧  Modifier'); self.edit_btn.clicked.connect(self.edit_selected); self.edit_btn.setEnabled(False); pl.addWidget(self.edit_btn)
        self.del_btn=QPushButton('🗑  Supprimer'); self.del_btn.clicked.connect(self.delete_selected); self.del_btn.setEnabled(False); pl.addWidget(self.del_btn)
        rr.addWidget(self.props,2)

        row=QHBoxLayout(); x=QLabel("🧩  BLOCS PERSONNALISÉS"); x.setStyleSheet("font-weight:bold;color:#cbd5e1;"); row.addWidget(x); row.addStretch()
        b=QPushButton("Gérer"); b.clicked.connect(self.manage_custom); row.addWidget(b); rr.addLayout(row)
        self.custom_list=BlockList(); self.custom_list.setItemDelegate(ColorLibraryDelegate(self.custom_list)); self.custom_list.itemDoubleClicked.connect(self.add_custom_from_list); self.custom_list.itemClicked.connect(self.select_custom_item); rr.addWidget(self.custom_list,2)

        mh=QLabel("⌁  MONITEUR SÉRIE"); mh.setStyleSheet("font-weight:bold;color:#cbd5e1;"); rr.addWidget(mh)
        sr=QHBoxLayout(); sr.setContentsMargins(0,0,0,0); sr.setSpacing(8)
        rb=QPushButton('Actualiser'); rb.clicked.connect(self.refresh_ports); rb.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed); sr.addWidget(rb,1)
        sb=QPushButton('Moniteur série'); sb.setToolTip('Moniteur série / Traceur série'); sb.clicked.connect(lambda:V22SerialDialog(self).exec()); sb.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed); sr.addWidget(sb,1); self.v22_serial_btn=sb
        rr.addLayout(sr)
        self.monitor=QPlainTextEdit(); self.monitor.setReadOnly(True); self.monitor.setStyleSheet("QPlainTextEdit{font-family:Consolas;background:#050b14;color:#4ade80;border:1px solid #1e293b;}")
        rr.addWidget(self.monitor,2)
        sr=QHBoxLayout(); self.serial_input=QLineEdit(); self.serial_input.setPlaceholderText('Envoyer un message…'); sr.addWidget(self.serial_input)
        b=QPushButton('Envoyer'); b.clicked.connect(self.send_serial); sr.addWidget(b); rr.addLayout(sr)
        self.right_stack.addWidget(info_page)
        self.ai_panel=AIPanel(self)
        self.right_stack.addWidget(self.ai_panel)
        self.right_panel=right
        split.addWidget(right)
        split.setSizes([245,930,320]); rl.addWidget(split,1)

        self.setCentralWidget(root)
        self.library_floating_btn=QPushButton("📚",root)
        self.library_floating_btn.setFixedSize(30,30)
        self.library_floating_btn.setToolTip("📚 Afficher / masquer la bibliothèque de blocs")
        self.library_floating_btn.setStyleSheet("QPushButton{background:#162238;border:1px solid #334155;border-radius:6px;color:#e2e8f0;font-size:11pt;font-weight:700;} QPushButton:hover{background:#203555;color:white;border-color:#60a5fa;} QPushButton:pressed{background:#1d4ed8;}")
        self.library_floating_btn.clicked.connect(self.toggle_library)
        self.library_floating_btn.setGeometry(8,104,30,30)
        self.library_floating_btn.raise_()
        self._right_hidden=False
        self._right_width=320
        self.right_floating_btn=QPushButton('◧',root)
        self.right_floating_btn.setFixedSize(30,30)
        self.right_floating_btn.setToolTip('Afficher / masquer le volet droit (informations / Assistant IA)')
        self.right_floating_btn.setStyleSheet("QPushButton{background:#162238;border:1px solid #334155;border-radius:6px;color:#e2e8f0;font-size:12pt;font-weight:700;} QPushButton:hover{background:#203555;color:white;border-color:#60a5fa;} QPushButton:pressed{background:#1d4ed8;}")
        self.right_floating_btn.clicked.connect(self.toggle_right_panel)
        self.right_floating_btn.setGeometry(self.width()-38,104,30,30)
        self.right_floating_btn.raise_()
        self.setStatusBar(QStatusBar()); self.status('Prêt.')
    def show_right_page(self, ai=True):
        sizes=self.main_split.sizes() if hasattr(self,'main_split') else None
        self.right_stack.setCurrentIndex(1 if ai else 0)
        if hasattr(self,'ai_switch_btn'):
            self.ai_switch_btn.setToolTip('Ouvrir l’assistant IA' if not ai else 'Ouvrir les informations du bloc')
        if ai and hasattr(self,'ai_panel'):
            self.ai_panel.update_context()
        if sizes and hasattr(self,'main_split'):
            QTimer.singleShot(0, lambda saved=sizes: self.main_split.setSizes(saved))
    def _L0_resizeEvent(self,e):
        super().resizeEvent(e)
        if hasattr(self,'library_floating_btn'):
            self.library_floating_btn.setGeometry(8,104,30,30)
            self.library_floating_btn.raise_()
        if hasattr(self,'right_floating_btn'):
            self.right_floating_btn.setGeometry(max(8,self.width()-38),104,30,30)
            self.right_floating_btn.raise_()
    def _L0_toggle_right_panel(self):
        if not hasattr(self,'main_split') or not hasattr(self,'right_panel'):
            return
        sizes=self.main_split.sizes()
        if not self._right_hidden:
            if len(sizes)>2 and sizes[2] > 0:
                self._right_width=max(260,sizes[2])
            self._right_hidden=True
            self.right_panel.setVisible(False)
            self.main_split.setSizes([sizes[0], (sizes[1]+self._right_width) if len(sizes)>1 else 900, 0])
            self.status('Volet droit masqué.')
        else:
            self._right_hidden=False
            self.right_panel.setVisible(True)
            sizes=self.main_split.sizes()
            total=sum(sizes)
            left=sizes[0] if sizes else 245
            self.main_split.setSizes([left,max(300,total-left-self._right_width),self._right_width])
            self.status('Volet droit affiché.')
        self.right_floating_btn.raise_()
    def toggle_library(self):
        # QSplitter conserve parfois l'espace d'un panneau simplement masqué.
        # On agit donc aussi sur sa largeur pour garantir un vrai ouvrir/fermer.
        if not self._library_hidden:
            sizes=self.main_split.sizes()
            if sizes and sizes[0] > 0: self._library_width=max(220,sizes[0])
            self._library_hidden=True
            self.left_panel.setVisible(False)
            self.main_split.setSizes([0,sizes[1]+self._library_width if len(sizes)>1 else 900,sizes[2] if len(sizes)>2 else 320])
            self.status('Bibliothèque masquée.')
        else:
            self._library_hidden=False
            self.left_panel.setVisible(True)
            sizes=self.main_split.sizes()
            total=sum(sizes)
            center=sizes[1] if len(sizes)>1 else 900
            right=sizes[2] if len(sizes)>2 else 320
            self.main_split.setSizes([self._library_width,max(300,total-self._library_width-right),right])
            self.status('Bibliothèque affichée.')
        if hasattr(self,'library_floating_btn'):
            self.library_floating_btn.raise_()
    def toggle_repeat_edit(self, repeat_node):
        # Le crayon active/désactive le mode de choix des blocs appartenant à ce RÉPÉTER.
        if self.canvas.repeat_select_mode and self.canvas.active_repeat is repeat_node:
            self.canvas.finish_repeat_selection(keep_frame=True)
            if repeat_node.pencil_button: repeat_node.pencil_button.setChecked(False)
            self.generate()
            self.save_history()
            self.status('Sélection du groupe terminée. Le cadre reste visible.')
            return

        # Si un autre groupe était édité, on termine proprement son édition avant d'ouvrir celui-ci.
        if self.canvas.repeat_select_mode and self.canvas.active_repeat is not repeat_node:
            self.canvas.finish_repeat_selection(keep_frame=True)

        self.canvas.repeat_select_mode=True
        self.canvas.active_repeat=repeat_node
        if repeat_node.pencil_button: repeat_node.pencil_button.setChecked(True)
        self.canvas.frame_repeat=repeat_node
        self.canvas.scene.clearSelection()
        repeat_node.setSelected(True)
        # Si le groupe avait déjà été mémorisé, le remettre en surbrillance pour l'éditer.
        for n in self.canvas.repeat_groups.get(repeat_node,set()):
            n.setSelected(True)
        self.canvas.viewport().setCursor(Qt.CursorShape.CrossCursor)
        self.canvas.update_selection_frame(force_repeat=True)
        self.status('Mode groupe RÉPÉTER : cliquez sur les blocs pour ajouter ou retirer, puis cliquez sur le crayon ou sur le quadrillage pour terminer.')
    def toggle_select_mode(self, checked):
        # Les deux modes gardent le cadre de sélection par glisser sur le quadrillage.
        # En mode Déplacer, la sélection multiple peut ensuite être déplacée ensemble.
        self.canvas.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.select_btn.setText('Sélection' if checked else 'Déplacer')
        self.canvas.move_mode=not checked
        self.status('Mode sélection activé.' if checked else 'Mode déplacement : encadrez plusieurs blocs puis faites-les glisser ensemble.')
    def set_history_retention(self,value): self.history_retention=value; self.save_settings(); self.prune_program_history(); self.save_program_history()
    def prune_program_history(self):
        if getattr(self,'history_retention','30 jours')=='Jamais': return
        days={'7 jours':7,'30 jours':30,'90 jours':90}.get(self.history_retention,30); cutoff=datetime.datetime.now()-datetime.timedelta(days=days); kept=[]
        for h in self.program_history:
            if h.get('pinned'): kept.append(h); continue
            try: dt=datetime.datetime.strptime(h.get('date','')+' '+h.get('time',''),'%d/%m/%Y %H:%M:%S')
            except Exception: kept.append(h); continue
            if dt>=cutoff: kept.append(h)
        self.program_history=kept
    def open_history(self):
        dlg=HistoryDialog(self,self.program_history); dlg.exec()
    def open_developer(self): DeveloperDialog(self).exec()
    def _L0_guide_locate(self,target):
        """Ouvre ou met en évidence l'élément correspondant à une rubrique du guide."""
        if target=='bibliotheques': self.open_library_manager(); return
        if target=='historique': self.open_history(); return
        if target=='projets': self.open_projects(); return
        if target=='assistant':
            self.show_right_page(True); self._guide_ensure_right(); self._guide_flash(getattr(self,'ai_panel',None)); return
        if target=='proprietes':
            self.show_right_page(False); self._guide_ensure_right(); self._guide_flash(getattr(self,'props',None)); return
        if target=='custom':
            if getattr(self,'_library_hidden',False): self.toggle_library()
            self._guide_flash(getattr(self,'custom_create_btn',None)); return
        if target=='developer':
            if getattr(self,'_library_hidden',False): self.toggle_library()
            self._guide_flash(getattr(self,'developer_btn',None)); return
        if target=='compiler': self._guide_flash(getattr(self,'compile_btn',None)); return
        if target=='perso': self._guide_flash(getattr(self,'perso_btn',None)); return
        if target=='upload': self._guide_flash(getattr(self,'upload_btn',None)); return
        if target=='serial': self.show_right_page(False); self._guide_flash(getattr(self,'monitor',None)); return
        if target=='blocks':
            if getattr(self,'_library_hidden',False): self.toggle_library()
            self._guide_flash(getattr(self,'library_search',None)); return
        if target=='ai_discussions':
            self.show_right_page(True); self._guide_ensure_right(); self.ai_panel.open_history(); return
        if target=='ai_settings':
            self.show_right_page(True); self._guide_ensure_right(); self.ai_panel.open_settings(); return
        if target=='code': self._guide_flash(getattr(self,'code',None))
    def _guide_ensure_right(self):
        try:
            rp=getattr(self,'right_panel',None)
            if rp is not None and not rp.isVisible(): self.toggle_right_panel()
        except Exception: pass
    def _guide_flash(self,widget):
        QApplication.processEvents()
        QTimer.singleShot(220,lambda w=widget:self._guide_flash_checked(w))
    def _guide_flash_checked(self,widget):
        try:
            QApplication.processEvents()
            if widget is None or not widget.isVisible() or widget.width()<6 or widget.height()<6:
                self.status('Cet élément n’est pas visible pour le moment (volet masqué ou fenêtre trop petite).'); return
        except RuntimeError:
            return
        self._guide_flash_now(widget)
    def _guide_flash_now(self,widget):
        if widget is None: return
        try:
            # Effet « projecteur » : aucune modification de mise en page, seulement un voile sombre
            # et une copie agrandie temporaire pour les petits boutons.
            token=int(getattr(self,'_guide_flash_token',0))+1
            self._guide_flash_token=token

            old_overlay=getattr(self,'_guide_overlay',None)
            if old_overlay is not None:
                try: old_overlay.hide(); old_overlay.deleteLater()
                except Exception: pass
            self._guide_overlay=None

            old_zoom=getattr(self,'_guide_zoom_label',None)
            if old_zoom is not None:
                try: old_zoom.hide(); old_zoom.deleteLater()
                except Exception: pass
            self._guide_zoom_label=None

            parent=self.centralWidget() or self
            overlay=GuideSpotlightOverlay(parent,widget,padding=8)
            self._guide_overlay=overlay

            # Pour les boutons, une copie 18 % plus grande reste au-dessus du projecteur.
            # Cela n'altère jamais la géométrie réelle du bouton ni celle des autres widgets.
            zoom_label=None
            if isinstance(widget,QPushButton) and widget.isVisible():
                pixmap=widget.grab()
                if not pixmap.isNull():
                    factor=1.18
                    scaled=pixmap.scaled(
                        int(pixmap.width()*factor),
                        int(pixmap.height()*factor),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    zoom_label=QLabel(parent)
                    zoom_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents,True)
                    zoom_label.setStyleSheet('QLabel{background:transparent;border:2px solid #ffffff;border-radius:6px;}')
                    zoom_label.setPixmap(scaled)
                    zoom_label.adjustSize()
                    target_pos=widget.mapTo(parent,QPointF(0,0).toPoint())
                    target_rect=widget.rect()
                    cx=target_pos.x()+target_rect.width()/2
                    cy=target_pos.y()+target_rect.height()/2
                    x=int(cx-zoom_label.width()/2)
                    y=int(cy-zoom_label.height()/2)
                    max_x=max(0,parent.width()-zoom_label.width())
                    max_y=max(0,parent.height()-zoom_label.height())
                    zoom_label.move(max(0,min(x,max_x)),max(0,min(y,max_y)))
                    self._guide_zoom_label=zoom_label

            overlay.show(); overlay.raise_()
            if zoom_label is not None:
                zoom_label.show(); zoom_label.raise_()
            QTimer.singleShot(2800,lambda t=token:self._remove_guide_flash(widget,t))
        except Exception:
            pass
    def _remove_guide_flash(self,widget,token=None):
        try:
            if token is not None and getattr(self,'_guide_flash_token',token)!=token:
                return
            overlay=getattr(self,'_guide_overlay',None)
            if overlay is not None:
                overlay.hide(); overlay.deleteLater()
                self._guide_overlay=None
            zoom=getattr(self,'_guide_zoom_label',None)
            if zoom is not None:
                zoom.hide(); zoom.deleteLater()
                self._guide_zoom_label=None
        except Exception:
            pass
    def load_integrated(self):
        try:return json.loads(INTEGRATED_FILE.read_text(encoding='utf-8'))
        except Exception:return {}
    def save_integrated(self,data=None):
        if data is None:data=self.integrated
        INTEGRATED_FILE.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8'); self.integrated=data
    def load_program_history(self):
        try:return json.loads(PROGRAM_HISTORY_FILE.read_text(encoding='utf-8'))
        except Exception:return []
    def save_program_history(self):
        PROGRAM_HISTORY_FILE.write_text(json.dumps(self.program_history,ensure_ascii=False,indent=2),encoding='utf-8')
    def add_program_history(self,action,code,port=''):
        now=datetime.datetime.now(); self.program_history.append({'date':now.strftime('%d/%m/%Y'),'time':now.strftime('%H:%M:%S'),'project':self.project_name.text().strip() or 'Mon projet','action':action,'port':port,'code':code,'pinned':False}); self.program_history=self.program_history[-300:]; self.save_program_history()
    def load_project_index(self):
        try: idx=json.loads(PROJECT_INDEX.read_text(encoding='utf-8'))
        except Exception: idx=[]
        valid=[]
        for p in idx:
            if p.get('path') and Path(p['path']).is_file(): valid.append(p)
        if valid!=idx: PROJECT_INDEX.write_text(json.dumps(valid,ensure_ascii=False,indent=2),encoding='utf-8')
        return valid
    def save_project_index(self,idx): PROJECT_INDEX.write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding='utf-8')
    def register_project(self,path):
        path=str(Path(path).resolve()); idx=self.load_project_index(); data=None
        try:data=json.loads(Path(path).read_text(encoding='utf-8'))
        except Exception: data={}
        rec={'path':path,'name':data.get('project',self.project_name.text().strip() or 'Mon projet'),'modified':datetime.datetime.now().strftime('%d/%m/%Y %H:%M'),'thumbnail':data.get('thumbnail','')}
        _nk=lambda q:os.path.normcase(os.path.abspath(str(q or ''))); idx=[p for p in idx if _nk(p.get('path'))!=_nk(path)]; idx.insert(0,rec); self.save_project_index(idx)
    def modify_project_card(self,p):
        dlg=QDialog(self); dlg.setWindowTitle('Modifier le projet'); dlg.resize(520,260); l=QVBoxLayout(dlg); name=QLineEdit(p.get('name','')); img=QLineEdit(p.get('thumbnail','')); img.setReadOnly(True); choose=QPushButton('Choisir une image…'); choose.clicked.connect(lambda:self.choose_project_image(img)); l.addWidget(QLabel('Nom du projet :')); l.addWidget(name); l.addWidget(QLabel('Image personnalisée :')); l.addWidget(img); l.addWidget(choose); row=QHBoxLayout(); row.addStretch(); ok=QPushButton('Enregistrer'); cancel=QPushButton('Annuler'); row.addWidget(cancel); row.addWidget(ok); l.addLayout(row); cancel.clicked.connect(dlg.reject)
        def save():
            p['name']=name.text().strip() or p.get('name','Mon projet'); p['thumbnail']=img.text().strip(); path=p.get('path','')
            if path:
                try:
                    data=json.loads(Path(path).read_text(encoding='utf-8')); data['project']=p['name']; data['thumbnail']=p['thumbnail']; Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
                except Exception: pass
            idx=self.load_project_index(); self.save_project_index(idx); dlg.accept()
        ok.clicked.connect(save); dlg.exec()
    def choose_project_image(self,target):
        dlg=QFileDialog(self,'Choisir une image')
        dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        dlg.setFileMode(QFileDialog.FileMode.ExistingFile)
        dlg.setNameFilter('Images (*.png *.jpg *.jpeg *.bmp *.webp)')
        box=dlg.findChild(QDialogButtonBox)
        if box:
            if box.button(QDialogButtonBox.StandardButton.Open): box.button(QDialogButtonBox.StandardButton.Open).setText('Ouvrir')
            if box.button(QDialogButtonBox.StandardButton.Cancel): box.button(QDialogButtonBox.StandardButton.Cancel).setText('Annuler')
        path=''
        if dlg.exec()==QDialog.DialogCode.Accepted:
            path=dlg.selectedFiles()[0] if dlg.selectedFiles() else ''
        if path:
            try: target.setText(base64.b64encode(Path(path).read_bytes()).decode('ascii'))
            except Exception: pass
    def delete_project_record(self,p):
        path=p.get('path','');
        if path:
            try: Path(path).unlink()
            except Exception: pass
        self.save_project_index([x for x in self.load_project_index() if x.get('path')!=path])
    def open_project_path(self,path):
        if not path: return
        self.restore(json.loads(Path(path).read_text(encoding='utf-8'))); self.history=[]; self.future=[]; self.save_history(); self.status('Projet ouvert.'); self.register_project(path); self.current_project_path=str(Path(path).resolve()); self._v25_dirty=False
    def load_source_as_project(self,source,name):
        self.project_name.setText(name or 'Projet restauré');
        dlg=QDialog(self); dlg.setWindowTitle('Restaurer le code comme projet'); l=QVBoxLayout(dlg); edit=QPlainTextEdit(); edit.setPlainText(source); edit.setReadOnly(True); l.addWidget(edit); row=QHBoxLayout(); row.addStretch(); save=QPushButton('Enregistrer comme projet'); close=QPushButton('Fermer'); row.addWidget(save); row.addWidget(close); l.addLayout(row); close.clicked.connect(dlg.reject)
        def do_save(): self.save_project(); dlg.accept()
        save.clicked.connect(do_save); dlg.exec()
    def _upload_after_compile_choice(self,source=None):
        return False
    def _L0_status(self,s): self.statusBar().showMessage(s,5000)
    def populate(self):
        self.lib.clear()
        integrated_keys=set(self.integrated.keys())
        for cat,blocks in CATS.items():
            header=QListWidgetItem(f'▾  {cat}'); header.setFlags(Qt.ItemFlag.NoItemFlags); header.setBackground(QBrush(QColor('#172338'))); header.setForeground(QBrush(QColor(COLORS[cat]))); self.lib.addItem(header)
            for title,kind in blocks:
                override=self.integrated.get(kind,{})
                shown_title=override.get('title',title); shown_cat=override.get('cat',cat); color=override.get('color',COLORS.get(cat,'#64748b'))
                data={'title':shown_title,'kind':kind,'cat':shown_cat,'color':color,'library':override.get('library',''),'code':override.get('code','')}
                it=QListWidgetItem(shown_title); it.setData(Qt.ItemDataRole.UserRole,data); it.setForeground(QBrush(QColor('#ffffff'))); it.setBackground(QBrush(QColor(color).darker(125))); self.lib.addItem(it)
                integrated_keys.discard(kind)
        for kind in integrated_keys:
            d=self.integrated[kind]; cat=d.get('cat',list(CATS.keys())[-1]); color=d.get('color','#64748b'); data={'title':d.get('title',kind),'kind':kind,'cat':cat,'color':color,'library':d.get('library',''),'code':d.get('code','')}; it=QListWidgetItem(data['title']); it.setData(Qt.ItemDataRole.UserRole,data); it.setForeground(QBrush(QColor('#ffffff'))); it.setBackground(QBrush(QColor(color).darker(125))); self.lib.addItem(it)
        self.custom_list.clear()
        for d in self.custom:
            data=dict(d); data.update({'title':d.get('name','Bloc personnalisé'),'kind':'custom','cat':'PERSONNALISÉ'})
            it=QListWidgetItem('🧩 '+d.get('name','Bloc personnalisé')); it.setToolTip(d.get('description','')); it.setData(Qt.ItemDataRole.UserRole,data); accent=QColor(d.get('color','#db2777')); it.setForeground(QBrush(QColor('#ffffff'))); it.setBackground(QBrush(accent.darker(125))); self.custom_list.addItem(it)
        self.refresh_ports()
    def filter_library(self,q):
        q=q.lower().strip()
        for i in range(self.lib.count()):
            it=self.lib.item(i); d=it.data(Qt.ItemDataRole.UserRole); it.setHidden(False if not d else bool(q and q not in it.text().lower()))
    def add_from_library(self,it):
        d=it.data(Qt.ItemDataRole.UserRole)
        if d: self.place(d['title'],d['kind'],d['cat'])
    def select_library_item(self,it):
        d=it.data(Qt.ItemDataRole.UserRole)
        if d:
            self.canvas.set_pending_library_block(d)
    def place_from_library(self,data,pos):
        self.place(data.get('title','Bloc'),data.get('kind','custom'),data.get('cat','PERSONNALISÉ'),pos=(pos.x()-125,pos.y()-44),params=data.get('params') or ({'description':data.get('description','')} if data.get('kind')=='custom' else None),code=data.get('code',''),color=data.get('color'))
    def drop_block(self,e):
        if not e.mimeData().hasText():
            e.ignore(); return
        try: d=json.loads(e.mimeData().text())
        except Exception:
            e.ignore(); return
        p=self.canvas.mapToScene(e.position().toPoint())
        self.place_from_library(d,QPointF(p.x(),p.y()))
        e.acceptProposedAction()
    def place(self,title,kind,cat,pos=None,params=None,code='',color=None):
        if pos is None:
            p=self.canvas.mapToScene(self.canvas.viewport().rect().center()); pos=(p.x()-120,p.y()-45)
        node=self.canvas.add_node(title,kind,cat,params,code,pos,color); self.generate(); self.status(f'Bloc ajouté : {title}')
        try:
            # La pose est terminée : un nouveau clic ne posera pas un deuxième bloc. Le bloc posé reste sélectionné.
            self.canvas.pending_library=None; self.canvas.viewport().unsetCursor()
            if node is None:
                ns=self.canvas.nodes(); node=ns[-1] if ns else None
            if node is not None:
                self.canvas.scene.clearSelection(); node.setSelected(True); self.canvas.update_selection_frame(); self.show_properties(node)
        except Exception as e: _v21_log('Sélection du bloc posé : '+repr(e))
    def add_center(self):
        items=[]
        for cat,bs in CATS.items(): items += [(f'{cat} — {t}',(t,k,cat)) for t,k in bs]
        text,ok=_combo_input(self,'Ajouter un bloc','Choisissez un bloc à ajouter :',[x[0] for x in items],'Ajouter')
        if ok:
            t,k,c=next(v for n,v in items if n==text); self.place(t,k,c)
    def create_custom(self):
        d=CustomDialog(self)
        if d.exec()==QDialog.DialogCode.Accepted:
            x=d.data()
            if not x['name']: msg_warning(self,'Bloc personnalisé','Donne un nom au bloc.'); return
            self.custom.append(x); self.save_custom(); self.populate(); self.status('Bloc personnalisé créé.')
    def manage_custom(self):
        dlg=QDialog(self); dlg.setWindowTitle('Gérer les blocs personnalisés'); dlg.resize(540,300)
        dlg.setStyleSheet("QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#e5e7eb;} QComboBox{background:#111a2b;color:#f8fafc;border:1px solid #334155;border-radius:6px;padding:7px;} QComboBox QAbstractItemView{background:#0b1220;color:#f8fafc;selection-background-color:#2563eb;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #3b4b63;border-radius:6px;padding:8px 14px;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton#primary{background:#2563eb;border-color:#2563eb;font-weight:700;} QPushButton#danger{background:#991b1b;border-color:#ef4444;font-weight:700;}")
        l=QVBoxLayout(dlg); l.setContentsMargins(18,18,18,18); l.setSpacing(12)
        title=QLabel('Gérer les blocs personnalisés'); title.setStyleSheet('font-size:11pt;font-weight:700;color:#f8fafc;'); l.addWidget(title)
        f=QFormLayout(); chooser=QComboBox(); chooser.addItems([d.get('name','Sans nom') for d in self.custom]); f.addRow('Bloc :',chooser); l.addLayout(f)
        desc=QLabel(); desc.setWordWrap(True); desc.setStyleSheet('color:#94a3b8;'); l.addWidget(desc)
        def refresh_desc():
            i=chooser.currentIndex(); desc.setText(self.custom[i].get('description','') if i>=0 else '')
        refresh_desc(); chooser.currentIndexChanged.connect(lambda _: refresh_desc())
        btns=QHBoxLayout(); create=QPushButton('＋  Créer'); create.setObjectName('primary'); edit=QPushButton('Modifier'); edit.setObjectName('primary'); delete=QPushButton('Supprimer'); delete.setObjectName('danger'); close=QPushButton('Fermer'); btns.addWidget(create); btns.addWidget(edit); btns.addWidget(delete); btns.addStretch(); btns.addWidget(close); l.addLayout(btns)
        def do_create():
            d=CustomDialog(dlg)
            if d.exec()==QDialog.DialogCode.Accepted:
                x=d.data()
                if not x['name']:
                    msg_warning(dlg,'Bloc personnalisé','Le nom du bloc ne peut pas être vide.'); return
                self.custom.append(x); self.save_custom(); self.populate()
                chooser.addItem(x['name']); chooser.setCurrentIndex(chooser.count()-1); refresh_desc()

        def do_edit():
            i=chooser.currentIndex();
            if i<0:return
            d=CustomDialog(dlg,self.custom[i])
            if d.exec()==QDialog.DialogCode.Accepted:
                x=d.data()
                if not x['name']:
                    msg_warning(dlg,'Bloc personnalisé','Le nom du bloc ne peut pas être vide.'); return
                old=self.custom[i]; placed=[n for n in self.canvas.nodes() if n.kind=='custom' and n.title==old.get('name')]; mode='all'
                if placed and any(str(old.get(f,''))!=str(x.get(f,'')) for f in ('name','code','description','color')):
                    mode=self._v25_ask_update_placed(dlg,len(placed),old.get('name','bloc'))
                    if mode is None: return
                self.custom[i]=x; chooser.setItemText(i,x['name']); refresh_desc(); self.populate(); self.save_custom()
                if mode=='all' and placed:
                    for n in placed:
                        n.title=x['name']; n.code=x.get('code',''); n.p['description']=x.get('description',''); n.custom_color=x.get('color')
                        try: n.refresh(); n.update()
                        except Exception: pass
                    self.generate(); self.save_history()
        def do_delete():
            i=chooser.currentIndex();
            if i<0:return
            name=self.custom[i].get('name','ce bloc')
            ans=msg_question(dlg,'Supprimer le bloc',f'Voulez-vous vraiment supprimer « {name} » ?')
            if ans==QMessageBox.StandardButton.Yes:
                self.custom.pop(i); self.populate(); self.save_custom()
                if not self.custom: dlg.accept(); return
                chooser.clear(); chooser.addItems([d.get('name','Sans nom') for d in self.custom]); chooser.setCurrentIndex(min(i,chooser.count()-1)); refresh_desc()
        def update_manage_buttons():
            has=chooser.currentIndex() >= 0
            edit.setEnabled(has); delete.setEnabled(has)
        chooser.currentIndexChanged.connect(lambda _: update_manage_buttons())
        update_manage_buttons()
        create.clicked.connect(do_create); edit.clicked.connect(do_edit); delete.clicked.connect(do_delete); close.clicked.connect(dlg.reject); dlg.exec(); self.save_custom(); self.populate()
    def select_custom_item(self,it):
        d=it.data(Qt.ItemDataRole.UserRole)
        if d:
            self.canvas.set_pending_library_block({
                'title':d.get('name','Bloc personnalisé'), 'kind':'custom', 'cat':'PERSONNALISÉ',
                'code':d.get('code',''), 'color':d.get('color','#db2777'),
                'params':{'description':d.get('description','')}
            })
    def add_custom_from_list(self,it):
        d=it.data(Qt.ItemDataRole.UserRole); self.place(d.get('name','Bloc personnalisé'),'custom','PERSONNALISÉ',code=d.get('code',''),color=d.get('color','#db2777'),params={'description':d.get('description','')})
    def show_properties(self,n):
        self.selected=n
        if hasattr(self,'ai_panel'):
            self.ai_panel.update_context()
            self.ai_panel.explain_btn.setEnabled(isinstance(n, Node) and bool(self.ai_panel.current))
        if isinstance(n,Wire):
            self.props.setTitle('Liaison sélectionnée')
            a=n.a.node.title; b=n.b.node.title
            branch=n.a.branch.upper() if n.a.branch else 'SORTIE'
            self.prop_label.setText(f'Connexion : {a}  →  {b}\n\nBranche : {branch}\n\nUtilise « Modifier » pour changer sa couleur, son arrondi ou son tracé, ou « Supprimer » pour l’enlever.')
            self.edit_btn.setEnabled(True); self.del_btn.setEnabled(True)
        elif isinstance(n,Node):
            self.props.setTitle(n.title); self.prop_label.setText('Catégorie : '+n.cat+'\n\n'+'\n'.join(f'• {k} = {v}' for k,v in n.p.items()) or 'Bloc personnalisé'); self.edit_btn.setEnabled(True); self.del_btn.setEnabled(True)
        else:
            self.props.setTitle('Aucune sélection'); self.prop_label.setText('Sélectionne un bloc ou une liaison dans l’organigramme.'); self.edit_btn.setEnabled(False); self.del_btn.setEnabled(False)
    def edit_selected(self):
        n=self.selected
        if not n:return
        if isinstance(n,Wire):
            self._v31_edit_wire(n);self.show_properties(n);return
        dlg=QDialog(self); dlg.setWindowTitle('Modifier le bloc'); dlg.resize(590,460)
        dlg.setStyleSheet("QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#e5e7eb;} QLineEdit,QComboBox,QPlainTextEdit{background:#111a2b;color:#f8fafc;border:1px solid #334155;border-radius:6px;padding:7px;} QComboBox QAbstractItemView{background:#0b1220;color:#f8fafc;selection-background-color:#2563eb;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #3b4b63;border-radius:6px;padding:8px 14px;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton#primary{background:#2563eb;border-color:#2563eb;font-weight:700;}")
        l=QVBoxLayout(dlg); l.setContentsMargins(18,18,18,18); l.setSpacing(9)
        title=QLabel('Modifier le bloc'); title.setStyleSheet('font-size:11pt;font-weight:700;color:#f8fafc;'); l.addWidget(title)
        f=QFormLayout(); f.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        title_edit=QLineEdit(n.title); category=QComboBox(); category.addItems(CATEGORY_OPTIONS); category.setCurrentText(n.cat if n.cat in CATEGORY_OPTIONS else n.cat); category.setEnabled(n.kind=='custom'); f.addRow('Nom du bloc :',title_edit); f.addRow('Catégorie :',category)
        edits={}
        for k,v in n.p.items():
            w=parameter_widget(k,v,dlg); edits[k]=w; f.addRow(k.replace('_',' ').capitalize()+' :',w)
        l.addLayout(f)
        desc_edit=None; code_edit=None
        if n.kind=='custom':
            desc_edit=QLineEdit(n.p.get('description','')); code_edit=QPlainTextEdit(n.code); code_edit.setMinimumHeight(130); l.addWidget(QLabel('Description :')); l.addWidget(desc_edit); l.addWidget(QLabel('Code Arduino du bloc :')); l.addWidget(code_edit,1)
        buttons=QHBoxLayout(); buttons.addStretch(); cancel=QPushButton('Annuler'); cancel.clicked.connect(dlg.reject); save=QPushButton('Enregistrer'); save.setObjectName('primary'); save.clicked.connect(dlg.accept); buttons.addWidget(cancel); buttons.addWidget(save); l.addLayout(buttons)
        if dlg.exec()==QDialog.DialogCode.Accepted:
            n.title=title_edit.text().strip() or n.title
            if n.kind=='custom': n.cat=category.currentText()
            for k,w in edits.items(): n.p[k]=w.currentText() if isinstance(w,QComboBox) else w.text()
            if n.kind=='custom':
                if desc_edit is not None:n.p['description']=desc_edit.text()
                if code_edit is not None:n.code=code_edit.toPlainText()
            n.refresh(); self.generate(); self.save_history(); self.show_properties(n)
    def _L0_duplicate_selected(self):
        n=self.selected
        if not n:
            self.status('Sélectionnez un bloc à dupliquer.')
            return
        new_node=self.canvas.add_node(n.title,n.kind,n.cat,dict(n.p),n.code,pos=(n.x()+35,n.y()+35),color=n.custom_color)
        self.canvas.scene.clearSelection(); new_node.setSelected(True); self.selected=new_node; self.show_properties(new_node); self.generate(); self.save_history(); self.status(f'Bloc dupliqué : {new_node.title}')
    def delete_selected(self):
        nodes=[n for n in self.canvas.scene.selectedItems() if isinstance(n,Node)]
        wires=[w for w in self.canvas.scene.selectedItems() if isinstance(w,Wire)]
        if len(nodes)>1 or wires and nodes:
            for w in wires: self.canvas.remove_wire(w)
            for n in list(nodes): self.canvas.remove_node(n)
            self.selected=None; self.show_properties(None); self.generate(); self.save_history(); self.status(f'{len(nodes)} bloc(s) supprimé(s).'); return
        if isinstance(self.selected,Wire):
            self.canvas.remove_wire(self.selected); self.selected=None; self.show_properties(None); self.generate(); self.save_history(); self.status('Liaison supprimée.'); return
        if isinstance(self.selected,Node):
            self.canvas.remove_node(self.selected); self.selected=None; self.show_properties(None); self.generate(); self.save_history(); self.status('Bloc supprimé.'); return
        self.status('Sélectionne un bloc ou une liaison à supprimer.')
    def on_canvas_changed(self):
        if self.restoring:return
        self.generate()
        self.save_history()
    def serialize(self):
        nodes=[]
        for n in self.canvas.nodes(): nodes.append({'title':n.title,'kind':n.kind,'cat':n.cat,'params':n.p,'code':n.code,'color':n.custom_color,'x':n.x(),'y':n.y()})
        con=[]
        for w in self.canvas.wires:
            branch=w.a.branch or 'out'; con.append({'a':self.canvas.nodes().index(w.a.node),'b':self.canvas.nodes().index(w.b.node),'branch':branch})
        repeat_groups=[]
        all_nodes=self.canvas.nodes()
        for r in all_nodes:
            if r.kind=='repeat':
                group=self._repeat_group_for(r)
                if group:
                    repeat_groups.append({'repeat_index':all_nodes.index(r),'group_indexes':[all_nodes.index(g) for g in group if g in all_nodes]})
        return {'version':'12','project':self.project_name.text(),'thumbnail':self.project_image,'nodes':nodes,'connections':con,'custom':self.custom,'repeat_groups':repeat_groups}
    def restore(self,data):
        self.restoring=True; self.canvas.scene.clear(); self.canvas.wires=[]; self.canvas.selection_frame=SelectionFrame(); self.canvas.scene.addItem(self.canvas.selection_frame); self.canvas.selection_frame.hide(); self.custom=data.get('custom',[]); self.project_name.setText(data.get('project','Mon projet')); self.project_image=data.get('thumbnail',''); ns=[]
        for d in data.get('nodes',[]): ns.append(self.canvas.add_node(d['title'],d['kind'],d['cat'],d.get('params'),d.get('code',''),(d.get('x',100),d.get('y',100)),d.get('color')))
        for c in data.get('connections',[]):
            if c['a']<len(ns) and c['b']<len(ns): self.canvas.connect(ns[c['a']],ns[c['b']],None if c.get('branch')=='out' else c.get('branch'))
        self.canvas.repeat_groups={}
        for g in data.get('repeat_groups',[]):
            ri=g.get('repeat_index',-1)
            if 0 <= ri < len(ns):
                self.canvas.repeat_groups[ns[ri]]={ns[i] for i in g.get('group_indexes',[]) if 0 <= i < len(ns)}
        self.canvas.frame_repeat=None
        self.restoring=False; self.populate(); self.generate(); self.canvas.update_scene_bounds(); self.canvas.fit_all()
    def save_history(self):
        if self.restoring:return
        snap=json.dumps(self.serialize(),ensure_ascii=False)
        if not self.history or self.history[-1]!=snap:
            if self.history: self._v25_dirty=True
            self.history.append(snap); self.history=self.history[-30:]; self.future.clear()
    def undo(self):
        if len(self.history)<=1:return
        cur=self.history.pop(); self.future.append(cur); self.restore(json.loads(self.history[-1])); self.status('Action annulée.')
    def redo(self):
        if not self.future:return
        snap=self.future.pop(); self.history.append(snap); self.restore(json.loads(snap)); self.status('Action rétablie.')
    def new_project(self):
        self.demo(); self.project_name.setText('Mon projet'); self.save_history(); self.current_project_path=None; self._v25_dirty=False
    # ================= V25 : projet courant, enregistrement automatique, partage, import =================
    def _v25_install(self):
        self.current_project_path=None; self._v25_dirty=False; self._v25_last_save=None; self._v25_saving=False
        self._v25_timer=QTimer(self); self._v25_timer.timeout.connect(self._v25_tick)
        self._v25_apply_prefs()
        QTimer.singleShot(2500,lambda:setattr(self,'_v25_dirty',False))   # l'état initial du démarrage n'est pas une modification
    def _v25_apply_prefs(self):
        pr=self._v18_prefs
        try: iv=max(5,int(pr.get('autosave_seconds',30) or 30))
        except Exception: iv=30
        self._v25_timer.setInterval(iv*1000)
        if pr.get('autosave',True): self._v25_timer.start()
        else: self._v25_timer.stop()
        try:
            self.canvas.repeat_frames_always=bool(pr.get('repeat_frames_always',False)); self.canvas._v25_update_repeat_frames()
        except Exception: pass
        self._update_v18_state()
    def _v25_tick(self):
        if self._v25_dirty and not getattr(self,'restoring',False): self._v25_autosave_now()
    def _v25_projects_dir(self):
        d=DATA_DIR/'projets'; d.mkdir(parents=True,exist_ok=True); return d
    def _v25_unique_path(self,name):
        name=re.sub(r'[\\\\/:*?"<>|]+','_',(name or 'Mon projet').strip()).strip(' .') or 'Mon projet'
        d=self._v25_projects_dir(); p=d/(name+'.unostudio'); k=2
        while p.exists(): p=d/f'{name} ({k}).unostudio'; k+=1
        return str(p)
    def _v25_autosave_now(self,force=False):
        try:
            if not force and not self._v25_dirty: return False
            if not self._v18_prefs.get('autosave',True): return False
            if self._v25_saving: return False
            path=self.current_project_path
            if not path or not Path(path).parent.is_dir(): path=self._v25_unique_path(self.project_name.text())
            self._v25_write_project(path); return True
        except Exception as e:
            _v21_log('Enregistrement automatique : '+repr(e)); return False
    def _v25_write_project(self,path):
        self._v25_saving=True
        try:
            d=self.serialize_full(); tmp=Path(str(path)+'.tmp')
            tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); os.replace(tmp,path)
            self.current_project_path=str(path); self._v25_dirty=False; self._v25_last_save=datetime.datetime.now()
            self.register_project(str(path)); self._update_v18_state()
        finally:
            self._v25_saving=False
    def serialize_full(self):
        d=self.serialize(); d['app']=APP; d['saved']=datetime.datetime.now().isoformat(timespec='seconds')
        try: d['code']=self.code.toPlainText()
        except Exception: d['code']=''
        try: d['preview']=self._v25_preview_b64()
        except Exception: d['preview']=''
        return d
    def _v25_scene_image(self,max_w=1600,light=True):
        nodes=self.canvas.nodes()
        if not nodes: return None
        rect=QRectF()
        for n in nodes: rect=rect.united(n.sceneBoundingRect())
        rect=rect.adjusted(-40,-40,40,40)
        w=max(240,min(max_w,int(rect.width()))); k=w/max(1.0,rect.width()); h=max(140,int(rect.height()*k))
        img=QImage(w,h,QImage.Format.Format_ARGB32); img.fill(QColor('#ffffff' if light else '#080f1c'))
        prev=_V23_LIGHT; globals()['_V23_LIGHT']=bool(light)
        p=QPainter(img); sel=getattr(self.canvas,'selection_frame',None); vis=False
        try:
            p.setRenderHint(QPainter.RenderHint.Antialiasing,True); p.setRenderHint(QPainter.RenderHint.TextAntialiasing,True)
            if sel is not None: vis=sel.isVisible(); sel.hide()
            self.canvas.scene.render(p,QRectF(0,0,w,h),rect)
        finally:
            p.end(); globals()['_V23_LIGHT']=prev
            if sel is not None and vis: sel.show()
        return img
    def _v25_preview_b64(self):
        img=self._v25_scene_image(640,True)
        if img is None: return ''
        ba=QByteArray(); buf=QBuffer(ba); buf.open(QIODevice.OpenModeFlag.WriteOnly); img.save(buf,'PNG'); buf.close()
        return base64.b64encode(bytes(ba)).decode('ascii')
    def _v25_export_pdf(self,path):
        w=QPdfWriter(path); w.setPageSize(QPageSize(QPageSize.PageSizeId.A4)); w.setResolution(150)
        name=self.project_name.text().strip() or 'Mon projet'; w.setTitle(name); w.setCreator(APP)
        p=QPainter(w); W=w.width(); H=w.height(); mg=int(W*0.07); state={'page':1}
        def footer():
            p.setFont(QFont('Segoe UI',8)); p.setPen(QColor('#94a3b8'))
            p.drawText(QRectF(0,H-mg+14,W,30),Qt.AlignmentFlag.AlignCenter,f'{APP}  —  {name}  —  page {state["page"]}')
        try:
            p.setPen(QColor('#0f172a')); p.setFont(QFont('Segoe UI',24,QFont.Weight.Bold)); p.drawText(QPointF(mg,mg+40),name)
            p.setFont(QFont('Segoe UI',10)); p.setPen(QColor('#64748b'))
            p.drawText(QPointF(mg,mg+82),f'{datetime.datetime.now().strftime("%d/%m/%Y %H:%M")}   ·   {len(self.canvas.nodes())} bloc(s)   ·   créé avec {APP}')
            p.setPen(QPen(QColor('#f59e0b'),5)); p.drawLine(QPointF(mg,mg+104),QPointF(mg+170,mg+104))
            p.setPen(QColor('#0f172a')); p.setFont(QFont('Segoe UI',13,QFont.Weight.DemiBold)); p.drawText(QPointF(mg,mg+156),'Logigramme')
            img=self._v25_scene_image(2400,True); top=mg+180; availw=W-2*mg; availh=H-top-mg-30
            if img is not None:
                k=min(availw/img.width(),availh/img.height(),1.6); tw=img.width()*k; th=img.height()*k
                p.setPen(QPen(QColor('#cbd5e1'),2)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawRoundedRect(QRectF(mg,top,availw,th+24),10,10)
                p.drawImage(QRectF(mg+(availw-tw)/2,top+12,tw,th),img)
            else:
                p.setPen(QColor('#94a3b8')); p.setFont(QFont('Segoe UI',11)); p.drawText(QPointF(mg,top+40),'(Le logigramme est vide.)')
            footer()
            w.newPage(); state['page']+=1
            p.setPen(QColor('#0f172a')); p.setFont(QFont('Segoe UI',13,QFont.Weight.DemiBold)); p.drawText(QPointF(mg,mg+10),'Code Arduino')
            fc=QFont('Consolas',8); fc.setStyleHint(QFont.StyleHint.Monospace); p.setFont(fc); lh=p.fontMetrics().height()+5; y=mg+60; num=1
            for line in self.code.toPlainText().replace('\t','    ').split('\n'):
                if y>H-mg-10:
                    footer(); w.newPage(); state['page']+=1; y=mg; p.setFont(fc)
                p.setPen(QColor('#94a3b8')); p.drawText(QRectF(mg-6,y-lh+8,52,lh),Qt.AlignmentFlag.AlignRight,str(num))
                p.setPen(QColor('#0f172a')); p.drawText(QPointF(mg+66,y),line); y+=lh; num+=1
            footer()
        finally:
            p.end()
    def share_project(self): V25ShareDialog(self).exec()
    def import_project_file(self,path,open_it=True):
        data=json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(data,dict) or not isinstance(data.get('nodes'),list):
            raise ValueError('Ce fichier n’est pas un projet UNO Studio valide.')
        dest=self._v25_unique_path(str(data.get('project') or Path(path).stem))
        shutil.copyfile(path,dest); self.register_project(dest)
        if open_it:
            self.open_project_path(dest)
        return dest
    def save_project(self,force_dialog=False):
        path=None if force_dialog is True else self.current_project_path
        if not path or not Path(path).parent.is_dir():
            start=self.current_project_path or self._v25_unique_path(self.project_name.text())
            path,_=QFileDialog.getSaveFileName(self,'Enregistrer le projet',start,'Projet UNO Studio (*.unostudio)')
            if not path: return
            if not path.lower().endswith('.unostudio'): path+='.unostudio'
        try:
            self._v25_write_project(path); self.status('Projet enregistré.')
        except Exception as e:
            msg_critical(self,'Enregistrement',str(e))
    def save_project_as(self): self.save_project(True)
    def closeEvent(self,event):
        try:
            if getattr(self,'_v25_dirty',False) and self._v18_prefs.get('autosave',True): self._v25_autosave_now(True)
        except Exception: pass
        super().closeEvent(event)
    def _v25_saved_text(self):
        if getattr(self,'_v25_dirty',False): return '  ·  modifications non enregistrées' if not self._v18_prefs.get('autosave',True) else '  ·  enregistrement automatique en attente'
        t=getattr(self,'_v25_last_save',None)
        return ('  ·  enregistré à '+t.strftime('%H:%M')) if t else ''
    # ---- blocs modifiés : mise à jour (ou non) des blocs déjà posés
    def _v25_default_title(self,kind):
        for cat,items in CATS.items():
            for title,k in items:
                if k==kind: return title
        return kind
    def _v25_default_cat(self,kind):
        for cat,items in CATS.items():
            for title,k in items:
                if k==kind: return cat
        return ''
    def _v25_ask_update_placed(self,parent,count,name):
        box=QMessageBox(parent); box.setWindowTitle('Blocs déjà posés'); box.setIcon(QMessageBox.Icon.Question)
        box.setText(('« %s » est déjà utilisé %d fois dans le logigramme.' % (name,count)) if count>1 else ('« %s » est déjà utilisé dans le logigramme.' % name))
        box.setInformativeText('Voulez-vous aussi modifier les blocs déjà posés, ou seulement celui de la bibliothèque ?')
        both=box.addButton('Modifier aussi le logigramme',QMessageBox.ButtonRole.AcceptRole)
        lib=box.addButton('Bibliothèque uniquement',QMessageBox.ButtonRole.ActionRole)
        box.addButton('Annuler',QMessageBox.ButtonRole.RejectRole); box.setDefaultButton(both); box.exec(); c=box.clickedButton()
        return 'all' if c is both else ('library' if c is lib else None)
    def _v25_confirm_block_update(self,parent,kind,old,new):
        old=old or {}
        nodes=[n for n in self.canvas.nodes() if n.kind==kind]
        base={'title':self._v25_default_title(kind),'cat':self._v25_default_cat(kind)}; base.update(old)
        fields=['title','cat','code','library']+(['color'] if 'color' in old else [])
        changed=any(str(base.get(f,''))!=str(new.get(f,'')) for f in fields)
        if not changed or not nodes: return 'all'
        return self._v25_ask_update_placed(parent,len(nodes),new.get('title') or kind)
    def _v25_apply_block_update(self,kind,old,new,mode):
        nodes=[n for n in self.canvas.nodes() if n.kind==kind]
        if not nodes: return
        old_title=(old or {}).get('title') or self._v25_default_title(kind)
        for n in nodes:
            if mode=='all':
                n.p.pop('__frozen_code',None)
                if n.title==old_title: n.title=new.get('title',n.title)
                n.cat=new.get('cat',n.cat); n.custom_color=new.get('color',n.custom_color)
            elif '__frozen_code' not in n.p:
                n.p['__frozen_code']=(old or {}).get('code','') or ''
            try: n.refresh(); n.update()
            except Exception: pass
        self.generate(); self.save_history()
    def open_project(self):
        path,_=QFileDialog.getOpenFileName(self,'Ouvrir un projet','','Projet UNO Studio (*.unostudio)')
        if path:
            try: self.restore(json.loads(Path(path).read_text(encoding='utf-8'))); self.history=[]; self.future=[]; self.save_history(); self.register_project(path); self.current_project_path=str(Path(path).resolve()); self._v25_dirty=False; self.status('Projet ouvert.')
            except Exception as e: msg_critical(self,'Erreur',str(e))
    def demo(self):
        self.restoring=True; self.canvas.scene.clear(); self.canvas.wires=[]; self.canvas.selection_frame=SelectionFrame(); self.canvas.scene.addItem(self.canvas.selection_frame); self.canvas.selection_frame.hide()
        a=self.canvas.add_node('Lire le bouton','button','ENTRÉES',{'broche':'2','nom':'bouton'},pos=(120,100)); b=self.canvas.add_node('SI bouton appuyé ?','if_else','LOGIQUE',{'expression':'digitalRead(2) == HIGH'},pos=(430,100)); c=self.canvas.add_node('Allumer la LED','digital_write','SORTIES',{'broche':'13','etat':'HIGH'},pos=(760,40)); d=self.canvas.add_node('Éteindre la LED','digital_write','SORTIES',{'broche':'13','etat':'LOW'},pos=(760,240)); e=self.canvas.add_node('Attendre','delay','TEMPS',{'millisecondes':'500'},pos=(1060,40)); f=self.canvas.add_node('Attendre','delay','TEMPS',{'millisecondes':'500'},pos=(1060,240)); self.canvas.connect(a,b); self.canvas.connect(b,c,'oui'); self.canvas.connect(b,d,'non'); self.canvas.connect(c,e); self.canvas.connect(d,f); self.restoring=False; self.generate(); QTimer.singleShot(50,self.canvas.fit_all)
    def align(self):
        ns=[x for x in self.canvas.scene.selectedItems() if isinstance(x,Node)]
        if ns:
            y=ns[0].y()
            for n in ns:n.setY(y)
            self.canvas.update_wires(); self.canvas.update_scene_bounds(); self.generate(); self.save_history()
    def fit(self): self.canvas.fit_all()
    def copy_code(self): QApplication.clipboard().setText(self.code.toPlainText()); self.status('Code copié.')
    def starts(self):
        targets={w.b.node for w in self.canvas.wires}; return [n for n in self.canvas.nodes() if n not in targets]
    def next_node(self,n,branch=None):
        s=n.sock(branch)
        for w in self.canvas.wires:
            if w.a is s:return w.b.node
    def next_nodes(self,n,branch=None):
        # V31 : TOUS les blocs reliés à une sortie (pas seulement le premier), triés de haut en bas.
        s=n.sock(branch); out=[]
        for w in self.canvas.wires:
            if w.a is s and w.b.node not in out: out.append(w.b.node)
        out.sort(key=lambda x:(x.y(),x.x()))
        return out
    def _v31_skip(self,x):
        ctx=getattr(self,'_v31_ctx',None) or []
        for r,g in getattr(self,'_v31_groups',{}).items():
            if r not in ctx and x in g: return True
        return False
    def _v31_follow(self,nodes,seen,ind,allowed):
        o=[]
        for t in nodes:
            if allowed is not None and t not in allowed: continue
            if self._v31_skip(t): continue
            o += self.seq(t,seen,ind,allowed=allowed)
        return o
    def seq(self,n,seen=None,ind=1,allowed=None):
        if not n:return []
        seen=set() if seen is None else set(seen)
        if n in seen:return ['  '*ind+'// Boucle détectée']
        seen.add(n); p=n.p;k=n.kind; pre='  '*ind; o=[]
        self.__dict__.setdefault('_v31_visited',set()).add(n)
        if k=='repeat':
            try: fois=max(0,int(float(str(p.get('fois','10')).replace(',','.'))))
            except Exception: fois=10
            group=self._repeat_group_for(n)
            if group:
                o.append(pre+f"for (int repetition_{id(n)} = 0; repetition_{id(n)} < {fois}; repetition_{id(n)}++) {{")
                # V31 : le corps de boucle contient uniquement le groupe ; les blocs reliés
                # à la sortie du groupe (ou du bloc Répéter) sont écrits APRÈS la boucle.
                starts=[]
                self.__dict__.setdefault('_v31_ctx',[]).append(n)
                try:
                    for g in group:
                        if self._v31_skip(g): continue
                        incoming=False
                        for w in self.canvas.wires:
                            if w.b.node is g and w.a.node in group:
                                incoming=True; break
                        if not incoming: starts.append(g)
                    starts.sort(key=lambda x:(x.y(),x.x()))
                    body_seen=set()
                    for g in starts:
                        o += self.seq(g,body_seen,ind+1,allowed=group)
                    if not starts:
                        o.append(pre+'  // Groupe vide')
                finally:
                    self._v31_ctx.pop()
                o.append(pre+'}')
                exits=[x for x in self.next_nodes(n) if x not in group]
                for w in self.canvas.wires:
                    if w.a.node in group and w.b.node not in group and w.b.node is not n and w.b.node not in exits:
                        exits.append(w.b.node)
                exits.sort(key=lambda x:(x.y(),x.x()))
                o += self._v31_follow(exits,seen,ind,allowed)
                return o
            # No explicit group selected: use the normal connected chain as the body.
            target=self.next_nodes(n)
            o.append(pre+f"for (int repetition_{id(n)} = 0; repetition_{id(n)} < {fois}; repetition_{id(n)}++) {{")
            if target:
                o += self._v31_follow(target,set(seen),ind+1,allowed)
            else:
                o.append(pre+'  // Aucun bloc à répéter')
            o.append(pre+'}')
            return o
        if p.get('__frozen_code'):
            o += [pre+line for line in str(p['__frozen_code']).splitlines()]
        elif k in self.integrated and self.integrated[k].get('code') and '__frozen_code' not in p:
            o += [pre+line for line in self.integrated[k].get('code','').splitlines()]
        elif k in ('button','digital_read'): o.append(pre+f"int {p.get('nom','valeur')} = digitalRead({p.get('broche','2')});")
        elif k=='analog_read': o.append(pre+f"int {p.get('nom','valeur')} = analogRead({p.get('broche','A0')});")
        elif k=='membrane_switch':
            fn=f"char touche_{id(n)} = lireTouche4x4_{id(n)}();"
            o.append(pre+fn); o.append(pre+f"if (touche_{id(n)} != 0) Serial.println(touche_{id(n)});")
        elif k=='joystick':
            o += [pre+f"int {p.get('nom_x','joystick_x')} = analogRead({p.get('x','A0')});", pre+f"int {p.get('nom_y','joystick_y')} = analogRead({p.get('y','A1')});", pre+f"int joystick_bouton_{id(n)} = digitalRead({p.get('bouton','2')});"]
        elif k=='rotary_encoder':
            o += [pre+f"int {p.get('nom','encodeur')}_clk = digitalRead({p.get('clk','2')});",pre+f"int {p.get('nom','encodeur')}_dt = digitalRead({p.get('dt','3')});",pre+f"int {p.get('nom','encodeur')}_sw = digitalRead({p.get('sw','4')});"]
        elif k=='ir_receiver':
            o += [pre+"if (IrReceiver.decode()) {",pre+"  Serial.println(IrReceiver.decodedIRData.decodedRawData, HEX);",pre+"  IrReceiver.resume();",pre+"}"]
        elif k in ('sound_sensor','water_sensor','photoresistor'):
            o.append(pre+f"int {p.get('nom','valeur')} = analogRead({p.get('broche','A0')});")
        elif k=='pir': o.append(pre+f"int {p.get('nom','mouvement')} = digitalRead({p.get('broche','2')});")
        elif k=='dht11':
            o += [pre+f"int {p.get('nom_temp','temperature')}_{id(n)} = 0;",pre+f"int {p.get('nom_hum','humidite')}_{id(n)} = 0;",pre+f"if (lireDHT11_{id(n)}({p.get('broche','2')}, {p.get('nom_temp','temperature')}_{id(n)}, {p.get('nom_hum','humidite')}_{id(n)})) {{",pre+f"  Serial.print(\"T=\"); Serial.print({p.get('nom_temp','temperature')}_{id(n)}); Serial.print(\" C H=\"); Serial.println({p.get('nom_hum','humidite')}_{id(n)});",pre+"}"]
        elif k=='thermistor':
            rfix=float(p.get('resistance','10000') or 10000)
            # Conversion Steinhart-Hart simplifiée pour un NTC 10k classique.
            nom=p.get('nom','temperature'); pin=p.get('broche','A0')
            o += [pre+f"int adc_{id(n)} = analogRead({pin});",pre+f"float rntc_{id(n)} = {rfix:g} * (1023.0 / max(1, adc_{id(n)}) - 1.0);",pre+f"float {nom} = 1.0 / (log(max(1.0, rntc_{id(n)}) / 10000.0) / 3950.0 + 1.0 / 298.15) - 273.15;"]
        elif k=='tilt': o.append(pre+f"int {p.get('nom','inclinaison')} = digitalRead({p.get('broche','2')});")
        elif k=='ultrasonic':
            nom=re.sub(r'[^A-Za-z0-9_]','_',str(p.get('nom','distance')))
            o += [pre+f"digitalWrite({p.get('trig','7')}, LOW);",pre+'delayMicroseconds(2);',pre+f"digitalWrite({p.get('trig','7')}, HIGH);",pre+'delayMicroseconds(10);',pre+f"digitalWrite({p.get('trig','7')}, LOW);",pre+f"long duree_{nom}_{id(n)} = pulseIn({p.get('echo','6')}, HIGH, 30000);",pre+f"float {nom} = duree_{nom}_{id(n)} * 0.0343 / 2.0;"]
        elif k=='builtin_led': o.append(pre+f"digitalWrite(LED_BUILTIN, {p.get('etat','HIGH')});")
        elif k=='digital_write': o.append(pre+f"digitalWrite({p.get('broche','13')}, {p.get('etat','HIGH')});")
        elif k=='pwm': o.append(pre+f"analogWrite({p.get('broche','9')}, {p.get('valeur','128')});")
        elif k in ('servo','servo_sg90'):
            pin=str(p.get('broche','9')); angle=str(p.get('angle','90')); name='servo_'+re.sub(r'[^A-Za-z0-9_]','_',pin)
            o.append(pre+f"{name}.write(constrain({angle}, 0, 180));")
        elif k=='active_buzzer': o.append(pre+f"digitalWrite({p.get('broche','8')}, {p.get('etat','HIGH')});")
        elif k=='passive_buzzer': o.append(pre+f"tone({p.get('broche','8')}, {p.get('frequence','1000')}, {p.get('duree','200')});")
        elif k=='relay': o.append(pre+f"digitalWrite({p.get('broche','7')}, {p.get('etat','HIGH')});")
        elif k=='fan_motor': o.append(pre+f"analogWrite({p.get('broche','5')}, constrain({p.get('vitesse','200')},0,255));")
        elif k=='rgb_led':
            o += [pre+f"analogWrite({p.get('r','9')}, constrain({p.get('rouge','0')},0,255));",pre+f"analogWrite({p.get('g','10')}, constrain({p.get('vert','0')},0,255));",pre+f"analogWrite({p.get('b','11')}, constrain({p.get('bleu','255')},0,255));"]
        elif k=='potentiometer': o.append(pre+f"int {p.get('nom','potentiometre')} = analogRead({p.get('broche','A0')});")
        elif k=='led': o.append(pre+f"digitalWrite({p.get('broche','13')}, {p.get('etat','HIGH')});")
        elif k=='rfid':
            o += [pre+'if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {', pre+'  Serial.print("UID: ");', pre+'  for (byte i = 0; i < rfid.uid.size; i++) { if (rfid.uid.uidByte[i] < 0x10) Serial.print("0"); Serial.print(rfid.uid.uidByte[i], HEX); Serial.print(" "); }', pre+'  Serial.println();', pre+'  rfid.PICC_HaltA();', pre+'  rfid.PCD_StopCrypto1();', pre+'}']
        elif k=='rtc_ds1307':
            o += [pre+"Wire.beginTransmission(0x68); Wire.write(0); Wire.endTransmission();",pre+"Wire.requestFrom(0x68, 7);",pre+"if (Wire.available() >= 7) {",pre+"  byte ss=Wire.read(), mm=Wire.read(), hh=Wire.read(), dow=Wire.read(), dd=Wire.read(), mo=Wire.read(), yy=Wire.read();",pre+"  Serial.print(\"RTC \" ); Serial.print(hh, HEX); Serial.print(\":\"); Serial.print(mm, HEX); Serial.print(\":\"); Serial.print(ss, HEX); Serial.print(\"  \" ); Serial.print(dd, HEX); Serial.print(\"/\"); Serial.print(mo, HEX); Serial.print(\"/20\"); Serial.println(yy, HEX);",pre+"}"]
        elif k=='gy521':
            o += [pre+'Wire.beginTransmission(0x68); Wire.write(0x3B); Wire.endTransmission(false); Wire.requestFrom(0x68, 14, true);', pre+'if (Wire.available() >= 14) {', pre+'  int16_t ax=Wire.read()<<8|Wire.read(), ay=Wire.read()<<8|Wire.read(), az=Wire.read()<<8|Wire.read();', pre+'  Wire.read(); Wire.read(); Wire.read(); Wire.read(); Wire.read(); Wire.read();', pre+'  int16_t gx=Wire.read()<<8|Wire.read(), gy=Wire.read()<<8|Wire.read(), gz=Wire.read()<<8|Wire.read();', pre+'  Serial.print("ACC "); Serial.print(ax); Serial.print(","); Serial.print(ay); Serial.print(","); Serial.println(az);', pre+'}']
        elif k=='lcd1602':
            # V8.6 : affichage LCD stable, sans clignotement et sans caractères
            # inattendus liés aux caractères UTF-8 non pris en charge par le LCD1602.
            # On remplace les caractères accentués courants par leur équivalent ASCII
            # et on complète la ligne avec des espaces pour effacer les anciens caractères.
            raw_text=str(p.get('texte','Bonjour !'))
            replacements = str.maketrans({
                'à':'a','â':'a','ä':'a','á':'a','ã':'a','å':'a','æ':'ae',
                'ç':'c','é':'e','è':'e','ê':'e','ë':'e','í':'i','ì':'i','î':'i','ï':'i',
                'ñ':'n','ó':'o','ò':'o','ô':'o','ö':'o','õ':'o','œ':'oe',
                'ú':'u','ù':'u','û':'u','ü':'u','ý':'y','ÿ':'y',
                'À':'A','Â':'A','Ä':'A','Á':'A','Ã':'A','Å':'A','Æ':'AE',
                'Ç':'C','É':'E','È':'E','Ê':'E','Ë':'E','Í':'I','Ì':'I','Î':'I','Ï':'I',
                'Ñ':'N','Ó':'O','Ò':'O','Ô':'O','Ö':'O','Õ':'O','Œ':'OE',
                'Ú':'U','Ù':'U','Û':'U','Ü':'U','Ý':'Y'
            })
            safe_text=raw_text.translate(replacements).encode('ascii','replace').decode('ascii')
            # Évite d'envoyer des chaînes de longueur variable et efface les restes
            # d'un texte précédent sans appeler lcd.clear() à chaque passage.
            safe_text=safe_text.replace('\\','/')
            text=json.dumps(safe_text,ensure_ascii=True)
            col=str(p.get('colonne','0'))
            ligne=str(p.get('ligne','0'))
            pad=f"String(lcd_text_{id(n)}) + String(\"                \").substring(0, max(0, 16 - min(16, String(lcd_text_{id(n)}).length())))"
            # Une variable statique permet de ne réécrire l'écran que lorsque le texte change.
            o += [
                pre+f"static const char* lcd_last_{id(n)} = nullptr;",
                pre+f"const char* lcd_now_{id(n)} = {text};",
                pre+f"if (lcd_last_{id(n)} == nullptr || strcmp(lcd_last_{id(n)}, lcd_now_{id(n)}) != 0) {{",
                pre+f"  lcd.setCursor(constrain({col},0,15), constrain({ligne},0,1));",
                pre+f"  lcd.print(\"                \");",
                pre+f"  lcd.setCursor(constrain({col},0,15), constrain({ligne},0,1));",
                pre+f"  lcd.print(lcd_now_{id(n)});",
                pre+f"  lcd_last_{id(n)} = lcd_now_{id(n)};",
                pre+"}"
            ]
        elif k=='max7219':
            o += [pre+f"max7219Write_{id(n)}(0x01, constrain({p.get('valeur','5')},0,9));"]
        elif k=='sevenseg1':
            o.append(pre+f"afficher7seg1_{id(n)}(constrain({p.get('chiffre','8')},0,9));")
        elif k=='sevenseg4':
            o.append(pre+f"afficher7seg4_{id(n)}({p.get('nombre','1234')});")
        elif k in ('stepper','uln2003_stepper'):
            o.append(pre+f"stepper4_{id(n)}({p.get('pas','512')}, {p.get('vitesse','8')});")
        elif k=='l293d':
            sens=str(p.get('sens','AVANT')).upper(); forward=sens in ('AVANT','FORWARD','1'); stop=sens=='STOP'
            if stop:
                o += [pre+f"digitalWrite({p.get('in1','4')}, LOW);",pre+f"digitalWrite({p.get('in2','5')}, LOW);",pre+f"analogWrite({p.get('enable','6')}, 0);"]
            else:
                o += [pre+f"digitalWrite({p.get('in1','4')}, {'HIGH' if forward else 'LOW'});",pre+f"digitalWrite({p.get('in2','5')}, {'LOW' if forward else 'HIGH'});",pre+f"analogWrite({p.get('enable','6')}, constrain({p.get('vitesse','200')},0,255));"]
        elif k=='serial_write': o.append(pre+f"Serial.println({json.dumps(p.get('message','Bonjour !'),ensure_ascii=False)});")
        elif k=='delay': o.append(pre+f"delay({p.get('millisecondes','500')});")
        elif k=='var_create': o.append(pre+f"int {p.get('nom','valeur')} = {p.get('valeur','0')};")
        elif k=='var_set': o.append(pre+f"{p.get('nom','valeur')} = {p.get('valeur','0')};")
        elif k=='var_get': o.append(pre+f"Serial.println({p.get('nom','valeur')});")
        elif k=='and': o.append(pre+f"bool logique_and_{id(n)} = ({p.get('gauche','true')}) && ({p.get('droite','true')});")
        elif k=='or': o.append(pre+f"bool logique_or_{id(n)} = ({p.get('gauche','false')}) || ({p.get('droite','false')});")
        elif k=='not': o.append(pre+f"bool logique_not_{id(n)} = !({p.get('expression','false')});")
        elif k=='compare': o.append(pre+f"bool comparaison_{id(n)} = ({p.get('gauche','0')} {p.get('operateur','==')} {p.get('droite','0')});")
        elif k=='timer':
            timer_name=re.sub(r'[^A-Za-z0-9_]','_',str(p.get('nom','chronometre'))); o.append(pre+f"unsigned long {timer_name}_{id(n)} = millis();")
        elif k=='serial_read': o.append(pre+f"String message_recu_{id(n)} = Serial.readStringUntil('\\n');")
        elif k=='serial_clear': o.append(pre+'while (Serial.available() > 0) Serial.read();')
        elif k.startswith('info_'): o.append(pre+"// "+str(p.get('description','Composant matériel')).replace('\\n',' '))
        elif k=='custom': o += [pre+line for line in n.code.splitlines()]
        elif k=='if_else':
            cond=str(p.get('expression','') or '').strip() or 'digitalRead(2) == HIGH'
            o.append(pre+f'if ({cond}) {{')
            t_yes=self.next_nodes(n,'oui')
            o += self._v31_follow(t_yes,seen,ind+1,allowed) if t_yes else [pre+'  // (aucun bloc relié à OUI)']
            t_no=self.next_nodes(n,'non')
            if t_no:
                o.append(pre+'} else {'); o += self._v31_follow(t_no,seen,ind+1,allowed)
            o.append(pre+'}')
        elif k in ('if','while'):
            cond=str(p.get('expression','') or '').strip() or 'digitalRead(2) == HIGH'
            o.append(pre+('if' if k=='if' else 'while')+f' ({cond}) {{')
            target=self.next_nodes(n)
            o += self._v31_follow(target,seen,ind+1,allowed) if target else [pre+'  // (aucun bloc à exécuter)']
            o.append(pre+'}')
            return o
        elif k.startswith('info_'): o.append(pre+'// Composant : '+str(getattr(n,'title',k)))
        else: o.append(pre+'delay(1);')
        o += self._v31_follow(self.next_nodes(n),seen,ind,allowed)
        return o
    def _v25_hoist(self,body):
        """Déclare une seule fois (en global) les variables créées dans loop() : plus d'erreur « redéclaration » ni de variable hors de portée dans un SI."""
        pat=re.compile(r'^(\s*)(unsigned long|long|int|float|double|bool|byte|char|String)\s+([A-Za-z_]\w*)\s*=\s*(.+);\s*$')
        decl={}; out=[]
        for line in body:
            m=pat.match(line)
            if m:
                ind,typ,name,val=m.groups(); decl.setdefault(name,typ); line=f'{ind}{name} = {val};'
            out.append(line)
        return out,[f'{t} {n};' for n,t in decl.items()]
    def _repeat_group_for(self, repeat_node):
        if hasattr(self.canvas,'repeat_groups') and repeat_node in self.canvas.repeat_groups:
            return set(self.canvas.repeat_groups.get(repeat_node,set()))
        selected=self.canvas.selected_nodes()
        if repeat_node not in selected:
            return set()
        return {n for n in selected if n is not repeat_node}
    def _block_libraries(self):
        libs=[]
        kinds={n.kind for n in self.canvas.nodes()}
        if 'servo_sg90' in kinds or 'servo' in kinds: libs.append('Servo')
        # LCD1602 parallèle : la bibliothèque LiquidCrystal est vérifiée/prise en charge avant compilation.
        if 'rfid' in kinds: libs.append('MFRC522')
        if 'ir_receiver' in kinds: libs.append('IRremote')
        for n in self.canvas.nodes():
            if n.kind in self.integrated and self.integrated[n.kind].get('library'): libs.append(self.integrated[n.kind]['library'])
        return list(dict.fromkeys(libs))
    def generate(self):
        nodes=self.canvas.nodes()
        # V12 : aucune valeur vide d'un bloc standard ne doit produire un code Arduino invalide.
        for n in nodes:
            n.p=normalized_params(n.kind, n.p)
            n.refresh()
        setup=[]; includes=[]; globals_code=[]
        servo_pins=[]
        for n in nodes:
            p=n.p; k=n.kind
            if k in ('button','digital_read','rotary_encoder','pir','tilt'): setup.append(f"pinMode({p.get('broche',p.get('clk','2'))}, INPUT);")
            if k=='joystick': setup.append(f"pinMode({p.get('bouton','2')}, INPUT_PULLUP);")
            if k in ('digital_write','pwm','active_buzzer','passive_buzzer','relay','fan_motor','led'): setup.append(f"pinMode({p.get('broche','13')}, OUTPUT);")
            if k=='builtin_led': setup.append('pinMode(LED_BUILTIN, OUTPUT);')
            if k=='rgb_led': setup += [f"pinMode({p.get('r','9')}, OUTPUT);",f"pinMode({p.get('g','10')}, OUTPUT);",f"pinMode({p.get('b','11')}, OUTPUT);"]
            if k=='servo_sg90' or k=='servo':
                pin=str(p.get('broche','9'))
                if pin not in servo_pins: servo_pins.append(pin)
            if k=='ultrasonic': setup += [f"pinMode({p.get('trig','7')}, OUTPUT);",f"pinMode({p.get('echo','6')}, INPUT);"]
            if k=='rotary_encoder': setup += [f"pinMode({p.get('clk','2')}, INPUT_PULLUP);",f"pinMode({p.get('dt','3')}, INPUT_PULLUP);",f"pinMode({p.get('sw','4')}, INPUT_PULLUP);"]
            if k=='ir_receiver': setup.append(f"IrReceiver.begin({p.get('broche','2')}, ENABLE_LED_FEEDBACK);")
            if k=='serial_write' or k=='serial_read' or k=='serial_clear' or k in ('rfid','rtc_ds1307','gy521','dht11','var_get'): setup.append('Serial.begin(9600);')
            if k=='dht11':
                setup.append(f"pinMode({p.get('broche','2')}, INPUT_PULLUP);")
                globals_code.append(self._dht_helper(n))
            if k=='rfid': setup += ['SPI.begin();',f"rfid.PCD_Init();"]
            if k in ('rtc_ds1307','gy521'): setup.append('Wire.begin();')
            if k=='gy521': setup += ["Wire.beginTransmission(0x68); Wire.write(0x6B); Wire.write(0); Wire.endTransmission(true);"]
            # LCD1602 : l'objet et l'initialisation sont uniques pour tout le projet,
            # même si plusieurs blocs LCD1602 sont présents dans l'organigramme.
            if k=='lcd1602': pass
            if k=='max7219':
                for pin in (p.get('din','11'),p.get('clk','13'),p.get('cs','10')): setup.append(f"pinMode({pin}, OUTPUT);")
                globals_code.append(f"void max7219Write_{id(n)}(byte reg, byte data) {{ digitalWrite({p.get('cs','10')}, LOW); shiftOut({p.get('din','11')}, {p.get('clk','13')}, MSBFIRST, reg); shiftOut({p.get('din','11')}, {p.get('clk','13')}, MSBFIRST, data); digitalWrite({p.get('cs','10')}, HIGH); }}")
                setup += [f"max7219Write_{id(n)}(0x09, 0x0F);",f"max7219Write_{id(n)}(0x0A, 0x08);",f"max7219Write_{id(n)}(0x0B, 0x07);",f"max7219Write_{id(n)}(0x0C, 0x01);"]
            if k=='sevenseg1':
                pins=[p.get(x) for x in ('a','b','c','d','e','f','g','dp')]
                setup += [f"pinMode({x}, OUTPUT);" for x in pins]
                globals_code.append(self._sevenseg1_helper(n))
            if k=='sevenseg4':
                pins=[p.get(x) for x in ('a','b','c','d','e','f','g','dp','d1','d2','d3','d4')]
                setup += [f"pinMode({x}, OUTPUT);" for x in pins]
                globals_code.append(self._sevenseg4_helper(n))
            if k in ('stepper','uln2003_stepper'):
                pins=[p.get(x) for x in ('in1','in2','in3','in4')]; setup += [f"pinMode({x}, OUTPUT);" for x in pins]; globals_code.append(self._stepper_helper(n))
            if k=='l293d': setup += [f"pinMode({p.get('in1','4')}, OUTPUT);",f"pinMode({p.get('in2','5')}, OUTPUT);",f"pinMode({p.get('enable','6')}, OUTPUT);"]
            if k=='membrane_switch':
                rows=[p.get(f'r{i}') for i in range(1,5)]; cols=[p.get(f'c{i}') for i in range(1,5)]
                setup += [f"pinMode({x}, INPUT_PULLUP);" for x in cols]; setup += [f"pinMode({x}, OUTPUT); digitalWrite({x}, HIGH);" for x in rows]; globals_code.append(self._keypad_helper(n))
        if 'lcd1602' in {n.kind for n in nodes}:
            includes.append('#include <LiquidCrystal.h>')
            includes.append('#include <string.h>')
        for n in nodes:
            if n.kind in self.integrated and self.integrated[n.kind].get('library'):
                lib=self.integrated[n.kind]['library'].strip()
                if lib:
                    header=lib if lib.lower().endswith('.h') else lib+'.h'
                    includes.append(f'#include <{header}>')
        if 'rfid' in {n.kind for n in nodes}: includes.append('#include <SPI.h>\n#include <MFRC522.h>')
        if 'ir_receiver' in {n.kind for n in nodes}: includes.append('#include <IRremote.hpp>')
        if 'servo_sg90' in {n.kind for n in nodes} or 'servo' in {n.kind for n in nodes}: includes.append('#include <Servo.h>')
        kinds={n.kind for n in nodes}
        if any(k in kinds for k in ('rtc_ds1307','gy521')): includes.append('#include <Wire.h>')
        setup=list(dict.fromkeys(setup))
        servo_decls=''.join(f'Servo servo_{re.sub(r"[^A-Za-z0-9_]","_",pin)};\n' for pin in servo_pins)
        for pin in servo_pins: setup.append(f"servo_{re.sub(r'[^A-Za-z0-9_]','_',pin)}.attach({pin});")
        lcd_nodes=[n for n in nodes if n.kind=='lcd1602']
        for n in nodes:
            if n.kind=='rfid': globals_code.append(f"MFRC522 rfid({n.p.get('ss','10')}, {n.p.get('rst','9')});")
        # Une seule déclaration LiquidCrystal, basée sur le premier bloc LCD du projet.
        # Tous les autres blocs réutilisent le même objet 'lcd'.
        if lcd_nodes:
            n=lcd_nodes[0]
            globals_code.append(f"LiquidCrystal lcd({n.p.get('rs','12')}, {n.p.get('e','11')}, {n.p.get('d4','5')}, {n.p.get('d5','4')}, {n.p.get('d6','3')}, {n.p.get('d7','2')});")
            setup.append('lcd.begin(16, 2);')
        body=[]; seen=set()
        self._v31_ctx=[]; self._v31_visited=set(); self._v31_groups={}
        for r in nodes:
            if r.kind=='repeat':
                g=self._repeat_group_for(r)
                if g: self._v31_groups[r]=g
        grouped=set()
        for g in self._v31_groups.values(): grouped.update(g)
        for n in sorted(self.starts(),key=lambda x:(x.y(),x.x())):
            if n in grouped: continue
            body += self.seq(n,seen)
        # V31 : aucun bloc ne doit disparaître (boucles fermées, groupes sans entrée…).
        for _round in range(len(nodes)+1):
            left=[n for n in sorted(nodes,key=lambda x:(x.y(),x.x())) if n not in self._v31_visited]
            if not left: break
            pick=next((n for n in left if n not in grouped),left[0])
            body += self.seq(pick,set())
        if not body: body=['  // Aucun bloc']
        body,_hoisted=self._v25_hoist(body)
        if _hoisted: globals_code.append('// Variables\n'+'\n'.join(_hoisted))
        include_text='\n'.join(dict.fromkeys(includes))
        prefix=(include_text+'\n\n') if include_text else ''
        global_text='\n\n'.join(x for x in [servo_decls]+globals_code if x.strip())
        if global_text: global_text+='\n\n'
        self.code.setPlainText('// Code généré par '+APP+'\n\n'+prefix+global_text+'void setup() {\n'+''.join('  '+x.strip()+'\n' for x in setup)+'}\n\nvoid loop() {\n'+'\n'.join(body)+'\n}\n')
    def _sevenseg1_helper(self,n):
        p=n.p; pins=[p[x] for x in ('a','b','c','d','e','f','g','dp')]; arr=','.join(pins)
        return f"void afficher7seg1_{id(n)}(int v) {{ v=((v%10)+10)%10; const int s[]={{ {arr} }}; const byte d[10]={{0b00111111,0b00000110,0b01011011,0b01001111,0b01100110,0b01101101,0b01111101,0b00000111,0b01111111,0b01101111}}; for(int i=0;i<7;i++) digitalWrite(s[i], (d[v]>>i)&1); }}"
    def _sevenseg4_helper(self,n):
        p=n.p; seg=','.join(p[x] for x in ('a','b','c','d','e','f','g','dp')); digs=','.join(p[x] for x in ('d1','d2','d3','d4'))
        return f"void afficher7seg4_{id(n)}(long num) {{ const int s[]={{ {seg} }}; const int dg[]={{ {digs} }}; const byte d[10]={{0b00111111,0b00000110,0b01011011,0b01001111,0b01100110,0b01101101,0b01111101,0b00000111,0b01111111,0b01101111}}; int val[4]={{(int)((num/1000)%10),(int)((num/100)%10),(int)((num/10)%10),(int)(num%10)}}; for(int pos=0;pos<4;pos++){{ for(int z=0;z<4;z++) digitalWrite(dg[z], LOW); for(int i=0;i<7;i++) digitalWrite(s[i], (d[val[pos]]>>i)&1); digitalWrite(dg[pos], HIGH); delay(2); }} }}"
    def _stepper_helper(self,n):
        p=n.p; pins=','.join(p[x] for x in ('in1','in2','in3','in4'))
        # 28BYJ-48 + ULN2003 : bobines appariées IN1/IN2 et IN3/IN4 -> 1100,0110,0011,1001.
        # Moteur bipolaire 4 fils (pilote L298N...) : 1010,0110,0101,1001.
        SEQ='{1,1,0,0}, {0,1,1,0}, {0,0,1,1}, {1,0,0,1}' if n.kind=='uln2003_stepper' else '{1,0,1,0}, {0,1,1,0}, {0,1,0,1}, {1,0,0,1}'
        return f"void stepper4_{id(n)}(long steps, int delai) {{ const int s[]={{ {pins} }}; const byte seq[4][4]={{ {SEQ} }}; int dir=steps>=0?1:-1; long count=steps>=0?steps:-steps; for(long i=0;i<count;i++){{ int q=(dir>0)?(i%4):(3-(i%4)); for(int j=0;j<4;j++) digitalWrite(s[j],seq[q][j]); delay(max(1,delai)); }} for(int j=0;j<4;j++) digitalWrite(s[j],LOW); }}"
    def _keypad_helper(self,n):
        p=n.p; rows=','.join(p[f'r{i}'] for i in range(1,5)); cols=','.join(p[f'c{i}'] for i in range(1,5))
        return """char lireTouche4x4_%d() { const int r[4]={%s}; const int c[4]={%s}; const char k[4][4]={{'1','2','3','A'},{'4','5','6','B'},{'7','8','9','C'},{'*','0','#','D'}}; for(int i=0;i<4;i++){ for(int z=0;z<4;z++) digitalWrite(r[z],HIGH); digitalWrite(r[i],LOW); for(int j=0;j<4;j++) if(digitalRead(c[j])==LOW){ delay(20); while(digitalRead(c[j])==LOW){}; return k[i][j]; } } return 0; }""" % (id(n), rows, cols)
    def _dht_helper(self,n):
        return (f"bool lireDHT11_{id(n)}(int pin, int &temperature, int &humidite) {{ byte data[5]={{0,0,0,0,0}}; "
                "pinMode(pin,OUTPUT); digitalWrite(pin,LOW); delay(20); digitalWrite(pin,HIGH); delayMicroseconds(30); pinMode(pin,INPUT_PULLUP); "
                "unsigned long t=micros(); while(digitalRead(pin)==HIGH){ if(micros()-t>200) return false; } "
                "t=micros(); while(digitalRead(pin)==LOW){ if(micros()-t>200) return false; } "
                "t=micros(); while(digitalRead(pin)==HIGH){ if(micros()-t>200) return false; } "
                "for(int i=0;i<40;i++){ t=micros(); while(digitalRead(pin)==LOW){ if(micros()-t>200) return false; } "
                "unsigned long start=micros(); while(digitalRead(pin)==HIGH){ if(micros()-start>200) return false; } "
                "data[i/8]<<=1; if(micros()-start>40) data[i/8]|=1; } "
                "if((byte)(data[0]+data[1]+data[2]+data[3])!=data[4]) return false; humidite=data[0]; temperature=data[2]; return true; }")
    def refresh_cli(self):
        cli=self._find_arduino_cli(); self.status('Arduino CLI détecté.' if cli else 'Arduino CLI non détecté — la génération de code reste disponible.')
        self.refresh_ports()
    def _L0_refresh_ports(self):
        cur=self.port.currentData() if self.port.count() else None
        self.port.blockSignals(True); self.port.clear()
        try:
            import serial.tools.list_ports
            for x in serial.tools.list_ports.comports():
                self.port.addItem(f'{x.device} — {x.description}',x.device); self.port.setItemData(self.port.count()-1,f'{x.device} — {x.description}',Qt.ItemDataRole.ToolTipRole)
        except Exception: pass
        for path,label in _v24_removable_drives():
            self.port.addItem(f'Carte SD — {label} ({path})','SD::'+path)
            self.port.setItemData(self.port.count()-1,'Copie le programme sur cette carte SD (fichier .ino, plus .hex si Arduino CLI est installé).',Qt.ItemDataRole.ToolTipRole)
        if self.port.count()==0:self.port.addItem('Aucun port détecté','')
        if cur:
            i=self.port.findData(cur)
            if i>=0: self.port.setCurrentIndex(i)
        self.port.blockSignals(False)
    def _v24_save_split(self):
        try:
            sizes=self.center_split.sizes()
            if len(sizes)==2 and sizes[1]>40:
                self._v18_prefs['code_height']=int(sizes[1]); self.save_settings()
        except Exception: pass
    def _v24_restore_split(self):
        try:
            h=int(self._v18_prefs.get('code_height',0) or 0)
            if h>60:
                tot=sum(self.center_split.sizes()) or (self.center_split.height() or 700)
                self.center_split.setSizes([max(160,tot-h),h])
        except Exception: pass
    def _v24_sd_copy(self,source,drive):
        """Copie le programme sur une carte SD : fichier .ino, et .hex compilé si Arduino CLI est disponible."""
        import tempfile
        if not os.path.isdir(drive):
            msg_warning(self,'Carte SD','La carte SD n’est plus accessible. Réinsérez-la puis rouvrez la liste « Port ».'); return False
        name=re.sub(r'[^A-Za-z0-9_-]+','_',self.project_name.text().strip() or 'MonProjet').strip('_') or 'MonProjet'
        copied=[]
        try:
            target=Path(drive)/(name+'.ino')
            with open(target,'w',encoding='utf-8',newline='\n') as f:
                f.write(source); f.flush()
                try: os.fsync(f.fileno())
                except Exception: pass
            copied.append(target.name)
        except Exception as e:
            msg_warning(self,'Carte SD','Impossible d’écrire sur la carte SD :\n'+str(e)+'\n\nVérifiez que la carte n’est pas protégée en écriture.'); return False
        cli=self._find_arduino_cli(); note=''
        if cli:
            try:
                with tempfile.TemporaryDirectory() as td:
                    sk=Path(td)/name; sk.mkdir(); (sk/(name+'.ino')).write_text(source,encoding='utf-8'); out=Path(td)/'build'
                    r=_run_cli([cli,'compile','--fqbn','arduino:avr:uno','--output-dir',str(out),str(sk)],300)
                    hx=out/(name+'.ino.hex')
                    if r.returncode==0 and hx.is_file():
                        dest=Path(drive)/(name+'.hex'); shutil.copyfile(hx,dest); copied.append(dest.name)
                    else: note='\n\nLe fichier .hex n’a pas pu être créé (erreur de compilation) : seul le fichier .ino a été copié.'
            except Exception as e: note='\n\nLe fichier .hex n’a pas pu être créé : '+str(e)
        else: note='\n\nArduino CLI est introuvable : seul le fichier .ino a été copié (pas de .hex).'
        self.status('Programme copié sur la carte SD '+str(drive)); 
        try: self.add_program_history('Copie sur carte SD',source,str(drive))
        except Exception: pass
        msg_information(self,'Carte SD','Fichier(s) copié(s) sur '+str(drive)+' :\n• '+'\n• '.join(copied)+note+'\n\nRetirez la carte en toute sécurité avant de la débrancher.')
        return True
    def _release_serial_for_upload(self):
        # Le port COM ne peut être ouvert que par un seul programme : on ferme le moniteur avant de téléverser.
        if getattr(self,'serial',None):
            try: self.serial.close()
            except Exception: pass
            self.serial=None
            try: self.connect_btn.setText('Connecter')
            except Exception: pass
            try: self.monitor.appendPlainText('Moniteur série fermé pour le téléversement.')
            except Exception: pass
    def _start_serial_reader(self):
        self._serial_gen=getattr(self,'_serial_gen',0)+1
        try: self.monitor.setMaximumBlockCount(5000)
        except Exception: pass
        gen=self._serial_gen
        QTimer.singleShot(50,lambda: self.read_serial(gen))
    def read_serial(self,gen=None):
        if not self.serial or (gen is not None and gen!=getattr(self,'_serial_gen',0)): return
        try:
            count=0
            while self.serial.in_waiting and count<200:
                line=self.serial.readline().decode(errors='replace').rstrip()
                if line: self.monitor.appendPlainText(line)
                count+=1
        except Exception as e:
            try: self.serial.close()
            except Exception: pass
            self.serial=None
            try: self.connect_btn.setText('Connecter')
            except Exception: pass
            self.monitor.appendPlainText('Connexion série perdue (carte débranchée ?) : '+str(e)); return
        QTimer.singleShot(80,lambda: self.read_serial(gen))
    def send_serial(self):
        if self.serial:
            try:self.serial.write((self.serial_input.text()+'\n').encode()); self.serial_input.clear()
            except Exception as e:self.monitor.appendPlainText('Erreur : '+str(e))
    def _L0_find_arduino_cli(self):
        # Cherche Arduino CLI dans le PATH puis à côté de UNO Studio.
        local=Path(os.environ.get('LOCALAPPDATA','')); pf=Path(os.environ.get('PROGRAMFILES',''))
        candidates = [
            shutil.which('arduino-cli'),
            str(BASE / 'arduino-cli.exe'),
            str(BASE / 'arduino-cli'),
            str(V23_CLI_DIR / 'arduino-cli.exe'),
            str(V23_CLI_DIR / 'arduino-cli'),
            str(local / 'Programs' / 'Arduino IDE' / 'resources' / 'app' / 'lib' / 'backend' / 'resources' / 'arduino-cli.exe'),
            str(pf / 'Arduino IDE' / 'resources' / 'app' / 'lib' / 'backend' / 'resources' / 'arduino-cli.exe'),
        ]
        for candidate in candidates:
            if candidate and Path(candidate).is_file():
                return candidate
        return None
    def _sketch_name(self):
        # Arduino CLI exige que le dossier du sketch et le fichier .ino
        # principal portent le même nom. On utilise un nom Windows sûr.
        raw = (self.project_name.text().strip() or 'MonProjet')
        name = re.sub(r'[^A-Za-z0-9_-]+', '_', raw, flags=re.UNICODE).strip('_')
        return name or 'MonProjet'
    def _prepare_temp_sketch(self, td):
        sketch_name = self._sketch_name()
        sketch_dir = Path(td) / sketch_name
        sketch_dir.mkdir(parents=True, exist_ok=True)
        ino = sketch_dir / f'{sketch_name}.ino'
        ino.write_text(self.code.toPlainText(), encoding='utf-8')
        return sketch_dir, ino
    def _ensure_libraries(self, cli):
        libs=self._block_libraries()
        if not libs: return True
        self.monitor.appendPlainText('Vérification des bibliothèques : '+', '.join(libs))
        for lib in libs:
            try:
                r=subprocess.run([cli,'lib','install',lib],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
            except Exception as e:
                msg_warning(self,'Bibliothèque Arduino',f'Impossible d’installer « {lib} ».\n\n{e}')
                return False
            out=self._clean_cli_output((r.stdout+'\n'+r.stderr).strip())
            if out: self.monitor.appendPlainText(out)
            if r.returncode!=0:
                msg_warning(self,'Bibliothèque Arduino manquante',f'Arduino CLI n’a pas réussi à installer « {lib} ».\n\n'+(out[-5000:] or 'Erreur inconnue.'))
                return False
        self.status('Bibliothèques nécessaires disponibles.')
        return True
    def _clean_cli_output(self, text):
        # Arduino CLI peut renvoyer des codes ANSI (\x1b[...m) qui apparaissaient
        # comme du texte bizarre dans les boîtes de dialogue Windows.
        return re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', text or '')
    def _run_source(self, source, upload=False, title='PERSO'):
        """Compile/téléverse un code Arduino fourni directement par l'utilisateur."""
        cli=self._find_arduino_cli()
        if not cli:
            cli=_v23_cli_missing_dialog(self)
            if not cli: return False
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            sketch_name=re.sub(r'[^A-Za-z0-9_-]+','_',self.project_name.text().strip() or 'MonProjet').strip('_') or 'MonProjet'
            sketch_dir=Path(td)/sketch_name; sketch_dir.mkdir(parents=True,exist_ok=True)
            ino=sketch_dir/f'{sketch_name}.ino'; ino.write_text(source,encoding='utf-8')
            cmd=[cli,'compile']
            if upload:
                dev=self.port.currentData()
                if isinstance(dev,str) and dev.startswith('SD::'):
                    return self._v24_sd_copy(source,dev[4:])
                if not dev:
                    msg_warning(self,'PERSO','Aucun port COM sélectionné.'); return False
                cmd += ['--upload']
                self._release_serial_for_upload()
            cmd += ['--fqbn','arduino:avr:uno']
            if upload: cmd += ['-p',str(self.port.currentData())]
            cmd += [str(sketch_dir)]
            r=_run_cli(cmd)
            out=self._clean_cli_output((r.stdout+'\n'+r.stderr).strip())
            self.monitor.appendPlainText(out or ('Téléversement terminé.' if upload else 'Compilation terminée.'))
            if r.returncode==0:
                self.status(('Code PERSO téléversé sur ' if upload else 'Code PERSO compilé sur ') + (str(self.port.currentData()) if upload else 'UNO R3') + '.')
                self.add_program_history('Téléversement réussi' if upload else 'Compilation réussie', source, str(self.port.currentData()) if upload else '')
                msg_information(self,title,('Code téléversé avec succès !' if upload else 'Compilation réussie !'))
                return True
            msg_warning(self,title+(' — téléversement échoué' if upload else ' — compilation échouée'),out[-6000:] or 'Erreur inconnue.')
            return False
    def _L0_compile(self):
        self.generate()
        cli = self._find_arduino_cli()
        if not cli:
            cli=_v23_cli_missing_dialog(self)
            if not cli: return
        if not self._ensure_libraries(cli):
            return
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            sketch_dir, _ = self._prepare_temp_sketch(td)
            r = _run_cli([cli, 'compile', '--fqbn', 'arduino:avr:uno', str(sketch_dir)])
            out = self._clean_cli_output(r.stdout + '\n' + r.stderr).strip()
            self.monitor.appendPlainText(out or 'Compilation terminée.')
            if r.returncode == 0:
                self.status('Compilation Arduino réussie.')
                self.add_program_history('Compilation réussie', self.code.toPlainText(), '')
                box=QDialog(self); box.setWindowTitle('Compilation'); box.setModal(True); box.setStyleSheet(_dialog_style()); box.resize(480,180)
                bl=QVBoxLayout(box); bl.setContentsMargins(20,18,20,16); bl.setSpacing(14); bl.addWidget(QLabel('Compilation Arduino réussie !'))
                br=QHBoxLayout(); br.addStretch(); stay=QPushButton('Fermer'); upb=QPushButton('Téléverser'); upb.setObjectName('primary'); br.addWidget(stay); br.addWidget(upb); bl.addLayout(br)
                stay.clicked.connect(box.reject); upb.clicked.connect(box.accept); box.exec()
                if box.result()==QDialog.DialogCode.Accepted: self.upload()
            else:
                msg_warning(self, 'Compilation échouée', out[-6000:] or 'Erreur inconnue.')
    def upload(self):
        self.generate()
        dev = self.port.currentData()
        if isinstance(dev,str) and dev.startswith('SD::'):
            self._v24_sd_copy(self.code.toPlainText(),dev[4:]); return
        cli = self._find_arduino_cli()
        if not cli:
            cli=_v23_cli_missing_dialog(self)
            if not cli: return
        if not dev:
            msg_warning(self, 'Téléversement', 'Aucun port COM sélectionné.')
            return
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            sketch_dir, _ = self._prepare_temp_sketch(td)
            # Compile et téléverse dans la même opération afin de conserver
            # les artefacts de compilation dans le même dossier temporaire.
            self._release_serial_for_upload()
            r = _run_cli([cli, 'compile', '--upload', '--fqbn', 'arduino:avr:uno',
                          '-p', str(dev), str(sketch_dir)])
            out = self._clean_cli_output(r.stdout + '\n' + r.stderr).strip()
            self.monitor.appendPlainText(out or 'Téléversement terminé.')
            if r.returncode == 0:
                self.status('Téléversement réussi sur ' + str(dev) + '.')
                self.add_program_history('Téléversement réussi', self.code.toPlainText(), str(dev))
                msg_information(self, 'Téléversement', 'Programme téléversé avec succès sur ' + str(dev) + ' !')
            else:
                msg_warning(self, 'Téléversement échoué', out[-6000:] or 'Erreur inconnue.')
    def load_custom(self):
        try:return json.loads(CUSTOM_FILE.read_text(encoding='utf-8'))
        except Exception:return []
    def save_custom(self): CUSTOM_FILE.write_text(json.dumps(self.custom,ensure_ascii=False,indent=2),encoding='utf-8')
    # ---- couche MainV18
    def _L1_init__(self):
        self._v18_prefs={'appearance':'Sombre','accent':'#2563eb','open_last_project':False,'confirm_delete':True,'tips':True}
        self._L0_init__(); self._v18_prefs.update(self.load_settings()); self.apply_v18_theme(); self._update_v18_state()
    def load_settings(self):
        try:d=json.loads(SETTINGS_FILE.read_text(encoding='utf-8')); d=d if isinstance(d,dict) else {}
        except Exception:d={}
        d.setdefault('history_retention','30 jours'); d.setdefault('appearance','Sombre'); d.setdefault('accent','#2563eb'); d.setdefault('open_last_project',False); d.setdefault('confirm_delete',True); d.setdefault('tips',True); return d
    def save_settings(self):SETTINGS_FILE.write_text(json.dumps(self._v18_prefs,ensure_ascii=False,indent=2),encoding='utf-8')
    def _L1_build(self):
        self._L0_build(); sb=self.statusBar()
        if not hasattr(self,'v18_project_state'):
            self.v18_project_state=QLabel('Projet : Mon projet'); self.v18_project_state.setStyleSheet('color:#94a3b8;padding:0 8px;'); sb.addPermanentWidget(self.v18_project_state)
            self.v18_ai_state=QLabel('IA : —'); self.v18_ai_state.setStyleSheet('color:#94a3b8;padding:0 8px;'); sb.addPermanentWidget(self.v18_ai_state)
            self.v18_settings_btn=QPushButton('⚙ Paramètres'); self.v18_settings_btn.setFixedHeight(26); self.v18_settings_btn.clicked.connect(self.open_v18_settings); sb.addPermanentWidget(self.v18_settings_btn); self.project_name.textChanged.connect(self._update_v18_state)
    def _update_v18_state(self,*_):
        if hasattr(self,'v18_project_state'):self.v18_project_state.setText('Projet : '+self.project_name.text().strip()+(self._v25_saved_text() if hasattr(self,'_v25_timer') else ''))
        if hasattr(self,'v18_ai_state') and hasattr(self,'ai_panel'):self.v18_ai_state.setText('IA : '+(self.ai_panel.display_name(self.ai_panel.current) if self.ai_panel.current else '—'))
    def _L1_status(self,s):self._update_v18_state(); return self._L0_status(s)
    # ---- couche MainV19
    def _L2_init__(self):
        self._v19_loading_last=False
        self._L1_init__()
        self.apply_v18_theme();self.refresh_v19_ui();self._load_last_project_if_requested()
    def _L2_build(self):self._L1_build();self.refresh_v19_ui()
    def _load_last_project_if_requested(self):
        if self._v19_loading_last or not self._v18_prefs.get('open_last_project',False):return
        self._v19_loading_last=True
        try:
            idx=self.load_project_index()
            if idx:
                path=idx[0].get('path','')
                if path and Path(path).is_file():
                    try:self.restore(json.loads(Path(path).read_text(encoding='utf-8')))
                    except Exception:pass
        finally:self._v19_loading_last=False
    def open_data_folder_v19(self):
        try:
            DATA_DIR.mkdir(parents=True,exist_ok=True)
            if os.name=='nt':subprocess.Popen(['explorer',str(DATA_DIR)])
        except Exception:pass
    def _L2_guide_locate(self,target):
        if target=='ai_discussions':self.show_right_page(True);self._guide_ensure_right();self.ai_panel.open_history();return
        if target=='ai_settings':self.show_right_page(True);self._guide_ensure_right();self.ai_panel.open_settings();return
        if target=='app_settings':self.open_v18_settings();return
        return self._L0_guide_locate(target)
    # ---- couche MainV19Complete
    def _L3_init__(self):
        self._v19_complete_loading_last=False
        self._L2_init__()
        self._ensure_complete_prefs()
        self.apply_v18_theme()
        self.refresh_v19_ui()
        self._install_complete_status()
        self._load_last_project_complete()
    def _ensure_complete_prefs(self):
        defaults={'appearance':'Sombre','accent':'#2563eb','open_last_project':False,'confirm_delete':True,'tips':True,'show_grid':True}
        changed=False
        for k,v in defaults.items():
            if k not in self._v18_prefs:self._v18_prefs[k]=v;changed=True
        if changed:self.save_settings()
    def build(self):
        self._L2_build();self._install_complete_status();self._apply_editor_prefs()
    def _install_complete_status(self):
        if hasattr(self,'v19_activity'):return
        sb=self.statusBar();self.v19_activity=QLabel('Prêt.');self.v19_activity.setStyleSheet('color:#94a3b8;padding:0 10px;');sb.addWidget(self.v19_activity,1)
    def status(self,s):
        out=self._L1_status(s)
        try:
            if hasattr(self,'v19_activity'):
                self.v19_activity.setText(str(s));light=self._effective_appearance()=='Clair';self.v19_activity.setStyleSheet(('color:#475569;' if light else 'color:#94a3b8;')+'padding:0 10px;')
        except Exception:pass
        return out
    def _effective_appearance(self):
        mode=self._v18_prefs.get('appearance','Sombre')
        if mode=='Système':
            try:return 'Clair' if QApplication.instance().styleHints().colorScheme()==Qt.ColorScheme.Light else 'Sombre'
            except Exception:return 'Sombre'
        return mode
    def _apply_editor_prefs(self):
        if hasattr(self,'canvas'):
            self.canvas.show_grid=bool(self._v18_prefs.get('show_grid',True));self.canvas.update()
    def refresh_v19_ui(self):
        try:
            if hasattr(self,'ai_panel'):
                self.ai_panel._apply_v19_scrollbars_complete();self.ai_panel._update_v19_complete_status();self.ai_panel._update_setup_actions()
        except Exception:pass
        self._apply_editor_prefs()
    def _load_last_project_complete(self):
        if self._v19_complete_loading_last or not self._v18_prefs.get('open_last_project',False):return
        self._v19_complete_loading_last=True
        try:
            idx=self.load_project_index()
            if idx:
                path=idx[0].get('path','')
                if path and Path(path).is_file():
                    try:self.restore(json.loads(Path(path).read_text(encoding='utf-8')))
                    except Exception:pass
        finally:self._v19_complete_loading_last=False
    def guide_locate(self,target):
        if target=='ai_discussions':self.show_right_page(True);self._guide_ensure_right();self.ai_panel.open_history();return
        if target=='ai_settings':self.show_right_page(True);self._guide_ensure_right();self.ai_panel.open_settings();return
        if target=='app_settings':self.open_v18_settings();return
        return self._L2_guide_locate(target)
    # ---- couche MainV19_2
    def _L4_init__(self):
        self._L3_init__()
        try:self.setWindowTitle(APP)
        except Exception:pass
    def duplicate_selected(self):
        nodes=[n for n in self.canvas.scene.selectedItems() if isinstance(n,Node)]
        if len(nodes)<=1:
            return self._L0_duplicate_selected()
        node_set=set(nodes);mapping={}
        for n in nodes:
            mapping[n]=self.canvas.add_node(n.title,n.kind,n.cat,dict(n.p),n.code,pos=(n.x()+35,n.y()+35),color=n.custom_color)
        for w in list(self.canvas.wires):
            a=getattr(w.a,'node',None);b=getattr(w.b,'node',None)
            if a in node_set and b in node_set:
                try:self.canvas.connect(mapping[a],mapping[b],getattr(w.a,'branch',None))
                except Exception:pass
        try:
            for old_repeat,group in list(self.canvas.repeat_groups.items()):
                if old_repeat in mapping:
                    new_members={mapping[g] for g in group if g in mapping}
                    if new_members:self.canvas.repeat_groups[mapping[old_repeat]]=new_members
        except Exception:pass
        self.canvas.scene.clearSelection()
        for new in mapping.values():new.setSelected(True)
        first=next(iter(mapping.values()));self.selected=first;self.canvas.update_selection_frame();self.show_properties(first);self.generate();self.save_history();self.status(f'{len(nodes)} blocs dupliqués avec leurs liaisons internes.')
    # ---- couche MainV19_4
    def _L5_init__(self):
        self._L4_init__()
        try: self.setWindowTitle(APP)
        except Exception: pass
    # ---- couche MainV19_5
    def _L6_init__(self):
        self._L5_init__()
        try:
            self.setWindowTitle(APP)
        except Exception:
            pass
    # ---- couche MainV19_6
    def _L7_init__(self):
        self._L6_init__()
        try:
            self.setWindowTitle(APP)
        except Exception:
            pass
    # ---- couche MainV19_7
    def _L8_init__(self):
        self._L7_init__()
        try:
            self.setWindowTitle(APP)
        except Exception:
            pass
        QTimer.singleShot(160, self._v197_startup_status)
    def _v197_startup_status(self):
        steps = []
        try:
            cli = self._find_arduino_cli()
            steps.append('Arduino CLI : détecté.' if cli else 'Arduino CLI : non détecté — génération de code disponible.')
        except Exception:
            steps.append('Arduino CLI : vérification impossible.')
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            steps.append('Données locales : dossier donnees prêt.')
        except Exception:
            steps.append('Données locales : vérification impossible.')
        try:
            valid = self.ai_panel.valid_names() if hasattr(self, 'ai_panel') else []
            steps.append(f'Assistant IA : {len(valid)} profil(s) fonctionnel(s).')
        except Exception:
            steps.append('Assistant IA : état vérifié.')
        steps.extend(['Organigramme : prêt.', 'Moniteur série : prêt.', APP+' : prêt.'])
        def show_step(index=0):
            if index >= len(steps):
                return
            self.status(steps[index])
            QTimer.singleShot(800, lambda i=index + 1: show_step(i))
        show_step()
    # ---- couche MainV19_8
    def _L9_init__(self):
        # Update the splash before the heavy UI is constructed.
        try:
            if getattr(self.__class__, '_v198_splash', None):
                self.__class__._v198_splash.set_status(25, 'Chargement des données locales...', 'Préparation du dossier donnees')
        except Exception:
            pass
        self._L8_init__()
        try:
            self.setWindowTitle(APP)
        except Exception:
            pass
        try:
            splash = getattr(self.__class__, '_v198_splash', None)
            if splash:
                splash.set_status(100, APP+' est prêt.', 'Initialisation terminée')
                QApplication.processEvents()
                splash.close()
                splash.deleteLater()
                self.__class__._v198_splash = None
        except Exception:
            pass
    # ---- couche MainV20_2
    def _L10_init__(self):
        self._L9_init__()
        try:
            self.setWindowTitle(APP)
        except Exception:
            pass
        self._v202_position_right_toggle()
        QTimer.singleShot(0, self._v202_position_right_toggle)
    def _v202_position_right_toggle(self):
        try:
            if not hasattr(self, 'right_floating_btn') or not hasattr(self, 'right_panel'):
                return
            # A small tab protrudes from the left edge of the right pane,
            # matching the library-side toggle style without consuming layout width.
            geo = self.right_panel.geometry()
            x = max(0, geo.left() - 15)
            y = 104
            self.right_floating_btn.setFixedSize(38, 34)
            self.right_floating_btn.setText('◧')
            self.right_floating_btn.setToolTip('Afficher / masquer le volet droit')
            self.right_floating_btn.setStyleSheet(
                "QPushButton{background:#162238;border:1px solid #334155;"
                "border-radius:7px;color:#e2e8f0;font-size:13pt;font-weight:700;}"
                "QPushButton:hover{background:#203555;color:white;border-color:#60a5fa;}"
                "QPushButton:pressed{background:#1d4ed8;color:white;}"
            )
            self.right_floating_btn.setGeometry(x, y, 38, 34)
            self.right_floating_btn.raise_()
        except Exception:
            pass
    def _L10_resizeEvent(self, event):
        self._L0_resizeEvent(event)
        QTimer.singleShot(0, self._v202_position_right_toggle)
    def _L10_toggle_right_panel(self):
        self._L0_toggle_right_panel()
        QTimer.singleShot(0, self._v202_position_right_toggle)
    # ---- couche V20_3Main
    _v198_splash=None
    def _L11_init__(self):
        _v203_install_error_logging(); self._L10_init__()
        try:self.setWindowTitle(APP)
        except Exception:pass
        self._v203_apply_theme(); self._v203_position_right_tab(); QTimer.singleShot(0,self._v203_position_right_tab); QTimer.singleShot(140,self._v203_startup_status)
    def _v203_style_main_widgets(self, light):
        try:
            text = '#111827' if light else '#e5e7eb'
            bg = '#f4f7fb' if light else '#070d18'
            border = '#cbd5e1' if light else '#26364d'
            std_bg = '#ffffff' if light else '#111a2b'
            hover = '#eff6ff' if light else '#1a2940'
            # Top navigation has a local stylesheet in the legacy base, so make it theme-aware explicitly.
            top_candidates=[]
            if hasattr(self,'centralWidget') and self.centralWidget():
                top_candidates=[w for w in self.centralWidget().findChildren(QWidget) if w.minimumHeight()==72 and w.maximumHeight()==72]
            if top_candidates:
                top=top_candidates[0]
                top.setStyleSheet(f'background:{"#ffffff" if light else "#090f1b"};border-bottom:1px solid {border};')
                for b in top.findChildren(QPushButton):
                    txt=b.text()
                    if b is getattr(self,'compile_btn',None):
                        b.setStyleSheet('QPushButton{background:#2563eb;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#1d4ed8;}')
                    elif b is getattr(self,'perso_btn',None):
                        b.setStyleSheet('QPushButton{background:#7c3aed;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#6d28d9;}')
                    elif b is getattr(self,'upload_btn',None):
                        b.setStyleSheet('QPushButton{background:#16a34a;color:white;border:0;font-weight:bold;} QPushButton:hover{background:#15803d;}')
                    elif 'Déconnecté' in txt or 'Connecté' in txt:
                        b.setStyleSheet(f'QPushButton{{background:{std_bg};color:{text};border:1px solid {border};border-radius:6px;padding:6px 10px;}} QPushButton:hover{{background:{hover};}}')
                    else:
                        b.setStyleSheet(f'QPushButton{{background:transparent;border:0;border-radius:6px;color:{text};font-size:9pt;}} QPushButton:hover{{background:{hover};color:{text};}}')
                for lab in top.findChildren(QLabel):
                    lab.setStyleSheet(f'color:{"#64748b" if light else "#94a3b8"};')
            # Standard controls outside the AI pane should follow the chosen theme too.
            ai = getattr(self,'ai_panel',None)
            cw=self.centralWidget() if hasattr(self,'centralWidget') else None
            if cw:
                for b in cw.findChildren(QPushButton):
                    if ai is not None and ai.isAncestorOf(b):
                        continue
                    if b in (getattr(self,'compile_btn',None),getattr(self,'perso_btn',None),getattr(self,'upload_btn',None)):
                        continue
                    if b is getattr(self,'right_floating_btn',None) or b is getattr(self,'library_floating_btn',None):
                        continue
                    if b.objectName()=='deleteTool':
                        b.setStyleSheet('QPushButton{background:#b91c1c;color:white;border:1px solid #ef4444;border-radius:6px;padding:6px 10px;}')
                    else:
                        b.setStyleSheet(f'QPushButton{{background:{std_bg};color:{text};border:1px solid {border};border-radius:6px;padding:6px 10px;}} QPushButton:hover{{background:{hover};color:{text};border-color:{"#2563eb" if light else "#3b82f6"};}}')
                for lab in cw.findChildren(QLabel):
                    if ai is not None and ai.isAncestorOf(lab):
                        continue
                    lab.setStyleSheet((lab.styleSheet() if not light else '') + f';color:{text};')
                for w in (getattr(self,'left_panel',None),getattr(self,'right_panel',None)):
                    if w is not None:
                        w.setStyleSheet(f'background:{bg};')
            if hasattr(self,'v19_activity'):
                self.v19_activity.setStyleSheet(f'color:{"#475569" if light else "#94a3b8"};padding:0 10px;')
        except Exception:
            pass
    def _v203_effective_light(self):
        try:
            mode=self._v18_prefs.get('appearance','Sombre')
            if mode=='Clair':return True
            if mode=='Système':return QApplication.instance().styleHints().colorScheme()==Qt.ColorScheme.Light
        except Exception:pass
        return False
    def _v203_apply_theme(self):
        app=QApplication.instance()
        if app is None:return
        light=self._v203_effective_light(); accent=self._v18_prefs.get('accent','#2563eb') or '#2563eb'
        pal=app.palette(); bg,base,alt,text,but,buttxt=(('#f4f7fb','#ffffff','#eef2f7','#111827','#ffffff','#111827') if light else ('#070d18','#0b1220','#0f172a','#e5e7eb','#111a2b','#dbe4ef'))
        pal.setColor(QPalette.ColorRole.Window,QColor(bg));pal.setColor(QPalette.ColorRole.Base,QColor(base));pal.setColor(QPalette.ColorRole.AlternateBase,QColor(alt));pal.setColor(QPalette.ColorRole.Text,QColor(text));pal.setColor(QPalette.ColorRole.WindowText,QColor(text));pal.setColor(QPalette.ColorRole.Button,QColor(but));pal.setColor(QPalette.ColorRole.ButtonText,QColor(buttxt));pal.setColor(QPalette.ColorRole.Highlight,QColor(accent));pal.setColor(QPalette.ColorRole.HighlightedText,QColor('#ffffff'));app.setPalette(pal)
        border='#cbd5e1' if light else '#26364d'; hover='#eff6ff' if light else '#1a2940'; sub='#475569' if light else '#94a3b8'
        marker='/* UNO_V20_3_THEME */'; old=app.styleSheet() or ''
        if marker in old:old=old.split(marker)[0]
        css=f"""{marker}
        QMainWindow{{background:{bg};color:{text};}} QWidget{{color:{text};}}
        QSplitter::handle{{background:{'#cbd5e1' if light else '#172235'};}}
        QStatusBar{{background:{'#e9eef5' if light else '#080f1c'};color:{sub};border-top:1px solid {border};}}
        QLineEdit,QComboBox,QPlainTextEdit,QTextEdit,QTextBrowser,QListWidget{{background:{base};color:{text};border:1px solid {border};}}
        QComboBox QAbstractItemView{{background:{base};color:{text};selection-background-color:{accent};selection-color:white;}}
        QPushButton{{background:{but};color:{buttxt};border:1px solid {border};border-radius:6px;padding:6px 10px;}}
        QPushButton:hover{{background:{hover};color:{text};border-color:{accent};}}
        QPushButton#deleteTool{{background:#b91c1c;color:white;border-color:#ef4444;}} QPushButton#primary{{background:{accent};color:white;border-color:{accent};}}
        QToolTip{{background:{'#ffffff' if light else '#111827'};color:{'#111827' if light else '#f8fafc'};border:1px solid {'#94a3b8' if light else '#334155'};}}
        QScrollBar:vertical,QScrollBar:horizontal{{background:{'#e9eef5' if light else '#0b1220'};}} QScrollBar::handle{{background:{'#94a3b8' if light else '#334155'};border-radius:5px;}}
        QScrollBar::add-line,QScrollBar::sub-line{{background:{'#dbe3ec' if light else '#111a2b'};border:none;}}
        QScrollBar::up-arrow:vertical,QScrollBar::down-arrow:vertical{{background:transparent;width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;}}
        QScrollBar::up-arrow:vertical{{border-bottom:7px solid {'#334155' if light else '#cbd5e1'};}} QScrollBar::down-arrow:vertical{{border-top:7px solid {'#334155' if light else '#cbd5e1'};}}
        QScrollBar::left-arrow:horizontal,QScrollBar::right-arrow:horizontal{{background:transparent;width:0;height:0;border-top:4px solid transparent;border-bottom:4px solid transparent;}}
        QScrollBar::left-arrow:horizontal{{border-right:7px solid {'#334155' if light else '#cbd5e1'};}} QScrollBar::right-arrow:horizontal{{border-left:7px solid {'#334155' if light else '#cbd5e1'};}}
        """
        app.setStyleSheet(old+'\n'+css+'\n'+_v24_scroll_css(light))
        try:
            if hasattr(self,'canvas'):self.canvas.setBackgroundBrush(QColor('#f7f9fc' if light else '#080f1c'));self.canvas.update()
            if hasattr(self,'code'):self.code.setStyleSheet('QPlainTextEdit{font-family:Consolas;font-size:10pt;background:#ffffff;color:#1f2937;border:1px solid #cbd5e1;border-radius:4px;}' if light else 'QPlainTextEdit{font-family:Consolas;font-size:10pt;background:#050b14;color:#dbeafe;border:1px solid #1e293b;border-radius:4px;}')
            if hasattr(self,'monitor'):self.monitor.setStyleSheet('QPlainTextEdit{font-family:Consolas;background:#ffffff;color:#166534;border:1px solid #cbd5e1;}' if light else 'QPlainTextEdit{font-family:Consolas;background:#050b14;color:#4ade80;border:1px solid #1e293b;}')
            if hasattr(self,'right_panel'):self.right_panel.setStyleSheet('background:#f4f7fb;' if light else 'background:#070d18;')
            if hasattr(self,'ai_panel'):
                self.ai_panel._v197_apply_triangles();self.ai_panel._v197_layout_empty_card();self.ai_panel.update_context()
                for w in self.ai_panel.findChildren(QFrame):
                    pass
                for w in self.ai_panel.findChildren(AIMessageWidget):w.apply_theme()
        except Exception:pass
        self._v203_style_main_widgets(light)
        try:self._update_v18_state()
        except Exception:pass
    def _L11_resizeEvent(self,event):self._L10_resizeEvent(event);QTimer.singleShot(0,self._v203_position_right_tab)
    def _L11_toggle_right_panel(self):self._L10_toggle_right_panel();QTimer.singleShot(0,self._v203_position_right_tab)
    def _v203_startup_status(self):
        steps=[]
        steps.append(APP+' : démarrage terminé.')
        try:steps.append('Arduino CLI : détecté.' if self._find_arduino_cli() else 'Arduino CLI : non détecté — génération de code disponible.')
        except Exception:steps.append('Arduino CLI : vérification impossible.')
        try:DATA_DIR.mkdir(parents=True,exist_ok=True);steps.append('Données locales : dossier donnees prêt.')
        except Exception:steps.append('Données locales : vérification impossible.')
        try:steps.append(f'Assistant IA : {len(self.ai_panel.valid_names())} profil(s) fonctionnel(s).')
        except Exception:steps.append('Assistant IA : état vérifié.')
        try:
            import serial.tools.list_ports
            steps.append(f'Ports : {len(list(serial.tools.list_ports.comports()))} port(s) détecté(s).')
        except Exception:steps.append('Ports : vérification indisponible.')
        steps.extend(['Organigramme : prêt.','Moniteur série : prêt.'])
        def show(i=0):
            if i>=len(steps):return
            self.status(steps[i]);QTimer.singleShot(650,lambda j=i+1:show(j))
        show()
    # ---- couche MainV21
    def _L12_init__(self):
        self._L11_init__()
        try: self.setWindowTitle(APP)
        except Exception: pass
        try:
            self._v18_prefs.setdefault('voice_speed', 1.0); self._v18_prefs.setdefault('voice_input', True); self._v18_prefs.setdefault('read_responses', True); self._v18_prefs.setdefault('auto_read', False)
        except Exception: pass
        self._v21_bind_splitter(); self._v21_apply_theme(); self._v21_position_right_tab(); QTimer.singleShot(0, self._v21_position_right_tab); QTimer.singleShot(120, self._v21_position_right_tab); QTimer.singleShot(220, self._v21_startup_status)
    def _v21_bind_splitter(self):
        try:
            if hasattr(self, 'main_split'): self.main_split.splitterMoved.connect(lambda *_: (self._v21_position_right_tab(), self._v21_reflow_ai()))
        except Exception: pass
    def _v21_reflow_ai(self):
        try:
            if hasattr(self, 'ai_panel'): self.ai_panel._v21_reflow()
        except Exception: pass
    def _v21_effective_light(self):
        try:
            mode = self._v18_prefs.get('appearance','Sombre');
            if mode == 'Clair': return True
            if mode == 'Système': return QApplication.instance().styleHints().colorScheme() == Qt.ColorScheme.Light
        except Exception: pass
        return False
    def _L12_resizeEvent(self,event):
        self._L11_resizeEvent(event); QTimer.singleShot(0,self._v21_position_right_tab); QTimer.singleShot(0,self._v21_reflow_ai)
    def showEvent(self,event):
        super().showEvent(event); QTimer.singleShot(0,self._v21_position_right_tab)
    def toggle_right_panel(self):
        self._L11_toggle_right_panel(); QTimer.singleShot(0,self._v21_position_right_tab)
    def open_v21_error_log(self): ErrorLogDialog(self).exec()
    def open_v20_3_error_log(self): self.open_v21_error_log()
    def _restart_application(self):
        try: subprocess.Popen([sys.executable,*sys.argv], cwd=str(BASE), creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)); QApplication.instance().quit()
        except Exception as e: _v21_log('Redémarrage impossible : ' + str(e)); msg_warning(self,'Redémarrage','Impossible de redémarrer automatiquement.\n\n' + str(e))
    # ---- couche MainV21_1
    def _L13_init__(self):
        self._L12_init__(); self.setWindowTitle(APP); self._v211_add_toolbar_panel_button(); self._v211_apply_full_theme(); QTimer.singleShot(0,self._v211_add_toolbar_panel_button); QTimer.singleShot(120,self._v211_apply_full_theme)
    def _v211_add_toolbar_panel_button(self):
        try:
            if hasattr(self,'right_toolbar_btn') and self.right_toolbar_btn is not None:return
            target=next((b for b in self.findChildren(QPushButton) if 'Adapter' in b.text()),None)
            if target is None:return
            layout=target.parentWidget().layout();
            if layout is None:return
            b=QPushButton('◧',target.parentWidget()); b.setFixedSize(max(34,target.height()),target.height()); b.setToolTip('Afficher / masquer le volet droit'); b.clicked.connect(self.toggle_right_panel); layout.insertWidget(layout.indexOf(target)+1,b); self.right_toolbar_btn=b
            if hasattr(self,'right_floating_btn'): self.right_floating_btn.hide()
        except Exception as e:_v21_log('Bouton volet V21.1 : '+repr(e))
    def _v21_position_right_tab(self):
        try:
            if hasattr(self,'right_floating_btn'): self.right_floating_btn.hide()
        except Exception:pass
    def _v203_position_right_tab(self):
        try:
            if hasattr(self,'right_floating_btn'): self.right_floating_btn.hide()
        except Exception:pass
    def open_guide(self):HelpGuideDialog(self).exec()
    def _find_arduino_cli(self):
        p=str(getattr(self,'_v18_prefs',{}).get('arduino_cli_path','') or '').strip()
        return p if p and Path(p).is_file() else self._L0_find_arduino_cli()
    def _L13_v211_apply_full_theme(self):
        app=QApplication.instance();
        if app is None:return
        light=_v211_exec_light(self); globals()['_V23_LIGHT']=bool(light); accent=self._v18_prefs.get('accent','#2563eb') or '#2563eb'; bg='#f4f7fb' if light else '#070d18'; panel='#ffffff' if light else '#0b1220'; text='#111827' if light else '#e5e7eb'; sub='#475569' if light else '#94a3b8'; border='#cbd5e1' if light else '#26364d'; button='#ffffff' if light else '#111a2b'; hover='#eff6ff' if light else '#1a2940'
        css=f'''QMainWindow{{background:{bg};color:{text};}} QWidget{{color:{text};}} QMenu{{background:{panel};color:{text};border:1px solid {border};}} QToolTip{{background:{'#ffffff' if light else '#111827'};color:{'#111827' if light else '#f8fafc'};border:1px solid {border};}} QLineEdit,QComboBox,QPlainTextEdit,QTextEdit,QTextBrowser,QListWidget{{background:{panel};color:{text};border:1px solid {border};border-radius:6px;}} QComboBox QAbstractItemView,QListView{{background:{panel};color:{text};selection-background-color:{accent};selection-color:#ffffff;}} QListWidget::item{{color:{text};}} QGroupBox{{background:transparent;color:{text};border:1px solid {border};border-radius:7px;margin-top:10px;padding-top:8px;}} QGroupBox::title{{color:{sub};subcontrol-origin:margin;left:10px;padding:0 5px;}} QPushButton{{background:{button};color:{text};border:1px solid {border};border-radius:6px;padding:6px 10px;}} QPushButton:hover{{background:{hover};color:{text};border-color:{accent};}} QPushButton:pressed{{background:{accent};color:#ffffff;}} QPushButton#primary{{background:{accent};color:#ffffff;border-color:{accent};}} QPushButton#deleteTool,QPushButton#danger{{background:#b91c1c;color:#ffffff;border-color:#ef4444;}} QCheckBox{{color:{text};}} QSplitter::handle{{background:{'#cbd5e1' if light else '#172235'};}} QStatusBar{{background:{'#e9eef5' if light else '#080f1c'};color:{sub};border-top:1px solid {border};}} QScrollBar:vertical,QScrollBar:horizontal{{background:{'#e9eef5' if light else '#0b1220'};width:10px;height:10px;}} QScrollBar::handle{{background:{'#94a3b8' if light else '#334155'};border-radius:5px;min-height:20px;min-width:20px;}} QScrollBar::add-line,QScrollBar::sub-line{{background:{'#dbe3ec' if light else '#111a2b'};border:none;}} QScrollBar::up-arrow:vertical,QScrollBar::down-arrow:vertical{{width:0;height:0;border-left:4px solid transparent;border-right:4px solid transparent;}} QScrollBar::up-arrow:vertical{{border-bottom:7px solid {'#334155' if light else '#cbd5e1'};}} QScrollBar::down-arrow:vertical{{border-top:7px solid {'#334155' if light else '#cbd5e1'};}} QScrollBar::left-arrow:horizontal,QScrollBar::right-arrow:horizontal{{width:0;height:0;border-top:4px solid transparent;border-bottom:4px solid transparent;}} QScrollBar::left-arrow:horizontal{{border-right:7px solid {'#334155' if light else '#cbd5e1'};}} QScrollBar::right-arrow:horizontal{{border-left:7px solid {'#334155' if light else '#cbd5e1'};}}'''
        pal=app.palette(); pal.setColor(QPalette.ColorRole.Window,QColor(bg)); pal.setColor(QPalette.ColorRole.Base,QColor(panel)); pal.setColor(QPalette.ColorRole.AlternateBase,QColor('#eef2f7' if light else '#0f172a')); pal.setColor(QPalette.ColorRole.Text,QColor(text)); pal.setColor(QPalette.ColorRole.WindowText,QColor(text)); pal.setColor(QPalette.ColorRole.Button,QColor(button)); pal.setColor(QPalette.ColorRole.ButtonText,QColor(text)); pal.setColor(QPalette.ColorRole.Highlight,QColor(accent)); pal.setColor(QPalette.ColorRole.HighlightedText,QColor('#ffffff')); app.setPalette(pal)
        marker='/* UNO_V21_1_THEME */'; old=app.styleSheet() or ''
        if marker in old: old=old.split(marker)[0]
        app.setStyleSheet(old+'\n'+marker+'\n'+css+'\n'+_v24_scroll_css(light))
        try:
            for b in self.findChildren(QPushButton):
                if b in (getattr(self,'compile_btn',None),getattr(self,'perso_btn',None),getattr(self,'upload_btn',None),getattr(self,'right_toolbar_btn',None)) or b.objectName() in ('deleteTool','primary','danger'):continue
                if hasattr(self,'ai_panel') and self.ai_panel.isAncestorOf(b):continue
                b.setStyleSheet('')
            for b in getattr(self,'nav_buttons',{}).values(): b.setStyleSheet(f'QPushButton{{background:transparent;border:0;color:{sub};font-size:9pt;border-radius:6px;}}QPushButton:hover{{background:{hover};color:{text};}}')
            if hasattr(self,'compile_btn'):self.compile_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;font-weight:bold;}QPushButton:hover{background:#1d4ed8;}')
            if hasattr(self,'perso_btn'):self.perso_btn.setStyleSheet('QPushButton{background:#7c3aed;color:#ffffff;border:0;font-weight:bold;}QPushButton:hover{background:#6d28d9;}')
            if hasattr(self,'upload_btn'):self.upload_btn.setStyleSheet('QPushButton{background:#16a34a;color:#ffffff;border:0;font-weight:bold;}QPushButton:hover{background:#15803d;}')
            if hasattr(self,'right_toolbar_btn'): self.right_toolbar_btn.setStyleSheet(f'QPushButton{{background:{button};color:{text};border:1px solid {border};border-radius:6px;font-weight:700;padding:0;}}QPushButton:hover{{background:{hover};border-color:{accent};}}')
            if hasattr(self,'code'): self.code.setStyleSheet('QPlainTextEdit{font-family:Consolas;background:#ffffff;color:#1f2937;border:1px solid #cbd5e1;}' if light else 'QPlainTextEdit{font-family:Consolas;background:#050b14;color:#dbeafe;border:1px solid #1e293b;}')
            if hasattr(self,'monitor'): self.monitor.setStyleSheet('QPlainTextEdit{font-family:Consolas;background:#ffffff;color:#166534;border:1px solid #cbd5e1;}' if light else 'QPlainTextEdit{font-family:Consolas;background:#050b14;color:#4ade80;border:1px solid #1e293b;}')
            if hasattr(self,'canvas'): self.canvas.setBackgroundBrush(QColor('#f7f9fc' if light else '#080f1c')); self.canvas.update()
            if hasattr(self,'left_panel'): self.left_panel.setStyleSheet(f'background:{bg};')
            if hasattr(self,'right_panel'): self.right_panel.setStyleSheet(f'background:{bg};')
            if hasattr(self,'ai_panel'):
                if hasattr(self.ai_panel,'mic_btn'): self.ai_panel.mic_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:12px;}')
                if hasattr(self.ai_panel,'send_btn'): self.ai_panel.send_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:12px;font-size:17pt;font-weight:700;padding:0;}QPushButton:disabled{background:#1e293b;color:#64748b;}')
                if hasattr(self.ai_panel,'_v211_reflow_now'): self.ai_panel._v211_reflow_now()
                for w in self.ai_panel.findChildren(AIMessageWidget):
                    try:w.apply_theme()
                    except Exception:pass
        except Exception as e:_v21_log('Theme V21.1 : '+repr(e))
        try:
            globals()['_V23_LIGHT']=bool(light)
            _v23_remap_tree(self,light); _v24_refresh_icons(self)
            if hasattr(self,'canvas'): self.canvas.scene.update(); self.canvas.viewport().update()
        except Exception as e:_v21_log('Mode clair V24 : '+repr(e))
        try:self._update_v18_state()
        except Exception:pass
    def _v21_apply_theme(self): self._v211_apply_full_theme()
    def apply_v18_theme(self): self._v211_apply_full_theme()
    # ---- couche MainV21_2
    def _L14_init__(self):
        self._L13_init__()
        self.setWindowTitle(APP)
        self._v212_fix_ui()
        QTimer.singleShot(0,self._v212_fix_ui)
        QTimer.singleShot(120,self._v212_fix_ui)
    def _v212_light(self):
        try: return _v211_exec_light(self)
        except Exception:
            try: return self._v21_effective_light()
            except Exception: return False
    def _v212_fix_top_nav(self):
        try:
            names=('Nouveau','Ouvrir','Enregistrer','Annuler','Rétablir','Bibliothèques','Historique','Projets','Aide')
            light=self._v212_light()
            for b in self.findChildren(QPushButton):
                txt=(b.text() or '')
                if any(txt.startswith(n) for n in names):
                    b.setStyleSheet(
                        'QPushButton{background:transparent;border:none;border-radius:0;color:#334155;font-size:9pt;padding:0;margin:0;} QPushButton:hover{background:rgba(230,239,250,120);border:none;color:#111827;}'
                        if light else
                        'QPushButton{background:transparent;border:none;border-radius:0;color:#cbd5e1;font-size:9pt;padding:0;margin:0;} QPushButton:hover{background:rgba(22,34,56,150);border:none;color:#ffffff;}'
                    )
        except Exception as e:
            _v21_log('Navigation V21.2 : '+repr(e))
    def _v212_fix_panel_button(self):
        try:
            target=next((b for b in self.findChildren(QPushButton)
                         if (b.text() or '').strip().startswith('Adapter')),None)
            b=getattr(self,'right_toolbar_btn',None)
            if target is None or b is None:
                return
            layout=getattr(self,'_toolbar_hdr',None) or target.parentWidget().layout()
            if layout is None:
                return

            # The toggle is a compact square, exactly the same height as Adapter,
            # and is always placed immediately to the right of Adapter.
            h=max(30,target.sizeHint().height(),target.height())
            b.setText('◧')
            b.setFixedSize(h,h)
            b.setMinimumSize(h,h)
            b.setMaximumSize(h,h)
            b.setSizePolicy(QSizePolicy.Policy.Fixed,QSizePolicy.Policy.Fixed)
            b.setObjectName('rightPanelToolbarButton')
            b.setContentsMargins(0,0,0,0)

            light=self._v212_light()
            b.setStyleSheet(
                'QPushButton#rightPanelToolbarButton{background:#ffffff;border:1px solid #cbd5e1;border-radius:6px;color:#111827;font-size:11pt;font-weight:700;padding:0;margin:0;} QPushButton#rightPanelToolbarButton:hover{background:#eff6ff;border-color:#2563eb;}'
                if light else
                'QPushButton#rightPanelToolbarButton{background:#162238;border:1px solid #334155;border-radius:6px;color:#e2e8f0;font-size:11pt;font-weight:700;padding:0;margin:0;} QPushButton#rightPanelToolbarButton:hover{background:#203555;color:#ffffff;border-color:#60a5fa;}'
            )

            # Remove any accidental stretches/placement and insert directly after Adapter.
            idx=layout.indexOf(b)
            if idx>=0:
                item=layout.takeAt(idx)
            else:
                item=None

            target_idx=layout.indexOf(target)
            if target_idx<0:
                if item is not None:
                    layout.addItem(item)
            else:
                if item is None:
                    layout.insertWidget(target_idx+1,b,0)
                else:
                    layout.insertItem(target_idx+1,item)

            layout.setAlignment(b,Qt.AlignmentFlag.AlignVCenter)
            if hasattr(self,'right_floating_btn'):
                self.right_floating_btn.hide()
        except Exception as e:
            _v21_log('Bouton volet V21.2 : '+repr(e))
    def _v212_fix_ui(self):
        self._v212_fix_top_nav()
        self._v212_fix_panel_button()
    def _v211_apply_full_theme(self):
        self._L13_v211_apply_full_theme()
        QTimer.singleShot(0,self._v212_fix_ui)
    def _L14_resizeEvent(self,event):
        self._L12_resizeEvent(event)
        QTimer.singleShot(0,self._v212_fix_ui)
    # ---- couche V22Main
    def __init__(self):
        st=_v22_load_store();self.v22_perso_code=str(st.get('perso_code',''));self.v22_project_meta=dict(st.get('project_meta',{}));self._L14_init__();self.setWindowTitle(APP);self._v22_set_icon();self._v22_ui();self._v22_add_serial_button();self._v22_tooltips();QTimer.singleShot(0,self._v22_ui);QTimer.singleShot(120,self._v22_ui);self._v23_install_extras()
    def _v23_install_extras(self):
        try:
            self._v23_filter=_V23ThemeFilter(self);QApplication.instance().installEventFilter(self._v23_filter)
            self._v25_install()
            def sc(seq,fn):
                x=QShortcut(QKeySequence(seq),self);x.setContext(Qt.ShortcutContext.WindowShortcut);x.activated.connect(fn);return x
            self._v23_shortcuts=[sc('Ctrl+N',self.new_project),sc('Ctrl+O',self.open_project),sc('Ctrl+S',self.save_project),sc('Ctrl+Shift+S',self.save_project_as),sc('Ctrl+Z',self.undo),sc('Ctrl+Y',self.redo),sc('Ctrl+Shift+Z',self.redo),sc('F5',self.compile),sc('Ctrl+U',self.upload),sc('Ctrl+B',self.toggle_right_panel),sc('F1',self.open_guide),sc('Ctrl+F',lambda:(self.library_search.setFocus(),self.library_search.selectAll()))]
            QTimer.singleShot(150,lambda:_v23_remap_tree(self,_v211_exec_light(self)))
        except Exception as e:_v21_log('Extras V23 : '+repr(e))
    def _v21_startup_status(self):
        try:
            self.status(APP+' : démarrage terminé.')
        except Exception: pass
    def _v22_set_icon(self):
        q=_v23_app_icon();self.setWindowIcon(q);QApplication.instance().setWindowIcon(q)
    def _v22_ui(self):
        # V22.0.2 : uniquement les cinq premiers boutons de navigation.
        # Aucun cadre/bordure ne doit apparaître, y compris au survol, au clic ou au focus.
        css='''QPushButton{background:transparent;border:0px;outline:0px;border-radius:6px;color:#cbd5e1;font-size:9pt;padding:0px;margin:0px;}
QPushButton:hover{background:#162238;color:#ffffff;border:0px;outline:0px;}
QPushButton:pressed{background:#203555;color:#ffffff;border:0px;outline:0px;}
QPushButton:focus{background:transparent;color:#cbd5e1;border:0px;outline:0px;}
QPushButton:focus:hover{background:#162238;color:#ffffff;border:0px;outline:0px;}'''
        targets=('📄 Nouveau','📂 Ouvrir','💾 Enregistrer','↶ Annuler','↷ Rétablir')
        for b in getattr(self,'nav_buttons',{}).values():
            t=(b.text() or '').replace('\n',' ').strip()
            if any(t.startswith(x) for x in targets):
                b.setFlat(True)
                b.setAutoDefault(False)
                b.setDefault(False)
                b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                b.clearFocus()
                b.setStyleSheet(css)
        # Harmonise les neuf boutons de navigation : texte sur la même ligne de base
        # et icônes légèrement plus grandes, sans toucher au reste de l'interface.
        nav_names=('Nouveau','Ouvrir','Enregistrer','Annuler','Rétablir','Bibliothèques','Historique','Projets','Aide')
        for b in getattr(self,'nav_buttons',{}).values():
            try:
                txt=(b.text() or '').replace('\n',' ').strip()
                if any(txt.startswith(n) for n in nav_names):
                    f=b.font(); f.setPointSize(10); b.setFont(f)
            except Exception:
                pass
        self._v22_move_toggle();self._v22_tooltips()
    def _v22_move_toggle(self):
        try:
            target=next((b for b in self.findChildren(QPushButton) if (b.text() or '').strip().startswith('Adapter')),None);b=getattr(self,'right_toolbar_btn',None)
            if not target or not b:return
            lay=getattr(self,'_toolbar_hdr',None) or target.parentWidget().layout();idx=lay.indexOf(b)
            if idx>=0:item=lay.takeAt(idx);lay.insertItem(lay.indexOf(target)+1,item)
            else:lay.insertWidget(lay.indexOf(target)+1,b)
            h=max(30,target.height());b.setFixedSize(h,h);b.setText('◧');b.setToolTip('Afficher / masquer le volet droit')
            if hasattr(self,'right_floating_btn'):self.right_floating_btn.hide()
        except Exception as e:_v21_log('Toggle volet V22 : '+repr(e))
    def _v22_add_serial_button(self):
        return
    def _v22_tooltips(self):
        try:
            for i in range(self.port.count()):
                if 'Bluetooth' in self.port.itemText(i):self.port.setItemData(i,'Liaison série Bluetooth virtuelle de Windows.',Qt.ItemDataRole.ToolTipRole)
        except Exception:pass
    def resizeEvent(self,e):self._L14_resizeEvent(e);QTimer.singleShot(0,self._v22_ui)
    def open_projects(self):V25ProjectsDialog(self).exec()
    def open_library_manager(self):V22LibraryManagerDialog(self,self._find_arduino_cli).exec()
    def open_v18_settings(self):SettingsDialog(self).exec()
    def _v22_friendly_serial_error(self,e):
        m=str(e).lower();
        if 'access is denied' in m or 'permission' in m:return 'Le port COM est déjà utilisé ou l’accès est refusé. Fermez l’autre moniteur série et réessayez.'
        if 'file not found' in m or 'no such file' in m:return 'Le port COM n’est plus disponible. Débranchez/rebranchez l’Arduino puis actualisez.'
        return 'Impossible d’ouvrir ce port série.\n\nDétail : '+str(e)
    def refresh_ports(self):self._L0_refresh_ports();self._v22_tooltips()
    def toggle_serial(self):
        try:
            import serial
            if self.serial:self.serial.close();self.serial=None;self.connect_btn.setText('Connecter');return
            dev=self.port.currentData();
            if isinstance(dev,str) and dev.startswith('SD::'):msg_information(self,'Moniteur série','Une carte SD est sélectionnée dans « Port ». Choisissez un port COM pour utiliser le moniteur série.');return
            if not dev:msg_warning(self,'Port série','Aucun port COM sélectionné.');return
            self.serial=serial.Serial(dev,9600,timeout=.05);self.connect_btn.setText('Déconnecter');self.monitor.appendPlainText('Connecté à '+str(dev));self._start_serial_reader()
        except Exception as e:self.serial=None;msg_warning(self,'Connexion série',self._v22_friendly_serial_error(e))
    def perso(self):
        dlg=QDialog(self);dlg.setWindowTitle('PERSO — Code Arduino sans logigramme');dlg.resize(820,650);dlg.setStyleSheet(_dialog_style());l=QVBoxLayout(dlg);l.addWidget(QLabel('Le code PERSO est conservé séparément du code généré par le logigramme.'));edit=QPlainTextEdit();edit.setPlainText(self.v22_perso_code or '#include <Arduino.h>\n\nvoid setup() {\n}\n\nvoid loop() {\n}\n');l.addWidget(edit,1);row=QHBoxLayout();row.addStretch();close=QPushButton('Fermer');comp=QPushButton('⚙ Compiler');up=QPushButton('⬆ Téléverser');comp.setObjectName('primary');up.setObjectName('success');row.addWidget(close);row.addWidget(comp);row.addWidget(up);l.addLayout(row)
        def save():self.v22_perso_code=edit.toPlainText();d=_v22_load_store();d['perso_code']=self.v22_perso_code;_v22_save_store(d)
        edit.textChanged.connect(save);close.clicked.connect(lambda:(save(),dlg.reject()));comp.clicked.connect(lambda:(save(),self._run_source(self.v22_perso_code,False,'PERSO')));up.clicked.connect(lambda:(save(),self._run_source(self.v22_perso_code,True,'PERSO')));dlg.exec()
    def modify_project_card_v22(self,p):
        dlg=QDialog(self);dlg.setWindowTitle('Modifier le projet');dlg.resize(560,360);dlg.setStyleSheet(_dialog_style());l=QVBoxLayout(dlg);f=QFormLayout();name=QLineEdit(p.get('name',''));desc=QLineEdit(p.get('description',''));img=QLineEdit(p.get('thumbnail',''));img.setReadOnly(True);f.addRow('Nom :',name);f.addRow('Informations :',desc);f.addRow('Image :',img);l.addLayout(f);pick=QPushButton('📂 Choisir une image…');pick.clicked.connect(lambda:self.choose_project_image(img));l.addWidget(pick);r=QHBoxLayout();r.addStretch();cancel=QPushButton('Annuler');save=QPushButton('Enregistrer');save.setObjectName('primary');r.addWidget(cancel);r.addWidget(save);l.addLayout(r);cancel.clicked.connect(dlg.reject)
        def do():
            p['name']=name.text().strip() or p.get('name','Mon projet');p['description']=desc.text().strip();p['thumbnail']=img.text().strip();path=p.get('path','')
            try:
                d=json.loads(Path(path).read_text(encoding='utf-8'));d.update({'project':p['name'],'thumbnail':p['thumbnail'],'project_description':p['description']});Path(path).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
            except Exception:pass
            idx=self.load_project_index();
            for x in idx:
                if x.get('path')==path:x.update({'name':p['name'],'thumbnail':p['thumbnail'],'modified':datetime.datetime.now().strftime('%d/%m/%Y %H:%M'),'description':p['description']})
            self.save_project_index(idx);dlg.accept()
        save.clicked.connect(do);dlg.exec()
    def show_ai_proposal(self,payload):
        payload=payload if isinstance(payload,dict) else {};ops=payload.get('operations',[]);dlg=QDialog(self);dlg.setWindowTitle('Proposition IA');dlg.resize(640,440);dlg.setStyleSheet(_dialog_style());l=QVBoxLayout(dlg);l.addWidget(QLabel(payload.get('message','Proposition de modification du logigramme.')));view=QPlainTextEdit();view.setReadOnly(True);view.setPlainText('\n'.join('• '+str(o) for o in ops) if ops else 'Aucune opération détectée.');l.addWidget(view,1);l.addWidget(QLabel('Aucune modification n’est faite dans cet aperçu.'));r=QHBoxLayout();r.addStretch();close=QPushButton('Fermer');apply=QPushButton('Appliquer');apply.setObjectName('primary');r.addWidget(close);r.addWidget(apply);l.addLayout(r);close.clicked.connect(dlg.reject);apply.clicked.connect(lambda:(dlg.accept(),self.apply_ai_proposal(payload)));dlg.exec()
    def apply_ai_proposal(self,payload):
        ops=payload.get('operations',[]) if isinstance(payload,dict) else [];by_title={n.title:n for n in self.canvas.nodes()};applied=0
        try:
            for o in ops:
                typ=o.get('type');n=by_title.get(o.get('title'))
                if typ=='set_param' and n:n.p.update({k:str(v) for k,v in (o.get('params') or {}).items()});n.refresh();applied+=1
                elif typ=='move_block' and n:n.setPos(float(o.get('x',n.x())),float(o.get('y',n.y())));applied+=1
                elif typ=='delete_block' and n:self.canvas.remove_node(n);applied+=1
                elif typ=='add_block':
                    d=o.get('block',{});nn=self.canvas.add_node(d.get('title','Bloc'),d.get('kind','custom'),d.get('cat','PERSONNALISÉ'),d.get('params',{}),d.get('code',''),(float(d.get('x',150)),float(d.get('y',150))),d.get('color'));by_title[nn.title]=nn;applied+=1
                elif typ=='connect':
                    a=by_title.get(o.get('from'));b=by_title.get(o.get('to'))
                    if a and b:self.canvas.connect(a,b,o.get('branch'));applied+=1
            self.generate();self.save_history();self.status(f'{applied} modification(s) appliquée(s).')
        except Exception as e:msg_warning(self,'Proposition IA','Impossible d’appliquer la proposition.\n\n'+str(e))
    def _v22_choose_library_conflicts(self,libs):
        if not libs:return True
        st=_v22_load_store(); defaults=st.get('arduino_library_defaults',{}) if isinstance(st,dict) else {}
        try:
            cli=self._find_arduino_cli();
            if not cli:return True
            r=subprocess.run([cli,'lib','list'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60);out=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',r.stdout+'\n'+r.stderr)
            names=[]
            for line in out.splitlines():
                m=re.match(r'^\s*([^\s]+)\s+(\S+)',line.strip());
                if m:names.append(m.group(1))
            groups={}
            for n in names:groups.setdefault(re.sub(r'[^a-z0-9]+','',n.lower()),[]).append(n)
            for lib in libs:
                key=re.sub(r'[^a-z0-9]+','',str(lib).lower()); vals=groups.get(key,[])
                if len(vals)>1 and key not in defaults:
                    box=QDialog(self);box.setWindowTitle('Choisir une bibliothèque Arduino');box.resize(560,280);box.setStyleSheet(_dialog_style());lay=QVBoxLayout(box);lay.addWidget(QLabel(f'Plusieurs bibliothèques correspondent à « {lib} ».')) ;combo=QComboBox();combo.addItems(vals);lay.addWidget(combo);remember=QCheckBox('Utiliser ce choix par défaut pour ce groupe');lay.addWidget(remember);rr=QHBoxLayout();rr.addStretch();cancel=QPushButton('Annuler');ok=QPushButton('Utiliser');ok.setObjectName('primary');rr.addWidget(cancel);rr.addWidget(ok);lay.addLayout(rr);cancel.clicked.connect(box.reject);ok.clicked.connect(box.accept)
                    if box.exec()!=QDialog.DialogCode.Accepted:return False
                    if remember.isChecked():defaults[key]=combo.currentText();st['arduino_library_defaults']=defaults;_v22_save_store(st)
        except Exception as e:_v21_log('Conflit bibliothèque V22 : '+repr(e))
        return True
    def compile(self):
        try:
            self.generate(); libs=self._block_libraries();
            if not self._v22_choose_library_conflicts(libs):return
        except Exception:pass
        return self._L0_compile()







# ======================================================================
# V25 — Partager, Mes projets (refonte) et import de projets
# ======================================================================
class V25ShareDialog(QDialog):
    """Partager le projet courant : fichier projet, PDF, image, code."""
    def __init__(self, main):
        super().__init__(main); self.main = main
        self.setWindowTitle('Partager le projet'); self.resize(600, 470); self.setStyleSheet(_dialog_style())
        root = QVBoxLayout(self); root.setContentsMargins(24, 22, 24, 18); root.setSpacing(12)
        t = QLabel('Partager « ' + (main.project_name.text().strip() or 'Mon projet') + ' »'); t.setStyleSheet('font-size:14pt;font-weight:700;'); root.addWidget(t)
        sub = QLabel('Choisissez le format. La personne qui le reçoit pourra lire ou rouvrir votre projet.'); sub.setWordWrap(True); sub.setStyleSheet('color:#94a3b8;'); root.addWidget(sub)
        for icon, title, desc, fn in [
            ('package', 'Fichier projet UNO Studio (.unostudio)', 'Contient le logigramme, le code et vos blocs personnalisés. Le destinataire clique sur « Importer » dans Mes projets pour tout retrouver.', self._share_file),
            ('file', 'Document PDF', 'Le logigramme et le code Arduino sur des pages A4, lisibles sans logiciel et prêtes à imprimer.', self._share_pdf),
            ('fit', 'Image du logigramme (PNG)', 'Une image du logigramme seul, pratique pour un rapport ou une présentation.', self._share_png),
            ('copy', 'Copier le code Arduino', 'Copie le code généré dans le presse-papiers.', self._share_code)]:
            root.addWidget(self._row(icon, title, desc, fn))
        root.addStretch(); close = QPushButton('Fermer'); close.clicked.connect(self.accept); r = QHBoxLayout(); r.addStretch(); r.addWidget(close); root.addLayout(r)
    def _row(self, icon, title, desc, fn):
        b = QPushButton(); b.setObjectName('v25shareRow'); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setMinimumHeight(78)
        b.setStyleSheet('QPushButton#v25shareRow{background:#111a2b;border:1px solid #334155;border-radius:10px;text-align:left;padding:0;}QPushButton#v25shareRow:hover{background:#162238;border-color:#60a5fa;}')
        lay = QHBoxLayout(b); lay.setContentsMargins(16, 8, 16, 8); lay.setSpacing(14)
        ic = QLabel(); pm = _v24_pixmap(icon, '#60a5fa', 30)
        if pm is not None: ic.setPixmap(pm)
        ic.setFixedWidth(36); ic.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True); lay.addWidget(ic)
        col = QVBoxLayout(); col.setSpacing(2)
        a = QLabel(title); a.setStyleSheet('font-weight:700;font-size:10.5pt;background:transparent;'); a.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        d = QLabel(desc); d.setWordWrap(True); d.setStyleSheet('color:#94a3b8;background:transparent;'); d.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        col.addWidget(a); col.addWidget(d); lay.addLayout(col, 1); b.clicked.connect(fn); return b
    def _name(self): return re.sub(r'[\\\\/:*?"<>|]+', '_', self.main.project_name.text().strip() or 'Mon projet').strip(' .') or 'Mon projet'
    def _done(self, path):
        msg_information(self, 'Partage', 'Fichier créé :\n' + str(path))
    def _share_file(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Exporter le projet', self._name() + '.unostudio', 'Projet UNO Studio (*.unostudio)')
        if not path: return
        try:
            Path(path).write_text(json.dumps(self.main.serialize_full(), ensure_ascii=False, indent=2), encoding='utf-8')
            msg_information(self, 'Projet exporté', 'Fichier créé :\n' + path + '\n\nEnvoyez-le à la personne : elle le rouvrira avec le bouton « Importer » de Mes projets.')
        except Exception as e: msg_warning(self, 'Partage', 'Impossible de créer le fichier.\n\n' + str(e))
    def _share_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Exporter en PDF', self._name() + '.pdf', 'Document PDF (*.pdf)')
        if not path: return
        try:
            self.main._v25_export_pdf(path); self._done(path)
        except Exception as e: msg_warning(self, 'Partage', 'Impossible de créer le PDF.\n\n' + str(e))
    def _share_png(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Exporter l’image', self._name() + '.png', 'Image PNG (*.png)')
        if not path: return
        try:
            img = self.main._v25_scene_image(2600, True)
            if img is None: msg_information(self, 'Partage', 'Le logigramme est vide.'); return
            img.save(path, 'PNG'); self._done(path)
        except Exception as e: msg_warning(self, 'Partage', 'Impossible de créer l’image.\n\n' + str(e))
    def _share_code(self):
        QApplication.clipboard().setText(self.main.code.toPlainText()); self.main.status('Code copié dans le presse-papiers.')
        msg_information(self, 'Partage', 'Le code Arduino a été copié. Vous pouvez le coller dans un message ou dans l’IDE Arduino.')

class V25ProjectCard(QFrame):
    openRequested = Signal(object); menuRequested = Signal(object, object)
    def __init__(self, project, parent=None):
        super().__init__(parent); self.project = project; self.setObjectName('V25Card'); self.setFixedSize(270, 336); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet('#V25Card{background:#0f1a2e;border:1px solid #26364d;border-radius:14px;}#V25Card:hover{background:#13213a;border-color:#60a5fa;}QLabel{background:transparent;color:#e5e7eb;}')
        info = self._read(); root = QVBoxLayout(self); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        self.image = QLabel(); self.image.setFixedHeight(144); self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setStyleSheet('background:#0a1322;border-top-left-radius:13px;border-top-right-radius:13px;border-bottom:1px solid #1e2c42;'); root.addWidget(self.image)
        self._set_image(project.get('thumbnail', '') or info.get('preview', ''))
        body = QVBoxLayout(); body.setContentsMargins(14, 10, 12, 12); body.setSpacing(3)
        nm = QLabel(); nm.setStyleSheet('font-size:10.5pt;font-weight:700;color:#f8fafc;'); nm.setText(QFontMetrics(nm.font()).elidedText(str(project.get('name', 'Mon projet')), Qt.TextElideMode.ElideRight, 240)); body.addWidget(nm)
        sub = QLabel('%s  ·  %d bloc(s)' % (project.get('modified', '—'), info.get('blocks', 0))); sub.setStyleSheet('color:#94a3b8;font-size:8.5pt;'); body.addWidget(sub)
        desc = (str(project.get('description', '') or info.get('description', '') or '')).strip()
        board = str(info.get('board', '') or '').strip()
        txt = desc if desc else 'Aucune description.'
        lab = QLabel(); lab.setWordWrap(True); lab.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        lab.setFixedHeight(64); lab.setToolTip((desc or 'Aucune description') + ((chr(10) + 'Carte : ' + board) if board else ''))
        shown = txt if len(txt) <= 150 else txt[:149].rstrip() + '…'
        lab.setText(shown + (('<br><span style="color:#64748b;">Carte : %s</span>' % _html.escape(board)) if False else ''))
        lab.setStyleSheet('color:%s;font-size:9pt;%s' % ('#cbd5e1' if desc else '#64748b', '' if desc else 'font-style:italic;'))
        body.addSpacing(2); body.addWidget(lab)
        if board:
            bl = QLabel('Carte : ' + board); bl.setStyleSheet('color:#64748b;font-size:8.5pt;'); body.addWidget(bl)
        body.addStretch(1)
        row = QHBoxLayout(); row.setSpacing(8)
        op = QPushButton('Ouvrir'); op.setObjectName('primary'); op.setCursor(Qt.CursorShape.PointingHandCursor); op.clicked.connect(lambda: self.openRequested.emit(self.project)); row.addWidget(op, 1)
        more = QPushButton(); more.setFixedSize(40, 34); more.setIcon(_v24_icon('ellipsis', '#cbd5e1', 20)); more.setIconSize(QSize(20, 20)); more.setToolTip('Plus d’actions : partager, renommer, dupliquer, supprimer…')
        more.clicked.connect(lambda: self.menuRequested.emit(self.project, more)); row.addWidget(more); body.addSpacing(5); body.addLayout(row); root.addLayout(body)
    def _read(self):
        out = {'blocks': 0, 'preview': ''}
        try:
            p = self.project.get('path', '')
            if p and Path(p).is_file():
                d = json.loads(Path(p).read_text(encoding='utf-8')); out['blocks'] = len(d.get('nodes', [])); out['preview'] = d.get('preview', '') or ''
                out['description'] = str(d.get('project_description', '') or ''); out['board'] = str(d.get('board', '') or '')
        except Exception: pass
        return out
    def _set_image(self, data):
        pix = QPixmap(); ok = False
        if data:
            try: ok = pix.loadFromData(base64.b64decode(str(data).encode('ascii'), validate=False))
            except Exception: ok = False
        if ok and not pix.isNull():
            self.image.setPixmap(pix.scaled(262, 138, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); return
        pm = _v24_pixmap('grid', '#35506f', 44)
        if pm is not None: self.image.setPixmap(pm)
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if isinstance(self.childAt(event.position().toPoint()), QPushButton): event.ignore(); super().mousePressEvent(event); return
            self.openRequested.emit(self.project); event.accept(); return
        super().mousePressEvent(event)

class V25ProjectsDialog(QDialog):
    """Mes projets : cartes avec aperçu du logigramme, recherche, tri, import et partage."""
    def __init__(self, main):
        super().__init__(main); self.main = main; self.projects = main.load_project_index(); self._cols = 0
        self.setWindowTitle('Mes projets'); self.resize(1120, 700); self.setStyleSheet(_dialog_style())
        root = QVBoxLayout(self); root.setContentsMargins(22, 18, 22, 16); root.setSpacing(10)
        top = QHBoxLayout(); top.setSpacing(8)
        t = QLabel('Mes projets'); t.setStyleSheet('font-size:16pt;font-weight:700;'); top.addWidget(t); top.addStretch()
        self.search = QLineEdit(); self.search.setPlaceholderText('Rechercher un projet…'); self.search.setFixedWidth(240); self.search.textChanged.connect(self.refresh); top.addWidget(self.search)
        self.sort = QComboBox(); self.sort.addItems(['Plus récents', 'Nom (A → Z)', 'Plus de blocs']); self.sort.currentIndexChanged.connect(self.refresh); top.addWidget(self.sort)
        root.addLayout(top)
        bar = QHBoxLayout(); bar.setSpacing(8)
        new = QPushButton('＋  Nouveau projet'); new.setObjectName('primary'); new.clicked.connect(self._new); bar.addWidget(new)
        imp = QPushButton('Importer…'); imp.setIcon(_v24_icon('download', '#f8fafc', 18)); imp.setToolTip('Importer un projet .unostudio reçu de quelqu’un'); imp.clicked.connect(self._import); bar.addWidget(imp)
        opn = QPushButton('Ouvrir un fichier…'); opn.setIcon(_v24_icon('folder_open', '#f8fafc', 18)); opn.clicked.connect(self._open_file); bar.addWidget(opn)
        shr = QPushButton('Partager le projet en cours…'); shr.setIcon(_v24_icon('share', '#f8fafc', 18)); shr.clicked.connect(lambda: V25ShareDialog(self.main).exec()); bar.addWidget(shr)
        bar.addStretch(); self.count = QLabel(''); self.count.setStyleSheet('color:#94a3b8;'); bar.addWidget(self.count); root.addLayout(bar)
        self.scroll = QScrollArea(); self.scroll.setWidgetResizable(True); self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.host = QWidget(); self.grid = QGridLayout(self.host); self.grid.setSpacing(14); self.grid.setContentsMargins(2, 6, 2, 6); self.grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.scroll.setWidget(self.host); root.addWidget(self.scroll, 1)
        foot = QHBoxLayout(); tip = QLabel('Astuce : vos projets sont enregistrés automatiquement dans le dossier « donnees/projets ».'); tip.setStyleSheet('color:#64748b;'); foot.addWidget(tip); foot.addStretch()
        close = QPushButton('Fermer'); close.clicked.connect(self.accept); foot.addWidget(close); root.addLayout(foot); self.refresh()
    def resizeEvent(self, e):
        super().resizeEvent(e)
        cols = max(1, (self.scroll.viewport().width() - 8) // 286)
        if cols != self._cols: self.refresh()
    def _count_blocks(self, p):
        try: return len(json.loads(Path(p.get('path', '')).read_text(encoding='utf-8')).get('nodes', []))
        except Exception: return 0
    def refresh(self, *_):
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        q = self.search.text().strip().lower(); vals = [p for p in self.projects if not q or q in str(p.get('name', '')).lower()]
        mode = self.sort.currentIndex()
        if mode == 1: vals.sort(key=lambda p: str(p.get('name', '')).lower())
        elif mode == 2: vals.sort(key=lambda p: -self._count_blocks(p))
        self._cols = max(1, (self.scroll.viewport().width() - 8) // 286)
        self.count.setText('%d projet(s)' % len(vals))
        if not vals:
            msg = QLabel('Aucun projet pour le moment.\nEnregistrez le projet en cours (Ctrl+S) ou importez un fichier .unostudio reçu de quelqu’un.' if not q else 'Aucun projet ne correspond à votre recherche.')
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter); msg.setStyleSheet('color:#94a3b8;font-size:11pt;padding:60px;'); self.grid.addWidget(msg, 0, 0, 1, self._cols); return
        for i, p in enumerate(vals):
            c = V25ProjectCard(p, self.host); c.openRequested.connect(self._open); c.menuRequested.connect(self._menu); self.grid.addWidget(c, i // self._cols, i % self._cols)
    def _reload(self): self.projects = self.main.load_project_index(); self.refresh()
    def _open(self, p):
        try:
            self.main.open_project_path(p.get('path', '')); self.accept()
        except Exception as e: msg_warning(self, 'Projet', 'Impossible d’ouvrir le projet.\n\n' + str(e))
    def _new(self):
        self.main.new_project(); self.accept()
    def _open_file(self):
        self.accept(); self.main.open_project()
    def _import(self):
        paths, _ = QFileDialog.getOpenFileNames(self, 'Importer des projets', '', 'Projet UNO Studio (*.unostudio);;Tous les fichiers (*)')
        if not paths: return
        ok = []; bad = []
        for pth in paths:
            try: ok.append(self.main.import_project_file(pth, open_it=False))
            except Exception as e: bad.append(Path(pth).name + ' : ' + str(e))
        self._reload()
        if bad: msg_warning(self, 'Importer', 'Certains fichiers n’ont pas pu être importés :\n\n' + '\n'.join(bad))
        if len(ok) == 1 and not bad and msg_question(self, 'Projet importé', 'Le projet a été importé dans votre liste.\n\nL’ouvrir maintenant ?') == QMessageBox.StandardButton.Yes:
            self.main.open_project_path(ok[0]); self.accept()
        elif ok and not bad: msg_information(self, 'Projet importé', '%d projet(s) ajouté(s) à votre liste.' % len(ok))
    def _menu(self, p, button):
        m = QMenu(self); m.setStyleSheet(_dialog_style() + 'QMenu::item{padding:8px 18px;}')
        def add(icon, text, fn):
            a = QAction(text, m); a.setIcon(_v24_icon(icon, '#cbd5e1', 16)); a.triggered.connect(lambda _=False: fn()); m.addAction(a); return a
        add('folder_open', 'Ouvrir', lambda: self._open(p))
        add('pencil', 'Modifier le nom et l’image…', lambda: (self.main.modify_project_card_v22(p), self._reload()))
        add('copy', 'Dupliquer', lambda: self._duplicate(p))
        add('share', 'Exporter le fichier projet…', lambda: self._export(p))
        add('folder', 'Afficher dans le dossier', lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(p.get('path', '')).parent))))
        m.addSeparator(); add('x', 'Retirer de la liste', lambda: self._forget(p))
        if self._managed(p): add('trash', 'Supprimer le fichier…', lambda: self._delete(p))
        m.exec(button.mapToGlobal(button.rect().bottomLeft()))
    def _managed(self, p):
        try: return Path(p.get('path', '')).resolve().parent == self.main._v25_projects_dir().resolve()
        except Exception: return False
    def _duplicate(self, p):
        try:
            d = json.loads(Path(p['path']).read_text(encoding='utf-8')); d['project'] = str(d.get('project') or p.get('name', 'Projet')) + ' (copie)'
            dest = self.main._v25_unique_path(d['project']); Path(dest).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8'); self.main.register_project(dest); self._reload()
        except Exception as e: msg_warning(self, 'Dupliquer', str(e))
    def _export(self, p):
        path, _ = QFileDialog.getSaveFileName(self, 'Exporter le projet', str(p.get('name', 'projet')) + '.unostudio', 'Projet UNO Studio (*.unostudio)')
        if path:
            try: shutil.copyfile(p['path'], path); msg_information(self, 'Projet exporté', 'Fichier créé :\n' + path)
            except Exception as e: msg_warning(self, 'Exporter', str(e))
    def _forget(self, p):
        idx = [x for x in self.main.load_project_index() if x.get('path') != p.get('path')]; self.main.save_project_index(idx); self._reload()
    def _delete(self, p):
        if msg_question(self, 'Supprimer le fichier', 'Supprimer définitivement « %s » ?\n\nCette action est irréversible.' % p.get('name', 'ce projet')) != QMessageBox.StandardButton.Yes: return
        try:
            Path(p['path']).unlink()
            if str(getattr(self.main, 'current_project_path', '')) == str(p.get('path')): self.main.current_project_path = None
        except Exception as e: msg_warning(self, 'Supprimer', str(e))
        self._reload()



# ======================================================================
# V25.1 — correctifs ciblés demandés : branchement intelligent, menus contextuels,
# navigation propriétés/assistant, saisie IA, synthèse vocale et sauvegarde des blocs.
# ======================================================================

# 1) Lorsqu'un bloc de lecture numérique est raccordé à SI/SINON, la condition
#    est automatiquement synchronisée avec la broche du bloc d'entrée.
_canvas_connect_v25_original = Canvas.connect

def _canvas_connect_v25(self, a, b, branch=None):
    adapted = False
    try:
        # Ne toucher à la condition que si la liaison est réellement possible.
        valid_connection = bool(a.sock(branch) and getattr(b, 'ins', None))
        input_kinds = {'button', 'digital_read'}
        if valid_connection and getattr(a, 'kind', '') in input_kinds and getattr(b, 'kind', '') == 'if_else':
            pin = str(getattr(a, 'p', {}).get('broche', '2')).strip() or '2'
            old_expr = str(getattr(b, 'p', {}).get('expression', '') or '')
            if re.search(r'digitalRead\s*\(', old_expr, flags=re.I):
                new_expr = re.sub(r'digitalRead\s*\([^)]*\)', f'digitalRead({pin})', old_expr, flags=re.I)
            else:
                new_expr = f'digitalRead({pin}) == HIGH'
            if new_expr != old_expr:
                b.p['expression'] = new_expr
                b.refresh()
                adapted = True
    except Exception as exc:
        _v21_log('Adaptation automatique SI/SINON : ' + repr(exc))
    result = _canvas_connect_v25_original(self, a, b, branch)
    if adapted:
        self.message.emit('Condition SI/SINON adaptée automatiquement à la broche D' + pin + '.')
    return result

Canvas.connect = _canvas_connect_v25


# 2) Sauvegarde atomique des définitions personnalisées : le fichier temporaire est
#    remplacé seulement après écriture complète, afin d'éviter les JSON tronqués.
def _main_save_custom_v25(self):
    tmp = None
    try:
        CUSTOM_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CUSTOM_FILE.with_name(CUSTOM_FILE.name + '.tmp')
        payload = json.dumps(self.custom, ensure_ascii=False, indent=2)
        with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(payload)
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass
        os.replace(str(tmp), str(CUSTOM_FILE))
        return True
    except Exception as exc:
        try:
            if tmp and tmp.exists():
                tmp.unlink()
        except Exception:
            pass
        _v21_log('Sauvegarde des blocs personnalisés V25.1 : ' + repr(exc))
        try:
            msg_warning(self, 'Blocs personnalisés', 'La modification n’a pas pu être enregistrée dans la bibliothèque.\n\n' + str(exc))
        except Exception:
            pass
        return False


def _main_edit_custom_definition_v25(self, index, parent=None):
    if not isinstance(index, int) or not (0 <= index < len(self.custom)):
        return False
    owner = parent or self
    old = dict(self.custom[index])
    dlg = CustomDialog(owner, old)
    if dlg.exec() != QDialog.DialogCode.Accepted:
        return False
    new = dlg.data()
    if not new.get('name', '').strip():
        msg_warning(owner, 'Bloc personnalisé', 'Le nom du bloc ne peut pas être vide.')
        return False

    old_name = old.get('name', '')
    placed = [n for n in self.canvas.nodes() if n.kind == 'custom' and n.title == old_name]
    fields = ('name', 'code', 'description', 'color', 'category')
    changed = any(str(old.get(k, '')) != str(new.get(k, '')) for k in fields)
    mode = 'all'
    if placed and changed:
        mode = self._v25_ask_update_placed(owner, len(placed), old_name or 'bloc personnalisé')
        if mode is None:
            return False

    self.custom[index] = dict(new)
    if not self.save_custom():
        self.custom[index] = old
        return False

    if mode == 'all':
        for node in placed:
            node.title = new['name']
            node.cat = new.get('category', node.cat)
            node.code = new.get('code', '')
            node.p['description'] = new.get('description', '')
            node.custom_color = new.get('color', node.custom_color)
            node.refresh()
            node.update()
        if placed:
            self.generate()
            self.save_history()
    self.populate()
    try:
        self._v25_dirty = True
    except Exception:
        pass
    self.status('Définition du bloc personnalisé enregistrée dans la bibliothèque.' + (' Logigramme mis à jour.' if mode == 'all' and placed else ''))
    return True


def _main_manage_custom_v25(self):
    dlg = QDialog(self)
    dlg.setWindowTitle('Gérer les blocs personnalisés')
    dlg.resize(560, 320)
    dlg.setStyleSheet("QDialog{background:#0b1220;color:#f8fafc;} QLabel{color:#e5e7eb;} QComboBox{background:#111a2b;color:#f8fafc;border:1px solid #334155;border-radius:6px;padding:7px;} QComboBox QAbstractItemView{background:#0b1220;color:#f8fafc;selection-background-color:#2563eb;} QPushButton{background:#162238;color:#f8fafc;border:1px solid #3b4b63;border-radius:6px;padding:8px 14px;} QPushButton:hover{background:#203555;border-color:#60a5fa;} QPushButton#primary{background:#2563eb;border-color:#2563eb;font-weight:700;} QPushButton#danger{background:#991b1b;border-color:#ef4444;font-weight:700;}")
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(18, 18, 18, 18)
    layout.setSpacing(12)
    heading = QLabel('Gérer les blocs personnalisés')
    heading.setStyleSheet('font-size:11pt;font-weight:700;color:#f8fafc;')
    layout.addWidget(heading)
    form = QFormLayout()
    chooser = QComboBox()
    chooser.addItems([d.get('name', 'Sans nom') for d in self.custom])
    form.addRow('Bloc :', chooser)
    layout.addLayout(form)
    description = QLabel('')
    description.setWordWrap(True)
    description.setStyleSheet('color:#94a3b8;')
    layout.addWidget(description)

    def refresh_desc():
        i = chooser.currentIndex()
        description.setText(self.custom[i].get('description', '') if 0 <= i < len(self.custom) else '')

    row = QHBoxLayout()
    create = QPushButton('＋  Créer')
    create.setObjectName('primary')
    edit = QPushButton('Modifier')
    edit.setObjectName('primary')
    delete = QPushButton('Supprimer')
    delete.setObjectName('danger')
    close = QPushButton('Fermer')
    for btn in (create, edit, delete):
        row.addWidget(btn)
    row.addStretch()
    row.addWidget(close)
    layout.addLayout(row)

    def refresh_chooser(select_index=None):
        chooser.blockSignals(True)
        chooser.clear()
        chooser.addItems([d.get('name', 'Sans nom') for d in self.custom])
        if self.custom:
            chooser.setCurrentIndex(max(0, min(select_index if select_index is not None else 0, len(self.custom)-1)))
        chooser.blockSignals(False)
        refresh_desc()
        update_buttons()

    def update_buttons(*_):
        has = 0 <= chooser.currentIndex() < len(self.custom)
        edit.setEnabled(has)
        delete.setEnabled(has)
        refresh_desc()

    def do_create():
        editor = CustomDialog(dlg)
        if editor.exec() != QDialog.DialogCode.Accepted:
            return
        value = editor.data()
        if not value.get('name', '').strip():
            msg_warning(dlg, 'Bloc personnalisé', 'Le nom du bloc ne peut pas être vide.')
            return
        self.custom.append(value)
        if not self.save_custom():
            self.custom.pop()
            return
        self.populate()
        refresh_chooser(len(self.custom)-1)
        self.status('Bloc personnalisé créé et enregistré.')

    def do_edit():
        index = chooser.currentIndex()
        if self._v25_edit_custom_definition(index, dlg):
            refresh_chooser(index)

    def do_delete():
        index = chooser.currentIndex()
        if not (0 <= index < len(self.custom)):
            return
        name = self.custom[index].get('name', 'ce bloc')
        if msg_question(dlg, 'Supprimer le bloc', f'Voulez-vous vraiment supprimer « {name} » de la bibliothèque ?\n\nLes blocs déjà placés dans un organigramme ne seront pas supprimés.') != QMessageBox.StandardButton.Yes:
            return
        removed = self.custom.pop(index)
        if not self.save_custom():
            self.custom.insert(index, removed)
            return
        self.populate()
        refresh_chooser(min(index, len(self.custom)-1) if self.custom else None)
        self.status('Bloc retiré de la bibliothèque.')
        if not self.custom:
            dlg.accept()

    chooser.currentIndexChanged.connect(update_buttons)
    create.clicked.connect(do_create)
    edit.clicked.connect(do_edit)
    delete.clicked.connect(do_delete)
    close.clicked.connect(dlg.reject)
    refresh_chooser(0)
    dlg.exec()
    self.populate()

def _main_create_custom_v25(self):
    dlg = CustomDialog(self)
    if dlg.exec() != QDialog.DialogCode.Accepted:
        return
    value = dlg.data()
    if not value.get('name', '').strip():
        msg_warning(self, 'Bloc personnalisé', 'Donne un nom au bloc.')
        return
    self.custom.append(value)
    if not self.save_custom():
        self.custom.pop()
        return
    self.populate()
    self.status('Bloc personnalisé créé et enregistré dans la bibliothèque.')


Main.save_custom = _main_save_custom_v25
Main._v25_edit_custom_definition = _main_edit_custom_definition_v25
Main.manage_custom = _main_manage_custom_v25
Main.create_custom = _main_create_custom_v25


# 3) Menus contextuels : clic droit sur un bloc posé, ou sur un bloc personnalisé
#    du volet droit. Aucune action supplémentaire au clic gauche.
def _main_show_node_context_menu_v25(self, node, global_pos):
    if not isinstance(node, Node) or node not in self.canvas.nodes():
        return
    if not node.isSelected():
        self.canvas.scene.clearSelection()
        node.setSelected(True)
    self.selected = node
    self.show_properties(node)
    menu = QMenu(self)
    menu.setStyleSheet(_dialog_style() + 'QMenu::item{padding:8px 22px 8px 12px;}')
    edit_action = menu.addAction(_v24_icon('pencil', None, 16), 'Modifier le bloc…')
    duplicate_action = menu.addAction(_v24_icon('copy', None, 16), 'Dupliquer')
    menu.addSeparator()
    delete_action = menu.addAction(_v24_icon('trash', '#ef4444', 16), 'Supprimer…')
    chosen = menu.exec(global_pos)
    if chosen is edit_action:
        self.edit_selected()
    elif chosen is duplicate_action:
        new_node = self.canvas.add_node(node.title, node.kind, node.cat, dict(node.p), node.code,
                                        pos=(node.x()+35, node.y()+35), color=node.custom_color)
        self.canvas.scene.clearSelection()
        new_node.setSelected(True)
        self.selected = new_node
        self.show_properties(new_node)
        self.generate()
        self.save_history()
        self.status('Bloc dupliqué : ' + new_node.title)
    elif chosen is delete_action:
        if msg_question(self, 'Supprimer le bloc', f'Voulez-vous vraiment supprimer « {node.title} » de l’organigramme ?') == QMessageBox.StandardButton.Yes:
            self.canvas.remove_node(node)
            if self.selected is node:
                self.selected = None
            self.show_properties(None)
            self.generate()
            self.save_history()
            self.status('Bloc supprimé de l’organigramme.')


def _main_custom_context_menu_v25(self, pos):
    item = self.custom_list.itemAt(pos)
    if item is None:
        return
    data = item.data(Qt.ItemDataRole.UserRole)
    if not isinstance(data, dict) or data.get('kind') != 'custom':
        return
    self.custom_list.setCurrentItem(item)
    name = data.get('name', data.get('title', ''))
    index = next((i for i, d in enumerate(self.custom) if d.get('name') == name), -1)
    if index < 0:
        return
    menu = QMenu(self.custom_list)
    menu.setStyleSheet(_dialog_style() + 'QMenu::item{padding:8px 22px 8px 12px;}')
    edit_action = menu.addAction(_v24_icon('pencil', None, 16), 'Modifier')
    add_action = menu.addAction(_v24_icon('plus', None, 16), 'Ajouter à l’organigramme')
    menu.addSeparator()
    delete_action = menu.addAction(_v24_icon('trash', '#ef4444', 16), 'Supprimer…')
    chosen = menu.exec(self.custom_list.viewport().mapToGlobal(pos))
    if chosen is edit_action:
        if self._v25_edit_custom_definition(index, self):
            self.populate()
    elif chosen is add_action:
        self.add_custom_from_list(item)
    elif chosen is delete_action:
        current = self.custom[index].get('name', 'ce bloc')
        if msg_question(self, 'Supprimer le bloc', f'Voulez-vous vraiment supprimer « {current} » de la bibliothèque ?\n\nLes blocs déjà placés ne seront pas supprimés.') == QMessageBox.StandardButton.Yes:
            removed = self.custom.pop(index)
            if self.save_custom():
                self.populate()
                self.status('Bloc personnalisé supprimé de la bibliothèque.')
            else:
                self.custom.insert(index, removed)


def _canvas_mouse_press_v25(self, event):
    if event.button() == Qt.MouseButton.RightButton:
        try:
            pos = event.position().toPoint()
        except Exception:
            pos = event.pos()
        item = self.itemAt(pos)
        if isinstance(item, Socket):
            item = item.node
        if isinstance(item, Node):
            main = self.parentWidget()
            while main is not None and not hasattr(main, 'show_node_context_menu'):
                main = main.parentWidget()
            if main is not None:
                main.show_node_context_menu(item, self.mapToGlobal(pos))
                event.accept()
                return
    return _canvas_mouse_press_v25_original(self, event)

_canvas_mouse_press_v25_original = Canvas.mousePressEvent
Canvas.mousePressEvent = _canvas_mouse_press_v25
Main.show_node_context_menu = _main_show_node_context_menu_v25
Main._v25_custom_context_menu = _main_custom_context_menu_v25


# 4) Après construction de l'interface, activer le menu clic droit et remplacer
#    l'étoile générique du volet Propriétés par le logo circulaire du fournisseur IA.
_main_build_v25_original = Main._L0_build

def _main_build_v25(self):
    _main_build_v25_original(self)
    try:
        self.custom_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.custom_list.customContextMenuRequested.connect(self._v25_custom_context_menu)
    except Exception as exc:
        _v21_log('Menu contextuel bibliothèque personnalisée : ' + repr(exc))
    try:
        self.port.setMinimumWidth(112)
        self.port.setMaximumWidth(210)
        self.port.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
    except Exception:
        pass
    try:
        old = self.ai_switch_btn
        parent = old.parentWidget()
        layout = parent.layout() if parent else None
        index = layout.indexOf(old) if layout else -1
        provider = self.ai_panel.provider_base(self.ai_panel.current) or self.ai_panel.current or 'UNO Studio'
        logo = AILogoButton(provider, parent)
        logo.setFixedSize(36, 36)
        logo.setToolTip('Ouvrir l’assistant IA')
        logo.clicked.connect(lambda: self.show_right_page(True))
        if layout is not None and index >= 0:
            layout.removeWidget(old)
            layout.insertWidget(index, logo)
        old.deleteLater()
        self.ai_switch_btn = logo
    except Exception as exc:
        _v21_log('Logo assistant du volet Propriétés : ' + repr(exc))

Main._L0_build = _main_build_v25


# 5) Dans l'en-tête IA : bouton retour Propriétés, logo circulaire réel du fournisseur,
#    commandes en icônes uniquement (y compris Options, sans libellé rectangulaire).
_aipanel_thread_v25_original = AIPanel._v25_thread_layout

def _aipanel_update_provider_logo_v25(self):
    try:
        name = getattr(self, 'current', '') or ''
        provider = (self.provider_base(name) or name or 'UNO Studio')
        logo = getattr(self, '_v25_provider_logo', None)
        if logo is not None:
            if getattr(logo, 'provider', None) != provider:
                logo.provider = provider
                logo.update()
            logo.setToolTip(self.display_name(name) if name else 'Assistant IA')
            logo.setEnabled(bool(name))
        main_logo = getattr(getattr(self, 'main', None), 'ai_switch_btn', None)
        if isinstance(main_logo, AILogoButton):
            if getattr(main_logo, 'provider', None) != provider:
                main_logo.provider = provider
                main_logo.update()
            main_logo.setToolTip('Ouvrir l’assistant IA' + ((' — ' + self.display_name(name)) if name else ''))
    except Exception:
        pass


def _aipanel_style_input_v25(self):
    try:
        action_widget = self.mic_btn.parentWidget()
        action_layout = action_widget.layout() if action_widget else None
        if action_layout is not None and hasattr(action_layout, 'setDirection'):
            action_layout.setDirection(QBoxLayout.Direction.LeftToRight)
        action_widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.mic_btn.setFixedSize(44, 44)
        self.mic_btn.setIcon(make_ai_icon('mic', '#ffffff'))
        self.mic_btn.setIconSize(QSize(20, 20))
        self.mic_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:22px;padding:0;} QPushButton:hover{background:#1d4ed8;} QPushButton:checked{background:#1e40af;}')
        self.send_btn.setFixedSize(44, 44)
        if not getattr(self, '_v25_send_animating', False):
            self.send_btn.setText('')
            self.send_btn.setIcon(_v24_icon('send', '#ffffff', 19))
            self.send_btn.setIconSize(QSize(19, 19))
        self.send_btn.setStyleSheet('QPushButton{background:#2563eb;color:#ffffff;border:0;border-radius:22px;padding:0;} QPushButton:hover{background:#1d4ed8;} QPushButton:disabled{background:#1e293b;color:#64748b;}')
    except Exception as exc:
        _v21_log('Barre de saisie IA V25.1 : ' + repr(exc))


def _aipanel_thread_v25(self):
    _aipanel_thread_v25_original(self)
    try:
        if not getattr(self, '_v25_header_fixed', False):
            header = getattr(self, '_v25_hdr', None)
            hl = header.layout() if header else None
            if hl is None:
                return
            widgets = []
            while hl.count():
                entry = hl.takeAt(0)
                widget = entry.widget()
                if widget is not None:
                    widgets.append(widget)
            title = next((w for w in widgets if isinstance(w, QLabel) and w.text() == 'Assistant IA'), None)
            old_star = next((w for w in widgets if isinstance(w, QLabel) and w is not title), None)
            old_chip = getattr(self, '_v25_chip', None)
            new_btn = next((w for w in widgets if isinstance(w, QPushButton) and 'Nouvelle discussion' in w.toolTip()), None)
            history_btn = next((w for w in widgets if isinstance(w, QPushButton) and 'Historique des discussions' in w.toolTip()), None)
            options_btn = next((w for w in widgets if isinstance(w, QPushButton) and 'Actions rapides' in w.toolTip()), None)

            info_btn = QPushButton('ⓘ', header)
            info_btn.setFixedSize(34, 34)
            info_btn.setToolTip('Revenir aux propriétés et aux informations du bloc sélectionné')
            info_btn.setStyleSheet('QPushButton{background:#162238;color:#e2e8f0;border:1px solid #475569;border-radius:17px;font-size:16pt;font-weight:700;padding:0;} QPushButton:hover{background:#203555;border-color:#60a5fa;}')
            info_btn.clicked.connect(lambda: self.main.show_right_page(False))
            provider = self.provider_base(self.current) or self.current or 'UNO Studio'
            provider_logo = AILogoButton(provider, header)
            provider_logo.setFixedSize(38, 38)
            provider_logo.setToolTip(self.display_name(self.current) if self.current else 'Assistant IA')
            provider_logo.clicked.connect(self.show_provider_menu)

            if old_star is not None:
                old_star.deleteLater()
            if old_chip is not None:
                old_chip.deleteLater()
            self._v25_chip = None
            hl.addWidget(info_btn)
            hl.addWidget(provider_logo)
            if title is not None:
                title.setVisible(True)
                hl.addWidget(title)
            hl.addStretch(1)
            for btn in (new_btn, history_btn, options_btn):
                if btn is not None:
                    hl.addWidget(btn)
            if options_btn is not None:
                options_btn.setText('')
                options_btn.setFixedSize(36, 34)
                options_btn.setIcon(_v24_icon('sliders', None, 18))
                options_btn.setIconSize(QSize(18, 18))
                options_btn.setToolTip('Options de l’assistant')
            self._v25_info_btn = info_btn
            self._v25_provider_logo = provider_logo
            self._v25_new_btn = new_btn
            self._v25_history_btn = history_btn
            self._v25_options_btn = options_btn
            self._v25_header_fixed = True
            header.setVisible(True)
        _aipanel_update_provider_logo_v25(self)
        _aipanel_style_input_v25(self)
    except Exception as exc:
        _v21_log('En-tête IA V25.1 : ' + repr(exc))


def _aipanel_enforce_v25(self):
    try:
        # Masquer l'ancien bandeau interne, remplacé par l'en-tête compact V25.1.
        names = ('info_btn', 'arrow_btn', 'discussion_btn', 'settings_btn', 'title_star', 'title_label', 'current_ai_label', 'context', 'explain_btn', 'analyze_btn')
        for name in names:
            widget = getattr(self, name, None)
            if widget is not None:
                widget.hide()
        logo_row = getattr(self, 'logo_row', None)
        if logo_row is not None:
            for i in range(logo_row.count()):
                widget = logo_row.itemAt(i).widget()
                if widget is not None:
                    widget.hide()
        header = getattr(self, '_v25_hdr', None)
        if header is not None:
            header.show()
        _aipanel_update_provider_logo_v25(self)
        _aipanel_style_input_v25(self)
    except RuntimeError:
        pass
    except Exception as exc:
        _v21_log('Actualisation en-tête IA V25.1 : ' + repr(exc))

_aipanel_show_provider_menu_v25_original = AIPanel.show_provider_menu

def _aipanel_show_provider_menu_v25(self):
    previous = getattr(self, '_v25_chip', None)
    anchor = getattr(self, '_v25_provider_logo', None)
    try:
        if anchor is not None:
            self._v25_chip = anchor
        return _aipanel_show_provider_menu_v25_original(self)
    finally:
        self._v25_chip = previous

AIPanel._v25_thread_layout = _aipanel_thread_v25
AIPanel._v25_enforce = _aipanel_enforce_v25
AIPanel.show_provider_menu = _aipanel_show_provider_menu_v25

# Horizontalement aligner les deux actions de saisie après la construction initiale.
_aipanel_apply_chat_layout_v25_original = AIPanel._apply_v18_chat_layout

def _aipanel_apply_chat_layout_v25(self):
    _aipanel_apply_chat_layout_v25_original(self)
    _aipanel_style_input_v25(self)

AIPanel._apply_v18_chat_layout = _aipanel_apply_chat_layout_v25

# L'animation du bouton Envoyer garde ses indicateurs de chargement, puis revient à l'icône.
_aipanel_animate_send_v25_original = AIPanel._animate_send_button

def _aipanel_animate_send_v25(self):
    _aipanel_animate_send_v25_original(self)
    try:
        self._v25_send_animating = bool(getattr(self, '_request_busy', False))
        if self._v25_send_animating:
            self.send_btn.setIcon(QIcon())
        else:
            self.send_btn.setText('')
            self.send_btn.setIcon(_v24_icon('send', '#ffffff', 19))
            self.send_btn.setIconSize(QSize(19, 19))
    except Exception:
        pass

_aipanel_stop_send_v25_original = AIPanel._stop_send_animation

def _aipanel_stop_send_v25(self):
    _aipanel_stop_send_v25_original(self)
    try:
        self._v25_send_animating = False
        self.send_btn.setText('')
        self.send_btn.setIcon(_v24_icon('send', '#ffffff', 19))
        self.send_btn.setIconSize(QSize(19, 19))
    except Exception:
        pass

AIPanel._animate_send_button = _aipanel_animate_send_v25
AIPanel._stop_send_animation = _aipanel_stop_send_v25


# 6) Nettoyer la lecture vocale : ne pas prononcer les mentions de copyright,
#    les listes de sources/citations, les URL ni les marqueurs techniques.
_aipanel_speech_plain_v25_original = AIPanel._speech_plain_text

def _aipanel_speech_plain_v25(self, text):
    value = _aipanel_speech_plain_v25_original(self, text or '')
    value = re.sub(r'.*?', ' ', value, flags=re.S)
    value = re.sub(r'\[(?:\s*\d+(?:\s*[,;–-]\s*\d+)*\s*)\]', ' ', value)
    value = re.sub(r'\[\s*(?:source|sources|citation|référence|references?)\s*[^\]]*\]', ' ', value, flags=re.I)
    value = re.sub(r'https?://\S+', ' ', value, flags=re.I)
    lines = []
    in_sources = False
    for raw in value.splitlines():
        line = raw.strip()
        if not line:
            in_sources = False
            continue
        if re.match(r'^(?:sources?|références?|references?|bibliographie|liens? utiles?)(?:\s*:|\s*$)', line, flags=re.I):
            in_sources = True
            continue
        if in_sources:
            continue
        if re.search(r'(?:copyright|©|all rights reserved|tous droits réservés|droits d’auteur|droits d\x27auteur|mentions légales|propulsé par|powered by|generated by)', line, flags=re.I):
            continue
        if re.match(r'^(?:\[?\d+\]?\s*[.)-]|[-•]\s*\[?\d+\]?\s*https?://)', line):
            continue
        line = re.sub(r'\s{2,}', ' ', line).strip()
        if line:
            lines.append(line)
    return '\n'.join(lines).strip()

AIPanel._speech_plain_text = _aipanel_speech_plain_v25


# 7) Le contexte transmis à l'IA contient aussi les liaisons et les branches du logigramme.
_aipanel_build_context_v25_original = AIPanel.build_context

def _aipanel_build_context_v25(self):
    result = _aipanel_build_context_v25_original(self)
    try:
        wires = []
        for wire in self.main.canvas.wires:
            a = getattr(getattr(wire, 'a', None), 'node', None)
            b = getattr(getattr(wire, 'b', None), 'node', None)
            if a is None or b is None:
                continue
            branch = getattr(wire.a, 'branch', None)
            wires.append({'de': a.title, 'vers': b.title, 'branche': branch or 'sortie'})
        result += '\n\nLiaisons du logigramme :\n' + json.dumps(wires, ensure_ascii=False)
    except Exception as exc:
        _v21_log('Contexte liaisons IA V25.1 : ' + repr(exc))
    return result

AIPanel.build_context = _aipanel_build_context_v25


# 8) Mise en page Markdown : tableaux pris en charge et largeur des bulles strictement
#    limitée au viewport pour empêcher les longs tableaux/URLs de déborder.
def _ai_message_to_html_v25(cls, md):
    lines = (md or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    out = []
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append('</ul>')
            in_ul = False
        if in_ol:
            out.append('</ol>')
            in_ol = False

    def cells(line):
        t = line.strip().strip('|')
        return [c.strip() for c in t.split('|')]

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            close_lists()
            i += 1
            continue
        if i + 1 < len(lines) and '|' in line and '|' in lines[i+1]:
            headers = cells(line)
            separators = cells(lines[i+1])
            if len(headers) == len(separators) and all(re.fullmatch(r':?-{3,}:?', c.replace(' ', '')) for c in separators):
                close_lists()
                out.append('<table><thead><tr>')
                for cell in headers:
                    out.append('<th>' + cls._inline(cell) + '</th>')
                out.append('</tr></thead><tbody>')
                i += 2
                while i < len(lines) and '|' in lines[i] and lines[i].strip():
                    row = cells(lines[i])
                    row = (row + [''] * len(headers))[:len(headers)]
                    out.append('<tr>')
                    for cell in row:
                        out.append('<td>' + cls._inline(cell) + '</td>')
                    out.append('</tr>')
                    i += 1
                out.append('</tbody></table>')
                continue
        if re.match(r'^\s*([-*_])\s*(?:[-*_]\s*){2,}$', line):
            close_lists(); out.append('<hr class="sep">'); i += 1; continue
        m = re.match(r'^\s*(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if m:
            close_lists(); level = min(4, len(m.group(1))); out.append(f'<h{level}>' + cls._inline(m.group(2)) + f'</h{level}>'); i += 1; continue
        if re.match(r'^\s*>\s?', line):
            close_lists(); txt = re.sub(r'^\s*>\s?', '', line); out.append('<div class="quote">' + cls._inline(txt) + '</div>'); i += 1; continue
        m = re.match(r'^\s*[-•]\s+(.+)$', line)
        if m:
            if in_ol: out.append('</ol>'); in_ol = False
            if not in_ul: out.append('<ul>'); in_ul = True
            out.append('<li>' + cls._inline(m.group(1)) + '</li>'); i += 1; continue
        m = re.match(r'^\s*\d+[.)]\s+(.+)$', line)
        if m:
            if in_ul: out.append('</ul>'); in_ul = False
            if not in_ol: out.append('<ol>'); in_ol = True
            out.append('<li>' + cls._inline(m.group(1)) + '</li>'); i += 1; continue
        close_lists(); out.append('<p>' + cls._inline(line) + '</p>'); i += 1
    close_lists()
    css = """<style>
    body{font-family:"Segoe UI";font-size:10pt;color:#f1f5f9;background:transparent;line-height:1.42;margin:2px;max-width:100%;}
    p{margin:5px 0;white-space:normal;overflow-wrap:anywhere;word-wrap:break-word;}
    h1,h2,h3,h4{margin:9px 0 5px;color:#f8fafc;white-space:normal;overflow-wrap:anywhere;}h1{font-size:15pt;}h2{font-size:13pt;}h3{font-size:11.5pt;}h4{font-size:10.5pt;}
    ul,ol{margin:4px 0 6px 18px;padding:0;}li{margin:2px 0;overflow-wrap:anywhere;}
    strong{font-weight:700;color:#ffffff;}em{color:#dbeafe;}
    code{background:#162238;color:#fde68a;border:1px solid #334155;border-radius:4px;padding:1px 4px;font-family:Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;}
    .quote{border-left:3px solid #64748b;padding:2px 0 2px 11px;margin:7px 0;color:#cbd5e1;overflow-wrap:anywhere;}
    hr.sep{border:0;border-top:1px solid #475569;margin:12px 0;}
    a{color:#93c5fd;overflow-wrap:anywhere;}
    table{border-collapse:collapse;width:100%;table-layout:fixed;margin:8px 0;}
    th,td{border:1px solid #475569;padding:5px 7px;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;word-wrap:break-word;}
    th{background:#162238;color:#ffffff;}td{background:transparent;color:#e5e7eb;}
    </style>"""
    return css + ''.join(out)

AIMessageText._to_html = classmethod(_ai_message_to_html_v25)


def _ai_message_chat_viewport_width_v25(self):
    try:
        parent = self.parentWidget()
        while parent is not None and not isinstance(parent, QScrollArea):
            parent = parent.parentWidget()
        if isinstance(parent, QScrollArea):
            return max(170, parent.viewport().width() - parent.verticalScrollBar().width() - 12)
    except Exception:
        pass
    try:
        return max(170, self.parentWidget().width() - 20)
    except Exception:
        return 600


def _ai_message_responsive_widths_v25(self):
    available = _ai_message_chat_viewport_width_v25(self)
    if self.role == 'assistant':
        return max(160, min(1000, available - 4, int(available * 0.96)))
    try:
        fm = QFontMetrics(self.font())
        longest = max((fm.horizontalAdvance(x) for x in (self.message_text or 'Bonjour').splitlines()), default=0)
        return max(150, min(int(available * 0.88), longest + 56))
    except Exception:
        return max(150, int(available * 0.84))


def _ai_message_reflow_v25(self):
    try:
        available = _ai_message_chat_viewport_width_v25(self)
        width = max(160, min(1000, available - 4, _ai_message_responsive_widths_v25(self)))
        self.setMinimumWidth(0)
        self.setMaximumWidth(width)
        self.setFixedWidth(width)
        layout = self.layout()
        if layout is not None:
            layout.setContentsMargins(12, 7, 12, 7)
            layout.setSpacing(5)
        for browser in self.findChildren(QTextBrowser):
            browser.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            browser.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
            browser.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
            bw = max(120, width - 24)
            browser.setMinimumWidth(0)
            browser.setMaximumWidth(bw)
            browser.setFixedWidth(bw)
            try:
                browser.document().setTextWidth(max(100, bw - 8))
                document_height = float(browser.document().documentLayout().documentSize().height())
            except Exception:
                document_height = 30
            code = browser.objectName() == 'AICodeBlock'
            if code:
                browser.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
                browser.setFixedHeight(max(42, min(440, int(document_height + 20))))
            else:
                browser.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                browser.setFixedHeight(max(30, min(900, int(document_height + 14))))
        if layout is not None:
            layout.activate()
        self.adjustSize()
    except Exception as exc:
        _v21_log('Redimensionnement bulle IA V25.1 : ' + repr(exc))

AIMessageWidget._chat_viewport_width = _ai_message_chat_viewport_width_v25
AIMessageWidget._responsive_widths = _ai_message_responsive_widths_v25
AIMessageWidget._compact_message_height = _ai_message_reflow_v25
AIMessageWidget.refresh_responsive_size = _ai_message_reflow_v25


# 9) Corriger l'ancien signal du bouton de retour en bas du chat : V21 le supprime
#    au profit de _v21_bottom_btn. Ne jamais appeler hide() sur le wrapper C++ supprimé.
def _aipanel_update_last_message_button_v25(self, *_):
    btn = getattr(self, 'v19_bottom_btn', None)
    if btn is None:
        return
    try:
        from shiboken6 import isValid as _shiboken_is_valid
        if not _shiboken_is_valid(btn):
            self.v19_bottom_btn = None
            return
        bar = self.chat_scroll.verticalScrollBar()
        btn.setVisible(bool(bar.maximum() - bar.value() > 45 and self.current))
    except RuntimeError:
        self.v19_bottom_btn = None
    except Exception as exc:
        _v21_log('Bouton ancien retour chat V25.1 : ' + repr(exc))


def _aipanel_update_bottom_btn_v21_v25(self, *_):
    btn = getattr(self, '_v21_bottom_btn', None)
    if btn is None:
        return
    try:
        from shiboken6 import isValid as _shiboken_is_valid
        if not _shiboken_is_valid(btn):
            self._v21_bottom_btn = None
            return
        bar = self.chat_scroll.verticalScrollBar()
        btn.setVisible(bool(self.current and bar.maximum() - bar.value() > 40))
        self._v21_position_bottom_button()
    except RuntimeError:
        self._v21_bottom_btn = None
    except Exception as exc:
        _v21_log('Bouton retour chat V21.1 V25.1 : ' + repr(exc))

AIPanel._update_last_message_button = _aipanel_update_last_message_button_v25
AIPanel._update_bottom_btn_v21 = _aipanel_update_bottom_btn_v21_v25


# 10) Arduino CLI peut se trouver dans le dossier parent du sous-dossier « vertions ».
def _main_find_arduino_cli_v25(self):
    configured = str(getattr(self, '_v18_prefs', {}).get('arduino_cli_path', '') or '').strip()
    if configured and Path(configured).is_file():
        return configured
    exe = 'arduino-cli.exe' if os.name == 'nt' else 'arduino-cli'
    candidates = [shutil.which('arduino-cli')]
    for folder in (BASE, BASE.parent, BASE.parent.parent):
        candidates.extend([str(folder / exe), str(folder / 'outils' / exe)])
    local = Path(os.environ.get('LOCALAPPDATA', ''))
    pf = Path(os.environ.get('PROGRAMFILES', ''))
    candidates.extend([
        str(local / 'Programs' / 'Arduino IDE' / 'resources' / 'app' / 'lib' / 'backend' / 'resources' / 'arduino-cli.exe'),
        str(pf / 'Arduino IDE' / 'resources' / 'app' / 'lib' / 'backend' / 'resources' / 'arduino-cli.exe'),
    ])
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return None

Main._L0_find_arduino_cli = _main_find_arduino_cli_v25


def _v24_find_cli_light_v25():
    try:
        d = json.loads(SETTINGS_FILE.read_text(encoding='utf-8'))
        p = str((d or {}).get('arduino_cli_path', '') or '').strip()
        if p and Path(p).is_file():
            return p
    except Exception:
        pass
    exe = 'arduino-cli.exe' if os.name == 'nt' else 'arduino-cli'
    for folder in (BASE, BASE.parent, BASE.parent.parent):
        for candidate in (folder / exe, folder / 'outils' / exe):
            if candidate.is_file():
                return str(candidate)
    return shutil.which('arduino-cli')

_v24_find_cli_light = _v24_find_cli_light_v25


# ======================================================================
# V26 — panneau IA détachable, en-tête compact et discussion améliorée.
# Le panneau AIPanel lui-même est déplacé dans une fenêtre secondaire :
# historique, fournisseur, contexte, requêtes et réponses restent partagés.
# ======================================================================

# 1) Le bouton IA de la page Propriétés utilise une icône générique (cerveau),
#    jamais le logo du fournisseur actuellement sélectionné.
_main_build_v26_original = Main._L0_build

def _main_build_v26(self):
    _main_build_v26_original(self)
    try:
        old = getattr(self, 'ai_switch_btn', None)
        parent = old.parentWidget() if old is not None else None
        layout = parent.layout() if parent is not None else None
        index = layout.indexOf(old) if layout is not None else -1
        btn = QPushButton(parent)
        btn.setObjectName('genericAiSwitchButton')
        btn.setFixedSize(36, 36)
        btn.setIcon(_v24_icon('brain', '#64748b' if _v211_exec_light(self) else '#e2e8f0', 21))
        btn.setIconSize(QSize(21, 21))
        btn.setToolTip('Ouvrir le volet IA')
        btn.setAccessibleName('Ouvrir le volet IA')
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(
            'QPushButton#genericAiSwitchButton{background:#ffffff;color:#334155;border:1px solid #cbd5e1;border-radius:18px;padding:0;}'
            'QPushButton#genericAiSwitchButton:hover{background:#eff6ff;border-color:#2563eb;}'
            if _v211_exec_light(self) else
            'QPushButton#genericAiSwitchButton{background:#162238;color:#e2e8f0;border:1px solid #475569;border-radius:18px;padding:0;}'
            'QPushButton#genericAiSwitchButton:hover{background:#203555;border-color:#60a5fa;}'
        )
        btn.clicked.connect(lambda: self.show_right_page(True))
        if layout is not None and index >= 0:
            layout.removeWidget(old)
            layout.insertWidget(index, btn)
        if old is not None:
            old.deleteLater()
        self.ai_switch_btn = btn
    except Exception as exc:
        _v21_log('Bouton IA générique V26 : ' + repr(exc))

Main._L0_build = _main_build_v26


# 2) Fenêtre flottante : elle héberge le même AIPanel (pas une copie), donc
#    les messages, conversations, fournisseurs et appels API sont communs.
class _V26AIPopoutWindow(QMainWindow):
    def __init__(self, main):
        super().__init__(main, Qt.WindowType.Window)
        self.main = main
        self.setObjectName('UNOStudioAIPopout')
        self.setWindowTitle('UNO Studio — volet IA')
        self.setMinimumSize(560, 460)
        self.resize(880, 760)
        try:
            self.setWindowIcon(main.windowIcon())
        except Exception:
            pass
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

    def closeEvent(self, event):
        try:
            if not getattr(self, '_v26_releasing', False):
                self.main._v26_reattach_ai_panel(self)
        except Exception as exc:
            _v21_log('Rattachement du volet IA V26 : ' + repr(exc))
        event.accept()


def _main_open_ai_panel_window_v26(self):
    try:
        win = getattr(self, '_v26_ai_popout', None)
        if win is not None:
            try:
                win.show()
                win.raise_()
                win.activateWindow()
                return
            except RuntimeError:
                self._v26_ai_popout = None
        panel = getattr(self, 'ai_panel', None)
        if panel is None:
            return
        self.right_stack.removeWidget(panel)
        # Le volet Propriétés reste visible dans UNO Studio pendant que l'IA
        # s'ouvre dans sa propre fenêtre.
        try:
            self.right_stack.setCurrentIndex(0)
        except Exception:
            pass
        win = _V26AIPopoutWindow(self)
        self._v26_ai_popout = win
        win.setCentralWidget(panel)
        try:
            name = panel.display_name(panel.current) if panel.current else 'IA'
            win.setWindowTitle('UNO Studio — ' + name)
        except Exception:
            pass
        # Place la fenêtre à côté de la fenêtre principale ; l'utilisateur
        # peut ensuite la déplacer sur un second écran.
        try:
            g = self.frameGeometry()
            win.move(g.topRight() + QPoint(14, 0))
        except Exception:
            pass
        win.show()
        win.raise_()
        win.activateWindow()
        QTimer.singleShot(80, panel._v26_apply_chat_theme)
    except Exception as exc:
        _v21_log('Ouverture du volet IA détaché V26 : ' + repr(exc))
        msg_warning(self, 'Volet IA', 'Impossible d’ouvrir le volet IA dans une fenêtre séparée.\n\n' + str(exc))


def _main_reattach_ai_panel_v26(self, window=None):
    try:
        win = window or getattr(self, '_v26_ai_popout', None)
        panel = None
        if win is not None:
            try:
                win._v26_releasing = True
                panel = win.takeCentralWidget()
            except RuntimeError:
                panel = None
        if panel is None:
            panel = getattr(self, 'ai_panel', None)
        if panel is None:
            self._v26_ai_popout = None
            return
        if self.right_stack.indexOf(panel) < 0:
            self.right_stack.addWidget(panel)
        self.ai_panel = panel
        self._v26_ai_popout = None
        # À la fermeture de la fenêtre secondaire, l'IA revient dans le volet
        # droit et celui-ci est rendu visible.
        if hasattr(self, 'right_panel'):
            self.right_panel.setVisible(True)
        if hasattr(self, '_right_hidden'):
            self._right_hidden = False
        try:
            sizes = self.main_split.sizes()
            if len(sizes) >= 3 and sizes[2] <= 0:
                right_width = max(280, int(getattr(self, '_right_width', 320)))
                total = max(sum(sizes), 900)
                center = max(420, total - (sizes[0] if sizes else 245) - right_width)
                self.main_split.setSizes([sizes[0] if sizes else 245, center, right_width])
        except Exception:
            pass
        self.show_right_page(True)
        QTimer.singleShot(80, panel._v26_apply_chat_theme)
    except Exception as exc:
        _v21_log('Fermeture/rattachement du volet IA V26 : ' + repr(exc))


Main.open_ai_panel_window = _main_open_ai_panel_window_v26
Main._v26_reattach_ai_panel = _main_reattach_ai_panel_v26

_main_show_right_page_v26_original = Main.show_right_page

def _main_show_right_page_v26(self, ai=True):
    if ai:
        win = getattr(self, '_v26_ai_popout', None)
        if win is not None:
            try:
                win.show()
                win.raise_()
                win.activateWindow()
                self.ai_panel.update_context()
                return
            except RuntimeError:
                self._v26_ai_popout = None
    return _main_show_right_page_v26_original(self, ai)

Main.show_right_page = _main_show_right_page_v26


# 3) Le titre « Assistant IA » est supprimé de l'en-tête. Le logo réel du
#    fournisseur (Gemini, Mistral, OpenAI, Claude ou profil personnalisé)
#    reste présent et continue d'ouvrir le sélecteur d'IA.
_aipanel_thread_v26_original = AIPanel._v25_thread_layout
_aipanel_enforce_v26_original = AIPanel._v25_enforce

def _aipanel_remove_header_title_v26(self):
    try:
        header = getattr(self, '_v25_hdr', None)
        layout = header.layout() if header is not None else None
        if layout is None:
            return
        for i in range(layout.count() - 1, -1, -1):
            widget = layout.itemAt(i).widget()
            if isinstance(widget, QLabel) and (widget.text() or '').strip().lower() == 'assistant ia':
                layout.removeWidget(widget)
                widget.hide()
                widget.deleteLater()
        provider_logo = getattr(self, '_v25_provider_logo', None)
        if provider_logo is not None:
            provider_logo.show()
        info_btn = getattr(self, '_v25_info_btn', None)
        if info_btn is not None:
            info_btn.setToolTip('Revenir aux propriétés')
    except Exception as exc:
        _v21_log('En-tête compact IA V26 : ' + repr(exc))


def _aipanel_thread_v26(self):
    _aipanel_thread_v26_original(self)
    _aipanel_remove_header_title_v26(self)
    QTimer.singleShot(0, self._v26_apply_chat_theme)


def _aipanel_enforce_v26(self):
    _aipanel_enforce_v26_original(self)
    _aipanel_remove_header_title_v26(self)

AIPanel._v25_thread_layout = _aipanel_thread_v26
AIPanel._v25_enforce = _aipanel_enforce_v26


# 4) Menu Options : suppression de « Relire la dernière réponse » et ajout,
#    tout en bas, de l'action permettant de détacher/rattacher le même panneau.
def _aipanel_show_options_menu_v26(self):
    menu = QMenu(self)
    light = _v211_exec_light(self.main)
    panel_bg = '#ffffff' if light else '#0b1220'
    panel_fg = '#1f2937' if light else '#f8fafc'
    border = '#cbd5e1' if light else '#334155'
    menu.setStyleSheet(
        f'QMenu{{background:{panel_bg};color:{panel_fg};border:1px solid {border};padding:6px;}}'
        f'QMenu::item{{padding:8px 24px 8px 12px;}}'
        f'QMenu::item:selected{{background:#2563eb;color:#ffffff;}}'
        f'QMenu::separator{{height:1px;background:{border};margin:6px 8px;}}'
        f'QMenu::item:disabled{{color:#94a3b8;font-weight:700;}}'
    )
    cur = self.current

    def head(parent, text):
        action = QAction(text, parent)
        action.setEnabled(False)
        parent.addAction(action)

    def act(parent, text, fn, icon=None, checked=None):
        action = QAction(text, parent)
        if icon:
            action.setIcon(_v24_icon(icon, None, 16))
        if checked is not None:
            action.setCheckable(True)
            action.setChecked(bool(checked))
        action.triggered.connect(lambda _=False, f=fn: f())
        parent.addAction(action)
        return action

    def settings():
        return self.assistant_settings_for(cur) if cur else dict(self.DEFAULT_ASSISTANT_SETTINGS)

    def toggle(key):
        if not cur:
            return
        value = self.assistant_settings_for(cur)
        value[key] = not value.get(key, False)
        self.save_assistant_settings(cur, value)
        self.update_context()

    def set_value(key, value):
        if cur:
            values = self.assistant_settings_for(cur)
            values[key] = value
            self.save_assistant_settings(cur, values)

    state = settings()
    head(menu, 'ACTIONS RAPIDES')
    act(menu, 'Expliquer le bloc sélectionné', self.explain_selected_block, 'bulb')
    act(menu, 'Analyser mon programme', self.analyze_program, 'search')
    act(menu, 'Corriger la dernière erreur de compilation', lambda: self.send_prompt('Corrige la dernière erreur de compilation de mon programme : explique la cause simplement, puis indique précisément quels blocs ou quels paramètres modifier. Ne modifie jamais directement le programme.', True), 'wrench')
    act(menu, 'Proposer des améliorations', lambda: self.send_prompt('Propose 3 améliorations simples et utiles pour mon programme actuel (fiabilité, lisibilité, comportement), avec les blocs à ajouter ou modifier.', True), 'sparkle')

    menu.addSeparator()
    head(menu, 'RÉGLAGES DE L’ASSISTANT')
    context_menu = menu.addMenu(_v24_icon('palette', None, 16), 'Ce que l’IA voit')
    for key, label in [('include_block', 'Le bloc sélectionné'), ('include_diagram', 'Le logigramme'), ('include_code', 'Le code généré'), ('include_libraries', 'Les bibliothèques'), ('include_board', 'La carte Arduino'), ('include_compile_errors', 'Les erreurs de compilation'), ('include_serial', 'Le moniteur série')]:
        act(context_menu, label, lambda k=key: toggle(k), None, state.get(key))
    levels = menu.addMenu(_v24_icon('brain', None, 16), 'Niveau des réponses')
    for value in ['Essentiel', 'Standard', 'Avancé', 'Expert Arduino']:
        act(levels, value, lambda v=value: set_value('level', v), None, state.get('level', 'Standard') == value)
    styles = menu.addMenu(_v24_icon('pencil', None, 16), 'Style des réponses')
    for value in ['Simple', 'Normal', 'Détaillé', 'Tutoriel']:
        act(styles, value, lambda v=value: set_value('style', v), None, state.get('style', 'Normal') == value)
    act(menu, 'Instructions de la discussion…' + (' (actives)' if self._v29_instructions_active() else ''), self._v29_open_instructions, 'pencil')
    act(menu, 'Lire les réponses à voix haute automatiquement', lambda: toggle('auto_read'), 'volume', state.get('auto_read'))

    menu.addSeparator()
    head(menu, 'DISCUSSION')
    act(menu, 'Nouvelle discussion', self.new_discussion, 'plus')
    act(menu, 'Historique et recherche…', self.open_history, 'history')
    act(menu, 'Exporter la discussion en texte…', self.export_discussion, 'download')
    act(menu, 'Effacer la discussion en cours…', self.clear_discussion, 'trash')

    menu.addSeparator()
    act(menu, 'Changer d’IA…', self.show_provider_menu, 'bot')
    act(menu, 'Profils, clés et modèles…', self.open_settings, 'gear')

    menu.addSeparator()
    popout = getattr(self.main, '_v26_ai_popout', None)
    if popout is None:
        act(menu, 'Ouvrir le volet IA dans une autre fenêtre', self.main.open_ai_panel_window, 'panel_right')
    else:
        act(menu, 'Rattacher le volet IA à UNO Studio', lambda: popout.close(), 'panel_right')

    anchor = getattr(self, '_v25_hdr', None) or self
    menu.exec(anchor.mapToGlobal(anchor.rect().bottomRight() - QPoint(300, 0)))

AIPanel.show_options_menu = _aipanel_show_options_menu_v26


# 5) Rendu du texte IA : Markdown mieux structuré (titres, paragraphes,
#    listes, tableaux, citations, liens, emphase et code inline), avec couleurs
#    adaptées automatiquement au mode clair/sombre.
def _ai_message_to_html_v26(cls, markdown_text):
    lines = (markdown_text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    output = []
    in_list = None
    paragraph = []
    light = bool(_V23_LIGHT)

    def inline(value):
        value = _html.escape(str(value), quote=False)
        value = re.sub(r'`([^`]+)`', r'<code>\1</code>', value)
        value = re.sub(r'\*\*([^*]+)\*\*|__([^_]+)__', lambda m: '<strong>' + (m.group(1) or m.group(2)) + '</strong>', value)
        value = re.sub(r'~~(.*?)~~', r'<del>\1</del>', value)
        value = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)|(?<!_)_([^_\n]+)_(?!_)', lambda m: '<em>' + (m.group(1) or m.group(2)) + '</em>', value)
        value = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<a href="\2">\1</a>', value)
        value = re.sub(r'(?<!["=])(https?://[^\s<]+)', r'<a href="\1">\1</a>', value)
        return value

    def close_list():
        nonlocal in_list
        if in_list:
            output.append('</' + in_list + '>')
            in_list = None

    def flush_paragraph():
        nonlocal paragraph
        if paragraph:
            output.append('<p>' + '<br>'.join(inline(x) for x in paragraph) + '</p>')
            paragraph = []

    def table_cells(line):
        value = line.strip()
        if value.startswith('|'):
            value = value[1:]
        if value.endswith('|'):
            value = value[:-1]
        return [cell.strip() for cell in value.split('|')]

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush_paragraph(); close_list(); i += 1; continue

        # Table Markdown: | A | B | followed by |---|---|.
        if i + 1 < len(lines) and '|' in line and '|' in lines[i + 1]:
            headers = table_cells(line)
            separators = table_cells(lines[i + 1])
            if len(headers) == len(separators) and headers and all(re.fullmatch(r':?-{3,}:?', c.replace(' ', '')) for c in separators):
                flush_paragraph(); close_list()
                output.append('<table><thead><tr>')
                for cell in headers:
                    output.append('<th>' + inline(cell) + '</th>')
                output.append('</tr></thead><tbody>')
                i += 2
                while i < len(lines) and lines[i].strip() and '|' in lines[i]:
                    cells = table_cells(lines[i])
                    cells = (cells + [''] * len(headers))[:len(headers)]
                    output.append('<tr>' + ''.join('<td>' + inline(cell) + '</td>' for cell in cells) + '</tr>')
                    i += 1
                output.append('</tbody></table>')
                continue

        if re.match(r'^\s*([-*_])\s*(?:[-*_]\s*){2,}$', line):
            flush_paragraph(); close_list(); output.append('<hr>'); i += 1; continue

        heading = re.match(r'^\s*(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if heading:
            flush_paragraph(); close_list()
            level = min(4, len(heading.group(1)))
            output.append(f'<h{level}>' + inline(heading.group(2)) + f'</h{level}>')
            i += 1; continue

        if re.match(r'^\s*>', line):
            flush_paragraph(); close_list()
            quote_lines = []
            while i < len(lines) and re.match(r'^\s*>', lines[i]):
                quote_lines.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            output.append('<blockquote>' + '<br>'.join(inline(x) for x in quote_lines) + '</blockquote>')
            continue

        bullet = re.match(r'^\s*[-+*]\s+(.+)$', line)
        numbered = re.match(r'^\s*\d+[.)]\s+(.+)$', line)
        if bullet or numbered:
            flush_paragraph()
            wanted = 'ul' if bullet else 'ol'
            if in_list != wanted:
                close_list(); output.append('<' + wanted + '>'); in_list = wanted
            content = (bullet or numbered).group(1)
            task = re.match(r'^\[([ xX])\]\s*(.*)$', content)
            if task:
                marker = '☑' if task.group(1).lower() == 'x' else '☐'
                content = marker + ' ' + task.group(2)
            output.append('<li>' + inline(content) + '</li>')
            i += 1; continue

        close_list()
        paragraph.append(line)
        i += 1

    flush_paragraph(); close_list()
    if light:
        text = '#1f2937'; strong = '#111827'; heading = '#0f172a'; subtle = '#475569'
        border = '#d7e0eb'; code_bg = '#f1f5f9'; code_fg = '#7c2d12'; table_head = '#eaf1f8'; quote_border = '#64748b'; link = '#1d4ed8'
    else:
        text = '#e5e7eb'; strong = '#ffffff'; heading = '#f8fafc'; subtle = '#cbd5e1'
        border = '#475569'; code_bg = '#162238'; code_fg = '#fde68a'; table_head = '#162238'; quote_border = '#64748b'; link = '#93c5fd'
    css = f'''<style>
    body{{font-family:"Segoe UI",sans-serif;font-size:10pt;color:{text};background:transparent;line-height:1.48;margin:2px;}}
    p{{margin:5px 0;white-space:normal;overflow-wrap:anywhere;word-wrap:break-word;}}
    h1,h2,h3,h4{{margin:12px 0 6px;color:{heading};font-weight:700;white-space:normal;overflow-wrap:anywhere;}}
    h1{{font-size:16pt;}}h2{{font-size:14pt;}}h3{{font-size:12pt;}}h4{{font-size:11pt;}}
    ul,ol{{margin:5px 0 8px 20px;padding:0;}}li{{margin:3px 0;padding-left:2px;overflow-wrap:anywhere;}}
    strong{{font-weight:700;color:{strong};}}em{{color:{subtle};}}del{{color:{subtle};}}
    code{{background:{code_bg};color:{code_fg};border:1px solid {border};border-radius:4px;padding:1px 5px;font-family:Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;}}
    blockquote{{border-left:3px solid {quote_border};padding:5px 0 5px 11px;margin:8px 0;color:{subtle};background:rgba(100,116,139,0.07);}}
    hr{{border:0;border-top:1px solid {border};margin:12px 0;}}
    a{{color:{link};text-decoration:none;overflow-wrap:anywhere;}}a:hover{{text-decoration:underline;}}
    table{{border-collapse:collapse;width:100%;table-layout:fixed;margin:9px 0;font-size:9.5pt;}}
    th,td{{border:1px solid {border};padding:6px 8px;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;word-break:break-word;}}
    th{{background:{table_head};color:{heading};font-weight:700;}}td{{background:transparent;color:{text};}}
    </style>'''
    return css + ''.join(output)

AIMessageText._to_html = classmethod(_ai_message_to_html_v26)


# 6) Les blocs de code ont aussi une palette dédiée et se redimensionnent
#    sans déborder dans les modes clair et sombre.
_ai_widget_add_assistant_content_v26_original = AIMessageWidget._add_assistant_content

def _ai_widget_add_assistant_content_v26(self, outer, text, copy_callback):
    position = 0
    pattern = re.compile(r'```([^\n`]*)\n?(.*?)```', re.S)
    for match in pattern.finditer(text or ''):
        prose = (text or '')[position:match.start()]
        if prose.strip():
            outer.addWidget(AIMessageText(prose, False, self))
        language = (match.group(1) or '').strip()
        code = (match.group(2) or '').strip('\n')
        block = QFrame(self)
        block.setObjectName('v26CodeCard')
        box = QVBoxLayout(block)
        box.setContentsMargins(8, 7, 8, 7)
        box.setSpacing(5)
        if language:
            language_label = QLabel(language.upper(), block)
            language_label.setStyleSheet('font-size:8pt;font-weight:700;color:#64748b;background:transparent;')
            box.addWidget(language_label)
        viewer = AIMessageText(code, True, block)
        viewer.setObjectName('AICodeBlock')
        viewer._v26_code_source = code
        box.addWidget(viewer)
        copy_code = QPushButton('⧉  Copier le code', block)
        copy_code.setFixedHeight(28)
        copy_code.setToolTip('Copier uniquement ce code')
        copy_code.clicked.connect(lambda checked=False, c=code, b=copy_code: copy_callback(c, b))
        row = QHBoxLayout(); row.addStretch(); row.addWidget(copy_code); box.addLayout(row)
        outer.addWidget(block)
        position = match.end()
    rest = (text or '')[position:]
    if rest.strip() or position == 0:
        outer.addWidget(AIMessageText(rest, False, self))

AIMessageWidget._add_assistant_content = _ai_widget_add_assistant_content_v26

_ai_message_text_init_v26_original = AIMessageText.__init__

def _ai_message_text_init_v26(self, content='', code=False, parent=None):
    _ai_message_text_init_v26_original(self, content, code, parent)
    self._v26_original_content = str(content or '')
    self._v26_is_code = bool(code)
    if code:
        light = bool(_V23_LIGHT)
        bg = '#f1f5f9' if light else '#07101d'
        fg = '#1f2937' if light else '#dbeafe'
        border = '#cbd5e1' if light else '#26364d'
        self.setStyleSheet(f'QTextBrowser{{background:{bg};border:1px solid {border};border-radius:8px;padding:10px;color:{fg};font-family:Consolas,monospace;font-size:9.5pt;}}')
        self.setPlainText(str(content or ''))
    else:
        self.setHtml(self._to_html(str(content or '')))

AIMessageText.__init__ = _ai_message_text_init_v26


def _ai_message_widget_refresh_render_v26(self):
    light = bool(_V23_LIGHT)
    for browser in self.findChildren(QTextBrowser):
        try:
            if getattr(browser, '_v26_is_code', False) or browser.objectName() == 'AICodeBlock':
                source = getattr(browser, '_v26_code_source', getattr(browser, '_v26_original_content', browser.toPlainText()))
                bg = '#f1f5f9' if light else '#07101d'
                fg = '#1f2937' if light else '#dbeafe'
                border = '#cbd5e1' if light else '#26364d'
                browser.setPlainText(source)
                browser.setStyleSheet(f'QTextBrowser{{background:{bg};border:1px solid {border};border-radius:8px;padding:10px;color:{fg};font-family:Consolas,monospace;font-size:9.5pt;}}')
            else:
                source = getattr(browser, '_v26_original_content', browser.toPlainText())
                browser.setHtml(AIMessageText._to_html(source))
                fg = '#1f2937' if light else '#e5e7eb'
                browser.setStyleSheet(f'QTextBrowser{{background:transparent;border:none;padding:0;margin:0;color:{fg};font-size:10pt;}}')
        except Exception:
            pass
    try:
        self._compact_message_height()
    except Exception:
        pass

_ai_widget_apply_theme_v26_original = AIMessageWidget.apply_theme

def _ai_widget_apply_theme_v26(self):
    _ai_widget_apply_theme_v26_original(self)
    _ai_message_widget_refresh_render_v26(self)

_ai_widget_apply_v22_style_v26_original = AIMessageWidget.apply_v22_style

def _ai_widget_apply_v22_style_v26(self):
    _ai_widget_apply_v22_style_v26_original(self)
    _ai_message_widget_refresh_render_v26(self)

AIMessageWidget.apply_theme = _ai_widget_apply_theme_v26
AIMessageWidget.apply_v22_style = _ai_widget_apply_v22_style_v26


# 7) Apparence de la zone de discussion et de saisie harmonisée avec le thème.
def _aipanel_apply_chat_theme_v26(self):
    try:
        light = _v211_exec_light(self.main)
        bg = '#f4f7fb' if light else '#050b14'
        panel = '#ffffff' if light else '#0b1220'
        border = '#cbd5e1' if light else '#26364d'
        text = '#1f2937' if light else '#e5e7eb'
        muted = '#64748b' if light else '#94a3b8'
        self.chat_scroll.setStyleSheet(f'QScrollArea{{background:{bg};border:1px solid {border};border-radius:10px;}} QWidget#message_container{{background:{bg};}}')
        self.message_container.setStyleSheet(f'QWidget#message_container{{background:{bg};}}')
        self.input.setStyleSheet(
            f'QPlainTextEdit{{background:{panel};color:{text};border:1px solid {border};border-radius:15px;padding:10px 12px;font-size:10pt;selection-background-color:#2563eb;}}'
            f'QPlainTextEdit:focus{{border:1px solid #3b82f6;}}'
        )
        self.input.setPlaceholderText('Écrire un message… (Entrée pour envoyer, Maj+Entrée pour une ligne)')
        self.context.setStyleSheet(f'QLabel{{color:{muted};background:{panel};border:1px solid {border};border-radius:8px;padding:7px;}}')
        self.chat_error.setStyleSheet('QLabel{color:#92400e;background:#fffbeb;border:1px solid #f59e0b;border-radius:8px;padding:8px;}' if light else 'QLabel{color:#fbbf24;background:#1f2937;border:1px solid #92400e;border-radius:8px;padding:8px;}')
        for widget in self.message_container.findChildren(AIMessageWidget):
            try:
                widget.apply_theme()
                widget.apply_v22_style()
            except Exception:
                pass
        _aipanel_style_input_v25(self)
        QTimer.singleShot(0, self._v21_reflow)
    except Exception as exc:
        _v21_log('Thème discussion IA V26 : ' + repr(exc))

AIPanel._v26_apply_chat_theme = _aipanel_apply_chat_theme_v26

_main_apply_theme_v26_original = Main._v21_apply_theme

def _main_apply_theme_v26(self):
    result = _main_apply_theme_v26_original(self)
    try:
        light = _v211_exec_light(self)
        button = getattr(self, 'ai_switch_btn', None)
        if button is not None:
            button.setIcon(_v24_icon('brain', '#64748b' if light else '#e2e8f0', 21))
            button.setStyleSheet(
                'QPushButton#genericAiSwitchButton{background:#ffffff;color:#334155;border:1px solid #cbd5e1;border-radius:18px;padding:0;}QPushButton#genericAiSwitchButton:hover{background:#eff6ff;border-color:#2563eb;}'
                if light else
                'QPushButton#genericAiSwitchButton{background:#162238;color:#e2e8f0;border:1px solid #475569;border-radius:18px;padding:0;}QPushButton#genericAiSwitchButton:hover{background:#203555;border-color:#60a5fa;}'
            )
    except Exception:
        pass
    panel = getattr(self, 'ai_panel', None)
    if panel is not None:
        QTimer.singleShot(0, panel._v26_apply_chat_theme)
    return result

Main._v21_apply_theme = _main_apply_theme_v26



# ======================================================================
# V26 — correctifs complémentaires demandés : icône IA, connexion par clic,
# saisie verticale et vraie fenêtre IA indépendante.
# ======================================================================

# 1) Icône générique de l'IA : étoiles / étincelles, plus lisibles qu'un cerveau.
_main_build_before_v26_fix = Main._L0_build

def _main_build_v26_fix(self):
    _main_build_before_v26_fix(self)
    try:
        btn = getattr(self, 'ai_switch_btn', None)
        if btn is not None:
            light = _v211_exec_light(self)
            btn.setIcon(_v24_icon('sparkle', '#64748b' if light else '#e2e8f0', 21))
            btn.setIconSize(QSize(21, 21))
            btn.setToolTip('Ouvrir le volet IA')
            btn.setAccessibleName('Ouvrir le volet IA')
    except Exception as exc:
        _v21_log('Icône générique IA V26 : ' + repr(exc))

Main._L0_build = _main_build_v26_fix

_main_apply_theme_before_v26_fix = Main._v21_apply_theme

def _main_apply_theme_v26_fix(self):
    result = _main_apply_theme_before_v26_fix(self)
    try:
        light = _v211_exec_light(self)
        btn = getattr(self, 'ai_switch_btn', None)
        if btn is not None:
            btn.setIcon(_v24_icon('sparkle', '#64748b' if light else '#e2e8f0', 21))
            btn.setIconSize(QSize(21, 21))
    except Exception:
        pass
    return result

Main._v21_apply_theme = _main_apply_theme_v26_fix


# 2) Connexion entre deux blocs par deux clics gauches sur leur corps.
#    Le premier clic choisit le bloc de départ ; le second le bloc d'arrivée.
#    Les sockets existants restent utilisables. Le clic droit n'est pas touché.
_node_paint_before_click_connect_v26 = Node.paint

def _node_paint_click_connect_v26(self, painter, option, widget=None):
    _node_paint_before_click_connect_v26(self, painter, option, widget)
    if getattr(self, '_v26_connect_pending', False):
        painter.save()
        pen = QPen(QColor('#38bdf8'), 3, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(self.boundingRect().adjusted(2, 2, -2, -2), 9, 9)
        painter.restore()

Node.paint = _node_paint_click_connect_v26


def _canvas_v26_clear_click_source(self):
    node = getattr(self, '_v26_connect_source', None)
    if node is not None:
        try:
            node._v26_connect_pending = False
            node.update()
        except RuntimeError:
            pass
    self._v26_connect_source = None


def _canvas_v26_branch_for_source(self, source):
    if getattr(source, 'kind', '') != 'if_else':
        return None
    used = set()
    for wire in getattr(self, 'wires', []):
        try:
            if wire.a.node is source and wire.a.branch in ('oui', 'non'):
                used.add(wire.a.branch)
        except RuntimeError:
            continue
    if 'oui' not in used:
        return 'oui'
    if 'non' not in used:
        return 'non'
    return '__v26_branches_full__'


_canvas_mouse_press_before_click_connect_v26 = Canvas.mousePressEvent

def _canvas_mouse_press_click_connect_v26(self, event):
    if event.button() != Qt.MouseButton.LeftButton:
        return _canvas_mouse_press_before_click_connect_v26(self, event)

    # En mode déplacement, sélection de groupe, placement de bloc ou édition
    # RÉPÉTER, on conserve intégralement le comportement existant.
    if (getattr(self, 'move_mode', False)
            or getattr(self, 'repeat_select_mode', False)
            or getattr(self, 'pending_library', None) is not None):
        return _canvas_mouse_press_before_click_connect_v26(self, event)

    item = self.itemAt(event.position().toPoint())
    click_source = getattr(self, '_v26_connect_source', None)

    # Une sortie cliquée explicitement annule le mode clic-clic et conserve
    # le raccordement classique par sockets.
    if isinstance(item, Socket) and item.role == 'out':
        _canvas_v26_clear_click_source(self)
        return _canvas_mouse_press_before_click_connect_v26(self, event)

    # Si une sortie classique est déjà sélectionnée, autoriser aussi un clic
    # sur le corps du bloc cible (ou sur son entrée) au lieu d'exiger le rond.
    if isinstance(item, Node) and getattr(self, 'pending', None) is not None:
        pending_socket = self.pending
        if getattr(pending_socket, 'role', None) == 'out' and pending_socket.node is not item:
            try:
                self.connect(pending_socket.node, item, pending_socket.branch)
                pending_socket.setBrush(QBrush(QColor('#0f172a')))
            finally:
                self.pending = None
                _canvas_v26_clear_click_source(self)
            return _canvas_mouse_press_before_click_connect_v26(self, event)

    if isinstance(item, Socket) and item.role == 'in' and click_source is not None:
        if item.node is not click_source:
            branch = _canvas_v26_branch_for_source(self, click_source)
            if branch == '__v26_branches_full__':
                self.message.emit('Les deux sorties OUI et NON de ce bloc sont déjà utilisées.')
            else:
                self.connect(click_source, item.node, branch)
            _canvas_v26_clear_click_source(self)
            event.accept()
            return

    if isinstance(item, Node):
        if click_source is None:
            self._v26_connect_source = item
            item._v26_connect_pending = True
            item.update()
            self.message.emit('Bloc de départ sélectionné. Cliquez sur un autre bloc pour le relier. Échap ou clic sur le fond pour annuler.')
        elif item is click_source:
            _canvas_v26_clear_click_source(self)
            self.message.emit('Sélection de connexion annulée.')
        else:
            # Un bloc SI/SINON choisit automatiquement sa prochaine sortie libre.
            branch = _canvas_v26_branch_for_source(self, click_source)
            if branch == '__v26_branches_full__':
                self.message.emit('Les deux sorties OUI et NON de ce bloc sont déjà utilisées.')
                _canvas_v26_clear_click_source(self)
            else:
                try:
                    self.connect(click_source, item, branch)
                finally:
                    _canvas_v26_clear_click_source(self)
            # On laisse ensuite la sélection normale mettre à jour le volet Propriétés.
        return _canvas_mouse_press_before_click_connect_v26(self, event)

    # Un clic gauche sur le quadrillage annule le premier bloc en attente.
    if click_source is not None and item is None:
        _canvas_v26_clear_click_source(self)
        self.message.emit('Connexion annulée.')

    return _canvas_mouse_press_before_click_connect_v26(self, event)

Canvas.mousePressEvent = _canvas_mouse_press_click_connect_v26

_canvas_key_press_before_click_connect_v26 = Canvas.keyPressEvent

def _canvas_key_press_click_connect_v26(self, event):
    if event.key() == Qt.Key.Key_Escape and getattr(self, '_v26_connect_source', None) is not None:
        _canvas_v26_clear_click_source(self)
        self.message.emit('Connexion annulée.')
        event.accept()
        return
    return _canvas_key_press_before_click_connect_v26(self, event)

Canvas.keyPressEvent = _canvas_key_press_click_connect_v26

_canvas_remove_node_before_click_connect_v26 = Canvas.remove_node

def _canvas_remove_node_click_connect_v26(self, node):
    if getattr(self, '_v26_connect_source', None) is node:
        _canvas_v26_clear_click_source(self)
    return _canvas_remove_node_before_click_connect_v26(self, node)

Canvas.remove_node = _canvas_remove_node_click_connect_v26


# 3) Les actions microphone / envoyer sont empilées verticalement à droite
#    de la zone de saisie, ce qui laisse davantage de largeur au texte.
_aipanel_style_input_before_v26_vertical = _aipanel_style_input_v25

def _aipanel_style_input_v26_vertical(self):
    _aipanel_style_input_before_v26_vertical(self)
    try:
        action_widget = self.mic_btn.parentWidget()
        action_layout = action_widget.layout() if action_widget is not None else None
        if action_layout is not None and hasattr(action_layout, 'setDirection'):
            action_layout.setDirection(QBoxLayout.Direction.TopToBottom)
            action_layout.setSpacing(5)
        if action_widget is not None:
            action_widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            action_widget.setFixedWidth(44)
        self.mic_btn.setFixedSize(44, 44)
        self.mic_btn.setToolTip('Parler au microphone')
        self.send_btn.setFixedSize(44, 44)
        self.send_btn.setToolTip('Envoyer le message')
        if not getattr(self, '_v25_send_animating', False):
            self.send_btn.setText('')
            self.send_btn.setIcon(_v24_icon('send', '#ffffff', 19))
            self.send_btn.setIconSize(QSize(19, 19))
    except Exception as exc:
        _v21_log('Disposition verticale des boutons IA V26 : ' + repr(exc))

_aipanel_style_input_v25 = _aipanel_style_input_v26_vertical


# 4) Fenêtre IA indépendante et réellement visible : on déplace l'instance
#    existante du panneau, sans la recréer ni perdre la conversation/contexte.
#    La fenêtre est top-level (sans parent Qt), et l'ouverture est différée
#    après la fermeture du menu Options pour éviter un conflit de réparentage.
class _V26AIPopoutWindowFixed(QMainWindow):
    def __init__(self, main):
        super().__init__(None, Qt.WindowType.Window)
        self._v26_main_ref = main
        self.setObjectName('UNOStudioAIPopout')
        self.setWindowTitle('UNO Studio — volet IA')
        self.setMinimumSize(600, 500)
        self.resize(900, 780)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowTitleHint
            | Qt.WindowType.WindowSystemMenuHint
            | Qt.WindowType.WindowMinMaxButtonsHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        try:
            self.setWindowIcon(main.windowIcon())
        except Exception:
            pass

    def closeEvent(self, event):
        main = getattr(self, '_v26_main_ref', None)
        try:
            if main is not None and not getattr(self, '_v26_releasing', False):
                main._v26_reattach_ai_panel(self)
        except Exception as exc:
            _v21_log('Rattachement fenêtre IA V26 : ' + repr(exc))
        event.accept()


def _main_open_ai_panel_window_v26_now(self):
    existing = getattr(self, '_v26_ai_popout', None)
    if existing is not None:
        try:
            existing.showNormal()
            existing.raise_()
            existing.activateWindow()
            panel = getattr(self, 'ai_panel', None)
            if panel is not None:
                panel.update_context()
            return
        except RuntimeError:
            self._v26_ai_popout = None

    panel = getattr(self, 'ai_panel', None)
    stack = getattr(self, 'right_stack', None)
    if panel is None or stack is None:
        msg_warning(self, 'Volet IA', 'Le panneau IA n’est pas encore initialisé.')
        return

    try:
        # Le volet Propriétés reste dans UNO Studio.
        if stack.indexOf(panel) >= 0:
            stack.removeWidget(panel)
        panel.hide()
        panel.setParent(None)

        win = _V26AIPopoutWindowFixed(self)
        self._v26_ai_popout = win
        win.setCentralWidget(panel)
        panel.show()

        try:
            provider = panel.display_name(panel.current) if panel.current else 'IA'
            win.setWindowTitle('UNO Studio — ' + str(provider))
        except Exception:
            pass

        # Place la fenêtre sur le second écran lorsqu'il existe ; sinon à un
        # emplacement visible du même écran que UNO Studio.
        try:
            screens = QApplication.screens()
            main_screen = self.screen()
            target_screen = next((s for s in screens if s is not main_screen), None)
            if target_screen is None:
                target_screen = main_screen or QApplication.primaryScreen()
            if target_screen is not None:
                area = target_screen.availableGeometry()
                if main_screen is not None and target_screen is main_screen:
                    x = self.frameGeometry().right() + 16
                    if x + win.width() > area.right():
                        x = area.left() + max(20, (area.width() - win.width()) // 2)
                    y = area.top() + max(30, (area.height() - win.height()) // 2)
                else:
                    x = area.left() + max(20, (area.width() - win.width()) // 2)
                    y = area.top() + max(30, (area.height() - win.height()) // 2)
                win.move(x, y)
        except Exception as exc:
            _v21_log('Positionnement fenêtre IA V26 : ' + repr(exc))

        # Montrer les propriétés sur le panneau droit principal.
        try:
            self.right_panel.setVisible(True)
            self._right_hidden = False
            self.right_stack.setCurrentIndex(0)
        except Exception:
            pass

        def show_window():
            try:
                if win is not None:
                    win.showNormal()
                    win.raise_()
                    win.activateWindow()
                    panel._v26_apply_chat_theme()
                    panel.update_context()
            except RuntimeError as exc:
                _v21_log('Affichage fenêtre IA V26 : ' + repr(exc))

        QTimer.singleShot(0, show_window)
    except Exception as exc:
        self._v26_ai_popout = None
        try:
            # En cas d'échec, remettre le même panneau dans UNO Studio.
            if stack.indexOf(panel) < 0:
                panel.setParent(stack)
                stack.addWidget(panel)
            panel.show()
            stack.setCurrentWidget(panel)
        except Exception:
            pass
        _v21_log('Ouverture fenêtre IA V26 : ' + repr(exc))
        msg_warning(self, 'Volet IA', 'Impossible d’ouvrir le volet IA dans une fenêtre séparée.\n\n' + str(exc))


def _main_open_ai_panel_window_v26_fixed(self):
    # Ouvrir après la fermeture du menu Options qui a déclenché l'action.
    QTimer.singleShot(0, lambda main=self: _main_open_ai_panel_window_v26_now(main))


def _main_reattach_ai_panel_v26_fixed(self, window=None):
    win = window or getattr(self, '_v26_ai_popout', None)
    panel = None
    try:
        if win is not None:
            win._v26_releasing = True
            panel = win.takeCentralWidget()
    except RuntimeError:
        panel = None

    if panel is None:
        panel = getattr(self, 'ai_panel', None)
    if panel is None:
        self._v26_ai_popout = None
        return

    try:
        panel.hide()
        panel.setParent(self.right_stack)
        if self.right_stack.indexOf(panel) < 0:
            self.right_stack.addWidget(panel)
        self.ai_panel = panel
        panel.show()
        self._v26_ai_popout = None

        if hasattr(self, 'right_panel'):
            self.right_panel.setVisible(True)
        if hasattr(self, '_right_hidden'):
            self._right_hidden = False
        try:
            sizes = self.main_split.sizes()
            if len(sizes) >= 3 and sizes[2] <= 0:
                right_width = max(300, int(getattr(self, '_right_width', 340)))
                total = max(sum(sizes), 1000)
                left_width = sizes[0] if sizes else 245
                center_width = max(420, total - left_width - right_width)
                self.main_split.setSizes([left_width, center_width, right_width])
        except Exception:
            pass
        self.right_stack.setCurrentWidget(panel)
        panel.update_context()
        QTimer.singleShot(80, panel._v26_apply_chat_theme)
    except Exception as exc:
        _v21_log('Réintégration volet IA V26 : ' + repr(exc))


Main.open_ai_panel_window = _main_open_ai_panel_window_v26_fixed
Main._v26_reattach_ai_panel = _main_reattach_ai_panel_v26_fixed

_main_show_right_page_before_v26_fixed = Main.show_right_page

def _main_show_right_page_v26_fixed(self, ai=True):
    if ai:
        win = getattr(self, '_v26_ai_popout', None)
        if win is not None:
            try:
                win.showNormal()
                win.raise_()
                win.activateWindow()
                panel = getattr(self, 'ai_panel', None)
                if panel is not None:
                    panel.update_context()
                return
            except RuntimeError:
                self._v26_ai_popout = None
    return _main_show_right_page_before_v26_fixed(self, ai)

Main.show_right_page = _main_show_right_page_v26_fixed

# Le menu est appelé depuis QMenu.exec(). Différer l'action garantit que le
# menu se ferme avant que son widget parent soit déplacé dans la fenêtre.
_aipanel_show_options_menu_before_v26_fixed = AIPanel.show_options_menu

def _aipanel_show_options_menu_v26_fixed(self):
    # Reconstituer le menu V26 existant avec le seul ajustement d'ouverture
    # différée ; le reste des options demeure inchangé.
    menu = QMenu(self)
    light = _v211_exec_light(self.main)
    bg = '#ffffff' if light else '#0b1220'
    fg = '#1f2937' if light else '#f8fafc'
    border = '#cbd5e1' if light else '#334155'
    menu.setStyleSheet(
        f'QMenu{{background:{bg};color:{fg};border:1px solid {border};padding:6px;}}'
        f'QMenu::item{{padding:8px 24px 8px 12px;}}'
        f'QMenu::item:selected{{background:#2563eb;color:#ffffff;}}'
        f'QMenu::separator{{height:1px;background:{border};margin:6px 8px;}}'
        f'QMenu::item:disabled{{color:#94a3b8;font-weight:700;}}'
    )
    cur = self.current

    def head(parent, text):
        action = QAction(text, parent); action.setEnabled(False); parent.addAction(action)

    def act(parent, text, fn, icon=None, checked=None):
        action = QAction(text, parent)
        if icon:
            action.setIcon(_v24_icon(icon, None, 16))
        if checked is not None:
            action.setCheckable(True); action.setChecked(bool(checked))
        action.triggered.connect(lambda _=False, f=fn: f())
        parent.addAction(action)
        return action

    def settings():
        return self.assistant_settings_for(cur) if cur else dict(self.DEFAULT_ASSISTANT_SETTINGS)

    def toggle(key):
        if not cur: return
        value = self.assistant_settings_for(cur); value[key] = not value.get(key, False)
        self.save_assistant_settings(cur, value); self.update_context()

    def set_value(key, value):
        if cur:
            values = self.assistant_settings_for(cur); values[key] = value
            self.save_assistant_settings(cur, values)

    state = settings()
    head(menu, 'ACTIONS RAPIDES')
    act(menu, 'Expliquer le bloc sélectionné', self.explain_selected_block, 'bulb')
    act(menu, 'Analyser mon programme', self.analyze_program, 'search')
    act(menu, 'Corriger la dernière erreur de compilation', lambda: self.send_prompt('Corrige la dernière erreur de compilation de mon programme : explique la cause simplement, puis indique précisément quels blocs ou quels paramètres modifier. Ne modifie jamais directement le programme.', True), 'wrench')
    act(menu, 'Proposer des améliorations', lambda: self.send_prompt('Propose 3 améliorations simples et utiles pour mon programme actuel (fiabilité, lisibilité, comportement), avec les blocs à ajouter ou modifier.', True), 'sparkle')
    menu.addSeparator(); head(menu, 'RÉGLAGES DE L’ASSISTANT')
    context_menu = menu.addMenu(_v24_icon('palette', None, 16), 'Ce que l’IA voit')
    for key, label in [('include_block', 'Le bloc sélectionné'), ('include_diagram', 'Le logigramme'), ('include_code', 'Le code généré'), ('include_libraries', 'Les bibliothèques'), ('include_board', 'La carte Arduino'), ('include_compile_errors', 'Les erreurs de compilation'), ('include_serial', 'Le moniteur série')]:
        act(context_menu, label, lambda k=key: toggle(k), None, state.get(key))
    levels = menu.addMenu(_v24_icon('brain', None, 16), 'Niveau des réponses')
    for value in ['Essentiel', 'Standard', 'Avancé', 'Expert Arduino']:
        act(levels, value, lambda v=value: set_value('level', v), None, state.get('level', 'Standard') == value)
    styles = menu.addMenu(_v24_icon('pencil', None, 16), 'Style des réponses')
    for value in ['Simple', 'Normal', 'Détaillé', 'Tutoriel']:
        act(styles, value, lambda v=value: set_value('style', v), None, state.get('style', 'Normal') == value)
    act(menu, 'Instructions de la discussion…' + (' (actives)' if self._v29_instructions_active() else ''), self._v29_open_instructions, 'pencil')
    act(menu, 'Lire les réponses à voix haute automatiquement', lambda: toggle('auto_read'), 'volume', state.get('auto_read'))
    menu.addSeparator(); head(menu, 'DISCUSSION')
    act(menu, 'Nouvelle discussion', self.new_discussion, 'plus')
    act(menu, 'Historique et recherche…', self.open_history, 'history')
    act(menu, 'Exporter la discussion en texte…', self.export_discussion, 'download')
    act(menu, 'Effacer la discussion en cours…', self.clear_discussion, 'trash')
    menu.addSeparator()
    act(menu, 'Changer d’IA…', self.show_provider_menu, 'bot')
    act(menu, 'Profils, clés et modèles…', self.open_settings, 'gear')
    menu.addSeparator()
    popout = getattr(self.main, '_v26_ai_popout', None)
    if popout is None:
        act(menu, 'Ouvrir le volet IA dans une autre fenêtre', lambda: QTimer.singleShot(0, self.main.open_ai_panel_window), 'panel_right')
    else:
        act(menu, 'Rattacher le volet IA à UNO Studio', lambda w=popout: QTimer.singleShot(0, w.close), 'panel_right')
    anchor = getattr(self, '_v25_hdr', None) or self
    menu.exec(anchor.mapToGlobal(anchor.rect().bottomRight() - QPoint(300, 0)))

AIPanel.show_options_menu = _aipanel_show_options_menu_v26_fixed



# ======================================================================
# V27 — ajustements ciblés demandés : connexion au clic en mode Déplacer,
# bouton de bibliothèque repositionné, retour depuis la fenêtre IA,
# sélecteur de port COM/SD toujours lisible.
# ======================================================================

# 1) Connexion de blocs par clic gauche également en mode Déplacer.
#    En mode Déplacer, la pression et le relâchement sont d'abord laissés au
#    Canvas existant : un vrai glisser déplace toujours les blocs. Un simple
#    clic (distance inférieure au seuil système) est ensuite interprété comme
#    un clic de connexion, sans déplacer légèrement le bloc.
_canvas_mouse_press_before_v27_move_connect = Canvas.mousePressEvent
_canvas_mouse_release_before_v27_move_connect = Canvas.mouseReleaseEvent


def _canvas_mouse_press_v27_move_connect(self, event):
    self._v27_move_click_candidate = None
    if (event.button() == Qt.MouseButton.LeftButton
            and getattr(self, 'move_mode', False)
            and not getattr(self, 'repeat_select_mode', False)
            and getattr(self, 'pending_library', None) is None):
        try:
            pos = event.position().toPoint()
            item = self.itemAt(pos)
            # Le clic sur un socket conserve le raccordement classique.
            if isinstance(item, Node):
                scene_pos = self.mapToScene(pos)
                local_pos = item.mapFromScene(scene_pos)
                on_repeat_pencil = False
                try:
                    on_repeat_pencil = bool(item._pencil_hit(local_pos))
                except Exception:
                    pass
                if not on_repeat_pencil:
                    if item.isSelected():
                        selected = [n for n in self.selected_nodes()]
                    else:
                        selected = [item]
                    positions = {n: QPointF(n.pos()) for n in selected}
                    self._v27_move_click_candidate = {
                        'node': item,
                        'pos': QPoint(pos),
                        'positions': positions,
                    }
        except Exception as exc:
            self._v27_move_click_candidate = None
            _v21_log('Préparation clic-connexion V27 : ' + repr(exc))
    return _canvas_mouse_press_before_v27_move_connect(self, event)


def _canvas_mouse_release_v27_move_connect(self, event):
    candidate = getattr(self, '_v27_move_click_candidate', None)
    self._v27_move_click_candidate = None
    result = _canvas_mouse_release_before_v27_move_connect(self, event)
    if candidate is None or event.button() != Qt.MouseButton.LeftButton:
        return result

    try:
        release_pos = event.position().toPoint()
        distance = (release_pos - candidate['pos']).manhattanLength()
        try:
            drag_threshold = max(4, int(QApplication.startDragDistance()))
        except Exception:
            drag_threshold = 8

        # Un déplacement réel garde le comportement Déplacer. Si une
        # connexion était en attente, elle est annulée pour éviter un état
        # ambigu après avoir volontairement déplacé un bloc.
        if distance > drag_threshold:
            if getattr(self, '_v26_connect_source', None) is not None:
                _canvas_v26_clear_click_source(self)
                self.message.emit('Connexion annulée : le bloc a été déplacé.')
            return result

        node = candidate.get('node')
        if node is None or node.scene() is not self.scene:
            return result

        # Le moteur de déplacement peut avoir suivi quelques pixels de
        # mouvement de souris : un clic simple remet exactement les positions.
        restored = False
        for selected_node, original_pos in candidate.get('positions', {}).items():
            try:
                if selected_node.scene() is self.scene and selected_node.pos() != original_pos:
                    selected_node.setPos(original_pos)
                    restored = True
            except RuntimeError:
                continue
        if restored:
            self.update_wires()
            self.update_scene_bounds()
            self.update_selection_frame()
            self.viewport().update()
            self.changed.emit()

        source = getattr(self, '_v26_connect_source', None)
        if source is None:
            self._v26_connect_source = node
            node._v26_connect_pending = True
            node.update()
            self.message.emit('Bloc de départ sélectionné. Cliquez sur un autre bloc pour le relier. Échap ou clic sur le fond pour annuler.')
        elif source is node:
            _canvas_v26_clear_click_source(self)
            self.message.emit('Sélection de connexion annulée.')
        else:
            branch = _canvas_v26_branch_for_source(self, source)
            if branch == '__v26_branches_full__':
                self.message.emit('Les deux sorties OUI et NON de ce bloc sont déjà utilisées.')
                _canvas_v26_clear_click_source(self)
            else:
                try:
                    self.connect(source, node, branch)
                finally:
                    _canvas_v26_clear_click_source(self)
        event.accept()
        return result
    except Exception as exc:
        _canvas_v26_clear_click_source(self)
        _v21_log('Connexion par clic en mode Déplacer V27 : ' + repr(exc))
        return result


Canvas.mousePressEvent = _canvas_mouse_press_v27_move_connect
Canvas.mouseReleaseEvent = _canvas_mouse_release_v27_move_connect


# 2) Bouton flottant de bibliothèque : lorsqu'elle est masquée, il remonte
#    à la hauteur des outils Sélection/Dupliquer/etc. Le libellé ORGANIGRAMME
#    reçoit une marge interne pour ne pas passer sous le bouton.
def _main_v27_position_library_button(self):
    try:
        button = getattr(self, 'library_floating_btn', None)
        root = self.centralWidget()
        if button is None or root is None:
            return

        label = getattr(self, '_v27_organigramme_label', None)
        hidden = bool(getattr(self, '_library_hidden', False))
        if hidden:
            target = getattr(self, 'select_btn', None)
            if target is not None:
                top = target.mapTo(root, QPoint(0, 0)).y()
                y = top + max(0, (target.height() - button.height()) // 2)
            else:
                y = 80
            button.setGeometry(8, max(72, y), 30, 30)
            if label is not None:
                label.setContentsMargins(40, 0, 0, 0)
        else:
            button.setGeometry(8, 104, 30, 30)
            if label is not None:
                label.setContentsMargins(0, 0, 0, 0)
        button.raise_()
    except RuntimeError:
        pass
    except Exception as exc:
        _v21_log('Position bouton bibliothèque V27 : ' + repr(exc))


_main_build_before_v27 = Main._L0_build

def _main_build_v27(self):
    _main_build_before_v27(self)
    try:
        hdr = getattr(self, '_toolbar_hdr', None)
        if hdr is not None:
            first_label = None
            for i in range(hdr.count()):
                widget = hdr.itemAt(i).widget()
                if isinstance(widget, QLabel):
                    if first_label is None:
                        first_label = widget
                    if 'ORGANIGRAMME' in (widget.text() or '').upper():
                        self._v27_organigramme_label = widget
                        break
            if getattr(self, '_v27_organigramme_label', None) is None:
                self._v27_organigramme_label = first_label
    except Exception as exc:
        _v21_log('Repérage titre organigramme V27 : ' + repr(exc))
    _main_v27_position_library_button(self)
    _main_v27_apply_port_combo(self)

Main._L0_build = _main_build_v27

_main_toggle_library_before_v27 = Main.toggle_library

def _main_toggle_library_v27(self):
    result = _main_toggle_library_before_v27(self)
    QTimer.singleShot(0, lambda main=self: _main_v27_position_library_button(main))
    QTimer.singleShot(80, lambda main=self: _main_v27_position_library_button(main))
    return result

Main.toggle_library = _main_toggle_library_v27

_main_resize_before_v27 = Main.resizeEvent

def _main_resize_v27(self, event):
    result = _main_resize_before_v27(self, event)
    QTimer.singleShot(0, lambda main=self: _main_v27_position_library_button(main))
    QTimer.singleShot(0, lambda main=self: _main_v27_apply_port_combo(main))
    return result

Main.resizeEvent = _main_resize_v27


# 3) Le bouton ⓘ dans la fenêtre IA détachée ferme cette fenêtre et revient
#    réellement à la page Propriétés dans UNO Studio. Dans le volet intégré,
#    il garde simplement son comportement habituel.
def _aipanel_return_to_properties_v27(self):
    main = getattr(self, 'main', None)
    if main is None:
        return
    popout = getattr(main, '_v26_ai_popout', None)
    if popout is not None:
        def close_and_return(m=main, w=popout):
            try:
                if w is not None:
                    w.close()
            except RuntimeError:
                pass
            QTimer.singleShot(0, lambda main_ref=m: main_ref.show_right_page(False))
        QTimer.singleShot(0, close_and_return)
    else:
        main.show_right_page(False)


_aipanel_thread_before_v27 = AIPanel._v25_thread_layout

def _aipanel_thread_v27(self):
    result = _aipanel_thread_before_v27(self)
    try:
        button = getattr(self, '_v25_info_btn', None)
        if button is not None and not getattr(button, '_v27_return_bound', False):
            try:
                button.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            button.clicked.connect(lambda _checked=False, panel=self: _aipanel_return_to_properties_v27(panel))
            button._v27_return_bound = True
    except Exception as exc:
        _v21_log('Bouton retour propriétés IA V27 : ' + repr(exc))
    return result

AIPanel._v25_thread_layout = _aipanel_thread_v27


# 4) Le sélecteur Port reste compact mais montre toujours le préfixe utile
#    (COM1/COM3/SD). La description complète reste dans la liste déroulante
#    et l'infobulle, et profite de la largeur disponible sur les grands écrans.
def _main_v27_apply_port_combo(self):
    try:
        port = getattr(self, 'port', None)
        if port is None:
            return
        port.setMinimumWidth(76)
        port.setMaximumWidth(190)
        port.setMinimumContentsLength(4)
        port.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        port.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        for index in range(port.count()):
            data = port.itemData(index)
            if isinstance(data, str) and data.startswith('SD::'):
                current_text = port.itemText(index)
                if current_text.startswith('Carte SD — '):
                    port.setItemText(index, 'SD — ' + current_text[len('Carte SD — '):])
                port.setItemData(
                    index,
                    'Carte SD sélectionnée : copie du programme sur ce support amovible. ' + data[4:],
                    Qt.ItemDataRole.ToolTipRole,
                )
        port.setToolTip('Port COM de la carte Arduino ou support SD. La liste affiche le nom court même lorsque la barre supérieure est étroite.')
    except RuntimeError:
        pass
    except Exception as exc:
        _v21_log('Sélecteur de port compact V27 : ' + repr(exc))


_main_refresh_ports_before_v27 = Main.refresh_ports

def _main_refresh_ports_v27(self):
    result = _main_refresh_ports_before_v27(self)
    _main_v27_apply_port_combo(self)
    return result

Main.refresh_ports = _main_refresh_ports_v27



# =====================================================================
# V28 — Nouvelle couche « messages » du fil de discussion IA
# Remplace proprement AIMessageText / AIMessageWidget (anciennes couches
# V18 à V26 empilées) : rendu Markdown complet (tableaux, listes
# imbriquées, tâches, barré, citations, liens), blocs de code colorés
# avec bouton Copier, bulles lisibles en thème clair et sombre,
# heure des messages et indicateur « l'IA écrit… ».
# Le moteur IA (fournisseurs, clés, requêtes) n'est pas modifié.
# =====================================================================
import html as _v28_html_mod


def _v28_palette(light=None):
    if light is None:
        light = bool(_V23_LIGHT)
    if light:
        return dict(
            text='#1f2937', muted='#64748b', ai_bg='#ffffff', ai_border='#d5dde8',
            user_bg='#e8f1ff', user_border='#c7dbf5', code_bg='#f1f5f9', code_head='#e2e8f0',
            code_border='#cbd5e1', code_text='#1f2937', inline_bg='#eef2f7', inline_fg='#b45309',
            accent='#2563eb', btn_bg='#f8fafc', btn_fg='#1f2937', btn_border='#cbd5e1', btn_hover='#eff6ff',
            th_bg='#e2e8f0', cell_border='#cbd5e1', quote='#94a3b8', link='#1d4ed8',
            kw='#7c3aed', typ='#0369a1', fn='#b45309', st='#15803d', num='#c2410c', cm='#94a3b8', pp='#be185d', const='#c2410c')
    return dict(
        text='#e5e7eb', muted='#94a3b8', ai_bg='#0b1628', ai_border='#26364d',
        user_bg='#173d6e', user_border='#356fae', code_bg='#07101d', code_head='#0f1b2e',
        code_border='#26364d', code_text='#dbeafe', inline_bg='#162238', inline_fg='#fde68a',
        accent='#60a5fa', btn_bg='#162238', btn_fg='#f8fafc', btn_border='#334155', btn_hover='#203555',
        th_bg='#162238', cell_border='#475569', quote='#64748b', link='#93c5fd',
        kw='#c084fc', typ='#7dd3fc', fn='#fcd34d', st='#86efac', num='#fdba74', cm='#64748b', pp='#f472b6', const='#fb923c')


_V28_PROVIDER_COLORS = {'openai': '#10a37f', 'gemini': '#6f8cff', 'claude': '#d97757', 'mistral': '#fa5310'}

_V28_KEYWORDS = set('''if else for while do switch case break continue return goto default const static volatile extern
inline struct class enum union typedef namespace template typename public private protected virtual override new delete
sizeof using try catch throw true false nullptr NULL and or not in is def lambda import from as pass with yield elif
None True False function var let async await export fi then done echo'''.split())
_V28_TYPES = set('''void int long short char float double bool boolean byte word unsigned signed String size_t
uint8_t uint16_t uint32_t uint64_t int8_t int16_t int32_t int64_t auto string list dict set tuple str'''.split())
_V28_ARDUINO_FN = set('''pinMode digitalWrite digitalRead analogRead analogWrite analogReference delay delayMicroseconds
millis micros tone noTone pulseIn shiftOut shiftIn attachInterrupt detachInterrupt map constrain abs min max pow sqrt
random randomSeed setup loop begin end print println write read available Serial Wire SPI Servo attach readMicroseconds
lcd setCursor clear init include define'''.split())
_V28_CONSTS = set('''HIGH LOW INPUT OUTPUT INPUT_PULLUP LED_BUILTIN A0 A1 A2 A3 A4 A5 PI CHANGE RISING FALLING
MSBFIRST LSBFIRST SERIAL_8N1'''.split())


def _v28_highlight(code, lang=''):
    """Colore du code (Arduino/C++/Python/JS/JSON/Bash) en HTML pour QTextBrowser."""
    pal = _v28_palette()
    lang = (lang or '').lower().strip()
    hash_comment = lang in ('python', 'py', 'bash', 'sh', 'shell', 'yaml', 'yml', 'toml', 'ini')
    parts = []
    if hash_comment:
        parts.append(r'(?P<cm>\#[^\n]*)')
    else:
        parts.append(r'(?P<cm>//[^\n]*|/\*.*?\*/)')
        parts.append(r'(?P<pp>^[ \t]*\#[ \t]*\w+)')
    parts += [r'''(?P<st>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')''',
              r'(?P<num>\b0[xX][0-9a-fA-F]+\b|\b0[bB][01]+\b|\b\d+(?:\.\d+)?(?:[eE][-+]?\d+)?[fFuUlL]*\b)',
              r'(?P<id>[A-Za-z_]\w*)']
    rx = re.compile('|'.join(parts), re.S | re.M)
    out = []
    pos = 0
    esc = lambda s: _v28_html_mod.escape(s, quote=False)
    for m in rx.finditer(code):
        if m.start() > pos:
            out.append(esc(code[pos:m.start()]))
        kind = m.lastgroup
        text = m.group(0)
        color = None
        if kind in ('cm', 'pp', 'st', 'num'):
            color = pal[kind]
        else:
            nxt = code[m.end():m.end() + 1]
            if text in _V28_CONSTS:
                color = pal['const']
            elif text in _V28_KEYWORDS:
                color = pal['kw']
            elif text in _V28_TYPES:
                color = pal['typ']
            elif text in _V28_ARDUINO_FN or nxt == '(':
                color = pal['fn']
        t = esc(text)
        out.append(f'<span style="color:{color}">{t}</span>' if color else t)
        pos = m.end()
    out.append(esc(code[pos:]))
    return '<pre style="margin:0;white-space:pre;">' + ''.join(out) + '</pre>'


def _v28_inline(text):
    """Markdown en ligne -> HTML (code, gras, italique, barré, liens)."""
    pal = _v28_palette()
    pieces = re.split(r'(`[^`\n]+`)', text)
    res = []
    for i, piece in enumerate(pieces):
        if i % 2 == 1:
            res.append('<code>' + _v28_html_mod.escape(piece[1:-1], quote=False) + '</code>')
            continue
        s = _v28_html_mod.escape(piece, quote=False)
        s = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<a href="\2">\1</a>', s)
        s = re.sub(r'(?<![\"=>\w])(https?://[^\s<)]+[^\s<).,;:!?])', r'<a href="\1">\1</a>', s)
        s = re.sub(r'\*\*\*([^*\n]+)\*\*\*', r'<b><i>\1</i></b>', s)
        s = re.sub(r'\*\*([^*\n]+)\*\*', r'<b>\1</b>', s)
        s = re.sub(r'__([^_\n]+)__', r'<b>\1</b>', s)
        s = re.sub(r'~~([^~\n]+)~~', r'<s>\1</s>', s)
        s = re.sub(r'(?<![\*\w])\*([^*\n]+)\*(?![\*\w])', r'<i>\1</i>', s)
        s = re.sub(r'(?<![_\w])_([^_\n]+)_(?![_\w])', r'<i>\1</i>', s)
        res.append(s)
    return ''.join(res)


def _v28_split_row(line):
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


def _v28_md_to_html(md):
    """Convertisseur Markdown -> HTML compatible Qt (blocs hors code ; le code est géré à part)."""
    pal = _v28_palette()
    lines = (md or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    out = []
    list_stack = []  # liste de (type, indent)

    def close_lists(to_indent=-1):
        while list_stack and list_stack[-1][1] > to_indent:
            out.append('</%s>' % list_stack.pop()[0])

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            close_lists(); i += 1; continue
        # séparateur
        if re.match(r'^\s*([-*_])\s*(?:\1\s*){2,}$', line):
            close_lists(); out.append('<hr>'); i += 1; continue
        # titre
        m = re.match(r'^\s*(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if m:
            close_lists(); lvl = min(4, len(m.group(1)))
            out.append('<h%d>%s</h%d>' % (lvl, _v28_inline(m.group(2)), lvl)); i += 1; continue
        # tableau
        if '|' in line and i + 1 < n and re.match(r'^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$', lines[i + 1]):
            close_lists()
            head = _v28_split_row(line)
            aligns = []
            for c in _v28_split_row(lines[i + 1]):
                aligns.append('center' if c.startswith(':') and c.endswith(':') else ('right' if c.endswith(':') else 'left'))
            rows = []
            i += 2
            while i < n and lines[i].strip() and '|' in lines[i]:
                rows.append(_v28_split_row(lines[i])); i += 1
            dk = QColor(pal['text']).lightness() > 128; cb = '#2b3b55' if dk else '#dbe3ee'; thb = '#14233b' if dk else '#eef2f8'; zebra = '#0d1a2e' if dk else '#f8fafc'
            t = ['<table border="0" cellspacing="0" cellpadding="0"' + ('' if _V33_NOWRAP[0] else ' width="100%"') + ' style="margin-top:6px;margin-bottom:8px;border-color:%s;"><tr>' % cb]
            for k, c in enumerate(head):
                t.append('<th align="%s"%s style="background-color:%s;padding:8px 12px;border-bottom:2px solid %s;font-weight:600;">%s</th>' % (aligns[k] if k < len(aligns) else 'left', ' nowrap="nowrap"' if _V33_NOWRAP[0] else '', thb, cb, _v28_inline(c)))
            t.append('</tr>')
            for ri, r in enumerate(rows):
                t.append('<tr>')
                for k in range(len(head)):
                    c = r[k] if k < len(r) else ''
                    t.append('<td align="%s"%s style="padding:7px 12px;border-bottom:1px solid %s;%s">%s</td>' % (aligns[k] if k < len(aligns) else 'left', ' nowrap="nowrap"' if _V33_NOWRAP[0] else '', cb, ('background-color:%s;' % zebra) if ri % 2 else '', _v28_inline(c)))
                t.append('</tr>')
            t.append('</table>')
            out.append(''.join(t)); out.append('<p style="margin:0;font-size:5pt;">&nbsp;</p>'); continue
        # citation
        if re.match(r'^\s*>', line):
            close_lists(); buf = []
            while i < n and re.match(r'^\s*>', lines[i]):
                buf.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
            out.append('<blockquote>' + '<br>'.join(_v28_inline(b) for b in buf) + '</blockquote>'); continue
        # listes
        m = re.match(r'^(\s*)([-*+•]|\d+[.)])\s+(.*)$', line)
        if m:
            indent = len(m.group(1).replace('\t', '    '))
            ltype = 'ol' if m.group(2)[0].isdigit() else 'ul'
            body = m.group(3)
            while list_stack and list_stack[-1][1] > indent:
                out.append('</%s>' % list_stack.pop()[0])
            if list_stack and list_stack[-1][1] == indent and list_stack[-1][0] != ltype:
                out.append('</%s>' % list_stack.pop()[0])
            if not list_stack or list_stack[-1][1] < indent:
                out.append('<%s>' % ltype); list_stack.append((ltype, indent))
            task = re.match(r'^\[( |x|X)\]\s+(.*)$', body)
            if task:
                body = ('☑ ' if task.group(1) in 'xX' else '☐ ') + task.group(2)
            out.append('<li>%s</li>' % _v28_inline(body)); i += 1; continue
        # paragraphe (lignes consécutives)
        close_lists()
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r'^\s*(#{1,6}\s|>|[-*+•]\s|\d+[.)]\s)', lines[i]) \
                and not ('|' in lines[i] and i + 1 < n and re.match(r'^\s*\|?\s*:?-{1,}', lines[i + 1])):
            buf.append(lines[i].strip()); i += 1
        out.append('<p>' + '<br>'.join(_v28_inline(b) for b in buf) + '</p>')
    close_lists()
    return ''.join(out)


def _v28_prose_css(fg=None):
    p = _v28_palette()
    if fg:
        p = dict(p); p['text'] = fg
        if QColor(fg).lightness() < 128:
            lp = _v28_palette(True); p['inline_bg'] = lp['inline_bg']; p['inline_fg'] = lp['inline_fg']; p['link'] = lp['link']
    return (
        f'body{{font-family:"Segoe UI","Noto Sans","DejaVu Sans",sans-serif;font-size:10pt;color:{p["text"]};}}'
        f'p{{margin:3px 0 6px 0;}} h1,h2,h3,h4{{margin:10px 0 4px 0;color:{p["text"]};}} h1{{font-size:15pt;}} h2{{font-size:13pt;}} h3{{font-size:11.5pt;}} h4{{font-size:10.5pt;}}'
        f'ul,ol{{margin:2px 0 6px 0;-qt-list-indent:1;}} li{{margin:2px 0;}} b{{color:{p["text"]};}}'
        f'code{{background:{p["inline_bg"]};color:{p["inline_fg"]};font-family:Consolas,"DejaVu Sans Mono",monospace;}}'
        f'a{{color:{p["link"]};}} hr{{background:{p["cell_border"]};}}'
        f'blockquote{{margin:6px 0 6px 6px;color:{p["muted"]};border-left:3px solid {p["quote"]};}}'
        f'th{{font-weight:bold;}}')


class AIMessageText(QTextBrowser):
    """Zone de texte riche (Markdown) d'une bulle ; la hauteur s'ajuste au contenu."""

    @classmethod
    def _to_html(cls, md):
        return '<style>' + _v28_prose_css() + '</style>' + _v28_md_to_html(md)

    def __init__(self, content='', code=False, parent=None, lang=''):
        QTextBrowser.__init__(self, parent)
        self._v28_code = bool(code)
        self._v28_source = str(content or '')
        self._v28_lang = lang or ''
        self.setReadOnly(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setOpenExternalLinks(True)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.LinksAccessibleByMouse)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.document().setDocumentMargin(0 if not code else 10)
        self.render_content()

    def render_content(self):
        pal = _v28_palette()
        if self._v28_code:
            self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
            self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            self.setStyleSheet(f'QTextBrowser{{background:{pal["code_bg"]};border:none;color:{pal["code_text"]};'
                               f'font-family:Consolas,"DejaVu Sans Mono",monospace;font-size:9.5pt;}}')
            self.setHtml('<style>pre{font-family:Consolas,"DejaVu Sans Mono",monospace;}</style>' + _v28_highlight(self._v28_source, self._v28_lang))
        else:
            self.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
            fg = getattr(self, '_v28_fg', None)
            self.setStyleSheet(f'QTextBrowser{{background:transparent;border:none;color:{fg or pal["text"]};font-size:10pt;}}')
            self.document().setDefaultStyleSheet(_v28_prose_css(fg))
            self.setHtml(_v28_md_to_html(self._v28_source))

    def fit(self, width):
        width = max(120, int(width))
        self.setFixedWidth(width)
        doc = self.document()
        if self._v28_code:
            doc.setTextWidth(-1)
            h = int(doc.documentLayout().documentSize().height()) + 2
            need_bar = doc.idealWidth() + 4 > width
            self.setFixedHeight(min(360, h) + (14 if need_bar else 0))
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded if h > 360 else Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        else:
            doc.setTextWidth(width)
            self.setFixedHeight(max(20, int(doc.documentLayout().documentSize().height()) + 2))

    def wheelEvent(self, e):
        bar = self.verticalScrollBar()
        if self._v28_code and bar.isVisible() and bar.maximum() > 0:
            QTextBrowser.wheelEvent(self, e)
        else:
            e.ignore()



def _v28_fit_button(btn, extra=26):
    try:
        icon_w = (btn.iconSize().width() + 8) if not btn.icon().isNull() else 0
        btn.setMinimumWidth(btn.fontMetrics().horizontalAdvance(btn.text()) + icon_w + 16 + extra)
    except Exception:
        pass


class _V28CodeCard(QFrame):
    """Bloc de code : en-tête (langage + Copier) et code coloré."""

    def __init__(self, code, lang, copy_callback, parent=None):
        super().__init__(parent)
        self.setObjectName('V28CodeCard')
        self._code = code
        self._lang = lang
        self._copy_callback = copy_callback
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        self.head = QFrame(self)
        self.head.setObjectName('V28CodeHead')
        hl = QHBoxLayout(self.head)
        hl.setContentsMargins(10, 3, 6, 3)
        hl.setSpacing(6)
        self.lang_label = QLabel((lang or 'code').upper(), self.head)
        hl.addWidget(self.lang_label)
        hl.addStretch()
        self.copy_btn = QPushButton('', self.head)
        self.copy_btn.setFixedSize(30, 24)
        self.copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_btn.setToolTip('Copier le code')
        self.copy_btn.clicked.connect(lambda checked=False: self._copy_code())
        self.perso_btn = QPushButton('', self.head)
        self.perso_btn.setFixedSize(30, 24)
        self.perso_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.perso_btn.setToolTip('Envoyer ce code vers PERSO (code personnel)')
        self.perso_btn.clicked.connect(lambda checked=False: self._send_perso())
        self.perso_btn.setVisible(_v291_looks_like_arduino(lang, code))
        hl.addWidget(self.perso_btn)
        hl.addWidget(self.copy_btn)
        self._set_icons()
        box.addWidget(self.head)
        self.view = AIMessageText(code, True, self, lang)
        box.addWidget(self.view)
        self.restyle()

    def _set_icons(self, copied=False):
        try:
            self.copy_btn.setIcon(_v24_icon('check' if copied else 'copy', None, 16)); self.copy_btn.setIconSize(QSize(16, 16))
            self.perso_btn.setIcon(_v24_icon('bolt', None, 16)); self.perso_btn.setIconSize(QSize(16, 16))
        except Exception:
            pass

    def _copy_code(self):
        QApplication.clipboard().setText(str(self._code or ''))
        self._set_icons(True)
        self.copy_btn.setToolTip('Copié !')
        QTimer.singleShot(1300, lambda: (self._set_icons(False), self.copy_btn.setToolTip('Copier le code')))

    def _send_perso(self):
        w = self.parentWidget()
        panel = w._panel() if w is not None and hasattr(w, '_panel') else None
        if panel is not None:
            panel.main._v291_send_code_to_perso(self._code)

    def restyle(self):
        p = _v28_palette()
        self._set_icons()
        self.setStyleSheet(
            f'#V28CodeCard{{background:{p["code_bg"]};border:1px solid {p["code_border"]};border-radius:9px;}}'
            f'#V28CodeHead{{background:{p["code_head"]};border:none;border-top-left-radius:8px;border-top-right-radius:8px;}}'
            f'#V28CodeHead QLabel{{color:{p["muted"]};font-size:8pt;font-weight:700;background:transparent;border:none;}}'
            f'#V28CodeHead QPushButton{{background:transparent;color:{p["muted"]};border:1px solid transparent;border-radius:6px;padding:0 8px;font-size:8.5pt;}}'
            f'#V28CodeHead QPushButton:hover{{color:{p["btn_fg"]};border-color:{p["btn_border"]};background:{p["btn_hover"]};}}')
        self.view.render_content()

    def fit(self, width):
        self.setFixedWidth(int(width))
        self.view.fit(int(width) - 2)
        self.setFixedHeight(self.head.sizeHint().height() + self.view.height() + 2)


def _v291_looks_like_arduino(lang, code):
    l = (lang or '').lower().strip()
    if l in ('cpp', 'c++', 'c', 'ino', 'arduino', 'h'):
        return True
    if l == '' and ('void setup' in code or 'void loop' in code or 'digitalWrite' in code or 'pinMode' in code):
        return True
    return False


def _v28_split_blocks(text, tables=False):
    """Découpe un message en blocs ('md', texte) et ('code', (langue, code))."""
    blocks = []
    pos = 0
    pattern = re.compile(r'```[ \t]*([^\n`]*)\n?(.*?)(?:```|\Z)', re.S)
    for m in pattern.finditer(text or ''):
        prose = (text or '')[pos:m.start()]
        if prose.strip():
            blocks.append(('md', prose))
        blocks.append(('code', ((m.group(1) or '').strip(), (m.group(2) or '').strip('\n'))))
        pos = m.end()
    rest = (text or '')[pos:]
    if rest.strip() or not blocks:
        blocks.append(('md', rest))
    if tables:
        out = []
        for k, p in blocks:
            out.extend(_v33_split_tables(p) if k == 'md' else [(k, p)])
        return out
    return blocks


class AIMessageWidget(QFrame):
    """Bulle de message V28 (utilisateur ou assistant)."""

    def __init__(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regen_callback=None, cont_callback=None):
        super().__init__(parent)
        self.role = role
        self.v22_raw_text = text or ''
        clean = re.sub(r'\[UNO_PROPOSAL\].*?\[/UNO_PROPOSAL\]', '', self.v22_raw_text, flags=re.S)
        clean = re.sub(r'\[UNO_ATTACH\].*?\[/UNO_ATTACH\]', '', clean, flags=re.S).strip()
        self.message_text = clean
        self._display_name = display_name or 'IA'
        self._copy_callback = copy_callback
        self._v22_proposal_added = False
        self._time_text = ''
        self._blocks = []
        self.setObjectName('AIUserBubble' if role == 'user' else 'AIAssistantBubble')
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Maximum)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 10, 14, 8)
        outer.setSpacing(6)
        self._outer = outer
        if role == 'assistant':
            head = QHBoxLayout(); head.setSpacing(8); head.setContentsMargins(0, 0, 0, 0)
            self.avatar = QLabel((self._display_name[:1] or 'IA').upper()); self.avatar.setFixedSize(24, 24); self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.who = QLabel(self._display_name)
            head.addWidget(self.avatar); head.addWidget(self.who); head.addStretch()
            outer.addLayout(head)
        for kind, payload in _v28_split_blocks(clean, True):
            if kind == 'code':
                blk = _V28CodeCard(payload[1], payload[0], copy_callback, self)
            elif kind == 'table':
                blk = _V33TableText(payload, False, self)
            else:
                blk = AIMessageText(payload, False, self)
            self._blocks.append(blk)
            outer.addWidget(blk)
        actions = QHBoxLayout(); actions.setContentsMargins(0, 0, 0, 0); actions.setSpacing(4)
        self.time_label = QLabel('')
        actions.addWidget(self.time_label); actions.addStretch()
        self.copy_btn = QPushButton('⧉  Copier'); self.copy_btn.setFixedHeight(26); self.copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_btn.setToolTip('Copier ce message')
        self.copy_btn.clicked.connect(lambda checked=False: copy_callback(self.message_text, self.copy_btn))
        _v28_fit_button(self.copy_btn, 22)
        actions.addWidget(self.copy_btn)
        self.read_btn = None
        if role == 'assistant' and speak_callback:
            self.read_btn = QPushButton(); self.read_btn.setIcon(make_ai_icon('speaker', '#f4c95d')); self.read_btn.setIconSize(QSize(16, 16))
            self.read_btn.setFixedSize(30, 26); self.read_btn.setToolTip('Lire cette réponse'); self.read_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.read_btn.clicked.connect(lambda checked=False: speak_callback(self.message_text, self.read_btn))
            actions.addWidget(self.read_btn)
        if role == 'assistant' and (regen_callback or cont_callback):
            more = QPushButton('⋯'); more.setFixedSize(30, 26); more.setToolTip('Autres actions sur cette réponse'); more.setCursor(Qt.CursorShape.PointingHandCursor)
            menu = QMenu(more)
            if regen_callback:
                act = QAction('↻  Régénérer', menu); act.triggered.connect(lambda checked=False: regen_callback()); menu.addAction(act)
            if cont_callback:
                act = QAction('↳  Continuer la réponse', menu); act.triggered.connect(lambda checked=False: cont_callback()); menu.addAction(act)
            more.setMenu(menu)
            self._more = more; self._menu = menu
            actions.addWidget(more)
        self._actions = actions
        outer.addLayout(actions)
        self.apply_v22_style()
        QTimer.singleShot(0, self.refresh_responsive_size)

    # ---- temps ----
    def set_time(self, ts):
        try:
            self._time_text = datetime.datetime.fromtimestamp(float(ts)).strftime('%H:%M') if ts else ''
        except Exception:
            self._time_text = ''
        self.time_label.setText(self._time_text)

    # ---- thème ----
    def _panel(self):
        return getattr(self.parentWidget(), '_v22_ai_panel', None) if self.parentWidget() else None

    def _bubble_colors(self):
        p = _v28_palette()
        d = {'ai_bg': p['ai_bg'], 'ai_border': p['ai_border'], 'user_bg': p['user_bg'], 'user_border': p['user_border']}
        try:
            panel = self._panel()
            if panel is not None:
                saved = panel._v29_slot(panel.current).get('bubble_colors', {})
                if isinstance(saved, dict):
                    d.update({k: v for k, v in saved.items() if k in d and isinstance(v, str) and v})
        except Exception:
            pass
        return d

    def apply_theme(self):
        self.apply_v22_style()

    def apply_v22_style(self):
        try:
            p = _v28_palette()
            c = self._bubble_colors()
            bg, border = (c['user_bg'], c['user_border']) if self.role == 'user' else (c['ai_bg'], c['ai_border'])
            name = self.objectName()
            fg = _v29_text_on(bg)
            fg_rgb = QColor(fg)
            soft = f'rgba({fg_rgb.red()},{fg_rgb.green()},{fg_rgb.blue()},170)'
            p = dict(p); p['muted'] = soft; p['btn_fg'] = fg
            self.setStyleSheet(
                f'#{name}{{background:{bg};border:1px solid {border};border-radius:14px;}}'
                f'#{name} QLabel{{background:transparent;border:none;color:{p["muted"]};font-size:8pt;}}'
                f'#{name} QPushButton{{background:transparent;color:{p["muted"]};border:1px solid transparent;border-radius:7px;padding:0 8px;font-size:8.5pt;}}'
                f'#{name} QPushButton:hover{{color:{p["btn_fg"]};background:{p["btn_hover"]};border-color:{p["btn_border"]};}}'
                f'#{name} QPushButton::menu-indicator{{image:none;width:0px;}}'
                f'#{name} QPushButton#V28Primary{{background:{p["accent"]};color:#ffffff;border:none;font-weight:700;}}'
                f'#{name} QPushButton#V28Primary:hover{{background:#3b82f6;}}'
                f'#{name} QPushButton#V28Ghost{{background:{p["btn_bg"]};color:{p["btn_fg"]};border:1px solid {p["btn_border"]};}}'
                f'#{name} QMenu{{background:{p["btn_bg"]};color:{p["btn_fg"]};}}')
            if self.role == 'assistant':
                key = {'OpenAI': 'openai', 'Gemini': 'gemini', 'Claude': 'claude'}.get(self._display_name.split()[0] if self._display_name else '', '')
                col = _V28_PROVIDER_COLORS.get(key, _V28_PROVIDER_COLORS.get((self._display_name or '').lower().split(' ')[0], p['accent']))
                self.avatar.setStyleSheet(f'QLabel{{background:{col};color:#ffffff;border-radius:12px;font-weight:700;font-size:9pt;}}')
                self.who.setStyleSheet(f'QLabel{{color:{fg};font-weight:700;font-size:9pt;background:transparent;}}')
            for blk in self._blocks:
                if isinstance(blk, _V28CodeCard):
                    blk.restyle()
                else:
                    blk._v28_fg = fg
                    blk.render_content()
            self.refresh_responsive_size()
            if self.role == 'assistant' and '[UNO_PROPOSAL]' in self.v22_raw_text:
                panel = self._panel()
                if panel is not None:
                    self._add_proposal_actions(panel)
        except Exception as e:
            try: _v21_log('Style bulle V28 : ' + repr(e))
            except Exception: pass

    def _add_proposal_actions(self, panel):
        if self._v22_proposal_added:
            return
        self._v22_proposal_added = True
        payload = {}
        m = re.search(r'\[UNO_PROPOSAL\](.*?)\[/UNO_PROPOSAL\]', self.v22_raw_text, re.S)
        if m:
            try: payload = json.loads(m.group(1).strip())
            except Exception: payload = {}
        row = QHBoxLayout(); row.setSpacing(8); row.addStretch()
        view = QPushButton('👁  Voir la proposition'); view.setObjectName('V28Ghost')
        apply_btn = QPushButton('✔  Appliquer'); apply_btn.setObjectName('V28Primary')
        for b in (view, apply_btn):
            b.setFixedHeight(30); b.setCursor(Qt.CursorShape.PointingHandCursor); _v28_fit_button(b, 22)
            row.addWidget(b)
        self._outer.insertLayout(self._outer.count() - 1, row)
        view.clicked.connect(lambda checked=False: panel.main.show_ai_proposal(payload))
        apply_btn.clicked.connect(lambda checked=False: panel.main.apply_ai_proposal(payload))
        self.apply_v22_style()

    # ---- dimensions ----
    def _chat_viewport_width(self):
        try:
            w = self.parentWidget()
            while w is not None and not isinstance(w, QScrollArea):
                w = w.parentWidget()
            if isinstance(w, QScrollArea):
                return max(200, w.viewport().width() - 10)
        except Exception:
            pass
        return max(200, getattr(self.parentWidget(), 'width', lambda: 760)() - 20)

    def _responsive_widths(self):
        avail = self._chat_viewport_width()
        if self.role == 'assistant':
            return max(200, min(1100, int(avail * .97)))
        try:
            fm = QFontMetrics(self.font())
            longest = max((fm.horizontalAdvance(x) for x in (self.message_text or 'Bonjour').splitlines()), default=0)
            return max(170, min(int(avail * .88), max(220, longest + 70)))
        except Exception:
            return max(170, int(avail * .85))

    def refresh_responsive_size(self):
        try:
            width = self._responsive_widths()
            self.setFixedWidth(width)
            inner = width - 30
            for blk in self._blocks:
                blk.fit(inner)
            self._outer.activate()
            self.setFixedHeight(self._outer.sizeHint().height())
        except Exception as e:
            try: _v21_log('Reflow bulle V28 : ' + repr(e))
            except Exception: pass

    _compact_message_height = refresh_responsive_size

    def resizeEvent(self, event):
        QFrame.resizeEvent(self, event)


class _V28TypingBubble(QFrame):
    """Bulle « l'IA écrit… » affichée pendant une requête."""

    def __init__(self, name, parent=None):
        super().__init__(parent)
        self.setObjectName('V28Typing')
        self._name = name or 'IA'
        self._n = 0
        lay = QHBoxLayout(self); lay.setContentsMargins(14, 9, 14, 9); lay.setSpacing(8)
        self.label = QLabel('')
        lay.addWidget(self.label)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.restyle()
        self._timer = QTimer(self); self._timer.setInterval(420); self._timer.timeout.connect(self._tick); self._timer.start()
        self._tick()

    def restyle(self):
        p = _v28_palette()
        self.setStyleSheet(f'#V28Typing{{background:{p["ai_bg"]};border:1px solid {p["ai_border"]};border-radius:14px;}}'
                           f'#V28Typing QLabel{{color:{p["muted"]};background:transparent;font-size:9.5pt;}}')

    def _tick(self):
        self._n = (self._n + 1) % 4
        self.label.setText('%s écrit%s' % (self._name, '.' * self._n + ' ' * (3 - self._n)))
        self.adjustSize()


def _v28_panel_show_typing(self):
    try:
        self._v28_hide_typing()
        bubble = _V28TypingBubble(self.display_name(self.current) if getattr(self, 'current', '') else 'IA', self.message_container)
        bubble.adjustSize()
        idx = max(0, self.message_layout.count() - 1)
        self.message_layout.insertWidget(idx, bubble, 0, Qt.AlignmentFlag.AlignLeft)
        self._v28_typing = bubble
        QTimer.singleShot(0, self._v22_scroll)
    except Exception as e:
        _v21_log('Indicateur de réponse V28 : ' + repr(e))


def _v28_panel_hide_typing(self):
    bubble = getattr(self, '_v28_typing', None)
    self._v28_typing = None
    if bubble is not None:
        try:
            self.message_layout.removeWidget(bubble)
            bubble.hide(); bubble.setParent(None); bubble.deleteLater()
        except Exception:
            pass


AIPanel._v28_show_typing = _v28_panel_show_typing
AIPanel._v28_hide_typing = _v28_panel_hide_typing
_v28_start_anim_original = AIPanel._start_send_animation
_v28_stop_anim_original = AIPanel._stop_send_animation


def _v28_start_anim(self):
    _v28_start_anim_original(self)
    self._v28_show_typing()


def _v28_stop_anim(self):
    self._v28_hide_typing()
    _v28_stop_anim_original(self)


AIPanel._start_send_animation = _v28_start_anim
AIPanel._stop_send_animation = _v28_stop_anim

_v28_format_original = AIPanel._format_message_widgets


def _v28_format_messages(self, messages):
    # Un rechargement du fil pendant une requête ne doit pas faire disparaître l'indicateur.
    self._v28_typing = None
    _v28_format_original(self, messages)
    if getattr(self, '_request_busy', False):
        self._v28_show_typing()


AIPanel._format_message_widgets = _v28_format_messages


# =====================================================================
# V29 — enregistrement (déjà idempotent), couleurs enregistrées,
# instructions de discussion, liaisons contournant les blocs.
# =====================================================================
def _v29_text_on(bg):
    c = QColor(bg)
    lum = 0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()
    return '#111827' if lum > 150 else '#f1f5f9'


def _v29_border_for(bg):
    c = QColor(bg)
    return (c.lighter(155) if c.lightness() < 128 else c.darker(125)).name()


def _v29_slot(self, name):
    """Dictionnaire réellement enregistré d'un profil IA (cfg_for renvoie une copie pour les IA intégrées)."""
    if name in AI_BUILTINS:
        return self.ai_data.setdefault('providers', {}).setdefault(AI_BUILTINS[name]['key'], {})
    return self.ai_data.setdefault('custom', {}).setdefault(name, {})


def _v29_get_ai_colors(self, name):
    d = {'ai_bg': '#0b1628', 'ai_border': '#26364d', 'user_bg': '#173d6e', 'user_border': '#356fae'}
    try:
        saved = self._v29_slot(name).get('bubble_colors', {})
        if isinstance(saved, dict):
            d.update({k: v for k, v in saved.items() if k in d and isinstance(v, str) and v})
    except Exception:
        pass
    return d


def _v29_save_colors(self, name, d):
    old = self._v29_get_ai_colors(name)
    new = {k: v for k, v in dict(d).items() if k in old}
    for bg_key, border_key in (('ai_bg', 'ai_border'), ('user_bg', 'user_border')):
        if new.get(bg_key) != old.get(bg_key):
            new[border_key] = _v29_border_for(new[bg_key])
    self._v29_slot(name)['bubble_colors'] = new
    self.save_ai_data()


AIPanel._v29_slot = _v29_slot
AIPanel._v29_get_ai_colors = _v29_get_ai_colors
AIPanel.get_ai_colors = _v29_get_ai_colors
AIPanel._save_colors = _v29_save_colors


def _v29_instructions_text(self):
    try:
        s = self.assistant_settings_for(self.current)
        if s.get('instructions_on', True):
            return str(s.get('instructions', '') or '').strip()
    except Exception:
        pass
    return ''


def _v29_instructions_active(self):
    return bool(self._v29_instructions_text())


def _v29_open_instructions(self):
    name = self.current
    if not name:
        return
    dlg = QDialog(self.window())
    dlg.setWindowTitle('Instructions de la discussion — ' + self.display_name(name))
    dlg.resize(560, 420)
    dlg.setStyleSheet(_dialog_style() + _v19_dialog_theme_css(self))
    lay = QVBoxLayout(dlg)
    title = QLabel('Instructions envoyées avec chaque message')
    title.setStyleSheet('font-size:13pt;font-weight:700;')
    lay.addWidget(title)
    info = QLabel('Écrivez ici ce que l’IA doit toujours savoir ou respecter dans cette discussion '
                  '(profil « ' + self.display_name(name) + ' »). Ces instructions ne servent que pour la discussion.\n'
                  'Exemples : « Réponds toujours en français simple. » · « Mes élèves ont 14 ans. » · « J’utilise une carte Arduino UNO. »')
    info.setWordWrap(True)
    info.setStyleSheet('color:#94a3b8;')
    lay.addWidget(info)
    cur = self.assistant_settings_for(name)
    edit = QPlainTextEdit()
    edit.setPlaceholderText('Par exemple : Réponds toujours en français simple, avec des phrases courtes.')
    edit.setPlainText(str(cur.get('instructions', '') or ''))
    lay.addWidget(edit, 1)
    row = QHBoxLayout()
    on = QCheckBox('Activer ces instructions')
    on.setChecked(bool(cur.get('instructions_on', True)))
    count = QLabel('')
    count.setStyleSheet('color:#94a3b8;')
    row.addWidget(on); row.addStretch(); row.addWidget(count)
    lay.addLayout(row)
    LIMIT = 2000

    def refresh():
        t = edit.toPlainText()
        if len(t) > LIMIT:
            edit.blockSignals(True); edit.setPlainText(t[:LIMIT]); edit.moveCursor(QTextCursor.MoveOperation.End); edit.blockSignals(False)
            t = t[:LIMIT]
        count.setText('%d / %d' % (len(t), LIMIT))
    edit.textChanged.connect(refresh)
    refresh()
    btns = QHBoxLayout()
    clear = QPushButton('Effacer')
    cancel = QPushButton('Annuler')
    save = QPushButton('Enregistrer'); save.setObjectName('primary')
    btns.addWidget(clear); btns.addStretch(); btns.addWidget(cancel); btns.addWidget(save)
    lay.addLayout(btns)
    clear.clicked.connect(lambda: edit.setPlainText(''))
    cancel.clicked.connect(dlg.reject)

    def do_save():
        s = self.assistant_settings_for(name)
        s['instructions'] = edit.toPlainText().strip()[:LIMIT]
        s['instructions_on'] = bool(on.isChecked())
        self.save_assistant_settings(name, s)
        try:
            self.main.status('Instructions de la discussion enregistrées.' if s['instructions'] else 'Instructions de la discussion effacées.')
        except Exception:
            pass
        dlg.accept()
    save.clicked.connect(do_save)
    dlg.exec()


AIPanel._v29_instructions_text = _v29_instructions_text
AIPanel._v29_instructions_active = _v29_instructions_active
AIPanel._v29_open_instructions = _v29_open_instructions

_v29_save_settings_original = AIPanel.save_assistant_settings


def _v29_save_settings(self, name, settings):
    # La fenêtre « Paramètres de l’IA » réécrit les réglages : on conserve les instructions.
    try:
        old = self.assistant_settings_for(name)
        settings = dict(settings)
        for k in ('instructions', 'instructions_on'):
            if k not in settings and k in old:
                settings[k] = old[k]
    except Exception:
        pass
    return _v29_save_settings_original(self, name, settings)


AIPanel.save_assistant_settings = _v29_save_settings
_v29_build_context_original = AIPanel.build_context


def _v29_build_context(self):
    base = _v29_build_context_original(self)
    txt = self._v29_instructions_text()
    if txt:
        base += ('\n\nINSTRUCTIONS PERMANENTES DE L’UTILISATEUR POUR CETTE DISCUSSION '
                 '(à appliquer dans chaque réponse, sans les rappeler) :\n' + txt)
    return base


AIPanel.build_context = _v29_build_context


# =====================================================================
# V29.1 — discussions en cercles, envoi du code vers PERSO,
# vue de l'organigramme toujours bien cadrée au démarrage.
# =====================================================================
def _v291_send_code_to_perso(self, code):
    code = str(code or '').strip('\n')
    if not code.strip():
        return
    template = '#include <Arduino.h>\n\nvoid setup() {\n}\n\nvoid loop() {\n}'
    existing = str(self.v22_perso_code or '')
    mode = 'replace'
    if existing.strip() and existing.strip() != template.strip():
        box = QMessageBox(self)
        box.setWindowTitle('Envoyer vers PERSO')
        box.setIcon(QMessageBox.Icon.Question)
        box.setText('Le code PERSO contient déjà du code.\nQue voulez-vous faire avec ce nouveau code ?')
        b_replace = box.addButton('Remplacer', QMessageBox.ButtonRole.DestructiveRole)
        b_append = box.addButton('Ajouter à la suite', QMessageBox.ButtonRole.AcceptRole)
        box.addButton('Annuler', QMessageBox.ButtonRole.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        if clicked is b_append:
            mode = 'append'
        elif clicked is b_replace:
            mode = 'replace'
        else:
            return
    if mode == 'append':
        self.v22_perso_code = existing.rstrip() + '\n\n// ---- Code ajouté depuis l’assistant IA ----\n' + code + '\n'
    else:
        self.v22_perso_code = code + '\n'
    d = _v22_load_store()
    d['perso_code'] = self.v22_perso_code
    _v22_save_store(d)
    try:
        self.status('Code envoyé vers PERSO.')
    except Exception:
        pass
    QTimer.singleShot(0, self.perso)


Main._v291_send_code_to_perso = _v291_send_code_to_perso


# ---------- discussions ouvertes : un cercle par discussion ----------
def _v291_tabs_list(self):
    name = self.current
    if not name:
        return []
    store = self.ai_data.setdefault('open_tabs', {})
    lst = list(store.get(name, []))
    valid = {s.get('id') for s in self.conversation_bucket(name)}
    new = [x for x in lst if x in valid]
    cs = self.current_session
    if cs and cs in valid and cs not in new:
        new.append(cs)
    while len(new) > 5:
        drop = next((x for x in new if x != cs), None)
        if drop is None:
            break
        new.remove(drop)
    if new != lst:
        store[name] = new
        try:
            self.save_ai_data()
        except Exception:
            pass
    return new


def _v291_session_title(self, sid):
    for s in self.conversation_bucket():
        if s.get('id') == sid:
            return str(s.get('title') or 'Nouvelle discussion')
    return 'Discussion'


def _v291_refresh_tabs(self, force=False):
    logo = getattr(self, '_v25_provider_logo', None)
    hdr = getattr(self, '_v25_hdr', None)
    if logo is None or hdr is None or hdr.layout() is None:
        return
    try:
        sids = self._v291_tabs_list()
        titles = tuple(self._v291_session_title(x) for x in sids)
        sig = (self.current, tuple(sids), self.current_session, titles)
        if not force and sig == getattr(self, '_v291_sig', None):
            return
        self._v291_sig = sig
        for w in getattr(self, '_v291_extras', []):
            try:
                w.hide(); w.setParent(None); w.deleteLater()
            except Exception:
                pass
        self._v291_extras = []
        n = len(sids)
        active = sids.index(self.current_session) if self.current_session in sids else 0
        provider = self.provider_base(self.current) or self.current or 'UNO Studio'
        lay = hdr.layout()
        if not getattr(logo, '_v291_connected', False):
            try:
                logo.clicked.disconnect()
            except Exception:
                pass
            logo.clicked.connect(lambda checked=False: self._v291_click(0))
            logo.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            logo.customContextMenuRequested.connect(lambda pos: self._v291_tab_menu(0, logo.mapToGlobal(pos)))
            logo._v291_connected = True
        logo.badge = 1 if n > 1 else 0
        logo.set_active(True if n <= 1 else active == 0)
        base = self.display_name(self.current) if self.current else 'Assistant IA'
        logo.setToolTip(base if n <= 1 else '%s — %s' % (base, titles[0]))
        pos = lay.indexOf(logo)
        for i in range(1, n):
            b = AILogoButton(provider, hdr)
            b.setFixedSize(logo.width(), logo.height())
            b.badge = i + 1
            b.set_active(active == i)
            b.setToolTip('%s — %s' % (base, titles[i]))
            b.clicked.connect(lambda checked=False, k=i: self._v291_click(k))
            b.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda p, k=i, bb=b: self._v291_tab_menu(k, bb.mapToGlobal(p)))
            lay.insertWidget(pos + i, b)
            self._v291_extras.append(b)
    except Exception as e:
        _v21_log('Cercles de discussion V29.1 : ' + repr(e))


def _v291_click(self, index):
    sids = self._v291_tabs_list()
    active = sids.index(self.current_session) if self.current_session in sids else 0
    if len(sids) <= 1 or index == active or index >= len(sids):
        self.show_provider_menu()
        return
    try:
        self._save_current_scroll()
    except Exception:
        pass
    self.current_session = sids[index]
    self.load_conversation()
    self.input.setFocus()


def _v291_tab_menu(self, index, global_pos):
    sids = self._v291_tabs_list()
    menu = QMenu(self)
    if len(sids) > 1 and index < len(sids):
        act = menu.addAction('Fermer cette discussion (reste dans l’historique)')
        act.triggered.connect(lambda checked=False: self._v291_close_tab(index))
    menu.addAction('Historique des discussions…').triggered.connect(lambda checked=False: self.open_history())
    menu.exec(global_pos)


def _v291_close_tab(self, index):
    sids = self._v291_tabs_list()
    if len(sids) <= 1 or index >= len(sids):
        return
    sid = sids[index]
    store = self.ai_data.setdefault('open_tabs', {})
    store[self.current] = [x for x in sids if x != sid]
    if self.current_session == sid:
        remaining = store[self.current]
        self.current_session = remaining[min(index, len(remaining) - 1)]
        self.save_ai_data()
        self.load_conversation()
    else:
        self.save_ai_data()
    self._v291_refresh_tabs(True)


AIPanel._v291_tabs_list = _v291_tabs_list
AIPanel._v291_session_title = _v291_session_title
AIPanel._v291_refresh_tabs = _v291_refresh_tabs
AIPanel._v291_click = _v291_click
AIPanel._v291_tab_menu = _v291_tab_menu
AIPanel._v291_close_tab = _v291_close_tab

_v291_load_conv_original = AIPanel.load_conversation


def _v291_load_conversation(self, *a, **k):
    r = _v291_load_conv_original(self, *a, **k)
    try:
        self._v291_refresh_tabs()
    except Exception:
        pass
    return r


AIPanel.load_conversation = _v291_load_conversation
_v291_new_disc_original = AIPanel.new_discussion


def _v291_new_discussion(self):
    # Pas de cercle en double : une discussion vide est simplement réutilisée.
    s = self.current_session_obj()
    if s is not None and not s.get('messages'):
        self.input.setFocus()
        return
    _v291_new_disc_original(self)


AIPanel.new_discussion = _v291_new_discussion
_v291_update_logo_original = _aipanel_update_provider_logo_v25


def _v291_update_logo(self):
    _v291_update_logo_original(self)
    try:
        self._v291_refresh_tabs()
    except Exception:
        pass


_aipanel_update_provider_logo_v25 = _v291_update_logo


# ---------- vue de l'organigramme : toujours cadrée ----------
def _v291_canvas_ok(self):
    try:
        r = self.scene.itemsBoundingRect()
        if not r.isValid() or r.isEmpty() or not self.nodes():
            return True
        vp = self.viewport().rect()
        if vp.width() < 200 or vp.height() < 150:
            return True
        vis = self.mapToScene(vp).boundingRect()
        sc = self.transform().m11()
        if not vis.intersects(r):
            return False
        if sc < 0.2 and r.width() * 0.2 < vp.width() and r.height() * 0.2 < vp.height():
            return False
        if sc > 4.0:
            return False
        return True
    except Exception:
        return True


def _v291_canvas_autofit(self, force=False):
    try:
        vp = self.viewport().rect()
        if vp.width() < 250 or vp.height() < 150:
            return
        if force or getattr(self, '_v291_auto', False) or not self._v291_canvas_ok():
            self.fit_all()
    except Exception:
        pass


Canvas._v291_canvas_ok = _v291_canvas_ok
Canvas._v291_autofit = _v291_canvas_autofit
_v291_canvas_init_original = Canvas.__init__


def _v291_canvas_init(self, *a, **k):
    _v291_canvas_init_original(self, *a, **k)
    self._v291_auto = True


Canvas.__init__ = _v291_canvas_init
_v291_canvas_resize_original = Canvas.resizeEvent


def _v291_canvas_resize(self, e):
    _v291_canvas_resize_original(self, e)
    if getattr(self, '_v291_auto', False):
        QTimer.singleShot(0, self._v291_autofit)


Canvas.resizeEvent = _v291_canvas_resize
_v291_canvas_wheel_original = Canvas.wheelEvent


def _v291_canvas_wheel(self, e):
    self._v291_auto = False
    _v291_canvas_wheel_original(self, e)


Canvas.wheelEvent = _v291_canvas_wheel
_v291_canvas_press_original = Canvas.mousePressEvent


def _v291_canvas_press(self, e):
    self._v291_auto = False
    _v291_canvas_press_original(self, e)


Canvas.mousePressEvent = _v291_canvas_press


def _v291_schedule_fit(main, delays=(0, 250, 900, 2000)):
    try:
        main.canvas._v291_auto = True
        for d in delays:
            QTimer.singleShot(d, main.canvas._v291_autofit)
    except Exception:
        pass


_v291_main_show_original = Main.showEvent


def _v291_main_show(self, event):
    _v291_main_show_original(self, event)
    if not getattr(self, '_v291_shown', False):
        self._v291_shown = True
        _v291_schedule_fit(self, (0, 200, 600, 1500, 3000))
    else:
        QTimer.singleShot(150, self.canvas._v291_autofit)


Main.showEvent = _v291_main_show
for _n in ('open_project_path', 'new_project', 'import_project_file', 'load_source_as_project'):
    if hasattr(Main, _n):
        def _mk(orig):
            def wrapper(self, *a, **k):
                r = orig(self, *a, **k)
                _v291_schedule_fit(self, (0, 200, 700))
                return r
            return wrapper
        setattr(Main, _n, _mk(getattr(Main, _n)))


# =====================================================================
# V30
# =====================================================================
import difflib as _v30_difflib
from PySide6.QtGui import QTransform
from PySide6.QtWidgets import QGraphicsItem

_V24_ICONS['enter'] = '<path d="M20 4v7a4 4 0 0 1-4 4H4"/><path d="m9 10-5 5 5 5"/>'


# ---------- 1. Boutons d'action des réponses : icônes seules ----------
def _v30_mix(bg, fg, t):
    b = QColor(bg); f = QColor(fg)
    return QColor(int(b.red() + (f.red() - b.red()) * t), int(b.green() + (f.green() - b.green()) * t),
                  int(b.blue() + (f.blue() - b.blue()) * t)).name()


def _v30_icon_color(self):
    try:
        c = self._bubble_colors()
        bg = c['user_bg'] if self.role == 'user' else c['ai_bg']
        return _v30_mix(bg, _v29_text_on(bg), 0.78)
    except Exception:
        return '#94a3b8'


def _v30_ghost_button(tip, parent=None):
    b = QPushButton(); b.setFixedSize(30, 26); b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setToolTip(tip); b.setIconSize(QSize(16, 16))
    return b


def _v30_msg_build_actions(self, copy_callback, speak_callback, regen_callback, cont_callback):
    lay = self._actions
    # Copier : icône seule
    try:
        self.copy_btn.clicked.disconnect()
    except Exception:
        pass
    self.copy_btn.setText('')
    self.copy_btn.setFixedSize(30, 26)
    self.copy_btn.setToolTip('Copier la réponse' if self.role == 'assistant' else 'Copier le message')
    self.copy_btn.clicked.connect(lambda checked=False: self._v30_copy())
    # l'ancien menu « ⋯ » disparaît
    more = getattr(self, '_more', None)
    if more is not None:
        try:
            lay.removeWidget(more); more.hide(); more.setParent(None); more.deleteLater()
        except Exception:
            pass
        self._more = None
    self.regen_btn = None; self.reply_btn = None
    self._v30_regen_cb = regen_callback; self._v30_cont_cb = cont_callback
    if self.role == 'assistant':
        if regen_callback:
            self.regen_btn = _v30_ghost_button('Régénérer la réponse')
            self.regen_btn.clicked.connect(lambda checked=False: regen_callback())
            lay.addWidget(self.regen_btn); self.regen_btn.hide()
        if cont_callback:
            self.reply_btn = _v30_ghost_button('Répondre : demander à l’IA de poursuivre sa réponse')
            self.reply_btn.clicked.connect(lambda checked=False: cont_callback())
            lay.addWidget(self.reply_btn); self.reply_btn.hide()
    if self.read_btn is not None:
        self.read_btn.setFixedSize(30, 26); self.read_btn.setToolTip('Lire à voix haute')
    self._v30_style_actions()


def _v30_msg_style_actions(self):
    col = _v30_icon_color(self)
    self._v30_col = col
    for btn, name in ((getattr(self, 'copy_btn', None), 'copy'), (getattr(self, 'regen_btn', None), 'refresh'),
                      (getattr(self, 'reply_btn', None), 'enter')):
        if btn is not None:
            btn.setText(''); btn.setIcon(_v24_icon(name, col, 16)); btn.setIconSize(QSize(16, 16))
    rb = getattr(self, 'read_btn', None)
    if rb is not None:
        rb.setProperty('v30col', col)
        if not rb.property('v30state'):
            rb.setIcon(_v24_icon('volume', col, 16)); rb.setIconSize(QSize(16, 16))


def _v30_msg_copy(self):
    QApplication.clipboard().setText(str(self.message_text or ''))
    col = getattr(self, '_v30_col', '#94a3b8')
    self.copy_btn.setIcon(_v24_icon('check', '#22c55e', 16))
    def back():
        try:
            self.copy_btn.setIcon(_v24_icon('copy', getattr(self, '_v30_col', col), 16))
        except RuntimeError:
            pass
    QTimer.singleShot(1300, back)


_v30_msg_init_original = AIMessageWidget.__init__


def _v30_msg_init(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regen_callback=None, cont_callback=None):
    _v30_msg_init_original(self, role, text, display_name, copy_callback, speak_callback, parent, regen_callback, cont_callback)
    try:
        self._v30_build_actions(copy_callback, speak_callback, regen_callback, cont_callback)
    except Exception as e:
        try: _v21_log('Actions V30 : ' + repr(e))
        except Exception: pass


AIMessageWidget.__init__ = _v30_msg_init
AIMessageWidget._v30_build_actions = _v30_msg_build_actions
AIMessageWidget._v30_style_actions = _v30_msg_style_actions
AIMessageWidget._v30_copy = _v30_msg_copy
_v30_msg_style_original = AIMessageWidget.apply_v22_style


def _v30_msg_style(self):
    _v30_msg_style_original(self)
    try:
        if getattr(self, '_actions', None) is not None and hasattr(self, 'copy_btn'):
            self._v30_style_actions()
    except Exception:
        pass


AIMessageWidget.apply_v22_style = _v30_msg_style
AIMessageWidget.apply_theme = lambda self: self.apply_v22_style()


def _v30_set_tts_state(self, button, state):
    if button is None:
        return
    try:
        col = button.property('v30col') or '#94a3b8'
        name = {'playing': 'pause', 'paused': 'play'}.get(state, 'volume')
        button.setProperty('v30state', '' if state in (None, 'stopped') else state)
        button.setIcon(_v24_icon(name, col, 16)); button.setIconSize(QSize(16, 16))
        button.setToolTip({'playing': 'Mettre la lecture en pause', 'paused': 'Reprendre la lecture'}.get(state, 'Lire à voix haute'))
    except Exception:
        pass


AIPanel._set_tts_button_state = _v30_set_tts_state


def _v30_refresh_actions(self):
    self._v30_actions_pending = False
    try:
        widgets = []
        for i in range(self.message_layout.count()):
            it = self.message_layout.itemAt(i)
            w = it.widget() if it is not None else None
            if isinstance(w, AIMessageWidget):
                widgets.append(w)
        last = None
        for w in widgets:
            if w.role == 'assistant':
                last = w
        for w in widgets:
            show = (w is last)
            for b in (getattr(w, 'regen_btn', None), getattr(w, 'reply_btn', None)):
                if b is not None:
                    b.setVisible(show)
    except Exception:
        pass


def _v30_refresh_actions_soon(self):
    if getattr(self, '_v30_actions_pending', False):
        return
    self._v30_actions_pending = True
    QTimer.singleShot(0, self._v30_refresh_actions)
    QTimer.singleShot(120, self._v30_refresh_actions)


AIPanel._v30_refresh_actions = _v30_refresh_actions
AIPanel._v30_refresh_actions_soon = _v30_refresh_actions_soon
_v30_replace_widget_original = AIPanel._replace_message_widget


def _v30_replace_widget(self, *a, **k):
    w = _v30_replace_widget_original(self, *a, **k)
    self._v30_refresh_actions_soon()
    return w


AIPanel._replace_message_widget = _v30_replace_widget
_v30_format_original = AIPanel._format_message_widgets


def _v30_format(self, messages):
    _v30_format_original(self, messages)
    self._v30_refresh_actions_soon()


AIPanel._format_message_widgets = _v30_format


# ---------- 2. Mémoire de défilement par discussion ----------
def _v30_save_scroll(self):
    try:
        sid = getattr(self, '_v30_shown_sid', None)
        if sid and hasattr(self, 'chat_scroll'):
            bar = self.chat_scroll.verticalScrollBar()
            self._v197_scroll_positions[sid] = (bar.value(), bar.maximum() - bar.value() <= 6)
    except Exception:
        pass


def _v30_restore_scroll(self):
    sid = self.current_session
    saved = self._v197_scroll_positions.get(sid)
    self._v30_shown_sid = sid
    def apply():
        try:
            if self.current_session != sid:
                return
            bar = self.chat_scroll.verticalScrollBar()
            if isinstance(saved, tuple) and not saved[1]:
                bar.setValue(max(0, min(bar.maximum(), saved[0])))
            else:
                bar.setValue(bar.maximum())
            self._update_last_message_button()
        except Exception:
            pass
    for d in (0, 150, 320, 520):
        QTimer.singleShot(d, apply)


AIPanel._save_current_scroll = _v30_save_scroll
AIPanel._restore_scroll_or_bottom = _v30_restore_scroll


# ---------- 3. Historique relié aux projets ----------
def _v30_proj_info(self):
    m = getattr(self, 'main', None)
    name = ''
    try:
        name = (m.project_name.text() or '').strip()
    except Exception:
        pass
    path = ''
    try:
        path = str(getattr(m, 'current_project_path', '') or '')
    except Exception:
        pass
    return {'name': name or 'Projet sans nom', 'path': path}


def _v30_same_project(p, q):
    if not p or not q:
        return False
    pa, qa = p.get('path') or '', q.get('path') or ''
    if pa and qa:
        return os.path.normcase(pa) == os.path.normcase(qa)
    return (p.get('name') or '').strip().lower() == (q.get('name') or '').strip().lower()


_v30_save_ai_original = AIPanel.save_ai_data


def _v30_save_ai(self, *a, **k):
    try:
        s = self.current_session_obj()
        if s is not None:
            info = self._v30_proj_info()
            if not s.get('project') or not s.get('messages'):
                s['project'] = info
            elif not s['project'].get('path') and info['path'] and s['project'].get('name', '').strip().lower() == info['name'].strip().lower():
                s['project']['path'] = info['path']
    except Exception:
        pass
    return _v30_save_ai_original(self, *a, **k)


AIPanel.save_ai_data = _v30_save_ai
AIPanel._v30_proj_info = _v30_proj_info


def _v30_hist_html(text):
    out = []
    try:
        for kind, payload in _v28_split_blocks(text or ''):
            if kind == 'code':
                out.append('<div style="margin:6px 0;">' + _v28_highlight(payload[1], payload[0]) + '</div>')
            else:
                out.append(AIMessageText._to_html(payload))
    except Exception:
        out = [AIMessageText._to_html(text or '')]
    return ''.join(out)


def _v30_open_history(self):
    if not self.current:
        return
    cur_proj = self._v30_proj_info()
    dlg = QDialog(self); dlg.setWindowTitle('Historique des discussions — ' + self.display_name(self.current)); dlg.resize(1040, 680)
    _outer = QVBoxLayout(dlg); _outer.setContentsMargins(8, 8, 8, 8)
    _tabs = QTabWidget(); _outer.addWidget(_tabs)
    _page = QWidget(); root = QVBoxLayout(_page); _tabs.addTab(_page, 'Discussions')
    top = QHBoxLayout(); title = QLabel('HISTORIQUE DES DISCUSSIONS'); title.setStyleSheet('font-size:13pt;font-weight:700;')
    top.addWidget(title); top.addStretch()
    flt = QComboBox(); flt.setMinimumWidth(260); flt.setToolTip('Filtrer par projet')
    top.addWidget(QLabel('Projet :')); top.addWidget(flt); root.addLayout(top)
    search = QLineEdit(); search.setPlaceholderText('Rechercher dans les titres, les projets et les messages…'); root.addWidget(search)
    body = QHBoxLayout(); lst = QListWidget(); lst.setMinimumWidth(340); preview = QTextBrowser()
    body.addWidget(lst, 1); body.addWidget(preview, 2); root.addLayout(body, 1)
    nav = QHBoxLayout(); count = QLabel('')
    prevb = QPushButton('▲'); nextb = QPushButton('▼'); prevb.setToolTip('Résultat précédent'); nextb.setToolTip('Résultat suivant')
    nav.addWidget(QLabel('Résultats :')); nav.addWidget(count); nav.addStretch(); nav.addWidget(prevb); nav.addWidget(nextb); root.addLayout(nav)
    sessions = list(self.conversation_bucket())
    def proj_of(s):
        p = s.get('project')
        return p if p else None
    # groupes de projets (le projet actuel d'abord)
    def build_groups():
        groups = []
        for s in sorted(sessions, key=lambda x: x.get('updated', 0), reverse=True):
            p = proj_of(s)
            g = next((g for g in groups if (g['p'] is None and p is None) or (g['p'] is not None and p is not None and _v30_same_project(g['p'], p))), None)
            if g is None:
                g = {'p': p, 'sessions': []}; groups.append(g)
            g['sessions'].append(s)
        groups.sort(key=lambda g: (0 if (g['p'] is not None and _v30_same_project(g['p'], cur_proj)) else (2 if g['p'] is None else 1), -max(x.get('updated', 0) for x in g['sessions'])))
        return groups
    state = {'groups': build_groups()}
    def label_of(g):
        if g['p'] is None:
            return 'Sans projet'
        return g['p'].get('name') or 'Projet sans nom'
    def fill_filter():
        flt.blockSignals(True); flt.clear()
        flt.addItem('Tous les projets', 'all')
        flt.addItem('Projet actuel : ' + cur_proj['name'], 'cur')
        for i, g in enumerate(state['groups']):
            if g['p'] is not None and _v30_same_project(g['p'], cur_proj):
                continue
            flt.addItem(label_of(g), 'g%d' % i)
        flt.blockSignals(False)
    def matches(s, q):
        if not q:
            return True
        pj = (proj_of(s) or {}).get('name', '')
        return q in (s.get('title', '') + ' ' + pj + ' ' + ' '.join(m.get('text', '') for m in s.get('messages', []))).lower()
    def render(keep=None):
        lst.clear(); q = search.text().strip().lower(); mode = flt.currentData() or 'all'
        first_sel = None
        for gi, g in enumerate(state['groups']):
            is_cur = g['p'] is not None and _v30_same_project(g['p'], cur_proj)
            if mode == 'cur' and not is_cur:
                continue
            if mode.startswith('g') and mode != 'all' and mode != 'cur' and mode != 'g%d' % gi:
                continue
            items = [s for s in g['sessions'] if matches(s, q)]
            if not items:
                continue
            head = QListWidgetItem(('● ' if is_cur else '▪ ') + label_of(g) + ('  (projet actuel)' if is_cur else '') + '  —  %d' % len(items))
            f = head.font(); f.setBold(True); head.setFont(f)
            head.setFlags(Qt.ItemFlag.ItemIsEnabled); head.setBackground(QColor(37, 99, 235, 45 if is_cur else 22))
            head.setData(Qt.ItemDataRole.UserRole, None); lst.addItem(head)
            for s in items:
                stamp = datetime.datetime.fromtimestamp(s.get('updated', time.time())).strftime('%d/%m/%Y %H:%M')
                it = QListWidgetItem('      ' + (s.get('title') or 'Discussion') + ' — ' + stamp)
                it.setData(Qt.ItemDataRole.UserRole, s.get('id')); lst.addItem(it)
                if first_sel is None or (keep and s.get('id') == keep):
                    if first_sel is None or keep:
                        first_sel = it
        if first_sel is not None:
            lst.setCurrentItem(first_sel)
        else:
            preview.clear()
    def show_item():
        it = lst.currentItem(); sid = it.data(Qt.ItemDataRole.UserRole) if it else None
        s = next((x for x in sessions if x.get('id') == sid), None)
        if not s:
            preview.clear(); return
        pj = proj_of(s)
        parts = ['<style>body{font-family:"Segoe UI";} .msg{margin-bottom:14px;} hr{border:0;border-top:1px solid #334155;}</style>',
                 '<h2>' + _html.escape(s.get('title', 'Discussion')) + '</h2>',
                 '<p><i>Projet : ' + _html.escape((pj or {}).get('name', 'Sans projet')) + '</i></p>']
        for m in s.get('messages', []):
            parts.append('<div class="msg"><b>' + _html.escape('Vous' if m.get('role') == 'user' else self.display_name(self.current)) + '</b><br>' + _v30_hist_html(m.get('text', '')) + '</div><hr>')
        preview.setHtml(''.join(parts)); QTimer.singleShot(30, update_count)
    def update_count():
        q = search.text().strip()
        if not q:
            count.setText(''); return
        doc = preview.document(); cur = QTextCursor(doc); cur.movePosition(QTextCursor.MoveOperation.Start); n = 0
        while True:
            nxt = doc.find(q, cur)
            if nxt.isNull(): break
            n += 1; cur = nxt
        count.setText(str(n))
    def jump(back=False):
        q = search.text().strip()
        if not q: return
        flag = QTextDocument.FindFlag.FindBackward if back else QTextDocument.FindFlag(0)
        if not preview.find(q, flag):
            preview.moveCursor(QTextCursor.MoveOperation.End if back else QTextCursor.MoveOperation.Start); preview.find(q, flag)
    row = QHBoxLayout()
    new = QPushButton('＋ Nouvelle discussion'); new.setObjectName('primary')
    op = QPushButton('Ouvrir la discussion'); delete = QPushButton('🗑 Supprimer'); delete.setObjectName('danger'); close = QPushButton('Fermer')
    row.addWidget(new); row.addStretch(); row.addWidget(op); row.addWidget(delete); row.addWidget(close); root.addLayout(row)
    def selected():
        it = lst.currentItem(); return it.data(Qt.ItemDataRole.UserRole) if it else None
    def open_sel():
        sid = selected()
        if not sid: return
        self._save_current_scroll(); self.current_session = sid; self.save_ai_data(); self.load_conversation(); dlg.accept()
    def new_disc():
        dlg.accept(); QTimer.singleShot(0, self.new_discussion)
    def delete_sel():
        sid = selected()
        if not sid: return
        if msg_question(dlg, 'Supprimer la discussion', 'Voulez-vous vraiment supprimer cette discussion ?') != QMessageBox.StandardButton.Yes: return
        self.ai_data['conversations'][self.current] = [s for s in self.conversation_bucket() if s.get('id') != sid]
        self.save_ai_data(); sessions[:] = [s for s in sessions if s.get('id') != sid]
        state['groups'] = build_groups(); render(); self.load_conversation()
    search.textChanged.connect(lambda _: (render(), update_count()))
    flt.currentIndexChanged.connect(lambda _: render())
    lst.currentRowChanged.connect(lambda _: show_item())
    prevb.clicked.connect(lambda: jump(True)); nextb.clicked.connect(lambda: jump(False))
    op.clicked.connect(open_sel); new.clicked.connect(new_disc); delete.clicked.connect(delete_sel); close.clicked.connect(dlg.reject)
    lst.itemDoubleClicked.connect(lambda _: open_sel())
    fill_filter(); render(self.current_session)
    def _open_from_artifact(sid):
        self._save_current_scroll(); self.current_session = sid; self.save_ai_data(); self.load_conversation(); dlg.accept()
    try:
        self._v31_build_artifacts_tab(dlg, _tabs, sessions, cur_proj, _open_from_artifact)
    except Exception as e:
        _v21_log('Artefacts V31 : ' + repr(e))
    self._v30_history_dialog = dlg
    dlg.exec()


AIPanel.open_history = _v30_open_history


# ---------- 4. Organigramme : cadrage fiable ----------
def _v30_diagram_rect(self):
    rect = None
    for n in self.nodes():
        r = QRectF(n.x(), n.y(), n._w, n._h)
        if getattr(n, 'kind', '') == 'repeat':
            r.adjust(0, -34, 0, 0)
        rect = r if rect is None else rect.united(r)
    return rect


_v30_fit_original = Canvas.fit_all


def _v30_fit_all(self):
    r = self._v30_diagram_rect()
    if r is None:
        return _v30_fit_original(self)
    try:
        self.update_scene_bounds()
    except Exception:
        pass
    r = r.adjusted(-60, -60, 60, 60)
    self.fitInView(r, Qt.AspectRatioMode.KeepAspectRatio)
    if self.transform().m11() > 1.2:
        self.setTransform(QTransform.fromScale(1.2, 1.2))
        self.centerOn(r.center())
    self.viewport().update()


Canvas._v30_diagram_rect = _v30_diagram_rect
Canvas.fit_all = _v30_fit_all
_v30_canvas_init_original = Canvas.__init__


def _v30_canvas_init(self, *a, **k):
    _v30_canvas_init_original(self, *a, **k)
    self._v30_sig = None; self._v30_halos = []
    self._v30_timer = QTimer(self); self._v30_timer.setInterval(400)
    self._v30_timer.timeout.connect(self._v30_poll)
    self._v30_timer.start()


def _v30_poll(self):
    try:
        if not getattr(self, '_v291_auto', False) or not self.isVisible():
            return
        vp = self.viewport().size()
        if vp.width() < 250 or vp.height() < 150:
            return
        r = self._v30_diagram_rect()
        if r is None:
            return
        sig = (vp.width(), vp.height(), round(r.x()), round(r.y()), round(r.width()), round(r.height()))
        if sig != self._v30_sig:
            self._v30_sig = sig
            self.fit_all()
    except Exception:
        pass


Canvas.__init__ = _v30_canvas_init
Canvas._v30_poll = _v30_poll


# ---------- 5. Ctrl + clic droit : sélection seule ----------
_v30_press_original = Canvas.mousePressEvent


def _v30_canvas_press(self, e):
    if e.button() == Qt.MouseButton.RightButton and (e.modifiers() & Qt.KeyboardModifier.ControlModifier):
        self._v291_auto = False
        try:
            pos = e.position().toPoint()
        except Exception:
            pos = e.pos()
        item = self.itemAt(pos)
        if isinstance(item, Socket):
            item = item.node
        if isinstance(item, Node):
            item.setSelected(not item.isSelected())
            try: self.update_selection_frame()
            except Exception: pass
            self.selected.emit(self.current_selection())
            n = len(self.selected_nodes())
            self.message.emit('%d bloc(s) sélectionné(s).' % n if n else 'Sélection vide.')
        e.accept()
        return
    _v30_press_original(self, e)


Canvas.mousePressEvent = _v30_canvas_press


# ---------- 6. Code Arduino -> surbrillance des blocs ----------
class _V30Halo(QGraphicsItem):
    def __init__(self, node):
        super().__init__(node)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemStacksBehindParent, True)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        r = QRectF(0, 0, node._w, node._h)
        if getattr(node, 'kind', '') == 'repeat':
            r.adjust(0, -34, 0, 0)
        self._r = r.adjusted(-5, -5, 5, 5)
    def boundingRect(self):
        return self._r.adjusted(-8, -8, 8, 8)
    def shape(self):
        return QPainterPath()
    def paint(self, p, opt, widget=None):
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(255, 255, 255, 120), 9)); p.drawRoundedRect(self._r, 18, 18)
        p.setPen(QPen(QColor('#38bdf8'), 2.6)); p.drawRoundedRect(self._r, 18, 18)


def _v30_clear_halos(self):
    for h in list(getattr(self, '_v30_halos', [])):
        try:
            from shiboken6 import isValid as _iv
            if _iv(h):
                if h.scene() is not None:
                    h.scene().removeItem(h)
        except Exception:
            pass
    self._v30_halos = []
    try: self.viewport().update()
    except Exception: pass


def _v30_highlight(self, nodes):
    self._v30_clear_halos()
    live = []
    for n in nodes:
        try:
            if n.scene() is self.scene:
                h = _V30Halo(n); self._v30_halos.append(h); live.append(n)
        except Exception:
            pass
    if live:
        try: self.ensureVisible(live[0].sceneBoundingRect(), 60, 60)
        except Exception: pass
    self.viewport().update()


Canvas._v30_clear_halos = _v30_clear_halos
Canvas._v30_highlight = _v30_highlight

_v30_seq_original = Main.seq


def _v30_seq(self, n, seen=None, ind=1, allowed=None):
    if not getattr(self, '_v30_cap', False):
        return _v30_seq_original(self, n, seen, ind, allowed)
    st = self.__dict__.setdefault('_v30_stack', [])
    fr = {'node': n, 'children': [], 'res': []}
    if st:
        st[-1]['children'].append(fr)
    else:
        self._v30_tops.append(fr)
    st.append(fr)
    try:
        r = _v30_seq_original(self, n, seen, ind, allowed)
    finally:
        st.pop()
    fr['res'] = list(r)
    return r


def _v30_assign(fr):
    r = fr['res']
    own = [fr['node']] * len(r)
    pos = 0
    for ch in fr['children']:
        cr = ch['res']
        if not cr:
            continue
        L = len(cr)
        found = -1
        for i in range(pos, len(r) - L + 1):
            if r[i:i + L] == cr:
                found = i; break
        if found < 0:
            continue
        own[found:found + L] = _v30_assign(ch)
        pos = found + L
    return own


_v30_generate_original = Main.generate


def _v30_generate(self, *a, **k):
    self._v30_tops = []; self._v30_stack = []; self._v30_cap = True
    try:
        res = _v30_generate_original(self, *a, **k)
    finally:
        self._v30_cap = False
    try:
        texts = []; tags = []
        for fr in self._v30_tops:
            texts += fr['res']; tags += _v30_assign(fr)
        final = self.code.toPlainText().split('\n')
        sm = _v30_difflib.SequenceMatcher(None, [t.strip() for t in texts], [l.strip() for l in final], autojunk=False)
        m = {}
        for blk in sm.get_matching_blocks():
            for j in range(blk.size):
                node = tags[blk.a + j]
                if node is not None and final[blk.b + j].strip():
                    m[blk.b + j] = node
        self._v30_line_nodes = m
    except Exception:
        self._v30_line_nodes = {}
    return res


Main.seq = _v30_seq
Main.generate = _v30_generate


def _v30_code_selection(self):
    try:
        cur = self.code.textCursor()
        if not cur.hasSelection():
            self.canvas._v30_clear_halos(); return
        doc = self.code.document()
        s, e = cur.selectionStart(), cur.selectionEnd()
        a = doc.findBlock(s).blockNumber(); b = doc.findBlock(max(s, e - 1)).blockNumber()
        mp = getattr(self, '_v30_line_nodes', {}) or {}
        nodes = []
        for i in range(a, b + 1):
            n = mp.get(i)
            if n is not None and n not in nodes:
                nodes.append(n)
        if nodes:
            self.canvas._v30_highlight(nodes)
        else:
            self.canvas._v30_clear_halos()
    except Exception:
        pass


Main._v30_code_selection = _v30_code_selection
_v30_main_init_original = Main.__init__


def _v30_main_init(self, *a, **k):
    _v30_main_init_original(self, *a, **k)
    try:
        self.code.selectionChanged.connect(self._v30_code_selection)
    except Exception:
        pass


Main.__init__ = _v30_main_init


# ---------- 7. Liaisons : le moins d'angles possible ----------
def _v30_seg_hits(p, q, R):
    # Liang-Barsky : le segment pq traverse-t-il le rectangle R ?
    x0, y0, dx, dy = p.x(), p.y(), q.x() - p.x(), q.y() - p.y()
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0 - R.left()), (dx, R.right() - x0), (-dy, y0 - R.top()), (dy, R.bottom() - y0)):
        if abs(pp) < 1e-9:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                if t > t1: return False
                if t > t0: t0 = t
            else:
                if t < t0: return False
                if t < t1: t1 = t
    return t1 - t0 > 1e-6


def _v30_free_route(a, a_down, b, node_a, node_b, node_rects):
    ra = [R for (n, R) in node_rects if n is not node_a]
    rb = [R for (n, R) in node_rects if n is not node_b]
    rab = [R for (n, R) in node_rects if n is not node_a and n is not node_b]
    allr = [R for (n, R) in node_rects]
    def ok(pts):
        for i in range(len(pts) - 1):
            if len(pts) == 2:
                rects = rab
            else:
                rects = ra if i == 0 else (rb if i == len(pts) - 2 else allr)
            for R in rects:
                if _v30_seg_hits(pts[i], pts[i + 1], R):
                    return False
        return True
    dx = b.x() - a.x(); dy = b.y() - a.y()
    if a_down:
        if dy >= 24 and dx >= 30:
            pts = [a, QPointF(a.x(), b.y()), b]
            if ok(pts): return pts
        if dx >= 70:
            pts = [a, QPointF(a.x(), a.y() + 24), QPointF(b.x() - 30, b.y()), b]
            if ok(pts): return pts
        return None
    if dx >= 30 and abs(dy) < 2.0:
        pts = [a, b]
        if ok(pts): return pts
    if dx >= 60:
        for s in (36, 24, 48, 64, 84, 110, 140, 180):
            cx = b.x() - s
            if cx < a.x() + 14:
                continue
            pts = [a, QPointF(cx, b.y()), b]
            if ok(pts): return pts
    if dx >= 70:
        pts = [a, QPointF(a.x() + 26, a.y()), QPointF(b.x() - 26, b.y()), b]
        if ok(pts): return pts
    return None


def _v30_wire_update_path(self, node_rects=None, used=None):
    a = self.a.scenePos(); b = self.b.scenePos()
    pts = None; smooth = None
    try:
        sc = self.scene()
        if node_rects is None:
            node_rects = _v29_node_rects(sc) if sc is not None else []
        if used is None:
            used = []
        a_down = getattr(self.a, 'branch', None) in ('oui', 'non')
        pts = _v30_free_route(a, a_down, b, self.a.node, self.b.node, node_rects)
        if pts is None and node_rects:
            pts = _v29_route(a, a_down, b, self.a.node, self.b.node, node_rects, used)
        if pts is None and node_rects:
            smooth = _v291_smooth_path(a, b, a_down, node_rects)
    except Exception:
        pts = None; smooth = None
    if smooth is not None:
        self.prepareGeometryChange(); self.setPath(smooth); return
    if pts:
        _v29_register_used(pts, used)
        p = _v29_poly_to_path(pts, float((getattr(self, '_v31', None) or {}).get('radius', 18.0)))
    else:
        dx = max(60, abs(b.x() - a.x()) * .45)
        p = QPainterPath(a); p.cubicTo(a.x() + dx, a.y(), b.x() - dx, b.y(), b.x(), b.y())
    self.prepareGeometryChange(); self.setPath(p)


Wire.update_path = _v30_wire_update_path

APP = 'UNO Studio V33'


# =====================================================================
# V31 — partie IA
# =====================================================================
_V24_ICONS['pause'] = '<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>'
_V24_ICONS['reply'] = '<path d="M9 14 4 9l5-5"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/>'
_V24_ICONS['layers'] = '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>'
_V24_ICONS['quote'] = '<path d="M3 21c3 0 7-1 7-8V5H4v8h4"/><path d="M14 21c3 0 7-1 7-8V5h-6v8h4"/>'
_V24_ICONS['keyboard'] = '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>'
_V24_ICONS['pointer'] = '<path d="m4 4 7 17 2.5-7.5L21 11z"/>'
_V24_ICONS['palette2'] = '<path d="M12 3a9 9 0 1 0 0 18c1.1 0 2-.9 2-2 0-.5-.2-1-.5-1.3-.3-.3-.5-.8-.5-1.2 0-1.1.9-2 2-2h2.3A3.7 3.7 0 0 0 21 11c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11" r="1"/><circle cx="12" cy="7.5" r="1"/><circle cx="16.5" cy="11" r="1"/>'
import uuid as _v31_uuid
from PySide6.QtCore import QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import QGraphicsOpacityEffect, QTabWidget, QTreeWidget, QTreeWidgetItem


# ---------- 1. Lecture vocale : le bouton montre toujours pause / lecture ----------
_v31_msg_init_original = AIMessageWidget.__init__


def _v31_msg_init(self, role, text, display_name, copy_callback, speak_callback=None, parent=None, regen_callback=None, cont_callback=None):
    _v31_msg_init_original(self, role, text, display_name, copy_callback, speak_callback, parent, regen_callback, cont_callback)
    try:
        panel = getattr(speak_callback, '__self__', None)
        rb = getattr(self, 'read_btn', None)
        if panel is not None and rb is not None:
            proc = getattr(panel, '_tts_process', None)
            if proc is not None and proc.poll() is None and panel._speech_plain_text(self.message_text) == getattr(panel, '_tts_text', None):
                panel._tts_button = rb
                panel._set_tts_button_state(rb, 'paused' if getattr(panel, '_tts_paused', False) else 'playing')
    except Exception:
        pass


AIMessageWidget.__init__ = _v31_msg_init


# ---------- 2. Cercles de discussions : adaptatifs, triés par récence ----------
class _V31MoreButton(QPushButton):
    def __init__(self, count, parent=None):
        super().__init__(parent)
        self.count = count
        self.setFixedSize(38, 38); self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip('%d autre(s) discussion(s) — cliquer pour les afficher' % count)

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        light = self.palette().window().color().lightness() > 150
        c = QPointF(self.width() / 2, self.height() / 2)
        hover = self.underMouse()
        p.setPen(QPen(QColor('#94a3b8' if light else ('#60a5fa' if hover else '#334155')), 1.4))
        p.setBrush(QBrush(QColor('#ffffff' if light else '#162238')))
        p.drawEllipse(c, 17, 17)
        pm = _v24_pixmap('layers', '#475569' if light else '#cbd5e1', 18)
        if pm is not None:
            p.drawPixmap(int(c.x() - pm.width() / pm.devicePixelRatio() / 2), int(c.y() - pm.height() / pm.devicePixelRatio() / 2), pm)
        bc = QPointF(self.width() - 10, self.height() - 10)
        p.setPen(QPen(QColor('#ffffff' if light else '#0b1628'), 1.6)); p.setBrush(QColor('#2563eb')); p.drawEllipse(bc, 8.5, 8.5)
        f = self.font(); f.setBold(True); f.setPixelSize(10); p.setFont(f); p.setPen(QColor('#ffffff'))
        p.drawText(QRectF(bc.x() - 9, bc.y() - 9, 18, 18), Qt.AlignmentFlag.AlignCenter, '+%d' % self.count if self.count < 10 else '9+')
        p.end()


class _V31ResizeWatcher(QObject):
    def __init__(self, panel):
        super().__init__(panel); self.panel = panel
    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.Resize, QEvent.Type.Show):
            self.panel._v31_schedule_tabs()
        return False


def _v31_tabs_list(self):
    name = self.current
    if not name:
        return []
    store = self.ai_data.setdefault('open_tabs', {})
    lst = list(store.get(name, []))
    bucket = {s.get('id'): s for s in self.conversation_bucket(name)}
    new = [x for x in lst if x in bucket]
    cs = self.current_session
    if cs and cs in bucket and cs not in new:
        new.append(cs)
    def _last(x):
        b = bucket[x]; ts = [float(m.get('time') or 0) for m in b.get('messages', []) if isinstance(m, dict)]
        return max(ts) if ts else float(b.get('updated', 0) or 0)
    new.sort(key=lambda x: -_last(x))
    if len(new) > 40:
        new = new[:40]
    if new != lst:
        store[name] = new
    return new


def _v31_capacity(self):
    hdr = getattr(self, '_v25_hdr', None); logo = getattr(self, '_v25_provider_logo', None)
    if hdr is None or logo is None or hdr.layout() is None:
        return 4
    lay = hdr.layout()
    if hdr.width() < 150:
        return 4
    skip = set(getattr(self, '_v291_extras', [])) | {logo}
    m = lay.contentsMargins(); used = m.left() + m.right(); n = 0
    for i in range(lay.count()):
        w = lay.itemAt(i).widget()
        if w is None or w in skip or w.isHidden():
            continue
        used += max(w.minimumWidth(), w.sizeHint().width()) if w.minimumWidth() != w.maximumWidth() else w.width(); n += 1
    sp = max(0, lay.spacing())
    used += sp * (n + 1)
    step = logo.width() + sp
    avail = hdr.width() - used
    return max(3, int((avail + sp) // step))


def _v31_refresh_tabs(self, force=False):
    logo = getattr(self, '_v25_provider_logo', None); hdr = getattr(self, '_v25_hdr', None)
    if logo is None or hdr is None or hdr.layout() is None:
        return
    try:
        if not getattr(self, '_v31_watch', None):
            self._v31_watch = _V31ResizeWatcher(self); hdr.installEventFilter(self._v31_watch)
        sids = self._v291_tabs_list()
        titles = tuple(self._v291_session_title(x) for x in sids)
        cap = self._v31_capacity()
        sig = (self.current, tuple(sids), self.current_session, titles, cap, 'v32')
        if not force and sig == getattr(self, '_v291_sig', None):
            return
        self._v291_sig = sig
        for w in getattr(self, '_v291_extras', []):
            try:
                w.hide(); w.setParent(None); w.deleteLater()
            except Exception:
                pass
        self._v291_extras = []
        shown = sids if len(sids) <= cap else sids[:max(1, cap - 1)]
        if self.current_session in sids and self.current_session not in shown:
            shown = shown[:-1] + [self.current_session]
        hidden = [x for x in sids if x not in shown]
        provider = self.provider_base(self.current) or self.current or 'UNO Studio'
        lay = hdr.layout()
        if not getattr(logo, '_v291_connected', False):
            try: logo.clicked.disconnect()
            except Exception: pass
            logo.clicked.connect(lambda checked=False: self._v32_click_sid((self._v291_tabs_list() or [None])[0]))
            logo.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            logo.customContextMenuRequested.connect(lambda pos: self._v32_tab_menu_sid((self._v291_tabs_list() or [None])[0], logo.mapToGlobal(pos)))
            logo._v291_connected = True
        logo.badge = 0; logo.set_active(bool(shown) and shown[0] == self.current_session)
        base = self.display_name(self.current) if self.current else 'Assistant IA'
        logo.setToolTip(base if len(sids) <= 1 or not shown else '%s — %s' % (base, self._v291_session_title(shown[0])))
        pos = lay.indexOf(logo)
        for i in range(1, len(shown)):
            b = AILogoButton(provider, hdr)
            b.setFixedSize(logo.width(), logo.height()); b.badge = 0; b.set_active(shown[i] == self.current_session)
            b.setToolTip('%s — %s' % (base, self._v291_session_title(shown[i])))
            b.clicked.connect(lambda checked=False, sid=shown[i]: self._v32_click_sid(sid))
            b.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda p, sid=shown[i], bb=b: self._v32_tab_menu_sid(sid, bb.mapToGlobal(p)))
            lay.insertWidget(pos + i, b); self._v291_extras.append(b)
        if hidden:
            more = _V31MoreButton(len(hidden), hdr)
            more.clicked.connect(lambda checked=False, h=list(hidden), mb=more: self._v31_more_menu(h, mb))
            lay.insertWidget(pos + len(shown), more); self._v291_extras.append(more)
    except Exception as e:
        _v21_log('Cercles de discussion V31 : ' + repr(e))


def _v31_schedule_tabs(self):
    if getattr(self, '_v31_tabs_pending', False):
        return
    self._v31_tabs_pending = True
    def run():
        self._v31_tabs_pending = False
        try: self._v291_refresh_tabs()
        except Exception: pass
    QTimer.singleShot(60, run)


def _v31_age(ts):
    try:
        d = max(0, time.time() - float(ts))
    except Exception:
        return ''
    if d < 90: return 'à l’instant'
    if d < 3600: return 'il y a %d min' % (d // 60)
    if d < 86400: return 'il y a %d h' % (d // 3600)
    return 'il y a %d j' % (d // 86400)


def _v31_open_session(self, sid):
    try: self._save_current_scroll()
    except Exception: pass
    self.current_session = sid
    self.load_conversation()
    try: self.input.setFocus()
    except Exception: pass


def _v31_more_menu(self, hidden, anchor):
    menu = QMenu(self)
    menu.setStyleSheet(_dialog_style() + 'QMenu{padding:6px;}QMenu::item{padding:8px 22px 8px 12px;}QMenu::separator{height:1px;background:#334155;margin:6px 8px;}')
    cap = menu.addAction('DISCUSSIONS MASQUÉES (de la plus récente à la plus ancienne)'); cap.setEnabled(False)
    bucket = {s.get('id'): s for s in self.conversation_bucket()}
    for sid in hidden:
        s = bucket.get(sid)
        if not s: continue
        t = str(s.get('title') or 'Nouvelle discussion')
        if len(t) > 46: t = t[:45] + '…'
        a = menu.addAction(_v24_icon('chat' if 'chat' in _V24_ICONS else 'bot', None, 16), '%s   ·   %s' % (t, _v31_age(s.get('updated'))))
        a.triggered.connect(lambda checked=False, x=sid: self._v31_open_session(x))
    menu.addSeparator()
    menu.addAction(_v24_icon('history', None, 16), 'Historique de toutes les discussions…').triggered.connect(lambda checked=False: self.open_history())
    menu.addAction(_v24_icon('plus', None, 16), 'Nouvelle discussion').triggered.connect(lambda checked=False: self.new_discussion())
    menu.addAction(_v24_icon('x', None, 16), 'Fermer les cercles masqués (ils restent dans l’historique)').triggered.connect(lambda checked=False: self._v31_close_hidden(hidden))
    menu.exec(anchor.mapToGlobal(QPoint(0, anchor.height() + 2)))


def _v31_close_hidden(self, hidden):
    store = self.ai_data.setdefault('open_tabs', {})
    store[self.current] = [x for x in store.get(self.current, []) if x not in hidden]
    self.save_ai_data(); self._v291_refresh_tabs(True)


AIPanel._v291_tabs_list = _v31_tabs_list
AIPanel._v31_capacity = _v31_capacity
AIPanel._v291_refresh_tabs = _v31_refresh_tabs
AIPanel._v31_schedule_tabs = _v31_schedule_tabs
AIPanel._v31_open_session = _v31_open_session
AIPanel._v31_more_menu = _v31_more_menu
AIPanel._v31_close_hidden = _v31_close_hidden
_v31_load_conv_original = AIPanel.load_conversation


def _v31_load_conversation(self, *a, **k):
    try:
        if self.current_session:
            self.ai_data.setdefault('tab_used', {})[self.current_session] = time.time()
    except Exception:
        pass
    return _v31_load_conv_original(self, *a, **k)


AIPanel.load_conversation = _v31_load_conversation
_v31_resize_original = AIPanel.resizeEvent


def _v31_panel_resize(self, e):
    _v31_resize_original(self, e)
    self._v31_schedule_tabs()


AIPanel.resizeEvent = _v31_panel_resize


# ---------- 3. Envoi : animation en trois étapes ----------
class _V31Progress(QFrame):
    """Bulle de progression : Envoi → Réflexion → Rédaction."""
    STAGES = ('Envoi du message', 'Réflexion', 'Rédaction de la réponse')
    SUBS = ('Analyse du contexte…', 'Réflexion en cours…', 'Vérification des blocs…', 'Préparation de la réponse…')

    def __init__(self, name, parent=None):
        super().__init__(parent)
        self.setObjectName('V31Progress'); self._name = name or 'IA'
        self.stage = 0; self._t0 = time.time(); self._phase = 0.0
        self.setFixedSize(300, 78)
        self._timer = QTimer(self); self._timer.setInterval(33); self._timer.timeout.connect(self._tick); self._timer.start()
        self.restyle()

    def restyle(self):
        self.update()

    def set_stage(self, i):
        self.stage = max(self.stage, int(i)); self.update()

    def _tick(self):
        self._phase = (self._phase + 0.035) % 1.0
        self.update()

    def paintEvent(self, e):
        pal = _v28_palette()
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(QPen(QColor(pal['ai_border']), 1.2)); p.setBrush(QColor(pal['ai_bg'])); p.drawRoundedRect(r, 16, 16)
        acc = QColor(pal['accent'])
        # étincelle animée
        cx, cy = 30, 28
        import math
        for k in range(3):
            ph = (self._phase + k / 3.0) % 1.0
            rad = 5 + 10 * ph
            c = QColor(acc); c.setAlpha(int(200 * (1 - ph)))
            p.setPen(QPen(c, 1.6)); p.setBrush(Qt.BrushStyle.NoBrush); p.drawEllipse(QPointF(cx, cy), rad, rad)
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(acc); p.drawEllipse(QPointF(cx, cy), 4.2 + 0.8 * math.sin(self._phase * 6.283), 4.2 + 0.8 * math.sin(self._phase * 6.283))
        # texte avec reflet qui passe
        f = self.font(); f.setPixelSize(14); f.setBold(True); p.setFont(f)
        txt = self.STAGES[min(self.stage, 2)]
        tr = QRectF(58, 10, self.width() - 70, 22)
        p.setPen(QColor(pal['text'])); p.drawText(tr, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt)
        fm = QFontMetrics(f); w = fm.horizontalAdvance(txt)
        sh = QLinearGradient(tr.left() + (w + 60) * self._phase - 40, 0, tr.left() + (w + 60) * self._phase + 10, 0)
        c0 = QColor(acc); c0.setAlpha(0); c1 = QColor(acc); c1.setAlpha(255)
        sh.setColorAt(0, c0); sh.setColorAt(0.5, c1); sh.setColorAt(1, c0)
        p.setPen(QPen(QBrush(sh), 1)); p.drawText(tr, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt)
        # sous-titre
        f2 = self.font(); f2.setPixelSize(11.5); p.setFont(f2); p.setPen(QColor(pal['muted']))
        el = int(time.time() - self._t0)
        if self.stage == 0:
            sub = 'Transmission à %s…' % self._name
        elif self.stage == 1:
            sub = self.SUBS[(el // 3) % len(self.SUBS)] + ('   %d s' % el if el >= 5 else '')
        else:
            sub = 'La réponse arrive…'
        p.drawText(QRectF(58, 32, self.width() - 70, 18), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, sub)
        # barre d'étapes
        bx, by, bw, bh, gap = 20, 60, (self.width() - 40 - 12) / 3.0, 5, 6
        for i in range(3):
            seg = QRectF(bx + i * (bw + gap), by, bw, bh)
            p.setPen(Qt.PenStyle.NoPen)
            base = QColor(pal['ai_border']); p.setBrush(base); p.drawRoundedRect(seg, 2.5, 2.5)
            if i < self.stage:
                p.setBrush(acc); p.drawRoundedRect(seg, 2.5, 2.5)
            elif i == self.stage:
                w2 = seg.width() * 0.45; x0 = seg.left() + (seg.width() + w2) * self._phase - w2
                clip = QPainterPath(); clip.addRoundedRect(seg, 2.5, 2.5); p.save(); p.setClipPath(clip)
                g = QLinearGradient(x0, 0, x0 + w2, 0); a0 = QColor(acc); a0.setAlpha(0); g.setColorAt(0, a0); g.setColorAt(0.5, acc); g.setColorAt(1, a0)
                p.setBrush(QBrush(g)); p.drawRect(QRectF(x0, seg.top(), w2, seg.height())); p.restore()
        p.end()


def _v31_show_typing(self):
    try:
        self._v28_hide_typing()
        bubble = _V31Progress(self.display_name(self.current) if getattr(self, 'current', '') else 'IA', self.message_container)
        idx = max(0, self.message_layout.count() - 1)
        self.message_layout.insertWidget(idx, bubble, 0, Qt.AlignmentFlag.AlignLeft)
        self._v28_typing = bubble
        QTimer.singleShot(650, lambda b=bubble: self._v31_to_stage(b, 1))
        QTimer.singleShot(0, self._v22_scroll)
    except Exception as e:
        _v21_log('Progression V31 : ' + repr(e))


def _v31_to_stage(self, bubble, i):
    try:
        if getattr(self, '_v28_typing', None) is bubble:
            bubble.set_stage(i)
    except RuntimeError:
        pass


AIPanel._v28_show_typing = _v31_show_typing
AIPanel._v31_to_stage = _v31_to_stage
_v31_on_ready_original = AIPanel._on_response_ready


def _v31_on_ready(self, answer, name):
    b = getattr(self, '_v28_typing', None)
    if b is None or getattr(self, '_request_cancelled', False) or name != self.current:
        return _v31_on_ready_original(self, answer, name)
    try: b.set_stage(2)
    except RuntimeError: return _v31_on_ready_original(self, answer, name)
    QTimer.singleShot(520, lambda: _v31_on_ready_original(self, answer, name))


AIPanel._on_response_ready = _v31_on_ready


def _v31_animate_send(self):
    try:
        self._send_anim_state = (getattr(self, '_send_anim_state', 0) + 1) % 4
        self.send_btn.setText(''); self.send_btn.setIcon(_v24_icon('stop', '#ffffff', 18)); self.send_btn.setIconSize(QSize(18, 18))
        self.send_btn.setToolTip('Arrêter la réponse')
    except Exception:
        pass


AIPanel._animate_send_button = _v31_animate_send
_v31_stop_anim_original = AIPanel._stop_send_animation


def _v31_stop_anim(self):
    _v31_stop_anim_original(self)
    try:
        self.send_btn.setText(''); self.send_btn.setIcon(_v24_icon('send', '#ffffff', 19)); self.send_btn.setIconSize(QSize(19, 19))
    except Exception:
        pass


AIPanel._stop_send_animation = _v31_stop_anim


def _v31_appear(w):
    try:
        eff = QGraphicsOpacityEffect(w); eff.setOpacity(0.0); w.setGraphicsEffect(eff)
        a = QPropertyAnimation(eff, b'opacity', w); a.setDuration(340); a.setStartValue(0.0); a.setEndValue(1.0)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        def done():
            try: w.setGraphicsEffect(None)
            except RuntimeError: pass
        a.finished.connect(done); a.start(); w._v31_anim = a
    except Exception:
        pass


def _v31_reveal_last(self):
    last = None
    for i in range(self.message_layout.count()):
        it = self.message_layout.itemAt(i); w = it.widget() if it else None
        if isinstance(w, AIMessageWidget):
            last = w
    if last is not None and not getattr(last, '_v31_shown', False):
        last._v31_shown = True
        _v31_appear(last)


AIPanel._v31_reveal_last = _v31_reveal_last
_v31_append_original = AIPanel.append_message


def _v31_append_message(self, role, text):
    r = _v31_append_original(self, role, text)
    QTimer.singleShot(0, self._v31_reveal_last)
    return r


AIPanel.append_message = _v31_append_message


# ---------- 4. Menu clic droit sur une bulle + « Répondre à ce message » ----------
def _v31_owner(w):
    while w is not None and not isinstance(w, AIMessageWidget):
        w = w.parentWidget()
    return w


def _v31_msg_index(self, widget):
    s = self.current_session_obj()
    if not s:
        return -1
    ws = []
    for i in range(self.message_layout.count()):
        it = self.message_layout.itemAt(i); x = it.widget() if it else None
        if isinstance(x, AIMessageWidget):
            ws.append(x)
    msgs = s.get('messages', [])
    try:
        pos = ws.index(widget)
    except ValueError:
        return -1
    raw = getattr(widget, 'v22_raw_text', None) or widget.message_text
    if pos < len(msgs) and msgs[pos].get('role') == widget.role and (msgs[pos].get('text') == raw or True):
        return pos
    for k, m in enumerate(msgs):
        if m.get('role') == widget.role and m.get('text') == raw:
            return k
    return -1


def _v31_excerpt(text, n=360):
    t = re.sub(r'\[UNO_PROPOSAL\].*?\[/UNO_PROPOSAL\]', '', text or '', flags=re.S)
    t = re.sub(r'```.*?```', '[code]', t, flags=re.S)
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:n - 1] + '…'


def _v31_ensure_chip(self):
    chip = getattr(self, '_v31_chip', None)
    try:
        if chip is not None and chip.parent() is not None:
            return chip
    except RuntimeError:
        pass
    chip = QFrame(); chip.setObjectName('V31ReplyChip')
    hl = QHBoxLayout(chip); hl.setContentsMargins(10, 6, 6, 6); hl.setSpacing(8)
    ic = QLabel(); pm = _v24_pixmap('reply', '#60a5fa', 16)
    if pm is not None: ic.setPixmap(pm)
    chip._label = QLabel(''); chip._label.setWordWrap(True)
    x = QPushButton(); x.setFixedSize(24, 24); x.setIcon(_v24_icon('x', None, 14)); x.setIconSize(QSize(14, 14)); x.setToolTip('Annuler la réponse ciblée')
    x.clicked.connect(self._v31_clear_reply)
    hl.addWidget(ic); hl.addWidget(chip._label, 1); hl.addWidget(x)
    chip.setStyleSheet('#V31ReplyChip{background:rgba(37,99,235,0.14);border:1px solid #2f5fb3;border-left:4px solid #3b82f6;border-radius:10px;}#V31ReplyChip QLabel{background:transparent;}')
    chip.hide()
    host = self.input.parentWidget(); lay = host.layout() if host is not None else None
    if lay is not None:
        idx = lay.indexOf(self.input)
        if idx >= 0:
            lay.insertWidget(idx, chip)
        else:
            lay.insertWidget(max(0, lay.count() - 1), chip)
    self._v31_chip = chip
    return chip


def _v31_set_reply(self, role, text):
    who = 'votre message' if role == 'user' else 'la réponse de ' + (self.display_name(self.current) if self.current else 'l’IA')
    self._v31_reply = {'role': role, 'text': text}
    chip = self._v31_ensure_chip()
    chip._label.setText('<b>Répondre à %s</b><br><span style="color:#94a3b8;">%s</span>' % (_html.escape(who), _html.escape(_v31_excerpt(text, 140))))
    chip.show()
    try: self.input.setFocus()
    except Exception: pass


def _v31_clear_reply(self):
    self._v31_reply = None
    chip = getattr(self, '_v31_chip', None)
    try:
        if chip is not None: chip.hide()
    except RuntimeError:
        pass


AIPanel._v31_ensure_chip = _v31_ensure_chip
AIPanel._v31_set_reply = _v31_set_reply
AIPanel._v31_clear_reply = _v31_clear_reply
_v31_send_original = AIPanel.send_prompt


def _v31_send_prompt(self, text, display_user=True):
    rep = getattr(self, '_v31_reply', None)
    if rep and display_user and (text or '').strip() and not getattr(self, '_request_busy', False):
        who = 'mon message' if rep['role'] == 'user' else 'ta réponse'
        quote = '\n'.join('> ' + ln for ln in ('↩ En réponse à %s :' % who, _v31_excerpt(rep['text'])))
        text = quote + '\n\n' + text.strip()
        self._v31_clear_reply()
    return _v31_send_original(self, text, display_user)


AIPanel.send_prompt = _v31_send_prompt


def _v31_delete_message(self, widget):
    idx = self._v31_msg_index(widget)
    s = self.current_session_obj()
    if idx < 0 or not s:
        return
    if msg_question(self, 'Supprimer le message', 'Supprimer ce message de la discussion ?') != QMessageBox.StandardButton.Yes:
        return
    s['messages'].pop(idx); s['updated'] = time.time(); self.save_ai_data(); self.load_conversation()


def _v31_edit_message(self, widget):
    idx = self._v31_msg_index(widget)
    s = self.current_session_obj()
    if idx < 0 or not s or getattr(self, '_request_busy', False):
        return
    later = len(s['messages']) - idx - 1
    if later > 0 and msg_question(self, 'Modifier ce message', 'Les %d message(s) suivant(s) seront retirés de la discussion pour repartir de ce message.\n\nContinuer ?' % later) != QMessageBox.StandardButton.Yes:
        return
    text = s['messages'][idx].get('text', '')
    del s['messages'][idx:]; s['updated'] = time.time(); self.save_ai_data(); self.load_conversation()
    self.input.setPlainText(text); self.input.setFocus()
    c = self.input.textCursor(); c.movePosition(QTextCursor.MoveOperation.End); self.input.setTextCursor(c)


def _v31_followup(self, widget, instruction):
    self._v31_set_reply(widget.role, getattr(widget, 'v22_raw_text', None) or widget.message_text)
    self.send_prompt(instruction, True)


def _v31_bubble_menu(self, widget, global_pos, source=None):
    menu = QMenu(self)
    menu.setStyleSheet(_dialog_style() + 'QMenu{padding:6px;}QMenu::item{padding:8px 22px 8px 12px;}QMenu::separator{height:1px;background:#334155;margin:6px 8px;}')
    text = getattr(widget, 'v22_raw_text', None) or widget.message_text
    is_ai = widget.role == 'assistant'
    sel = ''
    try:
        if source is not None and hasattr(source, 'textCursor'):
            sel = source.textCursor().selectedText().replace('\u2029', '\n')
    except Exception:
        pass
    A = {}
    A['reply'] = menu.addAction(_v24_icon('reply', None, 16), 'Répondre à ce message' + ('  (ma question à l’IA)' if not is_ai else ''))
    A['quote'] = menu.addAction(_v24_icon('quote', None, 16), 'Citer dans ma réponse')
    menu.addSeparator()
    if sel.strip():
        A['copysel'] = menu.addAction(_v24_icon('copy', None, 16), 'Copier la sélection')
    A['copy'] = menu.addAction(_v24_icon('copy', None, 16), 'Copier le message')
    A['copyplain'] = menu.addAction(_v24_icon('file', None, 16), 'Copier en texte brut (sans mise en forme)')
    if is_ai:
        sub = menu.addMenu(_v24_icon('sparkle', None, 16), 'Demander à l’IA…')
        for key, label, prompt in (('simple', 'Expliquer plus simplement', 'Explique cette réponse plus simplement, avec des mots de collégien.'),
                                    ('more', 'Développer davantage', 'Développe cette réponse avec plus de détails et des exemples.'),
                                    ('short', 'Résumer en 3 lignes', 'Résume cette réponse en 3 lignes maximum.'),
                                    ('example', 'Donner un exemple concret', 'Donne un exemple concret et testable avec UNO Studio.'),
                                    ('check', 'Vérifier cette réponse', 'Vérifie cette réponse : y a-t-il des erreurs ou des points à corriger ?')):
            a = sub.addAction(label); a.triggered.connect(lambda checked=False, pr=prompt: self._v31_followup(widget, pr))
        A['speak'] = menu.addAction(_v24_icon('volume', None, 16), 'Lire à voix haute')
        if getattr(widget, 'regen_btn', None) is not None and widget.regen_btn.isVisible():
            A['regen'] = menu.addAction(_v24_icon('refresh', None, 16), 'Régénérer la réponse')
    else:
        A['edit'] = menu.addAction(_v24_icon('pencil', None, 16), 'Modifier ce message et repartir de là')
    menu.addSeparator()
    A['info'] = menu.addAction(_v24_icon('info', None, 16), 'Informations (IA utilisée, durée, date…)')
    A['delete'] = menu.addAction(_v24_icon('trash', '#ef4444', 16), 'Supprimer ce message')
    ch = menu.exec(global_pos)
    if ch is None:
        return
    if ch is A.get('reply'): self._v31_set_reply(widget.role, text)
    elif ch is A.get('quote'):
        q = '\n'.join('> ' + l for l in (sel.strip() or _v31_excerpt(text, 600)).splitlines()) + '\n\n'
        cur = self.input.toPlainText(); self.input.setPlainText((cur + '\n' if cur.strip() else '') + q); self.input.setFocus()
        c = self.input.textCursor(); c.movePosition(QTextCursor.MoveOperation.End); self.input.setTextCursor(c)
    elif ch is A.get('copysel'): QApplication.clipboard().setText(sel)
    elif ch is A.get('copy'): QApplication.clipboard().setText(text)
    elif ch is A.get('copyplain'): QApplication.clipboard().setText(self._speech_plain_text(text))
    elif ch is A.get('speak'): self.toggle_tts_for_button(widget.message_text, widget.read_btn)
    elif ch is A.get('regen'): widget._v30_regen_cb()
    elif ch is A.get('edit'): self._v31_edit_message(widget)
    elif ch is A.get('delete'): self._v31_delete_message(widget)
    elif ch is A.get('info'): self._v32_show_info(widget)


AIPanel._v31_msg_index = _v31_msg_index
AIPanel._v31_delete_message = _v31_delete_message
AIPanel._v31_edit_message = _v31_edit_message
AIPanel._v31_followup = _v31_followup
AIPanel._v31_bubble_menu = _v31_bubble_menu


def _v31_widget_context(self, e):
    panel = self._panel() if hasattr(self, '_panel') else None
    if panel is None:
        return
    panel._v31_bubble_menu(self, e.globalPos(), None)
    e.accept()


def _v31_text_context(self, e):
    w = _v31_owner(self)
    panel = w._panel() if w is not None and hasattr(w, '_panel') else None
    if w is None or panel is None:
        return QTextBrowser.contextMenuEvent(self, e)
    panel._v31_bubble_menu(w, e.globalPos(), self)
    e.accept()


AIMessageWidget.contextMenuEvent = _v31_widget_context
AIMessageText.contextMenuEvent = _v31_text_context


# ---------- 5. Historique : onglet « Artefacts » ----------
_V31_EXT = {'arduino': 'ino', 'ino': 'ino', 'cpp': 'ino', 'c++': 'ino', 'c': 'c', 'h': 'h', 'python': 'py', 'py': 'py', 'javascript': 'js', 'js': 'js',
            'json': 'json', 'bash': 'sh', 'sh': 'sh', 'shell': 'sh', 'html': 'html', 'css': 'css', 'md': 'md', 'markdown': 'md', 'yaml': 'yml',
            'yml': 'yml', 'xml': 'xml', 'csv': 'csv', 'sql': 'sql', 'text': 'txt', 'txt': 'txt', '': 'txt'}


def _v31_guess_name(lang, code, n):
    lang = (lang or '').strip()
    m = re.search(r'([\w\-. ]+\.(?:ino|cpp|c|h|hpp|py|js|json|txt|md|html|css|sh|yml|yaml|xml|csv|sql))', lang)
    if not m:
        first = (code or '').strip().splitlines()[0] if (code or '').strip() else ''
        m = re.search(r'([\w\-.]+\.(?:ino|cpp|c|h|hpp|py|js|json|txt|md|html|css|sh|yml|yaml|xml|csv|sql))', first)
    if m:
        return m.group(1).strip()
    base = re.split(r'[\s:{(]', lang.lower())[0] if lang else ''
    ext = _V31_EXT.get(base, 'ino' if _v291_looks_like_arduino(lang, code) else (base[:4] or 'txt'))
    if ext == 'ino' and base not in ('arduino', 'ino', 'cpp', 'c++') and not _v291_looks_like_arduino(lang, code):
        ext = 'cpp'
    return 'code_%d.%s' % (n, ext)


def _v31_extract_artifacts(session):
    out = []; n = 0
    for mi, m in enumerate(session.get('messages', [])):
        if m.get('role') != 'assistant':
            continue
        text = m.get('text', '') or ''
        for kind, payload in _v28_split_blocks(text):
            if kind != 'code':
                continue
            lang, code = payload
            if not (code or '').strip():
                continue
            n += 1
            out.append({'type': 'Code', 'lang': (lang or 'texte').split()[0], 'code': code, 'name': _v31_guess_name(lang, code, n), 'msg': mi, 'time': m.get('time')})
        for pm in re.finditer(r'\[UNO_PROPOSAL\](.*?)\[/UNO_PROPOSAL\]', text, re.S):
            n += 1
            out.append({'type': 'Proposition', 'lang': 'json', 'code': pm.group(1).strip(), 'name': 'proposition_blocs_%d.json' % n, 'msg': mi, 'time': m.get('time')})
    return out


def _v31_build_artifacts_tab(self, dlg, tabs, sessions, cur_proj, open_cb):
    page = QWidget(); root = QVBoxLayout(page)
    top = QHBoxLayout(); title = QLabel('Tout ce que l’IA a créé, discussion par discussion'); title.setStyleSheet('font-weight:600;')
    top.addWidget(title); top.addStretch()
    typ = QComboBox(); typ.setMinimumWidth(170); top.addWidget(QLabel('Type :')); top.addWidget(typ); root.addLayout(top)
    search = QLineEdit(); search.setPlaceholderText('Rechercher un artefact (nom, langage, contenu)…'); root.addWidget(search)
    body = QHBoxLayout(); tree = QTreeWidget(); tree.setHeaderHidden(True); tree.setMinimumWidth(340)
    prev = QTextBrowser(); body.addWidget(tree, 1); body.addWidget(prev, 2); root.addLayout(body, 1)
    row = QHBoxLayout(); count = QLabel(''); row.addWidget(count); row.addStretch()
    bcopy = QPushButton('Copier'); bcopy.setIcon(_v24_icon('copy', None, 16)); bsave = QPushButton('Enregistrer sous…'); bsave.setIcon(_v24_icon('save', None, 16))
    ball = QPushButton('Tout enregistrer…'); ball.setIcon(_v24_icon('download', None, 16)); bperso = QPushButton('Envoyer vers PERSO'); bperso.setIcon(_v24_icon('bolt', None, 16))
    bopen = QPushButton('Ouvrir la discussion')
    for b in (bcopy, bsave, ball, bperso, bopen): row.addWidget(b)
    root.addLayout(row)
    data = []
    for s in sorted(sessions, key=lambda x: x.get('updated', 0), reverse=True):
        arts = _v31_extract_artifacts(s)
        if arts: data.append((s, arts))
    kinds = sorted({a['lang'].lower() for _, arts in data for a in arts})
    typ.addItem('Tous les types', ''); [typ.addItem(k, k) for k in kinds]
    def item_art(it):
        return it.data(0, Qt.ItemDataRole.UserRole) if it is not None else None
    def render():
        tree.clear(); q = search.text().strip().lower(); tf = typ.currentData() or ''; total = 0
        for s, arts in data:
            shown = [a for a in arts if (not tf or a['lang'].lower() == tf) and (not q or q in (a['name'] + ' ' + a['lang'] + ' ' + a['code']).lower() or q in str(s.get('title', '')).lower())]
            if not shown: continue
            pj = (s.get('project') or {}).get('name', 'Sans projet')
            top_it = QTreeWidgetItem(['%s  —  %s  (%d)' % (s.get('title') or 'Discussion', pj, len(shown))])
            f = top_it.font(0); f.setBold(True); top_it.setFont(0, f); top_it.setData(0, Qt.ItemDataRole.UserRole + 1, s.get('id'))
            tree.addTopLevelItem(top_it)
            for a in shown:
                lines = len((a['code'] or '').splitlines())
                ch = QTreeWidgetItem(['%s   ·   %s · %d ligne(s)' % (a['name'], a['lang'], lines)])
                ch.setIcon(0, _v24_icon('file', None, 16)); ch.setData(0, Qt.ItemDataRole.UserRole, a); ch.setData(0, Qt.ItemDataRole.UserRole + 1, s.get('id'))
                top_it.addChild(ch); total += 1
            top_it.setExpanded(True)
        count.setText('%d artefact(s)' % total)
        first = tree.topLevelItem(0)
        if first is not None and first.childCount(): tree.setCurrentItem(first.child(0))
        else: prev.setHtml('<p style="color:#94a3b8">Aucun artefact pour le moment : le code et les fichiers créés par l’IA apparaîtront ici.</p>')
    def cur():
        return item_art(tree.currentItem())
    def sid_of():
        it = tree.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole + 1) if it is not None else None
    def show():
        a = cur()
        if a is None:
            return
        prev.setHtml('<h3>%s</h3><p style="color:#94a3b8">%s · %d ligne(s)</p><div>%s</div>' % (_html.escape(a['name']), _html.escape(a['lang']), len((a['code'] or '').splitlines()), _v28_highlight(a['code'], a['lang'])))
        bperso.setVisible(_v291_looks_like_arduino(a['lang'], a['code']))
    def do_copy():
        a = cur()
        if a: QApplication.clipboard().setText(a['code'])
    def do_save():
        a = cur()
        if not a: return
        path, _ = QFileDialog.getSaveFileName(dlg, 'Enregistrer l’artefact', a['name'], 'Tous les fichiers (*)')
        if path:
            try: Path(path).write_text(a['code'], encoding='utf-8')
            except Exception as e: msg_warning(dlg, 'Enregistrer', str(e))
    def do_all():
        sid = sid_of(); entry = next(((s, arts) for s, arts in data if s.get('id') == sid), None)
        if not entry: return
        folder = QFileDialog.getExistingDirectory(dlg, 'Dossier de destination')
        if not folder: return
        used = set(); n = 0
        for a in entry[1]:
            nm = a['name']; base, ext = os.path.splitext(nm); k = 1
            while nm in used: k += 1; nm = '%s_%d%s' % (base, k, ext)
            used.add(nm)
            try: Path(folder, nm).write_text(a['code'], encoding='utf-8'); n += 1
            except Exception: pass
        msg_information(dlg, 'Artefacts enregistrés', '%d fichier(s) enregistré(s) dans :\n%s' % (n, folder))
    def do_perso():
        a = cur()
        if a:
            try: self.main._v291_send_code_to_perso(a['code'])
            except Exception as e: msg_warning(dlg, 'PERSO', str(e))
    def do_open():
        sid = sid_of()
        if sid: open_cb(sid)
    search.textChanged.connect(lambda _: render()); typ.currentIndexChanged.connect(lambda _: render())
    tree.currentItemChanged.connect(lambda *_: show())
    bcopy.clicked.connect(do_copy); bsave.clicked.connect(do_save); ball.clicked.connect(do_all); bperso.clicked.connect(do_perso); bopen.clicked.connect(do_open)
    tree.itemDoubleClicked.connect(lambda *_: do_open())
    render()
    tabs.addTab(page, 'Artefacts')
    return page


AIPanel._v31_build_artifacts_tab = _v31_build_artifacts_tab




# =====================================================================
# V31 — liaisons personnalisables, menu des blocs, raccourcis clavier
# =====================================================================
from PySide6.QtWidgets import QStyleOptionGraphicsItem, QStyle, QKeySequenceEdit, QInputDialog, QColorDialog, QSlider, QSpinBox, QDoubleSpinBox
_V31_WIRE_DEFAULT = {'color': None, 'width': 3.0, 'radius': 18.0, 'mode': 'auto', 'dash': 'solid', 'arrow': False}


def _v31_wire_style(self):
    st = getattr(self, '_v31', None)
    if st is None:
        st = dict(_V31_WIRE_DEFAULT); self._v31 = st
    return st


def _v31_wire_apply(self):
    st = self._v31_style()
    pen = QPen(self.pen())
    if st.get('color'):
        pen.setColor(QColor(st['color']))
    else:
        pen.setColor(QColor('#94a3b8' if not _V23_LIGHT else '#64748b'))
    pen.setWidthF(float(st.get('width', 3.0)))
    pen.setStyle({'dash': Qt.PenStyle.DashLine, 'dot': Qt.PenStyle.DotLine}.get(st.get('dash'), Qt.PenStyle.SolidLine))
    pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    self.setPen(pen)
    try: self.update_path()
    except Exception: pass
    self.update()


def _v31_wire_boundingrect(self):
    return QGraphicsPathItem.boundingRect(self).adjusted(-12, -12, 12, 12)


def _v31_wire_paint(self, painter, option, widget=None):
    st = self._v31_style(); pen = self.pen()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    if self.isSelected():
        g = QPen(QColor(56, 189, 248, 100), pen.widthF() + 8); g.setCapStyle(Qt.PenCapStyle.RoundCap); g.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(g); painter.setBrush(Qt.BrushStyle.NoBrush); painter.drawPath(self.path())
    opt = QStyleOptionGraphicsItem(option); opt.state &= ~QStyle.StateFlag.State_Selected
    QGraphicsPathItem.paint(self, painter, opt, widget)
    if st.get('arrow'):
        path = self.path()
        if path.elementCount() >= 2:
            end = path.pointAtPercent(1.0); before = path.pointAtPercent(0.985)
            ang = math.atan2(end.y() - before.y(), end.x() - before.x()); sz = 9 + pen.widthF()
            pts = [end, QPointF(end.x() - sz * math.cos(ang - 0.45), end.y() - sz * math.sin(ang - 0.45)), QPointF(end.x() - sz * math.cos(ang + 0.45), end.y() - sz * math.sin(ang + 0.45))]
            painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(pen.color()); painter.drawPolygon(QPolygonF(pts))


import math
Wire._v31_style = _v31_wire_style
Wire._v31_apply = _v31_wire_apply
Wire.boundingRect = _v31_wire_boundingrect
Wire.paint = _v31_wire_paint
_v31_wire_update_original = Wire.update_path


def _v31_wire_update_path(self, node_rects=None, used=None):
    st = getattr(self, '_v31', None) or _V31_WIRE_DEFAULT
    mode = st.get('mode', 'auto')
    if mode in ('curve', 'straight'):
        a = self.a.scenePos(); b = self.b.scenePos(); p = QPainterPath(a)
        if mode == 'curve':
            dx = max(60, abs(b.x() - a.x()) * .45); p.cubicTo(a.x() + dx, a.y(), b.x() - dx, b.y(), b.x(), b.y())
        else:
            p.lineTo(b)
        self.prepareGeometryChange(); self.setPath(p); return
    return _v31_wire_update_original(self, node_rects, used)


Wire.update_path = _v31_wire_update_path


def _v31_edit_wire(self, wire):
    sel = [i for i in self.canvas.scene.selectedItems() if isinstance(i, Wire)]
    if wire not in sel:
        sel = [wire]
    st0 = [dict(w._v31_style()) for w in sel]
    st = dict(sel[0]._v31_style())
    dlg = QDialog(self); dlg.setWindowTitle('Style de la liaison' if len(sel) == 1 else 'Style de %d liaisons' % len(sel)); dlg.setStyleSheet(_dialog_style()); dlg.setMinimumWidth(380)
    form = QFormLayout(dlg)
    colb = QPushButton(); mode = QComboBox(); mode.addItem('Automatique (contourne les blocs, peu d’angles)', 'auto'); mode.addItem('Courbe douce', 'curve'); mode.addItem('Ligne droite', 'straight')
    dash = QComboBox(); dash.addItem('Continu', 'solid'); dash.addItem('Tirets', 'dash'); dash.addItem('Pointillés', 'dot')
    width = QDoubleSpinBox(); width.setRange(1, 10); width.setSingleStep(0.5); width.setValue(float(st.get('width', 3)))
    rad = QSlider(Qt.Orientation.Horizontal); rad.setRange(0, 40); rad.setValue(int(st.get('radius', 18))); radl = QLabel(str(rad.value()) + ' px')
    arrow = QCheckBox('Afficher une flèche à l’arrivée'); arrow.setChecked(bool(st.get('arrow')))
    mode.setCurrentIndex(max(0, mode.findData(st.get('mode', 'auto')))); dash.setCurrentIndex(max(0, dash.findData(st.get('dash', 'solid'))))
    state = {'color': st.get('color')}
    def paint_btn():
        c = state['color']; colb.setText(c if c else 'Par défaut')
        colb.setStyleSheet('QPushButton{background:%s;color:%s;border:1px solid #64748b;border-radius:6px;padding:7px;}' % (c or '#334155', _v29_text_on(c or '#334155')))
    def pick():
        c = QColorDialog.getColor(QColor(state['color'] or '#94a3b8'), dlg, 'Couleur de la liaison')
        if c.isValid(): state['color'] = c.name(); paint_btn(); apply()
    def reset_color(): state['color'] = None; paint_btn(); apply()
    def apply(*_):
        radl.setText(str(rad.value()) + ' px')
        for w in sel:
            s = w._v31_style(); s.update({'color': state['color'], 'width': width.value(), 'radius': float(rad.value()), 'mode': mode.currentData(), 'dash': dash.currentData(), 'arrow': arrow.isChecked()})
            w._v31_apply()
        self.canvas.update_wires(); self.canvas.scene.update()
    colb.clicked.connect(pick); paint_btn()
    crow = QHBoxLayout(); crow.addWidget(colb, 1); rb = QPushButton('Par défaut'); rb.clicked.connect(reset_color); crow.addWidget(rb)
    rrow = QHBoxLayout(); rrow.addWidget(rad, 1); rrow.addWidget(radl)
    form.addRow('Couleur', crow); form.addRow('Épaisseur', width); form.addRow('Tracé', mode); form.addRow('Style de trait', dash); form.addRow('Arrondi des angles', rrow); form.addRow('', arrow)
    for sgn in (mode.currentIndexChanged, dash.currentIndexChanged, width.valueChanged, rad.valueChanged, arrow.toggled):
        sgn.connect(apply)
    btns = QHBoxLayout(); reset = QPushButton('Tout réinitialiser'); ok = QPushButton('Appliquer'); ok.setObjectName('primary'); cancel = QPushButton('Annuler')
    btns.addWidget(reset); btns.addStretch(); btns.addWidget(cancel); btns.addWidget(ok); form.addRow(btns)
    def do_reset():
        state['color'] = None; paint_btn(); width.setValue(3.0); rad.setValue(18); mode.setCurrentIndex(0); dash.setCurrentIndex(0); arrow.setChecked(False); apply()
    reset.clicked.connect(do_reset); ok.clicked.connect(dlg.accept); cancel.clicked.connect(dlg.reject)
    apply()
    if dlg.exec() == QDialog.DialogCode.Accepted:
        self.canvas.changed.emit()
    else:
        for w, s in zip(sel, st0):
            w._v31 = dict(s); w._v31_apply()
        self.canvas.update_wires()


def _v31_wire_menu(self, wire, global_pos):
    if not wire.isSelected():
        self.canvas.scene.clearSelection(); wire.setSelected(True)
    menu = QMenu(self); menu.setStyleSheet(_dialog_style() + 'QMenu::item{padding:8px 22px 8px 12px;}')
    n = len([i for i in self.canvas.scene.selectedItems() if isinstance(i, Wire)])
    ed = menu.addAction(_v24_icon('palette2', None, 16), 'Modifier la liaison… (couleur, arrondi, tracé)' if n < 2 else 'Modifier les %d liaisons…' % n)
    rs = menu.addAction(_v24_icon('undo', None, 16), 'Réinitialiser le style')
    menu.addSeparator()
    de = menu.addAction(_v24_icon('trash', '#ef4444', 16), 'Supprimer la liaison' if n < 2 else 'Supprimer les liaisons')
    ch = menu.exec(global_pos)
    if ch is ed: self._v31_edit_wire(wire)
    elif ch is rs:
        for w in [i for i in self.canvas.scene.selectedItems() if isinstance(i, Wire)]:
            w._v31 = dict(_V31_WIRE_DEFAULT); w._v31_apply()
        self.canvas.update_wires(); self.canvas.changed.emit()
    elif ch is de:
        for w in [i for i in self.canvas.scene.selectedItems() if isinstance(i, Wire)]:
            self.canvas.remove_wire(w)


Main._v31_edit_wire = _v31_edit_wire
Main._v31_wire_menu = _v31_wire_menu
_v31_press_original = Canvas.mousePressEvent


def _v31_canvas_press(self, e):
    if e.button() == Qt.MouseButton.RightButton and not (e.modifiers() & Qt.KeyboardModifier.ControlModifier):
        try: pos = e.position().toPoint()
        except Exception: pos = e.pos()
        item = self.itemAt(pos)
        if isinstance(item, Wire):
            self._v291_auto = False
            main = self.window()
            if hasattr(main, '_v31_wire_menu'):
                main._v31_wire_menu(item, self.mapToGlobal(pos)); e.accept(); return
    _v31_press_original(self, e)


Canvas.mousePressEvent = _v31_canvas_press
_v31_dbl_original = Canvas.mouseDoubleClickEvent


def _v31_canvas_dbl(self, e):
    try: pos = e.position().toPoint()
    except Exception: pos = e.pos()
    item = self.itemAt(pos)
    if isinstance(item, Wire):
        main = self.window()
        if hasattr(main, '_v31_edit_wire'):
            self.scene.clearSelection(); item.setSelected(True); main._v31_edit_wire(item); e.accept(); return
    _v31_dbl_original(self, e)


Canvas.mouseDoubleClickEvent = _v31_canvas_dbl
_v31_serialize_original = Main.serialize


def _v31_serialize(self):
    d = _v31_serialize_original(self)
    try:
        for c, w in zip(d.get('connections', []), self.canvas.wires):
            st = getattr(w, '_v31', None)
            if st and st != _V31_WIRE_DEFAULT:
                c['style'] = dict(st)
    except Exception:
        pass
    return d


_v31_restore_original = Main.restore


def _v31_restore(self, data):
    r = _v31_restore_original(self, data)
    try:
        cons = data.get('connections', [])
        if len(cons) == len(self.canvas.wires):
            for c, w in zip(cons, self.canvas.wires):
                if isinstance(c.get('style'), dict):
                    w._v31 = dict(_V31_WIRE_DEFAULT); w._v31.update(c['style']); w._v31_apply()
    except Exception:
        pass
    return r


Main.serialize = _v31_serialize
Main.restore = _v31_restore


# ---------- Menu contextuel des blocs ----------
def _v31_downstream(self, node, branch=None):
    seen = []; todo = [node] if branch is None else []
    if branch is not None:
        todo = self.next_nodes(node, branch)
    seen_set = set()
    while todo:
        x = todo.pop(0)
        if x in seen_set: continue
        seen_set.add(x); seen.append(x)
        for w in self.canvas.wires:
            if w.a.node is x and w.b.node not in seen_set: todo.append(w.b.node)
    return seen


def _v31_select_nodes(self, nodes):
    self.canvas.scene.clearSelection()
    for n in nodes: n.setSelected(True)
    try: self.canvas.update_selection_frame()
    except Exception: pass
    try: self.canvas.selected.emit(self.canvas.current_selection())
    except Exception: pass
    self.status('%d bloc(s) sélectionné(s).' % len(nodes))


def _v31_set_param(self, node, key, value):
    node.p[key] = value
    try: node.refresh()
    except Exception: pass
    self.canvas.changed.emit()
    try: self.show_properties(node)
    except Exception: pass


def _v31_show_in_code(self, node):
    mp = getattr(self, '_v30_line_nodes', {}) or {}
    lines = sorted(i for i, n in mp.items() if n is node)
    if not lines:
        self.status('Ce bloc n’a pas de ligne de code visible dans loop().'); return
    doc = self.code.document(); cur = QTextCursor(doc)
    cur.setPosition(doc.findBlockByNumber(lines[0]).position())
    last = doc.findBlockByNumber(lines[-1]); cur.setPosition(last.position() + last.length() - 1, QTextCursor.MoveMode.KeepAnchor)
    self.code.setTextCursor(cur); self.code.centerCursor()


def _v31_node_menu(self, node, global_pos):
    if not isinstance(node, Node) or node not in self.canvas.nodes():
        return
    if not node.isSelected():
        self.canvas.scene.clearSelection(); node.setSelected(True)
    self.selected = node; self.show_properties(node)
    selected = self.canvas.selected_nodes(); multi = len(selected) > 1
    menu = QMenu(self); menu.setStyleSheet(_dialog_style() + 'QMenu{padding:6px;}QMenu::item{padding:8px 22px 8px 12px;}QMenu::separator{height:1px;background:#334155;margin:6px 8px;}')
    sm = menu.addMenu(_v24_icon('pointer', None, 16), 'Sélectionner')
    acts = {}
    acts['only'] = sm.addAction('Ce bloc seulement')
    acts['down'] = sm.addAction('Ce bloc et tout ce qui suit')
    acts['kind'] = sm.addAction('Tous les blocs de ce type (%s)' % node.title)
    acts['all'] = sm.addAction('Tous les blocs')
    acts['inv'] = sm.addAction('Inverser la sélection')
    menu.addSeparator()
    special = []
    k = node.kind
    def add_special(text, fn, icon='sliders'):
        a = menu.addAction(_v24_icon(icon, None, 16), text); special.append((a, fn)); return a
    if k == 'repeat':
        add_special('Choisir les blocs à répéter…', lambda: node.repeatEditRequested.emit(node), 'redo')
        add_special('Nombre de répétitions…', lambda: self._v31_ask_param(node, 'fois', 'Répétitions', 'Nombre de répétitions :', int), 'sliders')
        g = self.canvas.repeat_groups.get(node, set())
        if g:
            add_special('Sélectionner les blocs répétés (%d)' % len(g), lambda: self._v31_select_nodes(list(g)), 'pointer')
            add_special('Retirer le groupe (répéter la suite)', lambda: (self.canvas.repeat_groups.pop(node, None), self.canvas.changed.emit()), 'x')
    elif k == 'if_else':
        add_special('Modifier la condition…', lambda: self._v31_ask_param(node, 'expression', 'Condition', 'Condition du SI :', str), 'pencil')
        add_special('Sélectionner la branche OUI', lambda: self._v31_select_nodes(self._v31_downstream(node, 'oui')), 'pointer')
        add_special('Sélectionner la branche NON', lambda: self._v31_select_nodes(self._v31_downstream(node, 'non')), 'pointer')
    elif k in ('if', 'while'):
        add_special('Modifier la condition…', lambda: self._v31_ask_param(node, 'expression', 'Condition', 'Condition :', str), 'pencil')
    elif k == 'delay':
        add_special('Durée d’attente…', lambda: self._v31_ask_param(node, 'millisecondes', 'Attendre', 'Durée en millisecondes :', int), 'hourglass')
    elif k == 'serial_write':
        add_special('Modifier le message…', lambda: self._v31_ask_param(node, 'message', 'Message', 'Texte envoyé sur le port série :', str), 'pencil')
    elif k in ('var_create', 'var_set', 'var_get'):
        add_special('Nom de la variable…', lambda: self._v31_ask_param(node, 'nom', 'Variable', 'Nom de la variable :', str), 'pencil')
        if k != 'var_get':
            add_special('Valeur…', lambda: self._v31_ask_param(node, 'valeur', 'Variable', 'Valeur :', str), 'pencil')
    elif k.startswith('info_'):
        add_special('Lire la description du composant', lambda: msg_information(self, node.title, str(node.p.get('description', 'Composant matériel'))), 'info')
    if k not in ('repeat',) and str(node.p.get('etat', '')).upper() in ('HIGH', 'LOW'):
        add_special('Basculer HIGH ↔ LOW', lambda: self._v31_set_param(node, 'etat', 'LOW' if str(node.p.get('etat')).upper() == 'HIGH' else 'HIGH'), 'refresh')
    if 'broche' in node.p:
        add_special('Changer de broche…', lambda: self._v31_ask_param(node, 'broche', 'Broche', 'Numéro / nom de broche :', str), 'plug')
    if special: menu.addSeparator()
    acts['edit'] = menu.addAction(_v24_icon('pencil', None, 16), 'Modifier le bloc…')
    acts['dup'] = menu.addAction(_v24_icon('copy', None, 16), 'Dupliquer' + (' la sélection (%d)' % len(selected) if multi else ''))
    acts['code'] = menu.addAction(_v24_icon('eye', None, 16), 'Voir dans le code Arduino')
    ai = getattr(self, 'ai_panel', None)
    acts['ai'] = menu.addAction(_v24_icon('bulb', None, 16), 'Expliquer ce bloc avec l’IA') if ai is not None else None
    menu.addSeparator()
    acts['del'] = menu.addAction(_v24_icon('trash', '#ef4444', 16), 'Supprimer…' if not multi else 'Supprimer les %d blocs…' % len(selected))
    ch = menu.exec(global_pos)
    if ch is None: return
    for a, fn in special:
        if ch is a: fn(); return
    if ch is acts['only']: self._v31_select_nodes([node])
    elif ch is acts['down']: self._v31_select_nodes(self._v31_downstream(node))
    elif ch is acts['kind']: self._v31_select_nodes([n for n in self.canvas.nodes() if n.kind == node.kind])
    elif ch is acts['all']: self._v31_select_nodes(self.canvas.nodes())
    elif ch is acts['inv']: self._v31_select_nodes([n for n in self.canvas.nodes() if not n.isSelected()])
    elif ch is acts['edit']: self.edit_selected()
    elif ch is acts['dup']: self._v31_duplicate_selection()
    elif ch is acts['code']: self._v31_show_in_code(node)
    elif acts['ai'] is not None and ch is acts['ai']:
        try: self.ai_switch_btn.click() if not self.ai_panel.isVisible() else None
        except Exception: pass
        ai.explain_selected_block()
    elif ch is acts['del']:
        if msg_question(self, 'Supprimer', ('Supprimer « %s » ?' % node.title) if not multi else 'Supprimer les %d blocs sélectionnés ?' % len(selected)) == QMessageBox.StandardButton.Yes:
            for n in (selected if multi else [node]): self.canvas.remove_node(n)
            self.selected = None; self.show_properties(None); self.generate(); self.save_history(); self.status('Bloc(s) supprimé(s).')


def _v31_ask_param(self, node, key, title, label, typ):
    cur = node.p.get(key, '')
    if typ is int:
        try: v, ok = QInputDialog.getInt(self, title, label, int(float(str(cur).replace(',', '.') or 0)), 0, 1000000)
        except Exception: v, ok = QInputDialog.getInt(self, title, label, 0, 0, 1000000)
        val = str(v)
    else:
        val, ok = QInputDialog.getText(self, title, label, text=str(cur))
    if ok:
        self._v31_set_param(node, key, val)


def _v31_duplicate_selection(self):
    sel = self.canvas.selected_nodes()
    if not sel:
        return
    new = []
    for n in sel:
        new.append(self.canvas.add_node(n.title, n.kind, n.cat, dict(n.p), n.code, pos=(n.x() + 35, n.y() + 35), color=n.custom_color))
    self._v31_select_nodes(new); self.generate(); self.save_history()


def _v31_select_all(self):
    self._v31_select_nodes(self.canvas.nodes())


Main._v31_downstream = _v31_downstream
Main._v31_select_nodes = _v31_select_nodes
Main._v31_set_param = _v31_set_param
Main._v31_show_in_code = _v31_show_in_code
Main._v31_ask_param = _v31_ask_param
Main._v31_duplicate_selection = _v31_duplicate_selection
Main._v31_select_all = _v31_select_all
Main.show_node_context_menu = _v31_node_menu


# ---------- Raccourcis clavier personnalisables ----------
def _v31_sc_defs(self):
    def find():
        self.library_search.setFocus(); self.library_search.selectAll()
    return [
        ('new', 'Nouveau projet', 'Ctrl+N', self.new_project), ('open', 'Ouvrir un projet', 'Ctrl+O', self.open_project),
        ('save', 'Enregistrer', 'Ctrl+S', self.save_project), ('saveas', 'Enregistrer sous…', 'Ctrl+Shift+S', self.save_project_as),
        ('undo', 'Annuler', 'Ctrl+Z', self.undo), ('redo', 'Rétablir', 'Ctrl+Y', self.redo), ('redo2', 'Rétablir (touche alternative)', 'Ctrl+Shift+Z', self.redo),
        ('compile', 'Compiler / vérifier le programme', 'F5', self.compile), ('upload', 'Téléverser sur la carte', 'Ctrl+U', self.upload),
        ('panel', 'Afficher / masquer le panneau de droite', 'Ctrl+B', self.toggle_right_panel), ('guide', 'Ouvrir l’aide', 'F1', self.open_guide),
        ('find', 'Rechercher un bloc', 'Ctrl+F', find), ('fit', 'Adapter la vue au logigramme', 'Ctrl+0', self.fit),
        ('selall', 'Sélectionner tous les blocs', 'Ctrl+Shift+A', self._v31_select_all), ('dup', 'Dupliquer la sélection', 'Ctrl+D', self._v31_duplicate_selection),
        ('align', 'Aligner les blocs sélectionnés', 'Ctrl+L', self.align), ('copycode', 'Copier le code Arduino généré', 'Ctrl+Shift+C', self.copy_code),
        ('ai', 'Ouvrir / fermer l’assistant IA', 'Ctrl+I', lambda: self.ai_switch_btn.click()),
        ('ainew', 'Nouvelle discussion avec l’IA', 'Ctrl+Shift+N', lambda: self.ai_panel.new_discussion()),
    ]


def _v31_apply_shortcuts(self):
    for x in list(getattr(self, '_v23_shortcuts', []) or []) + list(getattr(self, '_v31_shortcuts', []) or []):
        try: x.setEnabled(False); x.setParent(None); x.deleteLater()
        except Exception: pass
    custom = (getattr(self, '_v18_prefs', {}) or {}).get('shortcuts', {}) or {}
    out = []
    for sid, label, default, fn in self._v31_sc_defs():
        seq = custom.get(sid, default)
        if not seq: continue
        sc = QShortcut(QKeySequence(seq), self); sc.setContext(Qt.ShortcutContext.WindowShortcut)
        sc.activated.connect(lambda f=fn: f()); out.append(sc)
    self._v31_shortcuts = out; self._v23_shortcuts = []


Main._v31_sc_defs = _v31_sc_defs
Main._v31_apply_shortcuts = _v31_apply_shortcuts
_v31_install_original = Main._v23_install_extras


def _v31_install_extras(self):
    _v31_install_original(self)
    try: self._v31_apply_shortcuts()
    except Exception as e: _v21_log('Raccourcis V31 : ' + repr(e))


Main._v23_install_extras = _v31_install_extras
_v31_settings_build_original = SettingsDialog._build


def _v31_settings_build(self):
    _v31_settings_build_original(self)
    try:
        _, l = self._page('⌨ Raccourcis clavier', 'raccourcis clavier touches personnaliser')
        main = self.parent_main
        info = QLabel('Cliquez dans une case puis tapez la combinaison voulue. Une case vide = aucun raccourci. « ↺ » rétablit la touche d’origine.')
        info.setWordWrap(True); l.addWidget(info)
        area = QScrollArea(); area.setWidgetResizable(True); area.setFrameShape(QFrame.Shape.NoFrame)
        host = QWidget(); grid = QGridLayout(host); grid.setColumnStretch(0, 1); grid.setVerticalSpacing(6)
        custom = main._v18_prefs.get('shortcuts', {}) or {}
        self._v31_editors = {}
        for r, (sid, label, default, _fn) in enumerate(main._v31_sc_defs()):
            grid.addWidget(QLabel(label), r, 0)
            ed = QKeySequenceEdit(QKeySequence(custom.get(sid, default))); ed.setMaximumSequenceLength(1); ed.setMinimumWidth(170)
            rb = QPushButton('↺'); rb.setFixedWidth(34); rb.setToolTip('Rétablir : ' + default)
            cb = QPushButton('✕'); cb.setFixedWidth(34); cb.setToolTip('Aucun raccourci')
            rb.clicked.connect(lambda checked=False, e=ed, d=default: e.setKeySequence(QKeySequence(d)))
            cb.clicked.connect(lambda checked=False, e=ed: e.clear())
            grid.addWidget(ed, r, 1); grid.addWidget(rb, r, 2); grid.addWidget(cb, r, 3)
            self._v31_editors[sid] = (ed, default, label)
        area.setWidget(host); l.addWidget(area, 1)
        reset = QPushButton('Rétablir tous les raccourcis d’origine')
        reset.clicked.connect(lambda: [e.setKeySequence(QKeySequence(d)) for e, d, _ in self._v31_editors.values()])
        l.addWidget(reset)
    except Exception as e:
        _v21_log('Page raccourcis V31 : ' + repr(e))


def _v31_commit_shortcuts(self):
    eds = getattr(self, '_v31_editors', None)
    if not eds:
        return True
    seen = {}; dup = []
    for sid, (ed, default, label) in eds.items():
        k = ed.keySequence().toString(QKeySequence.SequenceFormat.PortableText)
        if k:
            if k in seen: dup.append('%s : « %s » et « %s »' % (k, seen[k], label))
            seen[k] = label
    if dup:
        msg_warning(self, 'Raccourcis en conflit', 'Une même combinaison est utilisée deux fois :\n\n' + '\n'.join(dup) + '\n\nModifiez-en une avant d’enregistrer.')
        return False
    prefs = self.parent_main._v18_prefs
    prefs['shortcuts'] = {sid: ed.keySequence().toString(QKeySequence.SequenceFormat.PortableText) for sid, (ed, default, _) in eds.items()
                          if ed.keySequence().toString(QKeySequence.SequenceFormat.PortableText) != default}
    try: self.parent_main.save_settings()
    except Exception: pass
    self.parent_main._v31_apply_shortcuts()
    return True


_v31_settings_save_original = SettingsDialog._save


def _v31_settings_save(self, *a, **k):
    if not _v31_commit_shortcuts(self):
        return
    return _v31_settings_save_original(self, *a, **k)


SettingsDialog._build = _v31_settings_build
SettingsDialog._save = _v31_settings_save
_v31_reset_page_original = SettingsDialog._reset_current_page


def _v31_reset_page(self, *a, **k):
    try:
        if 'Raccourcis' in self.nav.currentItem().text():
            for e, d, _ in self._v31_editors.values(): e.setKeySequence(QKeySequence(d))
            return
    except Exception:
        pass
    return _v31_reset_page_original(self, *a, **k)


SettingsDialog._reset_current_page = _v31_reset_page


# ======================================================================
# V32 — Partie 1 : icônes, infos des réponses, auto-modification, discussions, paramètres
# ======================================================================
_V24_ICONS['keyboard'] = '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M8 12h.01M12 12h.01M16 12h.01M7 16h10"/>'
_V24_ICONS['database'] = '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>'
_V24_ICONS['paperclip'] = '<path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l8.57-8.57A4 4 0 1 1 18 8.84l-8.59 8.57a2 2 0 0 1-2.83-2.83l8.49-8.48"/>'
_V24_ICONS['image'] = '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>'
_V24_ICONS['clock'] = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'
_V24_ICONS['shield'] = '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>'
_V24_EMOJI['⌨'] = 'keyboard'; _V24_EMOJI['🗄'] = 'database'; _V24_EMOJI['🖼'] = 'image'
_V24_CACHE.clear()

from PySide6.QtWidgets import QHeaderView
from PySide6.QtGui import QGuiApplication
import base64 as _b64_v32, mimetypes as _mt_v32, zipfile as _zf_v32


# ---------- 1. Métadonnées de chaque réponse ----------
_v32_worker_original = AIPanel._request_worker


def _v32_request_worker(self, name, text):
    cfg = {}
    try: cfg = self.cfg_for(name) or {}
    except Exception: pass
    self._v32_meta_pending = {'provider': self.display_name(name), 'base': self.provider_base(name) or name, 'model': cfg.get('model', ''), 'sent': time.time(),
                              'in_chars': len(text or ''), 'attachments': len(getattr(self, '_v32_send_att', []) or [])}
    try:
        return _v32_worker_original(self, name, text)
    finally:
        try: self._v32_meta_pending['done'] = time.time()
        except Exception: pass


AIPanel._request_worker = _v32_request_worker
_v32_append_orig = AIPanel.append_message


def _v32_append_message(self, role, text):
    att = list(getattr(self, '_v32_send_att', []) or [])
    if role == 'user' and att and '[UNO_ATTACH]' not in (text or ''):
        text = (text or '') + '\n' + '\n'.join('[UNO_ATTACH]%s|%s|%s[/UNO_ATTACH]' % (a['name'], a['path'], a['kind']) for a in att)
    meta = None
    if role == 'assistant':
        meta = getattr(self, '_v32_meta_pending', None); self._v32_meta_pending = None
    r = _v32_append_orig(self, role, text)
    try:
        s = self.current_session_obj()
        if s and s.get('messages') and s['messages'][-1].get('role') == role:
            if meta:
                m = dict(meta); m['received'] = time.time(); m['duration'] = max(0.0, float(meta.get('done') or m['received']) - float(meta['sent']))
                m['out_chars'] = len(text or ''); m.pop('done', None)
                s['messages'][-1]['meta'] = m
            elif role == 'assistant':
                s['messages'][-1]['meta'] = {'provider': self.display_name(self.current), 'base': self.provider_base(self.current) or self.current, 'model': (self.cfg_for(self.current) or {}).get('model', ''), 'out_chars': len(text or '')}
            self.save_ai_data()
    except Exception as e:
        _v21_log('Méta réponse V32 : ' + repr(e))
    if role == 'assistant' and '[UNO_PROPOSAL]' in (text or '') and (getattr(self.main, '_v18_prefs', {}) or {}).get('ai_self_modify', False):
        QTimer.singleShot(350, lambda t=text: self._v32_auto_apply(t))
    return r


AIPanel.append_message = _v32_append_message


def _v32_auto_apply(self, text):
    try:
        n = 0
        for pm in re.finditer(r'\[UNO_PROPOSAL\](.*?)\[/UNO_PROPOSAL\]', text, re.S):
            try: payload = json.loads(pm.group(1).strip())
            except Exception: continue
            self.main.apply_ai_proposal(payload); n += 1
        if n:
            self.main.status('L’IA a modifié le projet automatiquement (option activée dans les paramètres). Ctrl+Z pour annuler.')
    except Exception as e:
        _v21_log('Auto-modification IA : ' + repr(e))


AIPanel._v32_auto_apply = _v32_auto_apply
_v32_ctx_orig = AIPanel.build_context


def _v32_build_context(self):
    base = _v32_ctx_orig(self)
    on = bool((getattr(self.main, '_v18_prefs', {}) or {}).get('ai_self_modify', False))
    note = ('AUTO-MODIFICATION ACTIVÉE : l’utilisateur t’autorise à modifier directement son projet. Tout bloc [UNO_PROPOSAL] valide que tu écris sera appliqué automatiquement.'
            if on else 'AUTO-MODIFICATION DÉSACTIVÉE : tu ne modifies jamais le projet toi-même. Tu peux proposer un bloc [UNO_PROPOSAL] ; l’utilisateur décidera de cliquer sur « Appliquer ».')
    return base + '\n\n' + note


AIPanel.build_context = _v32_build_context


def _v32_fmt_dur(sec):
    sec = float(sec or 0)
    return '%.1f s' % sec if sec < 60 else '%d min %02d s' % (sec // 60, sec % 60)


def _v32_find_msg(self, widget):
    s = self.current_session_obj()
    if not s: return None, -1
    raw = getattr(widget, 'v22_raw_text', None) or widget.message_text
    for i in range(len(s['messages']) - 1, -1, -1):
        m = s['messages'][i]
        if m.get('role') == widget.role and (m.get('text') == raw or m.get('text', '').startswith(raw[:200])):
            return m, i
    return None, -1


def _v32_info_rows(self, widget):
    m, idx = self._v32_find_msg(widget)
    meta = (m or {}).get('meta') or {}
    ts = (m or {}).get('time')
    raw = (m or {}).get('text') or getattr(widget, 'v22_raw_text', '') or ''
    clean = re.sub(r'\[UNO_[A-Z]+\].*?\[/UNO_[A-Z]+\]', '', raw, flags=re.S)
    rows = []
    if widget.role == 'assistant':
        rows.append(('IA utilisée', meta.get('provider') or self.display_name(self.current) + '  (profil actuel — non enregistré)'))
        rows.append(('Fournisseur', meta.get('base') or self.provider_base(self.current) or '—'))
        rows.append(('Modèle', meta.get('model') or '— (réponse antérieure à la V32)'))
        if meta.get('duration') is not None: rows.append(('Temps de réponse', _v32_fmt_dur(meta['duration'])))
        else: rows.append(('Temps de réponse', '— (non mesuré)'))
        if meta.get('sent'): rows.append(('Question envoyée à', datetime.datetime.fromtimestamp(meta['sent']).strftime('%d/%m/%Y  %H:%M:%S')))
        rows.append(('Réponse reçue le', datetime.datetime.fromtimestamp(ts).strftime('%d/%m/%Y  à  %H:%M:%S') if ts else '—'))
    else:
        rows.append(('Auteur', 'Vous'))
        rows.append(('Envoyé le', datetime.datetime.fromtimestamp(ts).strftime('%d/%m/%Y  à  %H:%M:%S') if ts else '—'))
    words = len(re.findall(r'\w+', clean))
    rows.append(('Longueur', '%d mots · %d caractères' % (words, len(clean))))
    codes = len(re.findall(r'```', clean)) // 2
    if codes: rows.append(('Blocs de code', str(codes)))
    na = len(re.findall(r'\[UNO_ATTACH\]', raw))
    if na: rows.append(('Pièces jointes / images', str(na)))
    s = self.current_session_obj()
    if s:
        rows.append(('Discussion', str(s.get('title') or 'Discussion')))
        if idx >= 0: rows.append(('Position', 'message %d sur %d' % (idx + 1, len(s['messages']))))
    return rows


def _v32_show_info(self, widget):
    dlg = QDialog(self); dlg.setWindowTitle('Informations sur le message'); dlg.setStyleSheet(_dialog_style()); dlg.setMinimumWidth(470)
    root = QVBoxLayout(dlg); root.setContentsMargins(20, 18, 20, 16); root.setSpacing(10)
    top = QHBoxLayout(); logo = QLabel(); logo.setFixedSize(40, 40)
    m, _ = self._v32_find_msg(widget); base = ((m or {}).get('meta') or {}).get('base') or (self.provider_base(self.current) or '')
    if widget.role == 'assistant': logo.setPixmap(_v32_logo_pixmap(base, self._v32_name_of(widget), 40))
    else: logo.setPixmap(_v24_pixmap('pointer', '#94a3b8', 28) or QPixmap())
    t = QLabel('Réponse de l’IA' if widget.role == 'assistant' else 'Votre message'); t.setStyleSheet('font-size:13pt;font-weight:700;')
    top.addWidget(logo); top.addWidget(t, 1); root.addLayout(top)
    grid = QGridLayout(); grid.setHorizontalSpacing(18); grid.setVerticalSpacing(8); grid.setColumnStretch(1, 1)
    for r, (k, v) in enumerate(self._v32_info_rows(widget)):
        a = QLabel(k); a.setStyleSheet('color:#94a3b8;'); b = QLabel(v); b.setWordWrap(True); b.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse); b.setStyleSheet('font-weight:600;')
        grid.addWidget(a, r, 0, Qt.AlignmentFlag.AlignTop); grid.addWidget(b, r, 1)
    root.addLayout(grid)
    row = QHBoxLayout(); row.addStretch(); c = QPushButton('Copier'); c.setIcon(_v24_icon('copy', None, 16)); ok = QPushButton('Fermer'); ok.setObjectName('primary')
    c.clicked.connect(lambda: QApplication.clipboard().setText('\n'.join('%s : %s' % kv for kv in self._v32_info_rows(widget)))); ok.clicked.connect(dlg.accept)
    row.addWidget(c); row.addWidget(ok); root.addLayout(row)
    self._v32_last_info = dlg
    dlg.exec()


def _v32_name_of(self, widget):
    return getattr(widget, '_display_name', '') or self.display_name(self.current)


AIPanel._v32_find_msg = _v32_find_msg; AIPanel._v32_info_rows = _v32_info_rows; AIPanel._v32_show_info = _v32_show_info; AIPanel._v32_name_of = _v32_name_of


# ---------- 2. Logo du fournisseur sur les réponses ----------
def _v32_logo_pixmap(base, name='', size=24):
    dpr = 2.0; px = int(size * dpr)
    pm = QPixmap(px, px); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing, True); p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    light = bool(_V23_LIGHT)
    p.setPen(QPen(QColor('#cbd5e1' if light else '#334155'), 1.4)); p.setBrush(QColor('#ffffff' if light else '#162238'))
    p.drawEllipse(QRectF(1, 1, px - 2, px - 2))
    key = base if base in AILogoButton.SVG_PATHS else None
    if key:
        color, path = AILogoButton.SVG_PATHS[key]
        if light and key == 'OpenAI': color = '#111827'
        if key == 'Gemini':
            svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><defs><linearGradient id="g" x1="3" y1="21" x2="21" y2="3" gradientUnits="userSpaceOnUse">'
                   '<stop offset="0" stop-color="#4285f4"/><stop offset="0.55" stop-color="#9b72cb"/><stop offset="1" stop-color="#d96570"/></linearGradient></defs><path fill="url(#g)" d="%s"/></svg>' % path)
        else:
            svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="%s" d="%s"/></svg>' % (color, path)
        r = QSvgRenderer(QByteArray(svg.encode('utf-8'))); m = px * 0.22
        r.render(p, QRectF(m, m, px - 2 * m, px - 2 * m))
    else:
        nm = (name or base or '?').strip(); hue = sum(ord(c) for c in nm) % 360
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor.fromHsv(hue, 150, 215)); p.drawEllipse(QRectF(px * .14, px * .14, px * .72, px * .72))
        f = QFont(); f.setBold(True); f.setPixelSize(int(px * .4)); p.setFont(f); p.setPen(QColor('#ffffff'))
        p.drawText(QRectF(0, 0, px, px), Qt.AlignmentFlag.AlignCenter, (nm[:1] or '?').upper())
    p.end(); pm.setDevicePixelRatio(dpr)
    return pm


_v32_style_orig = AIMessageWidget.apply_v22_style


def _v32_apply_style(self, *a, **k):
    r = _v32_style_orig(self, *a, **k)
    try:
        if self.role == 'assistant' and hasattr(self, 'avatar'):
            panel = self._panel() if hasattr(self, '_panel') else None
            base = ''
            if panel is not None:
                m, _ = panel._v32_find_msg(self)
                base = ((m or {}).get('meta') or {}).get('base') or panel.provider_base(panel.current) or ''
            self.avatar.setStyleSheet('QLabel{background:transparent;border:0;}'); self.avatar.setText('')
            self.avatar.setPixmap(_v32_logo_pixmap(base, self._display_name, 24))
    except Exception as e:
        _v21_log('Logo réponse V32 : ' + repr(e))
    return r


AIMessageWidget.apply_v22_style = _v32_apply_style


# ---------- 3. Cercles de discussion : clic par identifiant + liste des masquées ----------
def _v32_click_sid(self, sid):
    if not sid: return
    if sid == self.current_session:
        self.show_provider_menu(); return
    self._v31_open_session(sid)


def _v32_tab_menu_sid(self, sid, pos):
    menu = QMenu(self); sids = self._v291_tabs_list()
    if len(sids) > 1 and sid in sids:
        menu.addAction('Fermer cette discussion (reste dans l’historique)').triggered.connect(lambda checked=False: self._v291_close_tab(sids.index(sid)))
    menu.addAction(_v24_icon('edit', None, 16), 'Renommer la discussion…').triggered.connect(lambda checked=False: self._v33_rename_sid(sid))
    menu.addAction('Historique des discussions…').triggered.connect(lambda checked=False: self.open_history())
    menu.exec(pos)


class _V32DiscRow(QFrame):
    clicked = Signal(str)
    def __init__(self, sid, title, preview, age, count, pm, current, parent=None):
        super().__init__(parent); self.sid = sid; self.setCursor(Qt.CursorShape.PointingHandCursor); self.setObjectName('V32Row')
        lay = QHBoxLayout(self); lay.setContentsMargins(10, 8, 12, 8); lay.setSpacing(12)
        lg = QLabel(); lg.setPixmap(pm); lg.setFixedSize(38, 38); lay.addWidget(lg)
        col = QVBoxLayout(); col.setSpacing(2)
        t = QLabel(title); t.setStyleSheet('font-weight:700;font-size:10pt;background:transparent;')
        pv = QLabel(preview); pv.setStyleSheet('color:#94a3b8;font-size:8.5pt;background:transparent;')
        col.addWidget(t); col.addWidget(pv); lay.addLayout(col, 1)
        right = QVBoxLayout(); right.setSpacing(2)
        a = QLabel(age); a.setStyleSheet('color:#94a3b8;font-size:8.5pt;background:transparent;'); a.setAlignment(Qt.AlignmentFlag.AlignRight)
        c = QLabel('%d msg' % count); c.setStyleSheet('color:#64748b;font-size:8pt;background:transparent;'); c.setAlignment(Qt.AlignmentFlag.AlignRight)
        right.addWidget(a); right.addWidget(c); lay.addLayout(right)
        self.setStyleSheet('QFrame#V32Row{background:%s;border-radius:9px;}QFrame#V32Row:hover{background:#1e3a5f;}' % ('#16304f' if current else 'transparent'))
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: self.clicked.emit(self.sid)


def _v32_more_menu(self, hidden, anchor):
    old = getattr(self, '_v32_popup', None)
    if old is not None:
        try: old.close(); old.deleteLater()
        except Exception: pass
    pop = QFrame(self.window(), Qt.WindowType.Popup); pop.setObjectName('V32Pop'); pop.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
    pop.setStyleSheet(_dialog_style() + 'QFrame#V32Pop{background:#0e1a2e;border:1px solid #334155;border-radius:12px;}QLabel{background:transparent;}')
    root = QVBoxLayout(pop); root.setContentsMargins(8, 10, 8, 8); root.setSpacing(2)
    h = QLabel('  Autres discussions  ·  de la plus récente à la plus ancienne'); h.setStyleSheet('color:#94a3b8;font-size:8.5pt;font-weight:700;padding:2px 4px 6px 4px;'); root.addWidget(h)
    bucket = {s.get('id'): s for s in self.conversation_bucket()}
    base = self.provider_base(self.current) or self.current or ''
    pm = _v32_logo_pixmap(base, self.display_name(self.current), 38)
    area = QScrollArea(); area.setWidgetResizable(True); area.setFrameShape(QFrame.Shape.NoFrame); area.setStyleSheet('QScrollArea{background:transparent;border:0;}')
    host = QWidget(); hl = QVBoxLayout(host); hl.setContentsMargins(0, 0, 0, 0); hl.setSpacing(2)
    n = 0
    for sid in hidden:
        s = bucket.get(sid)
        if not s: continue
        msgs = [m for m in s.get('messages', []) if isinstance(m, dict)]
        last = re.sub(r'\[UNO_[A-Z]+\].*?\[/UNO_[A-Z]+\]|[`#>*]', '', (msgs[-1].get('text', '') if msgs else ''), flags=re.S).replace('\n', ' ').strip()
        last = (last[:62] + '…') if len(last) > 62 else (last or 'Discussion vide')
        ts = max([float(m.get('time') or 0) for m in msgs] or [float(s.get('updated') or 0)])
        t = str(s.get('title') or 'Nouvelle discussion'); t = (t[:40] + '…') if len(t) > 40 else t
        r = _V32DiscRow(sid, t, last, _v31_age(ts), len(msgs), pm, False, host)
        r.clicked.connect(lambda sid_, p=pop: (p.close(), self._v31_open_session(sid_))); hl.addWidget(r); n += 1
    hl.addStretch(); area.setWidget(host); area.setMinimumWidth(380); _hmax = int(QGuiApplication.primaryScreen().availableGeometry().height() * 0.5); area.setMaximumHeight(min(_hmax, 62 * max(1, n) + 8)); area.setMinimumHeight(min(_hmax, 62 * max(1, n) + 8)); root.addWidget(area)
    sep = QFrame(); sep.setFixedHeight(1); sep.setStyleSheet('background:#26364d;'); root.addWidget(sep)
    row = QHBoxLayout(); row.setSpacing(6)
    for icon, label, fn in (('history', 'Historique…', lambda: self.open_history()), ('plus', 'Nouvelle', lambda: self.new_discussion()), ('x', 'Fermer', lambda: None)):
        b = QPushButton(label); b.setIcon(_v24_icon(icon, None, 15)); b.clicked.connect(lambda checked=False, f=fn: (pop.close(), f())); row.addWidget(b)
    root.addLayout(row)
    pop.adjustSize(); self._v32_popup = pop
    pt = anchor.mapToGlobal(QPoint(0, anchor.height() + 4))
    scr = QGuiApplication.screenAt(pt) or QGuiApplication.primaryScreen(); geo = scr.availableGeometry()
    pop.adjustSize(); x = max(geo.left() + 8, min(pt.x(), geo.right() - pop.width() - 8)); y = pt.y()
    if y + pop.height() > geo.bottom() - 8: y = max(geo.top() + 8, geo.bottom() - pop.height() - 8)
    pop.move(x, y); pop.show()
    return pop


AIPanel._v32_click_sid = _v32_click_sid; AIPanel._v32_tab_menu_sid = _v32_tab_menu_sid; AIPanel._v31_more_menu = _v32_more_menu


# ---------- 4. Propriétés : liaison modifiable (voir show_properties / edit_selected) ----------


# ---------- 5. Paramètres : stockage, auto-modification, raccourcis ----------
def _v32_size_fmt(n):
    n = float(n)
    for u in ('o', 'Ko', 'Mo', 'Go'):
        if n < 1024 or u == 'Go': return ('%d %s' % (n, u)) if u == 'o' else ('%.1f %s' % (n, u))
        n /= 1024


def _v32_path_size(p):
    p = Path(p); tot = 0
    try:
        if p.is_file(): return p.stat().st_size
        for f in p.rglob('*'):
            try:
                if f.is_file(): tot += f.stat().st_size
            except Exception: pass
    except Exception: pass
    return tot


def _v32_storage_items(panel, main):
    """Liste (clé, titre, détail, taille, supprimable, suppression) — rien n’est supprimé sans confirmation."""
    items = []
    ai = panel.ai_data if panel is not None else {}
    convs = ai.get('conversations', {}) if isinstance(ai, dict) else {}
    def jsize(o):
        try: return len(json.dumps(o, ensure_ascii=False).encode('utf-8'))
        except Exception: return 0
    def del_profile(name):
        def f():
            b = panel.conversation_bucket(name); b[:] = []
            ai.setdefault('open_tabs', {})[name] = []
            if name == panel.current: panel.current_session = None
            panel.save_ai_data()
            try: panel.load_conversation()
            except Exception: pass
        return f
    for name, lst in list(convs.items()):
        if not lst: continue
        try: dn = panel.display_name(name)
        except Exception: dn = name
        nmsg = sum(len(s.get('messages', [])) for s in lst)
        items.append(('conv:' + name, 'Conversations — ' + dn, '%d discussion(s), %d message(s)' % (len(lst), nmsg), jsize(lst), True, del_profile(name)))
    def old_sessions(days):
        lim = time.time() - days * 86400
        return [(n, s) for n, lst in convs.items() for s in lst if float(s.get('updated') or 0) < lim]
    def del_old(days):
        def f():
            lim = time.time() - days * 86400
            for n, lst in convs.items(): lst[:] = [s for s in lst if float(s.get('updated') or 0) >= lim]
            for n in list(ai.get('open_tabs', {}).keys()):
                ids = {s.get('id') for s in convs.get(n, [])}; ai['open_tabs'][n] = [x for x in ai['open_tabs'][n] if x in ids]
            panel.save_ai_data()
            try:
                if panel.current_session and not panel.current_session_obj(): panel.current_session = None
                panel.load_conversation()
            except Exception: pass
        return f
    for d in (30, 90):
        o = old_sessions(d)
        if o: items.append(('old%d' % d, 'Discussions inactives depuis plus de %d jours' % d, '%d discussion(s) (déjà comptées ci-dessus)' % len(o), jsize([s for _, s in o]), True, del_old(d)))
    def dirrm(p, keep=False):
        def f():
            p_ = Path(p)
            if p_.is_dir():
                for x in list(p_.iterdir()):
                    try: shutil.rmtree(x) if x.is_dir() else x.unlink()
                    except Exception: pass
            elif p_.is_file(): p_.unlink()
        return f
    cands = [('att', 'Pièces jointes envoyées à l’IA', DATA_DIR / 'pieces_jointes', 'Copies des images et documents joints'), ('img', 'Images générées par l’IA', DATA_DIR / 'images_ia', 'Images créées par l’assistant (à enregistrer avant si besoin)'),
             ('ico', 'Icônes en cache', DATA_DIR / 'icones', 'Recréées automatiquement'), ('prog', 'Historique des programmes', PROGRAM_HISTORY_FILE, 'Versions précédentes du logigramme (annuler/rétablir)'),
             ('log', 'Journal d’erreurs', V21_ERROR_LOG, 'Utile uniquement pour diagnostiquer un problème')]
    for k, t, p, d in cands:
        if Path(p).exists():
            sz = _v32_path_size(p)
            if sz: items.append((k, t, d, sz, True, dirrm(p)))
    try:
        tmp = Path(_tempfile_v192.gettempdir()); vs = [x for x in tmp.glob('uno_voice*')] + [x for x in tmp.glob('uno_v32*')]
        sz = sum(_v32_path_size(x) for x in vs)
        if sz:
            def f(vs=vs):
                for x in vs:
                    try: shutil.rmtree(x) if x.is_dir() else x.unlink()
                    except Exception: pass
            items.append(('tmp', 'Fichiers temporaires vocaux', 'Enregistrements du microphone restés dans le dossier temporaire', sz, True, f))
    except Exception: pass
    listed = {'conv', 'old30', 'old90'}
    known = [Path(p) for _, _, p, _ in cands]
    protected = [('Paramètres, clés API chiffrées et profils IA', AI_FILE), ('Blocs personnalisés', CUSTOM_FILE), ('Blocs intégrés', INTEGRATED_FILE), ('Index des projets', PROJECT_INDEX)]
    for t, p in protected:
        if Path(p).exists(): items.append(('prot', t, 'Données essentielles : non supprimables ici', _v32_path_size(p), False, None))
    return items


def _v32_make_storage(self):
    _, l = self._page('🗄 Stockage', 'stockage espace disque supprimer nettoyer données conversations cache images')
    main = self.parent_main; panel = getattr(main, 'ai_panel', None)
    info = QLabel('Voici tout ce que UNO Studio conserve sur cet ordinateur. Cochez ce que vous jugez inutile puis cliquez sur « Supprimer la sélection » : rien n’est supprimé sans votre confirmation.')
    info.setWordWrap(True); l.addWidget(info)
    self._v32_total = QLabel(''); self._v32_total.setStyleSheet('font-size:11pt;font-weight:700;'); l.addWidget(self._v32_total)
    tree = QTreeWidget(); tree.setColumnCount(3); tree.setHeaderLabels(['Élément', 'Détail', 'Taille']); tree.setRootIsDecorated(False); tree.setUniformRowHeights(True)
    tree.setStyleSheet('QTreeWidget::item{height:32px;}QTreeWidget::indicator{width:16px;height:16px;border:1px solid #64748b;border-radius:4px;background:#0b1220;}QTreeWidget::indicator:checked{background:#2563eb;border-color:#93c5fd;}')
    tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch); tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch); tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
    l.addWidget(tree, 1); self._v32_tree = tree
    row = QHBoxLayout(); rf = QPushButton('Actualiser'); rf.setIcon(_v24_icon('refresh', None, 16)); op = QPushButton('Ouvrir le dossier des données'); op.setIcon(_v24_icon('folder_open', None, 16))
    dl = QPushButton('Supprimer la sélection…'); dl.setObjectName('danger'); dl.setIcon(_v24_icon('trash', '#ef4444', 16))
    row.addWidget(rf); row.addWidget(op); row.addStretch(); row.addWidget(dl); l.addLayout(row)
    def refresh():
        tree.clear(); its = _v32_storage_items(panel, main); self._v32_items = its
        total = _v32_path_size(DATA_DIR)
        self._v32_total.setText('Espace utilisé : %s' % _v32_size_fmt(total))
        for key, title, detail, size, ok, fn in its:
            it = QTreeWidgetItem([title, detail, _v32_size_fmt(size)]); it.setData(0, Qt.ItemDataRole.UserRole, key)
            if ok: it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable); it.setCheckState(0, Qt.CheckState.Unchecked)
            else:
                it.setIcon(0, _v24_icon('shield', None, 16)); it.setForeground(0, QBrush(QColor('#94a3b8')))
            it.setTextAlignment(2, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter); tree.addTopLevelItem(it)
    def delete():
        chosen = [(i, self._v32_items[i]) for i in range(tree.topLevelItemCount()) if tree.topLevelItem(i).checkState(0) == Qt.CheckState.Checked and self._v32_items[i][4]]
        if not chosen:
            msg_information(self, 'Stockage', 'Cochez d’abord au moins un élément à supprimer.'); return
        tot = sum(c[1][3] for c in chosen)
        if msg_question(self, 'Supprimer définitivement ?', 'Vous allez supprimer :\n\n' + '\n'.join('• %s  (%s)' % (c[1][1], _v32_size_fmt(c[1][3])) for c in chosen) + '\n\nEspace libéré : environ %s.\nCette action est définitive.' % _v32_size_fmt(tot)) != QMessageBox.StandardButton.Yes:
            return
        errs = []
        for _, it in chosen:
            try: it[5]()
            except Exception as e: errs.append('%s : %s' % (it[1], e))
        refresh()
        if errs: msg_warning(self, 'Stockage', 'Certains éléments n’ont pas pu être supprimés :\n\n' + '\n'.join(errs))
        else: msg_information(self, 'Stockage', 'Suppression terminée.')
    rf.clicked.connect(refresh); dl.clicked.connect(delete); op.clicked.connect(main.open_data_folder_v19)
    self._v32_refresh_storage = refresh; refresh()


_v32_build_orig = SettingsDialog._build


def _v32_check_dups(self):
    eds = getattr(self, '_v31_editors', None) or {}
    seen = {}; dup = []
    for sid, (ed, default, label) in eds.items():
        k = ed.keySequence().toString(QKeySequence.SequenceFormat.PortableText)
        if k:
            if k in seen: dup.append((k, seen[k], label))
            seen[k] = label
    return dup


def _v32_mark_dups(self):
    eds = getattr(self, '_v31_editors', None) or {}
    dup = self._v32_check_dups(); bad = set()
    for k, a, b in dup: bad.add(a); bad.add(b)
    for sid, (ed, default, label) in eds.items():
        ed.setStyleSheet('QKeySequenceEdit{border:1.5px solid #ef4444;border-radius:6px;}' if label in bad else '')
    lab = getattr(self, '_v32_dup_label', None)
    if lab is not None:
        if dup:
            lab.setText('⚠ Raccourcis identiques : ' + ' ; '.join('%s (%s / %s)' % d for d in dup)); lab.show()
        else: lab.hide()


def _v32_build(self):
    _v32_build_orig(self)
    try:
        self._v32_make_storage()
    except Exception as e: _v21_log('Page stockage V32 : ' + repr(e))
    try:
        main = self.parent_main; prefs = main._v18_prefs
        idx = next(i for i in range(self.nav.count()) if 'Assistant IA' in self.nav.item(i).text())
        lay = self.pages.widget(idx).layout()
        self._v32_selfmod = ToggleSwitch(bool(prefs.get('ai_self_modify', False)), self, main)
        row = self._info_row('Autoriser l’IA à modifier elle-même mon projet', self._v32_selfmod, 'Auto-modification par l’IA',
                             'Désactivé par défaut. Si vous l’activez, les propositions de l’IA (ajouter, déplacer, relier, modifier ou supprimer des blocs) sont appliquées automatiquement, sans cliquer sur « Appliquer ». Vous pouvez toujours annuler avec Ctrl+Z.')
        lay.insertLayout(max(0, lay.count() - 1), row)
    except Exception as e: _v21_log('Option auto-modification V32 : ' + repr(e))
    try:
        eds = self._v31_editors
        host = list(eds.values())[0][0].parentWidget().parentWidget().parentWidget()
        page_lay = self.pages.widget(next(i for i in range(self.nav.count()) if 'Raccourcis' in self.nav.item(i).text())).layout()
        self._v32_dup_label = QLabel(''); self._v32_dup_label.setWordWrap(True); self._v32_dup_label.setStyleSheet('color:#fca5a5;background:#3b1219;border:1px solid #7f1d1d;border-radius:6px;padding:7px;'); self._v32_dup_label.hide()
        page_lay.insertWidget(2, self._v32_dup_label)
        for sid, (ed, d, lb) in eds.items(): ed.keySequenceChanged.connect(lambda *_: self._v32_mark_dups())
    except Exception as e: _v21_log('Alerte raccourcis V32 : ' + repr(e))


SettingsDialog._v32_make_storage = _v32_make_storage; SettingsDialog._v32_check_dups = _v32_check_dups; SettingsDialog._v32_mark_dups = _v32_mark_dups
SettingsDialog._build = _v32_build
_v32_commit_orig = _v31_commit_shortcuts


def _v32_commit(self):
    dup = self._v32_check_dups()
    if dup:
        box = QMessageBox(self); box.setIcon(QMessageBox.Icon.Warning); box.setWindowTitle('Raccourcis clavier identiques'); box.setStyleSheet(_dialog_style())
        box.setText('Plusieurs actions utilisent la même combinaison :\n\n' + '\n'.join('• %s : « %s » et « %s »' % d for d in dup) + '\n\nQue faire ?')
        fix = box.addButton('Corriger', QMessageBox.ButtonRole.RejectRole); keep = box.addButton('Enregistrer sans les raccourcis', QMessageBox.ButtonRole.AcceptRole)
        box.exec()
        if box.clickedButton() is not keep:
            try: self.nav.setCurrentRow(next(i for i in range(self.nav.count()) if 'Raccourcis' in self.nav.item(i).text()))
            except Exception: pass
            return False
        self._v32_skip_shortcuts = True; return True
    self._v32_skip_shortcuts = False
    return _v32_commit_orig(self)


_v31_commit_shortcuts = _v32_commit
_v32_save_orig = SettingsDialog._save


def _v32_save(self, *a, **k):
    sm = getattr(self, '_v32_selfmod', None)
    if sm is not None and self.parent_main._v32_pref_changed('ai_self_modify', sm.isChecked()):
        pass
    return _v32_save_orig(self, *a, **k)


def _v32_pref_changed(self, key, val):
    self._v18_prefs[key] = bool(val); return True


Main._v32_pref_changed = _v32_pref_changed
SettingsDialog._save = _v32_save
_v32_reject_orig = SettingsDialog.reject


def _v32_reject(self):
    try:
        dup = self._v32_check_dups()
        if dup:
            msg_warning(self, 'Raccourcis non enregistrés', 'Vous fermez les paramètres alors que plusieurs raccourcis sont identiques :\n\n' + '\n'.join('• %s : « %s » et « %s »' % d for d in dup) + '\n\nRien n’a été enregistré : vos raccourcis précédents restent actifs.')
    except Exception: pass
    return _v32_reject_orig(self)


SettingsDialog.reject = _v32_reject


# ======================================================================
# V32 — Partie 2 : pièces jointes, vision, génération d'images, historique envoyé à l'IA
# ======================================================================
_V32_TEXT_EXT = {'txt', 'md', 'py', 'ino', 'cpp', 'c', 'h', 'hpp', 'json', 'csv', 'tsv', 'html', 'htm', 'xml', 'yml', 'yaml', 'ini', 'log', 'js', 'css', 'sql', 'sh', 'bat', 'cfg'}
_V32_IMG_EXT = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp'}
_V32_ATT_DIR = DATA_DIR / 'pieces_jointes'
_V32_IMG_DIR = DATA_DIR / 'images_ia'
_v32_md_orig = _v28_md_to_html


def _v32_md_to_html(md):
    md = re.sub(r'\[UNO_ATTACH\]([^|\]]*)\|[^\]]*?\[/UNO_ATTACH\]', lambda m: '\n\n*Pièce jointe : %s*\n' % m.group(1), md or '')
    return _v32_md_orig(md)


_v28_md_to_html = _v32_md_to_html


def _v32_kind_of(path):
    ext = Path(path).suffix.lower().lstrip('.')
    if ext in _V32_IMG_EXT: return 'image'
    if ext in _V32_TEXT_EXT: return 'text'
    if ext in ('pdf', 'docx', 'xlsx', 'pptx'): return ext
    return 'other'


def _v32_extract_text(path, kind=None, limit=60000):
    """Texte d'un document (None si illisible)."""
    kind = kind or _v32_kind_of(path); out = None
    try:
        if kind == 'text': out = Path(path).read_text(encoding='utf-8', errors='replace')
        elif kind == 'pdf':
            try:
                import pypdf
                out = '\n'.join((pg.extract_text() or '') for pg in pypdf.PdfReader(str(path)).pages)
            except Exception:
                try:
                    import PyPDF2
                    out = '\n'.join((pg.extract_text() or '') for pg in PyPDF2.PdfReader(str(path)).pages)
                except Exception: out = None
        elif kind in ('docx', 'pptx', 'xlsx'):
            with _zf_v32.ZipFile(str(path)) as z:
                names = z.namelist(); parts = []
                if kind == 'docx': files = ['word/document.xml']
                elif kind == 'pptx': files = sorted([n for n in names if re.match(r'ppt/slides/slide\d+\.xml', n)], key=lambda x: int(re.findall(r'\d+', x)[0]))
                else: files = [n for n in ('xl/sharedStrings.xml',) if n in names]
                for f in files:
                    x = z.read(f).decode('utf-8', errors='replace')
                    x = re.sub(r'</w:p>|</a:p>|</si>', '\n', x); x = re.sub(r'<[^>]+>', '', x)
                    parts.append(_html.unescape(x))
                out = '\n'.join(parts)
    except Exception as e:
        _v21_log('Lecture pièce jointe : ' + repr(e)); out = None
    if out is not None:
        out = out.strip()
        if len(out) > limit: out = out[:limit] + '\n[… texte tronqué …]'
    return out


def _v32_safe_name(n):
    n = re.sub(r'[^\w.\- ]', '_', n or 'fichier'); return n[:80] or 'fichier'


def _v32_store(path_or_pixmap, name=None):
    """Copie le fichier (ou enregistre l'image) dans donnees/pieces_jointes et renvoie le dict de la pièce jointe."""
    _V32_ATT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]
    if isinstance(path_or_pixmap, (QPixmap, QImage)):
        nm = _v32_safe_name(name or 'image.png'); dst = _V32_ATT_DIR / (stamp + '_' + nm); path_or_pixmap.save(str(dst), 'PNG')
    else:
        nm = _v32_safe_name(name or Path(path_or_pixmap).name); dst = _V32_ATT_DIR / (stamp + '_' + nm); shutil.copy2(str(path_or_pixmap), str(dst))
    return {'name': nm, 'path': str(dst), 'kind': _v32_kind_of(dst), 'size': dst.stat().st_size}


class _V32Thumb(QLabel):
    def __init__(self, path, maxw=300, maxh=220, parent=None):
        super().__init__(parent); self.path = str(path); self.setCursor(Qt.CursorShape.PointingHandCursor)
        pm = QPixmap(self.path)
        if pm.isNull(): self.setText('Image introuvable'); return
        sc = pm.scaled(int(maxw * 2), int(maxh * 2), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation); sc.setDevicePixelRatio(2.0); self.setPixmap(sc)
        self.setFixedSize(int(sc.width() / 2), int(sc.height() / 2)); self.setStyleSheet('QLabel{border:1px solid #334155;border-radius:8px;background:#0b1220;}')
        self.setToolTip('Clic : agrandir · clic droit : enregistrer / copier')
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton: _v32_view_image(self.path, self)
    def contextMenuEvent(self, e):
        m = QMenu(self); m.setStyleSheet(_dialog_style())
        a1 = m.addAction(_v24_icon('save', None, 16), 'Enregistrer l’image sous…'); a2 = m.addAction(_v24_icon('copy', None, 16), 'Copier l’image'); a3 = m.addAction(_v24_icon('eye', None, 16), 'Agrandir')
        ch = m.exec(e.globalPos())
        if ch is a1:
            dst, _ = QFileDialog.getSaveFileName(self, 'Enregistrer l’image', Path(self.path).name, 'Images (*.png)')
            if dst: shutil.copy2(self.path, dst)
        elif ch is a2: QApplication.clipboard().setPixmap(QPixmap(self.path))
        elif ch is a3: _v32_view_image(self.path, self)


def _v32_view_image(path, parent=None):
    d = QDialog(parent); d.setWindowTitle(Path(path).name); d.setStyleSheet(_dialog_style()); l = QVBoxLayout(d)
    sa = QScrollArea(); sa.setWidgetResizable(True); lab = QLabel(); pm = QPixmap(str(path)); lab.setPixmap(pm.scaled(1000, 760, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
    sa.setWidget(lab); l.addWidget(sa); d.resize(1040, 800); d.exec()


class _V32FileChip(QPushButton):
    def __init__(self, a, parent=None):
        super().__init__(parent); self.setFlat(True); self.setCursor(Qt.CursorShape.PointingHandCursor); self.path = a['path']
        self.setText(a['name'] if len(a['name']) < 34 else a['name'][:31] + '…'); self.setIcon(_v24_icon('paperclip', None, 16))
        self.setStyleSheet('QPushButton{border:1px solid #334155;border-radius:12px;padding:5px 12px;background:#101c30;color:#e5e7eb;text-align:left;}QPushButton:hover{background:#1b2c4a;}')
        self.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(self.path)))


_v32_msg_init_orig = AIMessageWidget.__init__


def _v32_msg_init(self, role, text, display_name, *a, **k):
    _v32_msg_init_orig(self, role, text, display_name, *a, **k)
    try:
        atts = re.findall(r'\[UNO_ATTACH\]([^|\]]*)\|([^|\]]*)\|([^\]]*?)\[/UNO_ATTACH\]', self.v22_raw_text or '')
        if not atts: return
        host = QWidget(self); hl = QVBoxLayout(host); hl.setContentsMargins(0, 2, 0, 2); hl.setSpacing(6); host.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        rowl = QHBoxLayout(); rowl.setSpacing(6); rowl.setContentsMargins(0, 0, 0, 0); has_row = False
        for nm, pth, kind in atts:
            if kind == 'image' and Path(pth).is_file():
                th = _V32Thumb(pth, 340 if role == 'assistant' else 260, 260 if role == 'assistant' else 190, host); hl.addWidget(th, 0, Qt.AlignmentFlag.AlignLeft)
            else:
                rowl.addWidget(_V32FileChip({'name': nm, 'path': pth}, host)); has_row = True
        if has_row: rowl.addStretch(); hl.addLayout(rowl)
        self._outer.insertWidget(max(0, self._outer.count() - 1), host); self._v32_att_host = host
    except Exception as e:
        _v21_log('Pièces jointes bulle V32 : ' + repr(e))


AIMessageWidget.__init__ = _v32_msg_init


# ---------- interface du panneau : bouton « + » et pastilles ----------
class _V32Chip(QFrame):
    removed = Signal(object)
    def __init__(self, att, parent=None):
        super().__init__(parent); self.att = att; self.setObjectName('V32Chip')
        l = QHBoxLayout(self); l.setContentsMargins(6, 4, 4, 4); l.setSpacing(6)
        ic = QLabel(); ic.setFixedSize(28, 28)
        if att['kind'] == 'image':
            pm = QPixmap(att['path']).scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation); pm.setDevicePixelRatio(2.0); ic.setPixmap(pm)
        else: ic.setPixmap(_v24_pixmap('file', '#94a3b8', 22) or QPixmap()); ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nm = QLabel(att['name'] if len(att['name']) < 26 else att['name'][:23] + '…'); nm.setStyleSheet('font-size:8.5pt;background:transparent;')
        x = QPushButton(); x.setIcon(_v24_icon('x', None, 12)); x.setFixedSize(20, 20); x.setFlat(True); x.setToolTip('Retirer'); x.clicked.connect(lambda: self.removed.emit(self))
        l.addWidget(ic); l.addWidget(nm); l.addWidget(x)
        self.setStyleSheet('QFrame#V32Chip{background:#13213a;border:1px solid #334155;border-radius:10px;}')


class _V32InputFilter(QObject):
    def __init__(self, panel):
        super().__init__(panel); self.panel = panel
    def eventFilter(self, obj, ev):
        t = ev.type()
        if t in (QEvent.Type.DragEnter, QEvent.Type.DragMove) and ev.mimeData().hasUrls():
            ev.acceptProposedAction(); return True
        if t == QEvent.Type.Drop and ev.mimeData().hasUrls():
            for u in ev.mimeData().urls():
                if u.isLocalFile(): self.panel._v32_add_file(u.toLocalFile())
            ev.acceptProposedAction(); return True
        if t == QEvent.Type.KeyPress and ev.matches(QKeySequence.StandardKey.Paste):
            md = QApplication.clipboard().mimeData()
            if md.hasImage() and not md.hasText():
                img = QApplication.clipboard().image()
                if not img.isNull(): self.panel._v32_add_att(_v32_store(img, 'image_collee.png')); return True
        return False


_v32_init_orig = AIPanel.__init__


def _v32_panel_init(self, main):
    _v32_init_orig(self, main)
    self._v32_atts = []; self._v32_send_att = []; self._v32_att_pending = False
    try:
        cp = self.chat_page.layout(); input_row = None; row_idx = cp.count()
        for i in range(cp.count()):
            lo = cp.itemAt(i).layout()
            if lo is not None and lo.indexOf(self.input) >= 0: input_row = lo; row_idx = i; break
        self._v32_row_idx = row_idx
        self.attach_btn = QPushButton(); self.attach_btn.setIcon(_v24_icon('plus', '#ffffff', 22)); self.attach_btn.setIconSize(QSize(22, 22)); self.attach_btn.setFixedSize(42, 42)
        self.attach_btn.setToolTip('Joindre : image, document, capture… ou générer une image'); self.attach_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        try: self.attach_btn.setStyleSheet(self.mic_btn.styleSheet())
        except Exception: pass
        self.attach_btn.clicked.connect(self._v32_attach_menu)
        input_row.insertWidget(0, self.attach_btn, 0, Qt.AlignmentFlag.AlignBottom)
        self._v32_chip_host = QWidget(); self._v32_chip_lay = QHBoxLayout(self._v32_chip_host); self._v32_chip_lay.setContentsMargins(0, 0, 0, 0); self._v32_chip_lay.setSpacing(6); self._v32_chip_lay.addStretch()
        sc = QScrollArea(); sc.setWidget(self._v32_chip_host); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.Shape.NoFrame); sc.setFixedHeight(48); sc.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sc.setStyleSheet('QScrollArea{background:transparent;border:0;}'); sc.hide(); self._v32_chip_scroll = sc
        cp.insertWidget(row_idx, sc)
        self._v32_filter = _V32InputFilter(self)
        self.input.setAcceptDrops(True)
        for w in (self.input, self.input.viewport()):
            w.installEventFilter(self._v32_filter)
    except Exception as e:
        _v21_log('Bouton + V32 : ' + repr(e))


AIPanel.__init__ = _v32_panel_init


def _v32_add_att(self, att):
    self._v32_atts.append(att)
    ch = _V32Chip(att, self._v32_chip_host); ch.removed.connect(self._v32_remove_chip)
    self._v32_chip_lay.insertWidget(self._v32_chip_lay.count() - 1, ch); self._v32_chip_scroll.show(); self._sync_send_state()


def _v32_remove_chip(self, chip):
    try: self._v32_atts.remove(chip.att)
    except ValueError: pass
    chip.setParent(None); chip.deleteLater()
    if not self._v32_atts: self._v32_chip_scroll.hide()
    self._sync_send_state()


def _v32_clear_chips(self):
    self._v32_atts = []
    while self._v32_chip_lay.count() > 1:
        it = self._v32_chip_lay.takeAt(0)
        if it.widget(): it.widget().deleteLater()
    self._v32_chip_scroll.hide()


def _v32_add_file(self, path):
    try:
        p = Path(path)
        if not p.is_file(): return
        if p.stat().st_size > 20 * 1024 * 1024:
            msg_warning(self, 'Pièce jointe', '« %s » dépasse 20 Mo : fichier non joint.' % p.name); return
        k = _v32_kind_of(p)
        if k == 'other':
            if _v32_extract_text(p, 'text', 200) is None or b'\x00' in p.read_bytes()[:2000]:
                msg_warning(self, 'Pièce jointe', 'Le format de « %s » n’est pas pris en charge.\nFormats : images (png, jpg, webp, gif), PDF, Word, PowerPoint, Excel et fichiers texte/code.' % p.name); return
        self._v32_add_att(_v32_store(p))
    except Exception as e:
        msg_warning(self, 'Pièce jointe', 'Impossible de joindre le fichier :\n' + str(e))


def _v32_attach_menu(self):
    m = QMenu(self); m.setStyleSheet(_dialog_style() + 'QMenu{padding:6px;}QMenu::item{padding:8px 22px 8px 12px;}')
    a_img = m.addAction(_v24_icon('image', None, 16), 'Image…'); a_doc = m.addAction(_v24_icon('file', None, 16), 'Document ou fichier (PDF, Word, texte, code…)…'); m.addSeparator()
    a_cap = m.addAction(_v24_icon('chip', None, 16), 'Capture de mon organigramme'); a_code = m.addAction(_v24_icon('save', None, 16), 'Mon code Arduino actuel'); m.addSeparator()
    a_gen = m.addAction(_v24_icon('sparkle', None, 16), 'Générer une image avec l’IA…')
    ch = m.exec(self.attach_btn.mapToGlobal(QPoint(0, -m.sizeHint().height() - 4)))
    self._v32_menu_choice(ch, dict(img=a_img, doc=a_doc, cap=a_cap, code=a_code, gen=a_gen))


def _v32_menu_choice(self, ch, A):
    if ch is None: return
    if ch is A['img']:
        fs, _ = QFileDialog.getOpenFileNames(self, 'Joindre des images', '', 'Images (*.png *.jpg *.jpeg *.webp *.gif *.bmp)')
        for f in fs: self._v32_add_file(f)
    elif ch is A['doc']:
        fs, _ = QFileDialog.getOpenFileNames(self, 'Joindre des documents', '', 'Documents (*.pdf *.docx *.pptx *.xlsx *.txt *.md *.ino *.cpp *.c *.h *.py *.json *.csv *.html *.xml *.log);;Tous les fichiers (*)')
        for f in fs: self._v32_add_file(f)
    elif ch is A['cap']:
        try:
            pm = self.main.canvas.grab(); self._v32_add_att(_v32_store(pm, 'organigramme.png'))
        except Exception as e: msg_warning(self, 'Capture', str(e))
    elif ch is A['code']:
        try:
            _V32_ATT_DIR.mkdir(parents=True, exist_ok=True)
            tmp = Path(_tempfile_v192.gettempdir()) / 'programme.ino'; tmp.write_text(self.main.code.toPlainText(), encoding='utf-8'); self._v32_add_att(_v32_store(tmp, 'programme.ino'))
        except Exception as e: msg_warning(self, 'Code', str(e))
    elif ch is A['gen']:
        self.input.setPlainText('/image '); self.input.setFocus(); c = self.input.textCursor(); c.movePosition(QTextCursor.MoveOperation.End); self.input.setTextCursor(c)


AIPanel._v32_add_att = _v32_add_att; AIPanel._v32_remove_chip = _v32_remove_chip; AIPanel._v32_clear_chips = _v32_clear_chips
AIPanel._v32_add_file = _v32_add_file; AIPanel._v32_attach_menu = _v32_attach_menu; AIPanel._v32_menu_choice = _v32_menu_choice
_v32_sync_orig = AIPanel._sync_send_state


def _v32_sync(self):
    _v32_sync_orig(self)
    try:
        if getattr(self, '_v32_atts', None) and self.current and not self._request_busy: self.send_btn.setEnabled(True)
    except Exception: pass


AIPanel._sync_send_state = _v32_sync
_v32_send_orig = AIPanel.send


def _v32_send(self):
    if not self._request_busy and getattr(self, '_v32_atts', None) and not self.input.toPlainText().strip():
        self.input.setPlainText('Regarde la pièce jointe, décris-la et explique ce qui est utile pour mon projet.')
    return _v32_send_orig(self)


AIPanel.send = _v32_send
_v32_sp_orig = AIPanel.send_prompt


def _v32_send_prompt(self, text, display_user=True):
    if self._request_busy or not self.current or not (text or '').strip():
        return _v32_sp_orig(self, text, display_user)
    if getattr(self, '_v32_atts', None):
        self._v32_send_att = list(self._v32_atts); self._v32_clear_chips(); self._v32_att_pending = True
    elif display_user:
        self._v32_send_att = []
    return _v32_sp_orig(self, text, display_user)


AIPanel.send_prompt = _v32_send_prompt
_v32_app2 = AIPanel.append_message


def _v32_append2(self, role, text):
    if role == 'user' and not getattr(self, '_v32_att_pending', False):
        saved = self._v32_send_att; self._v32_send_att = []
        try: return _v32_app2(self, role, text)
        finally: self._v32_send_att = saved
    if role == 'user': self._v32_att_pending = False
    return _v32_app2(self, role, text)


AIPanel.append_message = _v32_append2


# ---------- appel au fournisseur : historique, images, documents, génération d'images ----------
_V32_IMG_RE = re.compile(r'^\s*(?:/image\b|(?:g[ée]n[èe]re|cr[ée]e|dessine|fais|fait|produis|r[ée]alise|cr[ée]er|g[ée]n[ée]rer|dessiner)(?:-moi|\s+moi)?\s+(?:une?|des|l[’\']?)\s*(?:nouvelle\s+)?(?:image|illustration|dessin|photo|logo|affiche|ic[ôo]ne|visuel|sch[ée]ma illustr[ée])s?\b)', re.I)


def _v32_is_image_request(text):
    t = re.sub(r'^(?:>.*\n)+\s*', '', text or '')
    return bool(_V32_IMG_RE.match(t))


def _v32_history(self, text, limit=14):
    try:
        s = self.current_session_obj(); msgs = [m for m in (s or {}).get('messages', []) if isinstance(m, dict)]
        if msgs and msgs[-1].get('role') == 'user': msgs = msgs[:-1]
        out = []
        for m in msgs[-limit:]:
            t = re.sub(r'\[UNO_ATTACH\]([^|\]]*)\|[^\]]*?\[/UNO_ATTACH\]', r'(pièce jointe : \1)', m.get('text', ''))
            t = re.sub(r'\[UNO_PROPOSAL\].*?\[/UNO_PROPOSAL\]', '(proposition de modification)', t, flags=re.S)
            if len(t) > 1800: t = t[:1800] + ' […]'
            out.append(('Utilisateur' if m.get('role') == 'user' else 'Assistant') + ' : ' + t)
        return ('Historique récent de cette discussion (pour garder le contexte) :\n' + '\n\n'.join(out) + '\n\n') if out else ''
    except Exception:
        return ''


def _v32_image_request_body(self, base, cfg, prompt, images):
    return None


def _v32_extract_answer_text(result):
    if result.get('output_text'): return result['output_text']
    parts = []
    for o in result.get('output', []) or []:
        for c in (o.get('content', []) if isinstance(o, dict) else []):
            if isinstance(c, dict) and c.get('text'): parts.append(c['text'])
    for step in result.get('steps', []) or []:
        for c in (step.get('content', []) if isinstance(step, dict) else []):
            if isinstance(c, dict) and c.get('text'): parts.append(c['text'])
    return '\n'.join(parts)


def _v32_call_provider(self, name, text):
    self._api_request_provider = name
    cfg = self.cfg_for(name); key = cfg.get('api_key', ''); model = cfg.get('model', '')
    if not key or not cfg.get('valid'): raise RuntimeError('Cette IA n’est pas configurée ou sa clé API n’est pas valide.')
    if _v32_is_image_request(text): return self._v32_generate_image(name, text)
    atts = list(getattr(self, '_v32_send_att', []) or []); images = []; doc_texts = []; pdfs = []
    for a in atts:
        k = a.get('kind') or _v32_kind_of(a['path'])
        if k == 'image':
            try:
                img = QImage(a['path'])
                if not img.isNull() and max(img.width(), img.height()) > 1600:
                    img = img.scaled(1600, 1600, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    ba = QByteArray(); buf = QBuffer(ba); buf.open(QIODevice.OpenModeFlag.WriteOnly); img.save(buf, 'PNG'); data = bytes(ba); mime = 'image/png'
                else:
                    data = Path(a['path']).read_bytes(); mime = _mt_v32.guess_type(a['path'])[0] or 'image/png'
                images.append((a['name'], mime, _b64_v32.b64encode(data).decode('ascii')))
            except Exception as e: doc_texts.append((a['name'], '(image illisible : %s)' % e))
        else:
            t = _v32_extract_text(a['path'], k)
            if t is None and k == 'pdf': pdfs.append((a['name'], _b64_v32.b64encode(Path(a['path']).read_bytes()).decode('ascii')))
            elif t is None: doc_texts.append((a['name'], '(contenu illisible)'))
            else: doc_texts.append((a['name'], t))
    prompt = self.build_context() + '\n\n' + self._v32_history(text) + 'Question de l’utilisateur :\n' + text
    for n, t in doc_texts: prompt += '\n\n--- Pièce jointe « %s » ---\n%s\n--- fin de « %s » ---' % (n, t, n)
    if images: prompt += '\n\n(%d image(s) jointe(s) : %s)' % (len(images), ', '.join(i[0] for i in images))
    endpoint = cfg.get('endpoint', ''); headers = {'Content-Type': 'application/json'}; base = self.provider_base(name) or name
    if base == 'OpenAI' or cfg.get('type') == 'openai_compatible':
        headers['Authorization'] = 'Bearer ' + key
        if images:
            content = [{'type': 'input_text', 'text': prompt}] + [{'type': 'input_image', 'image_url': 'data:%s;base64,%s' % (mi, d)} for _, mi, d in images]
            body = {'model': model, 'input': [{'role': 'user', 'content': content}]}
        else: body = {'model': model, 'input': prompt}
        r = self.http_json(endpoint, headers, body); return _v32_extract_answer_text(r) or json.dumps(r, ensure_ascii=False)
    if base == 'Gemini':
        if images:
            body = {'model': model, 'input': [{'type': 'text', 'text': prompt}] + [{'type': 'image', 'data': d, 'mime_type': mi} for _, mi, d in images], 'store': False}
        else: body = {'model': model, 'input': prompt, 'store': False}
        r = self.http_json(endpoint, {'Content-Type': 'application/json', 'x-goog-api-key': key}, body); return _v32_extract_answer_text(r) or json.dumps(r, ensure_ascii=False)
    if base == 'Claude':
        headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'})
        content = [{'type': 'image', 'source': {'type': 'base64', 'media_type': mi, 'data': d}} for _, mi, d in images]
        content += [{'type': 'document', 'source': {'type': 'base64', 'media_type': 'application/pdf', 'data': d}} for _, d in pdfs]
        content.append({'type': 'text', 'text': prompt})
        r = self.http_json(endpoint, headers, {'model': model, 'max_tokens': 4096, 'messages': [{'role': 'user', 'content': content if len(content) > 1 else prompt}]})
        return '\n'.join(x.get('text', '') for x in r.get('content', []) if isinstance(x, dict))
    if base == 'Mistral AI':
        headers['Authorization'] = 'Bearer ' + key
        content = [{'type': 'text', 'text': prompt}] + [{'type': 'image_url', 'image_url': 'data:%s;base64,%s' % (mi, d)} for _, mi, d in images]
        r = self.http_json(endpoint, headers, {'model': model, 'messages': [{'role': 'user', 'content': content if images else prompt}]})
        return r.get('choices', [{}])[0].get('message', {}).get('content', '')
    raise RuntimeError('Fournisseur IA inconnu.')


def _v32_image_profile(self, name):
    """Profil capable de générer des images : le profil actuel s'il est OpenAI/Gemini, sinon un autre profil valide."""
    order = [name] + [n for n in self.all_names() if n != name]
    for n in order:
        try:
            c = self.cfg_for(n); b = self.provider_base(n) or n
            if c.get('api_key') and c.get('valid') and (b in ('OpenAI', 'Gemini')): return n, b, c
        except Exception: pass
    return None, None, None


def _v32_generate_image(self, name, text):
    prompt = re.sub(r'^(?:>.*\n)+\s*', '', text or '').strip(); prompt = re.sub(r'^/image\b\s*', '', prompt, flags=re.I).strip() or text
    n, base, cfg = self._v32_image_profile(name)
    if not n:
        raise RuntimeError('Aucune IA configurée ne sait générer d’images. Ajoutez un profil OpenAI ou Gemini avec une clé valide (Claude et Mistral ne génèrent pas d’images).')
    self._api_request_provider = n; key = cfg['api_key']; data = None
    if base == 'OpenAI':
        r = self.http_json('https://api.openai.com/v1/images/generations', {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key}, {'model': 'gpt-image-1', 'prompt': prompt, 'size': '1024x1024', 'n': 1})
        it = (r.get('data') or [{}])[0]
        if it.get('b64_json'): data = _b64_v32.b64decode(it['b64_json'])
        elif it.get('url'):
            with urllib.request.urlopen(it['url'], timeout=60) as rr: data = rr.read()
    else:
        last = None
        for mdl, extra in (('gemini-2.5-flash-image', {}), ('gemini-2.0-flash-preview-image-generation', {'generationConfig': {'responseModalities': ['TEXT', 'IMAGE']}})):
            try:
                body = {'contents': [{'parts': [{'text': prompt}]}]}; body.update(extra)
                r = self.http_json('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent' % mdl, {'Content-Type': 'application/json', 'x-goog-api-key': key}, body)
                for c in r.get('candidates', []):
                    for p in c.get('content', {}).get('parts', []):
                        d = p.get('inlineData') or p.get('inline_data')
                        if d and d.get('data'): data = _b64_v32.b64decode(d['data']); break
                    if data: break
                if data: break
            except AIAPIError as e: last = e
        if not data and last: raise last
    if not data: raise RuntimeError('Le fournisseur n’a renvoyé aucune image.')
    _V32_IMG_DIR.mkdir(parents=True, exist_ok=True)
    f = _V32_IMG_DIR / ('image_%s.png' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')); f.write_bytes(data)
    who = '' if n == name else '\n\n*(Générée avec le profil « %s », car le profil actuel ne crée pas d’images.)*' % self.display_name(n)
    return 'Voici l’image générée à partir de votre demande :\n\n> %s\n\n[UNO_ATTACH]%s|%s|image[/UNO_ATTACH]%s' % (prompt[:300], f.name, f, who)


AIPanel._v32_history = _v32_history; AIPanel._v32_image_profile = _v32_image_profile; AIPanel._v32_generate_image = _v32_generate_image
AIPanel.call_provider = _v32_call_provider


# ======================================================================
# V32 — Partie 3 : microphone (enregistrement Qt + transcription, repli Windows)
# ======================================================================
import wave as _wave_v32, array as _array_v32
try:
    from PySide6.QtMultimedia import QAudioSource, QAudioFormat, QMediaDevices
    _V32_HAS_AUDIO = True
except Exception:
    _V32_HAS_AUDIO = False


class _V32Bridge(QObject):
    done = Signal(str, str)      # texte, erreur
    status = Signal(str)


class _V32Recorder(QObject):
    """Enregistre le micro en WAV 16 bits mono ; arrêt automatique après la parole (silence) ou si rien n'est entendu."""
    level = Signal(float)
    finished = Signal(str, str)  # chemin WAV ou '', raison : manual|silence|nospeech|max|error:...
    SILENCE_AFTER_SPEECH = 1.8
    NO_SPEECH_TIMEOUT = 15.0
    MAX_SECONDS = 90.0

    def __init__(self, parent=None, device_name=''):
        super().__init__(parent); self.device_name = device_name or ''; self.src = None; self.io = None; self.samples = _array_v32.array('h'); self.rate = 16000
        self.fmt = None; self.t = 0.0; self.noise = None; self.speech = False; self.last_voice = 0.0; self.peak = 0.0; self.active = False; self._ncal = 0; self._pending = b''

    def device(self):
        devs = QMediaDevices.audioInputs()
        for d in devs:
            if self.device_name and d.description() == self.device_name: return d
        return QMediaDevices.defaultAudioInput() if devs else None

    def start(self):
        if not _V32_HAS_AUDIO: self.finished.emit('', 'error:QtMultimedia indisponible'); return False
        d = self.device()
        if d is None or d.isNull(): self.finished.emit('', 'error:Aucun microphone détecté sur cet ordinateur.'); return False
        f = QAudioFormat(); f.setSampleRate(16000); f.setChannelCount(1); f.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not d.isFormatSupported(f): f = d.preferredFormat()
        self.fmt = f; self.rate = f.sampleRate() or 16000
        self.src = QAudioSource(d, f, self); self.io = self.src.start()
        if self.io is None: self.finished.emit('', 'error:Impossible d’ouvrir le microphone (autorisation Windows ?).'); return False
        self.io.readyRead.connect(self._on_ready); self.active = True; self._timer = QTimer(self); self._timer.setInterval(120); self._timer.timeout.connect(self._on_ready); self._timer.start()
        return True

    def _on_ready(self):
        if not self.active or self.io is None: return
        try: data = bytes(self.io.readAll())
        except Exception: data = b''
        if data: self.feed_bytes(data)

    def _convert(self, data):
        f = self.fmt; ch = max(1, f.channelCount() if f else 1); sf = f.sampleFormat() if f else None
        data = self._pending + data
        if sf == QAudioFormat.SampleFormat.Float: sz = 4; a = _array_v32.array('f')
        elif sf == QAudioFormat.SampleFormat.Int32: sz = 4; a = _array_v32.array('i')
        elif sf == QAudioFormat.SampleFormat.UInt8: sz = 1; a = None
        else: sz = 2; a = _array_v32.array('h')
        frame = sz * ch; n = (len(data) // frame) * frame; self._pending = data[n:]; data = data[:n]
        if sz == 1: raw = [((b - 128) << 8) for b in data]
        else:
            a.frombytes(data)
            if sf == QAudioFormat.SampleFormat.Float: raw = [max(-32768, min(32767, int(x * 32767))) for x in a]
            elif sf == QAudioFormat.SampleFormat.Int32: raw = [x >> 16 for x in a]
            else: raw = list(a)
        if ch > 1: raw = [sum(raw[i:i + ch]) // ch for i in range(0, len(raw), ch)]
        return raw

    def feed_bytes(self, data):
        raw = self._convert(data)
        if not raw: return
        self.samples.extend(raw)
        dt = len(raw) / float(self.rate); self.t += dt
        rms = (sum(x * x for x in raw) / len(raw)) ** 0.5 / 32768.0
        self.peak = max(self.peak, rms); self.level.emit(min(1.0, rms * 6))
        self.noise = rms if self.noise is None else min(self.noise, rms)
        thr = min(0.05, max(0.012, (self.noise or 0) * 3.0))
        if rms > thr:
            self.speech = True; self.last_voice = self.t
        if self.t > self.MAX_SECONDS: self.stop('max')
        elif self.speech and self.t - self.last_voice > self.SILENCE_AFTER_SPEECH: self.stop('silence')
        elif not self.speech and self.t > self.NO_SPEECH_TIMEOUT: self.stop('nospeech')

    def stop(self, reason='manual'):
        if not self.active: return
        self.active = False
        try: self._timer.stop()
        except Exception: pass
        try:
            self._on_ready_last = None
            if self.io is not None:
                try: data = bytes(self.io.readAll())
                except Exception: data = b''
                if data: self.samples.extend(self._convert(data))
            if self.src is not None: self.src.stop()
        except Exception: pass
        path = ''
        try:
            if len(self.samples) > self.rate * 0.3:
                d = Path(_tempfile_v192.mkdtemp(prefix='uno_v32_')); path = str(d / 'dictee.wav')
                with _wave_v32.open(path, 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(self.rate); w.writeframes(self.samples.tobytes())
        except Exception as e:
            self.finished.emit('', 'error:' + str(e)); return
        self.finished.emit(path, reason)


def _v32_multipart(fields, file_field, filename, content, mime):
    bd = '----uno%d' % int(time.time() * 1000); out = b''
    for k, v in fields.items(): out += ('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (bd, k, v)).encode('utf-8')
    out += ('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (bd, file_field, filename, mime)).encode('utf-8') + content + b'\r\n'
    out += ('--%s--\r\n' % bd).encode('utf-8')
    return out, 'multipart/form-data; boundary=' + bd


def _v32_http_raw(url, headers, body, timeout=90):
    req = urllib.request.Request(url, data=body, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        raise RuntimeError('HTTP %s : %s' % (e.code, e.read().decode('utf-8', errors='replace')[:300]))


def _v32_win_script():
    return r'''
Add-Type -AssemblyName System.Speech
try {
  $ri = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | Where-Object { $_.Culture.Name -like 'fr*' } | Select-Object -First 1
  if ($ri -eq $null) { Write-Output '__UNO_NO_FR__'; exit 0 }
  $rec = New-Object System.Speech.Recognition.SpeechRecognitionEngine($ri)
  $rec.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
  $rec.SetInputToWaveFile($args[0])
  while ($true) { $r = $rec.Recognize(); if ($r -eq $null) { break }; Write-Output ('__UNO_TEXT__' + $r.Text) }
} catch { Write-Output ('__UNO_ERR__' + $_.Exception.Message) }
'''


def _v32_transcribe(panel, wav_path):
    """Renvoie (texte, erreur). Fournisseur IA configuré en priorité (précis), sinon reconnaissance Windows sur le fichier enregistré."""
    audio = Path(wav_path).read_bytes(); errs = []
    order = [panel.current] + [n for n in panel.all_names() if n != panel.current]
    for n in order:
        try:
            c = panel.cfg_for(n); b = panel.provider_base(n) or n
            if not (c.get('api_key') and c.get('valid')): continue
            if b == 'OpenAI' and not c.get('type') == 'openai_compatible_custom':
                for mdl in ('gpt-4o-mini-transcribe', 'whisper-1'):
                    try:
                        body, ct = _v32_multipart({'model': mdl, 'language': 'fr', 'response_format': 'json'}, 'file', 'dictee.wav', audio, 'audio/wav')
                        r = _v32_http_raw('https://api.openai.com/v1/audio/transcriptions', {'Authorization': 'Bearer ' + c['api_key'], 'Content-Type': ct}, body)
                        if (r.get('text') or '').strip(): return r['text'].strip(), ''
                        return '', ''
                    except Exception as e: errs.append('OpenAI/%s : %s' % (mdl, e))
            elif b == 'Gemini':
                for mdl in ('gemini-2.5-flash', 'gemini-2.0-flash'):
                    try:
                        body = json.dumps({'contents': [{'parts': [{'text': 'Transcris fidèlement cet enregistrement audio en français. Réponds uniquement avec le texte dit, sans commentaire. S’il n’y a aucune parole, réponds exactement : [vide]'},
                                                                   {'inline_data': {'mime_type': 'audio/wav', 'data': _b64_v32.b64encode(audio).decode('ascii')}}]}]}).encode('utf-8')
                        r = _v32_http_raw('https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent' % mdl, {'x-goog-api-key': c['api_key'], 'Content-Type': 'application/json'}, body)
                        t = ''.join(p.get('text', '') for cd in r.get('candidates', []) for p in cd.get('content', {}).get('parts', [])).strip()
                        return ('' if t.lower().strip('[] .') == 'vide' else t), ''
                    except Exception as e: errs.append('Gemini/%s : %s' % (mdl, e))
        except Exception as e: errs.append(str(e))
    if _os_v19.name == 'nt':
        try:
            sp = Path(wav_path).with_name('rec.ps1'); sp.write_text(_v32_win_script(), encoding='utf-8-sig')
            r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(sp), str(wav_path)], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            out = r.stdout or ''
            if '__UNO_NO_FR__' in out: return '', 'La reconnaissance vocale française de Windows n’est pas installée (Paramètres Windows → Heure et langue → Voix), et aucune IA OpenAI/Gemini n’est configurée pour transcrire.'
            m = re.search(r'__UNO_ERR__(.*)', out)
            if m: return '', 'Erreur de reconnaissance Windows : ' + m.group(1).strip()
            return ' '.join(x[len('__UNO_TEXT__'):].strip() for x in out.splitlines() if x.startswith('__UNO_TEXT__')).strip(), ''
        except Exception as e: errs.append('Windows : %s' % e)
    return '', 'Transcription impossible.' + (' Détails : ' + ' | '.join(errs[-2:]) if errs else ' Configurez une IA OpenAI ou Gemini, ou utilisez Windows avec le français installé.')


_V32_MIC_ON = 'QPushButton{background:#dc2626;border:0;border-radius:17px;}'


def _v32_toggle_voice(self):
    if not getattr(self.main, '_v18_prefs', {}).get('voice_input', True):
        _v19_info(self, 'Entrée vocale', 'L’entrée vocale est désactivée dans Paramètres → Voix.'); return
    if not self.current:
        msg_information(self, 'Entrée vocale', 'Configurez puis validez au moins une IA avant d’utiliser le microphone.'); return
    if not self.assistant_settings_for(self.current).get('voice_input', True):
        _v19_info(self, 'Entrée vocale', 'La saisie vocale est désactivée pour ce profil.'); return
    if getattr(self, '_v32_transcribing', False): return
    rec = getattr(self, '_v32_rec', None)
    if rec is not None and rec.active:
        rec.stop('manual'); return
    self._v32_start_recording()


def _v32_start_recording(self):
    if not hasattr(self, '_v32_bridge'):
        self._v32_bridge = _V32Bridge(self); self._v32_bridge.done.connect(self._v32_voice_done)
        self._v32_mic_label = QLabel(''); self._v32_mic_label.setWordWrap(True); self._v32_mic_label.setMinimumWidth(0); self._v32_mic_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum); self._v32_mic_label.setStyleSheet('QLabel{color:#fecaca;background:#3b1219;border:1px solid #7f1d1d;border-radius:8px;padding:6px 10px;}'); self._v32_mic_label.hide()
        (getattr(self, '_v33_wrap_lay', None) or self.chat_page.layout()).insertWidget(0, self._v32_mic_label)
    name = (getattr(self.main, '_v18_prefs', {}) or {}).get('mic_device', '')
    rec = _V32Recorder(self, name); self._v32_rec = rec; rec.level.connect(self._v32_on_level); rec.finished.connect(self._v32_on_finished)
    self._v32_levels = []
    if rec.start():
        self._v32_saved_style = self.mic_btn.styleSheet(); self.mic_btn.setStyleSheet(_V32_MIC_ON); self.mic_btn.setToolTip('Cliquer pour terminer l’enregistrement')
        self._v32_mic_label.setText('●  Écoute… parlez maintenant'); self._v32_mic_label.show()


def _v32_on_level(self, lv):
    self._v32_levels.append(lv)
    rec = self._v32_rec; bars = int(round(min(1.0, lv) * 12))
    self._v32_mic_label.setText('●  %s   %s   (%ds)' % ('Parole détectée' if rec.speech else 'Écoute… parlez maintenant', '▮' * bars + '▯' * (12 - bars), int(rec.t)))


def _v32_on_finished(self, path, reason):
    rec = getattr(self, '_v32_rec', None)
    try: self.mic_btn.setStyleSheet(getattr(self, '_v32_saved_style', '')); self.mic_btn.setToolTip('Parler au microphone')
    except Exception: pass
    def err(t):
        self._v32_mic_label.setText(t); self._v32_mic_label.show(); QTimer.singleShot(9000, lambda: self._v32_mic_label.hide())
    if reason.startswith('error:'):
        err('Microphone : ' + reason[6:]); return
    if not path:
        err('Enregistrement trop court. Cliquez sur le micro puis parlez.'); return
    peak = getattr(rec, 'peak', 0) if rec else 0
    if peak < 0.004:
        err('Aucun son reçu du microphone. Vérifiez : Windows → Paramètres → Confidentialité → Microphone (autoriser les applications de bureau), le volume d’entrée et le micro choisi dans UNO Studio → Paramètres → Voix.')
        shutil.rmtree(Path(path).parent, ignore_errors=True); return
    self._v32_transcribing = True; self._v32_mic_label.setText('Transcription en cours…'); self._v32_mic_label.show()
    def work():
        try: t, e = _v32_transcribe(self, path)
        except Exception as ex: t, e = '', str(ex)
        shutil.rmtree(Path(path).parent, ignore_errors=True)
        self._v32_bridge.done.emit(t, e)
    threading.Thread(target=work, daemon=True).start()


def _v32_voice_done(self, text, error):
    self._v32_transcribing = False
    if error:
        self._v32_mic_label.setText(error); self._v32_mic_label.show(); QTimer.singleShot(12000, lambda: self._v32_mic_label.hide()); return
    if not text.strip():
        self._v32_mic_label.setText('Je n’ai compris aucune parole. Parlez plus près du micro, puis réessayez.'); self._v32_mic_label.show(); QTimer.singleShot(7000, lambda: self._v32_mic_label.hide()); return
    self._v32_mic_label.hide()
    self.input.setPlainText(text.strip()); self._sync_send_state()
    if (getattr(self.main, '_v18_prefs', {}) or {}).get('mic_autosend', True): self.send_prompt(text.strip(), True)
    else: self.input.setFocus()


AIPanel.toggle_voice_input = _v32_toggle_voice
AIPanel._v32_start_recording = _v32_start_recording; AIPanel._v32_on_level = _v32_on_level; AIPanel._v32_on_finished = _v32_on_finished; AIPanel._v32_voice_done = _v32_voice_done
_v32_build2 = SettingsDialog._build


def _v32_build_voice(self):
    _v32_build2(self)
    try:
        idx = next(i for i in range(self.nav.count()) if 'Voix' in self.nav.item(i).text()); lay = self.pages.widget(idx).layout()
        self._v32_mic_combo = QComboBox(); self._v32_mic_combo.addItem('Microphone par défaut du système', '')
        if _V32_HAS_AUDIO:
            for d in QMediaDevices.audioInputs(): self._v32_mic_combo.addItem(d.description(), d.description())
        cur = self.parent_main._v18_prefs.get('mic_device', ''); i = self._v32_mic_combo.findData(cur); self._v32_mic_combo.setCurrentIndex(max(0, i))
        row = QHBoxLayout(); row.addWidget(QLabel('Microphone utilisé'), 1); row.addWidget(self._v32_mic_combo); lay.insertLayout(max(0, lay.count() - 2), row)
    except Exception as e: _v21_log('Choix du micro V32 : ' + repr(e))


SettingsDialog._build = _v32_build_voice
_v32_save2 = SettingsDialog._save


def _v32_save_mic(self, *a, **k):
    try:
        if getattr(self, '_v32_mic_combo', None) is not None: self.parent_main._v18_prefs['mic_device'] = self._v32_mic_combo.currentData() or ''
    except Exception: pass
    return _v32_save2(self, *a, **k)


SettingsDialog._save = _v32_save_mic



# ======================================================================
# V33 — molette, tableaux défilants, barre de saisie, thème global, paramètres, minuteur, images
# ======================================================================
_V33_NOWRAP = [False]


def _v33_split_tables(md):
    lines = (md or '').split('\n'); out = []; buf = []; i = 0
    sep = re.compile(r'^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$')
    while i < len(lines):
        if '|' in lines[i] and i + 1 < len(lines) and '|' in lines[i + 1] and sep.match(lines[i + 1]):
            j = i + 2
            while j < len(lines) and '|' in lines[j] and lines[j].strip(): j += 1
            if buf and ''.join(buf).strip(): out.append(('md', '\n'.join(buf)))
            buf = []; out.append(('table', '\n'.join(lines[i:j]))); i = j
        else:
            buf.append(lines[i]); i += 1
    if buf and ''.join(buf).strip(): out.append(('md', '\n'.join(buf)))
    return out or [('md', md)]


class _V33TableText(AIMessageText):
    """Tableau Markdown : garde sa largeur naturelle et défile horizontalement s'il est trop large."""
    def render_content(self):
        _V33_NOWRAP[0] = True
        try: AIMessageText.render_content(self)
        finally: _V33_NOWRAP[0] = False
        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    def fit(self, width):
        width = max(120, int(width)); doc = self.document(); doc.setTextWidth(-1)
        ideal = int(doc.idealWidth()) + 4; h = int(doc.documentLayout().documentSize().height()) + 4
        self.setFixedWidth(min(width, max(160, ideal)))
        need = ideal > width
        self.setFixedHeight(h + (16 if need else 0))
    def wheelEvent(self, e):
        bar = self.horizontalScrollBar()
        if bar.isVisible() and bar.maximum() > 0 and (e.modifiers() & Qt.KeyboardModifier.ShiftModifier or abs(e.angleDelta().x()) > abs(e.angleDelta().y())):
            bar.setValue(bar.value() - (e.angleDelta().x() or e.angleDelta().y())); e.accept()
        else: e.ignore()


# ---------- Molette = zoom ; clic gauche/droit maintenu + molette = déplacement ----------
def _v33_wheel(self, e):
    self._v291_auto = False
    dy = e.angleDelta().y() or e.angleDelta().x()
    if not dy: e.ignore(); return
    b = e.buttons()
    if b & Qt.MouseButton.LeftButton:
        bar = self.verticalScrollBar(); bar.setValue(bar.value() - int(dy * 0.9))
    elif b & Qt.MouseButton.RightButton:
        bar = self.horizontalScrollBar(); bar.setValue(bar.value() - int(dy * 0.9))
    else:
        f = 1.15 if dy > 0 else 1 / 1.15; cur = self.transform().m11()
        if not (0.12 <= cur * f <= 4.0): e.accept(); return
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse); self.scale(f, f)
    e.accept(); self.viewport().update()


Canvas.wheelEvent = _v33_wheel


# ---------- Thème global : infobulles, menus, boîtes de message ----------
def _v33_global_css(light):
    panel, border, text, muted = ('#ffffff', '#cbd5e1', '#111827', '#475569') if light else ('#0f1a2e', '#2b3a52', '#e5e7eb', '#94a3b8')
    return ('/*V33*/QToolTip{background:%(p)s;color:%(t)s;border:1px solid %(b)s;border-radius:6px;padding:6px 9px;font-size:9pt;}'
            'QMenu{background:%(p)s;color:%(t)s;border:1px solid %(b)s;padding:6px;}'
            'QMenu::item{padding:7px 26px 7px 12px;border-radius:6px;}QMenu::item:selected{background:#1d4ed8;color:#ffffff;}'
            'QMenu::item:disabled{color:%(m)s;}QMenu::separator{height:1px;background:%(b)s;margin:5px 8px;}QMenu::icon{padding-left:6px;}'
            'QMessageBox{background:%(p)s;}QMessageBox QLabel{color:%(t)s;background:transparent;}/*V33end*/') % {'p': panel, 'b': border, 't': text, 'm': muted}


def _v33_apply_app_style(main=None):
    try:
        app = QApplication.instance(); light = False
        try: light = bool(_v211_exec_light(main)) if main is not None else False
        except Exception: pass
        css = _v33_global_css(light); cur = app.styleSheet() or ''
        cur = re.sub(r'/\*V33\*/.*?/\*V33end\*/', '', cur, flags=re.S)
        if css not in cur: app.setStyleSheet(cur + css)
    except Exception as e:
        _v21_log('Thème global V33 : ' + repr(e))


# ---------- Barre de saisie façon chat moderne ----------
class _V33FocusFilter(QObject):
    def __init__(self, panel):
        super().__init__(panel); self.panel = panel
    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.FocusIn, QEvent.Type.FocusOut):
            box = getattr(self.panel, '_v33_box', None)
            if box is not None:
                box.setProperty('focus', ev.type() == QEvent.Type.FocusIn); box.style().unpolish(box); box.style().polish(box)
        return False


def _v33_build_input(self):
    if getattr(self, '_v33_box', None) is not None: return
    cp = self.chat_page.layout(); input_row = None; idx = -1
    for i in range(cp.count()):
        lo = cp.itemAt(i).layout()
        if lo is not None and lo.indexOf(self.input) >= 0: input_row = lo; idx = i; break
    if input_row is None: return
    act = self.mic_btn.parentWidget()
    wrap = QWidget(); wl = QVBoxLayout(wrap); wl.setContentsMargins(0, 0, 0, 0); wl.setSpacing(4); self._v33_wrap_lay = wl
    box = QFrame(); box.setObjectName('V33Box'); v = QVBoxLayout(box); v.setContentsMargins(14, 10, 10, 8); v.setSpacing(2)
    for w in (self.attach_btn, self.input, act):
        try: input_row.removeWidget(w)
        except Exception: pass
    chips = getattr(self, '_v32_chip_scroll', None)
    if chips is not None: cp.removeWidget(chips); v.addWidget(chips)
    v.addWidget(self.input)
    bar = QHBoxLayout(); bar.setSpacing(4); bar.setContentsMargins(0, 0, 0, 0)
    bar.addWidget(self.attach_btn); bar.addStretch()
    self.mic_btn.setParent(box); self.send_btn.setParent(box); bar.addWidget(self.mic_btn); bar.addWidget(self.send_btn); v.addLayout(bar)
    act.hide(); self._v33_act_old = act; act.setParent(self)
    wl.addWidget(box)
    foot = QHBoxLayout(); foot.setContentsMargins(8, 0, 8, 0)
    self._v33_note = QLabel('L’IA peut se tromper.'); self._v33_model = QLabel('')
    self._v33_note.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum); self._v33_note.setMinimumWidth(0); self._v33_model.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
    foot.addWidget(self._v33_note, 1); foot.addWidget(self._v33_model, 0, Qt.AlignmentFlag.AlignRight); wl.addLayout(foot)
    cp.insertWidget(idx, wrap); 
    for i in range(cp.count()):
        if cp.itemAt(i).layout() is input_row: cp.takeAt(i); break
    self._v33_box = box; self._v33_filter = _V33FocusFilter(self); self.input.installEventFilter(self._v33_filter)
    self.input.setPlaceholderText('Écrire un message à l’IA…')
    self.input._min_height = 58; self.input._max_height = 190; self.input.setMinimumHeight(58); self.input.setMaximumHeight(190)
    try: self.input.update_height()
    except Exception: pass
    _v33_style_input(self)


def _v33_style_input(self):
    try:
        light = False
        try: light = bool(_v211_exec_light(self.main))
        except Exception: pass
        panel, border, text, muted = ('#ffffff', '#cbd5e1', '#111827', '#64748b') if light else ('#0f1a2e', '#2b3a52', '#e5e7eb', '#94a3b8')
        box = getattr(self, '_v33_box', None)
        if box is None: return
        box.setStyleSheet('QFrame#V33Box{background:%s;border:1px solid %s;border-radius:20px;}QFrame#V33Box[focus="true"]{border:1px solid #3b82f6;}' % (panel, border))
        self.input.setPlaceholderText('Écrire un message à l’IA…')
        self.input.setStyleSheet('QPlainTextEdit{background:transparent;color:%s;border:0;padding:2px 2px;font-size:10.5pt;selection-background-color:#2563eb;}' % text)
        flat = 'QPushButton{background:transparent;border:0;border-radius:17px;padding:0;}QPushButton:hover{background:rgba(148,163,184,.20);}QPushButton:checked{background:rgba(37,99,235,.35);}'
        self.attach_btn.setFixedSize(34, 34); self.attach_btn.setIcon(_v24_icon('plus', muted, 22)); self.attach_btn.setIconSize(QSize(22, 22)); self.attach_btn.setStyleSheet(flat)
        if not getattr(self, '_v32_rec', None) or not self._v32_rec.active:
            self.mic_btn.setStyleSheet(flat)
        self.mic_btn.setFixedSize(34, 34); self.mic_btn.setIcon(make_ai_icon('mic', muted)); self.mic_btn.setIconSize(QSize(19, 19)); self.mic_btn.setToolTip('Parler au microphone')
        self.send_btn.setFixedSize(36, 36); self.send_btn.setToolTip('Envoyer le message (Entrée)')
        self.send_btn.setStyleSheet('QPushButton{background:#2563eb;border:0;border-radius:18px;padding:0;}QPushButton:hover{background:#1d4ed8;}QPushButton:disabled{background:%s;}' % ('#e2e8f0' if light else '#1b2a42'))
        if not getattr(self, '_v25_send_animating', False) and not getattr(self, '_request_busy', False):
            self.send_btn.setText(''); self.send_btn.setIcon(_v24_icon('send', '#ffffff' if self.send_btn.isEnabled() else muted, 18)); self.send_btn.setIconSize(QSize(18, 18))
        small = 'QLabel{color:%s;font-size:8pt;background:transparent;}' % muted
        self._v33_note.setStyleSheet(small); self._v33_model.setStyleSheet(small.replace('8pt;', '8pt;font-weight:600;'))
        self._v33_update_footer()
    except Exception as e:
        _v21_log('Barre de saisie V33 : ' + repr(e))


def _v33_update_footer(self):
    try:
        if not self.current: self._v33_model.setText(''); return
        mdl = (self.cfg_for(self.current) or {}).get('model', '')
        t = self.display_name(self.current) + ((' · ' + mdl) if mdl else '')
        if self._v33_model.text() != t: self._v33_model.setText(t)
    except Exception: pass


AIPanel._v33_update_footer = _v33_update_footer
_aipanel_style_input_v25 = _v33_style_input
AIPanel._v21_sync_input_height = lambda self: None
_v33_init_prev = AIPanel.__init__


def _v33_panel_init(self, main):
    _v33_init_prev(self, main)
    try:
        _v33_build_input(self)
        QTimer.singleShot(0, lambda: _v33_apply_app_style(main))
    except Exception as e:
        _v21_log('Init V33 : ' + repr(e))


AIPanel.__init__ = _v33_panel_init
_v33_sync_prev = AIPanel._sync_send_state


def _v33_sync(self):
    _v33_sync_prev(self)
    try:
        if getattr(self, '_v33_box', None) is not None:
            _v33_style_input(self)
    except Exception: pass


AIPanel._sync_send_state = _v33_sync


# ---------- Renommer une discussion ----------
def _v33_rename_sid(self, sid):
    s = next((x for x in self.conversation_bucket() if x.get('id') == sid), None)
    if s is None: return
    new, ok = _text_input(self, 'Renommer la discussion', 'Nouveau nom :', str(s.get('title') or ''))
    new = (new or '').strip()
    if not ok or not new: return
    s['title'] = new[:80]; self.save_ai_data(); self._v291_sig = None
    try: self._v291_refresh_tabs(True)
    except Exception: pass


AIPanel._v33_rename_sid = _v33_rename_sid


# ---------- Images : requête longue, modèles de secours, détection élargie ----------
_V32_IMG_RE = re.compile(r'^\s*/image\b', re.I)
_V33_IMG_LOOSE = re.compile(r'\b(g[ée]n[èe]re\w*|g[ée]n[ée]r\w*|cr[ée]e\w*|cr[ée]\w*|dessin\w*|fais|fait|produi\w*|r[ée]alis\w*|imagine\w*|illustre\w*)\b[^.\n?!]{0,45}\b(image|illustration|dessin|photo|affiche|visuel|logo|ic[ôo]ne)s?\b', re.I)


def _v32_is_image_request(text):
    t = re.sub(r'^(?:>.*\n)+\s*', '', text or '').strip().split('\n')[0][:200]
    if _V32_IMG_RE.match(t): return True
    if re.search(r'\b(code|bloc|programme|arduino|fichier|capture)\b', t, re.I) and not re.search(r'\b(image|photo|illustration|dessin)\b', t, re.I): return False
    return bool(_V33_IMG_LOOSE.search(t)) and not re.search(r'\b(explique|analyse|d[ée]cris|d[ée]crire|regarde)\b', t, re.I)


def _v33_post(self, provider, url, headers, data, timeout=200):
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', errors='replace'); code, msg, _ = _json_error_details(body); kind, retryable = _classify_api_error(e.code, code, msg)
        ra = e.headers.get('Retry-After') if e.headers else None
        raise AIAPIError(provider, e.code, code, msg, body, retryable, kind, ra)
    except urllib.error.URLError as e:
        raise AIAPIError(provider, None, 'network', str(e.reason), '', True, 'network', None)
    except Exception as e:
        raise AIAPIError(provider, None, 'timeout', str(e), '', True, 'network', None)


def _v32_generate_image(self, name, text):
    prompt = re.sub(r'^(?:>.*\n)+\s*', '', text or '').strip(); prompt = re.sub(r'^/image\b\s*', '', prompt, flags=re.I).strip() or text
    n, base, cfg = self._v32_image_profile(name)
    if not n:
        raise RuntimeError('Aucune IA configurée ne sait générer d’images. Ajoutez un profil OpenAI ou Gemini avec une clé valide (Claude et Mistral ne génèrent pas d’images).')
    self._api_request_provider = n; key = cfg['api_key']; data = None; last = None; pname = base
    if base == 'OpenAI':
        for mdl in ('gpt-image-1', 'dall-e-3', 'dall-e-2'):
            body = {'model': mdl, 'prompt': prompt, 'size': '1024x1024', 'n': 1}
            if mdl.startswith('dall-e'): body['response_format'] = 'b64_json'
            try:
                r = self._v33_post(pname, 'https://api.openai.com/v1/images/generations', {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key}, body)
                it = (r.get('data') or [{}])[0]
                if it.get('b64_json'): data = _b64_v32.b64decode(it['b64_json'])
                elif it.get('url'):
                    with urllib.request.urlopen(it['url'], timeout=90) as rr: data = rr.read()
                if data: break
            except AIAPIError as e:
                last = e
                if e.kind in ('auth', 'rate_limit', 'network'): break
    else:
        hdr = {'Content-Type': 'application/json', 'x-goog-api-key': key}
        for mdl, extra in (('gemini-2.5-flash-image', {}), ('gemini-2.5-flash-image-preview', {}), ('gemini-2.0-flash-preview-image-generation', {'generationConfig': {'responseModalities': ['TEXT', 'IMAGE']}})):
            try:
                bd = {'contents': [{'parts': [{'text': prompt}]}]}; bd.update(extra)
                r = self._v33_post(pname, 'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent' % mdl, hdr, bd)
                for c in r.get('candidates', []):
                    for p in c.get('content', {}).get('parts', []):
                        d = p.get('inlineData') or p.get('inline_data')
                        if d and d.get('data'): data = _b64_v32.b64decode(d['data']); break
                    if data: break
                if data: break
            except AIAPIError as e:
                last = e
                if e.kind in ('auth', 'rate_limit', 'network'): break
        if not data and (last is None or last.kind not in ('auth', 'rate_limit', 'network')):
            try:
                r = self._v33_post(pname, 'https://generativelanguage.googleapis.com/v1beta/models/imagen-4.0-generate-001:predict', hdr, {'instances': [{'prompt': prompt}], 'parameters': {'sampleCount': 1}})
                pr = (r.get('predictions') or [{}])[0]
                if pr.get('bytesBase64Encoded'): data = _b64_v32.b64decode(pr['bytesBase64Encoded'])
            except AIAPIError as e: last = last or e
    if not data:
        if last: raise last
        raise RuntimeError('Le fournisseur n’a renvoyé aucune image (modèle d’image non disponible pour votre clé).')
    _V32_IMG_DIR.mkdir(parents=True, exist_ok=True)
    f = _V32_IMG_DIR / ('image_%s.png' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S')); f.write_bytes(data)
    who = '' if n == name else '\n\n*(Générée avec le profil « %s », car le profil actuel ne crée pas d’images.)*' % self.display_name(n)
    return 'Voici l’image générée à partir de votre demande :\n\n> %s\n\n[UNO_ATTACH]%s|%s|image[/UNO_ATTACH]%s' % (prompt[:300], f.name, f, who)


AIPanel._v33_post = _v33_post; AIPanel._v32_generate_image = _v32_generate_image


# ---------- Minuteur d'erreur partagé entre les discussions d'une même IA ----------
_V33_COOLDOWN = {}
_v33_err_prev = AIPanel._show_chat_error


def _v33_show_chat_error(self, e):
    r = _v33_err_prev(self, e)
    try:
        if isinstance(e, AIAPIError) and e.kind == 'rate_limit':
            ra = float(re.findall(r'\d+(?:\.\d+)?', str(e.retry_after or ''))[0]) if re.findall(r'\d+', str(e.retry_after or '')) else 0
            if ra > 0:
                _V33_COOLDOWN[self.current] = {'until': time.time() + ra, 'sid': self.current_session, 'text': getattr(self, 'last_failed_text', ''), 'notified': False}
                self._v33_ensure_timer()
    except Exception as ex:
        _v21_log('Minuteur IA : ' + repr(ex))
    return r


def _v33_ensure_timer(self):
    if getattr(self, '_v33_cd_timer', None) is None:
        self._v33_cd_timer = QTimer(self); self._v33_cd_timer.setInterval(1000); self._v33_cd_timer.timeout.connect(self._v33_tick)
    if not self._v33_cd_timer.isActive(): self._v33_cd_timer.start()
    self._v33_tick()


def _v33_tick(self):
    cd = _V33_COOLDOWN.get(self.current)
    if not cd:
        if not _V33_COOLDOWN: self._v33_cd_timer.stop()
        return
    left = cd['until'] - time.time(); prefs = getattr(self.main, '_v18_prefs', {}) or {}
    if getattr(self, '_request_busy', False): return
    if left > 0:
        if self.last_error is None or (isinstance(self.last_error, AIAPIError) and self.last_error.kind == 'rate_limit'):
            m_, s_ = divmod(int(left + 0.99), 60)
            self.chat_error.setText('⏳ L’IA « %s » est temporairement limitée.\nNouvel essai possible dans %d:%02d.' % (self.display_name(self.current), m_, s_)); self.chat_error.show()
            self.retry_btn.setText('Réessayer (%ds)' % int(left + 0.99)); self.retry_btn.setEnabled(False); self.retry_btn.setVisible(bool(cd.get('text')) and cd.get('sid') == self.current_session)
    else:
        self.retry_btn.setEnabled(True); self.retry_btn.setText('🔄 Réessayer')
        can = bool(cd.get('text')) and cd.get('sid') == self.current_session and prefs.get('ai_retry_prompt', True)
        if can:
            self.last_failed_text = cd['text']; self.chat_error.setText('✅ Le délai est terminé : vous pouvez réessayer avec « %s ».' % self.display_name(self.current)); self.chat_error.show(); self.retry_btn.show()
        else:
            self.chat_error.setText('✅ Le délai est terminé : « %s » est de nouveau disponible.' % self.display_name(self.current)); self.chat_error.show(); self.retry_btn.hide()
            QTimer.singleShot(6000, lambda: self.chat_error.hide() if 'terminé' in self.chat_error.text() else None)
        self.last_error = None; _V33_COOLDOWN.pop(self.current, None)
        if not _V33_COOLDOWN: self._v33_cd_timer.stop()


AIPanel._show_chat_error = _v33_show_chat_error; AIPanel._v33_ensure_timer = _v33_ensure_timer; AIPanel._v33_tick = _v33_tick
_v33_load_prev = AIPanel.load_conversation


def _v33_load_conversation(self, *a, **k):
    r = _v33_load_prev(self, *a, **k)
    try:
        if _V33_COOLDOWN.get(self.current): self._v33_ensure_timer()
    except Exception: pass
    return r


AIPanel.load_conversation = _v33_load_conversation


# ---------- Paramètres de l'IA (fenêtre ouverte depuis une discussion) ----------
_v33_open_settings_prev = AIPanel.open_settings


def _v33_fix_ai_dialog(self):
    for dlg in QApplication.topLevelWidgets():
        if not isinstance(dlg, QDialog) or not dlg.isVisible() or 'Paramètres de l’IA' not in dlg.windowTitle() or getattr(dlg, '_v33_done', False): continue
        dlg._v33_done = True
        try:
            try: _lt = bool(_v211_exec_light(self.main))
            except Exception: _lt = False
            if not _V23_LIGHT:
                dlg.setStyleSheet(dlg.styleSheet() + 'QLabel{color:#e5e7eb;background:transparent;}QGroupBox{color:#e5e7eb;}QCheckBox{color:#e5e7eb;}QTabBar::tab{color:#cbd5e1;padding:8px 16px;background:transparent;}QTabBar::tab:selected{color:#ffffff;background:#13213a;border-bottom:2px solid #3b82f6;}')
                for lb in dlg.findChildren(QLabel):
                    if lb.text().startswith('PARAM'): lb.setStyleSheet('font-size:15pt;font-weight:700;color:#f8fafc;background:transparent;')
                    elif len(lb.text()) < 40 and not lb.text().startswith('<img'): lb.setStyleSheet(lb.styleSheet() + 'QLabel{color:#e5e7eb;background:transparent;}')
            geo = QGuiApplication.primaryScreen().availableGeometry(); dlg.setMaximumHeight(geo.height() - 40); dlg.resize(min(dlg.width(), geo.width() - 40), min(dlg.height(), int(geo.height() * 0.86)))
            dlg.move(geo.center().x() - dlg.width() // 2, max(geo.top() + 10, geo.center().y() - dlg.height() // 2))
            prov = next((cb for cb in dlg.findChildren(QComboBox) if cb.count() > 0 and cb.itemData(0) in self.all_names()), None)
            if prov is not None and self.current:
                i = prov.findData(self.current)
                if i >= 0 and i != prov.currentIndex(): prov.setCurrentIndex(i)
            root = dlg.layout()
            if prov is not None and root is not None:
                row = QHBoxLayout(); lab = QLabel('IA configurée :'); lab.setStyleSheet('font-weight:700;'); top = QComboBox()
                for i in range(prov.count()): top.addItem(prov.itemText(i), prov.itemData(i))
                top.setCurrentIndex(prov.currentIndex()); top.setMinimumWidth(260)
                top.activated.connect(lambda i, t=top, p=prov: p.setCurrentIndex(t.currentIndex()))
                prov.currentIndexChanged.connect(lambda i, t=top: (t.blockSignals(True), t.setCurrentIndex(i) if i < t.count() else None, t.blockSignals(False)))
                row.addWidget(lab); row.addWidget(top, 1); root.insertLayout(1, row)
            if root is not None:
                brow = QHBoxLayout(); brow.addStretch(); close = QPushButton('Fermer'); ok = QPushButton('Confirmer'); ok.setObjectName('primary'); ok.setIcon(_v24_icon('check', '#ffffff', 16))
                close.clicked.connect(dlg.accept)
                def confirm(d=dlg):
                    t = next((b for b in d.findChildren(QPushButton) if b.text().startswith('Tester la connexion') and b.isEnabled()), None)
                    if t is not None and any(isinstance(w, QLineEdit) and w.echoMode() == QLineEdit.EchoMode.Password and w.text().strip() for w in d.findChildren(QLineEdit)): t.click()
                    d.accept()
                ok.clicked.connect(confirm); brow.addWidget(close); brow.addWidget(ok); root.addLayout(brow)
        except Exception as e:
            _v21_log('Fenêtre IA V33 : ' + repr(e))


def _v33_open_settings(self):
    for d in (0, 60, 200): QTimer.singleShot(d, lambda: self._v33_fix_ai_dialog())
    return _v33_open_settings_prev(self)


AIPanel._v33_fix_ai_dialog = _v33_fix_ai_dialog; AIPanel.open_settings = _v33_open_settings


# ---------- Fenêtre Paramètres principale ----------
_v33_build_prev = SettingsDialog._build


def _v33_build(self):
    _v33_build_prev(self)
    main = self.parent_main; prefs = main._v18_prefs
    try:
        geo = QGuiApplication.primaryScreen().availableGeometry()
        self.setMaximumHeight(geo.height() - 30); self.resize(min(1080, geo.width() - 40), min(760, int(geo.height() * 0.85)))
    except Exception: pass
    try:
        vi = next(i for i in range(self.nav.count()) if 'Voix' in self.nav.item(i).text()); vl = self.pages.widget(vi).layout()
        self._v33_autosend = ToggleSwitch(bool(prefs.get('mic_autosend', True)), self, main)
        vl.insertLayout(max(0, vl.count() - 2), self._info_row('Envoyer automatiquement après la dictée', self._v33_autosend, 'Envoi automatique', 'Activé : dès que vous avez fini de parler, le message est envoyé à l’IA. Désactivé : le texte est placé dans la zone de saisie pour être relu avant l’envoi.'))
    except Exception as e: _v21_log('Option micro V33 : ' + repr(e))
    try:
        ai = next(i for i in range(self.nav.count()) if 'Assistant IA' in self.nav.item(i).text()); al = self.pages.widget(ai).layout()
        self._v33_retryprompt = ToggleSwitch(bool(prefs.get('ai_retry_prompt', True)), self, main)
        al.insertLayout(max(0, al.count() - 1), self._info_row('Proposer de réessayer quand le minuteur d’une IA se termine', self._v33_retryprompt, 'Minuteur d’erreur IA', 'Quand une IA répond « trop de demandes » avec un délai, un minuteur s’affiche dans toutes les discussions de cette IA. À la fin, UNO Studio vous propose de réessayer le message qui a échoué.'))
    except Exception as e: _v21_log('Option minuteur V33 : ' + repr(e))
    try:   # « Assistant IA » en première position
        ai = next(i for i in range(self.nav.count()) if 'Assistant IA' in self.nav.item(i).text())
        if ai > 0:
            it = self.nav.takeItem(ai); self.nav.insertItem(0, it)
            w = self.pages.widget(ai); self.pages.removeWidget(w); self.pages.insertWidget(0, w)
            e = self.entries.pop(ai); self.entries.insert(0, e)
            mp = {}
            for k, v in self._pages_for_reset.items(): mp[0 if k == ai else (k + 1 if k < ai else k)] = v
            self._pages_for_reset = mp
        self.nav.setCurrentRow(0); self.pages.setCurrentIndex(0)
    except Exception as e: _v21_log('Ordre des pages V33 : ' + repr(e))
    try:
        ok = QPushButton('Confirmer'); ok.setObjectName('primary'); ok.setIcon(_v24_icon('check', '#ffffff', 16)); ok.setToolTip('Enregistre et ferme les paramètres')
        foot = self.save_btn.parentWidget().layout() if False else None
        lay = self.layout(); last = lay.itemAt(lay.count() - 1).layout()
        last.addWidget(ok); self._v33_confirm = ok; self.save_btn.setObjectName(''); self.save_btn.setText('Appliquer'); self.save_btn.style().unpolish(self.save_btn); self.save_btn.style().polish(self.save_btn)
        ok.clicked.connect(self._v33_confirm_clicked)
    except Exception as e: _v21_log('Bouton Confirmer V33 : ' + repr(e))


def _v33_confirm_clicked(self):
    dup = self._v32_check_dups()
    self._save()
    if not dup: self.accept()


SettingsDialog._build = _v33_build; SettingsDialog._v33_confirm_clicked = _v33_confirm_clicked
_v33_save_prev = SettingsDialog._save


def _v33_save(self, *a, **k):
    try:
        p = self.parent_main._v18_prefs
        if getattr(self, '_v33_autosend', None) is not None: p['mic_autosend'] = bool(self._v33_autosend.isChecked())
        if getattr(self, '_v33_retryprompt', None) is not None: p['ai_retry_prompt'] = bool(self._v33_retryprompt.isChecked())
    except Exception: pass
    return _v33_save_prev(self, *a, **k)


SettingsDialog._save = _v33_save


if __name__=='__main__':
    app=QApplication(sys.argv); app.setStyle('Fusion'); _v203_install_error_logging()
    app.setWindowIcon(_v23_app_icon())
    splash=_v22_create_splash()
    try:splash.set_status(5,'Initialisation de l’application…')
    except Exception:pass
    splash.show(); app.processEvents()
    problems=[]
    try:
        for key,pct,msg in [('system',14,'Vérification du système…'),('data',28,'Vérification des données locales…'),('cli',42,'Recherche d’Arduino CLI…'),('ia',56,'Préparation de l’assistant IA…'),('serial',68,'Vérification du moniteur série…')]:
            splash.set_status(pct,msg); app.processEvents()
            state,text,hint=_v24_system_checks_step(key); splash.set_check(key,state,text)
            if state!='ok': problems.append((key,state,text,hint))
        splash.set_status(80,'Chargement des blocs…'); app.processEvents()
        w=Main(); w.show(); app.processEvents()
        splash.set_status(100,(APP+' est prêt.') if not problems else 'Démarrage terminé — %d point(s) à vérifier'%len(problems)); app.processEvents()
        t0=time.time()
        while time.time()-t0<(2.2 if problems else 0.6):
            app.processEvents(); time.sleep(0.02)
        splash.close(); splash.deleteLater()
        if problems: QTimer.singleShot(300,lambda:_v24_report_problems(w,problems))
        QTimer.singleShot(200,w._v24_restore_split)
        sys.exit(app.exec())
    except Exception as e:
        _v21_log('Exception fatale au lancement V24 : '+repr(e)); raise
