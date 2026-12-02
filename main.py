import sys, os, subprocess, shutil
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QSettings, QPropertyAnimation, QEasingCurve, QSize
from PySide6.QtGui import QFont, QColor, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget, QTextEdit, QLineEdit, QFileDialog,
    QMessageBox, QComboBox, QFormLayout, QCheckBox, QProgressBar, QSplashScreen,
    QGraphicsOpacityEffect, QGroupBox
)

APP_NAME = "OneFlash Tool"
GITHUB_URL = "https://github.com/KornoxOff"

DARK_STYLE = """
* { font-family: 'Segoe UI'; }
QMainWindow, QWidget { background: #0c0b10; color: #eeeaf5; }
QFrame#Sidebar { background: #111018; border-right: 1px solid #292333; }
QFrame#Topbar { background: #111018; border-bottom: 1px solid #292333; }
QLabel#Brand { color: #ffffff; font-size: 21px; font-weight: 800; letter-spacing: 1px; }
QLabel#SubBrand { color: #a78acb; font-size: 10px; font-weight: 600; }
QLabel#PageTitle { font-size: 25px; font-weight: 750; color: #fff; }
QLabel#Muted { color: #a49bad; }
QPushButton { background: #211a2d; color: #eeeaf5; border: 1px solid #382b49;
  border-radius: 9px; padding: 10px 14px; font-weight: 600; }
QPushButton:hover { background: #30213f; border-color: #8952c8; }
QPushButton:pressed { background: #51258a; }
QPushButton#Nav { text-align: left; padding: 12px 14px; background: transparent;
  border: 0; color: #bcb3c8; }
QPushButton#Nav:hover { background: #211a2d; color: white; }
QPushButton#Nav[active="true"] { background: #2a1c3b; color: #d7b6ff;
  border-left: 3px solid #a45bff; }
QPushButton#Primary { background: #7026c9; border: 1px solid #8e4de0; color: white; }
QPushButton#Primary:hover { background: #8438df; }
QLineEdit, QComboBox, QTextEdit { background: #15121c; color: #f3eff8;
  border: 1px solid #382f45; border-radius: 8px; padding: 9px; selection-background-color: #7026c9; }
QTextEdit { font-family: Consolas; font-size: 12px; }
QGroupBox { border: 1px solid #30283b; border-radius: 12px; margin-top: 12px;
  padding: 14px; font-weight: 700; color: #d9c2f4; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; }
QCheckBox { spacing: 8px; color: #c9c1d2; }
QProgressBar { background: #201a29; border: 0; border-radius: 5px; height: 8px; text-align: center; }
QProgressBar::chunk { background: #9a50e8; border-radius: 5px; }
"""

def run_command(args, timeout=20):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out.strip() or f"Commande terminée (code {p.returncode})."
    except FileNotFoundError:
        return 127, f"Outil introuvable : {args[0]}\nConfigure son chemin dans Settings."
    except subprocess.TimeoutExpired:
        return 124, "Délai dépassé. Vérifie la connexion du téléphone."
    except Exception as e:
        return 1, str(e)

class Splash(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setFixedSize(520, 300)
        self.setStyleSheet("background:#0c0b10;border:1px solid #38234e;border-radius:18px;")
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignCenter)
        logo = QLabel("◈")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("color:#b879ff;font-size:64px;font-weight:900;")
        name = QLabel("ONEFLASH TOOL")
        name.setAlignment(Qt.AlignCenter)
        name.setStyleSheet("color:white;font-size:27px;font-weight:900;letter-spacing:3px;")
        sub = QLabel("ANDROID REPAIR & FLASHING UTILITY")
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color:#a88bc7;font-size:10px;letter-spacing:2px;")
        self.status = QLabel("Initialisation des ressources…")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color:#9e91aa;font-size:11px;")
        self.bar = QProgressBar()
        self.bar.setRange(0, 100); self.bar.setValue(0); self.bar.setTextVisible(False)
        self.bar.setFixedWidth(310)
        lay.addStretch(); lay.addWidget(logo); lay.addWidget(name); lay.addWidget(sub)
        lay.addSpacing(22); lay.addWidget(self.status, alignment=Qt.AlignCenter)
        lay.addWidget(self.bar, alignment=Qt.AlignCenter); lay.addStretch()
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.anim = QPropertyAnimation(self.effect, b"opacity")
        self.anim.setDuration(650); self.anim.setStartValue(0.0); self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()
        self.start_ms = 0
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(60)
        QTimer.singleShot(6000, self.finish)
    def tick(self):
        self.bar.setValue(min(96, self.bar.value()+1))
    def finish(self):
        self.timer.stop()
        self.bar.setValue(100)
        self.close()
        self.main = MainWindow()
        self.main.show()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("KornoxOff", "OneFlashTool")
        self.setWindowTitle("OneFlash Tool")
        self.resize(1180, 760)
        self.setMinimumSize(980, 650)
        central = QWidget(); self.setCentralWidget(central)
        root = QHBoxLayout(central); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        side = QFrame(); side.setObjectName("Sidebar"); side.setFixedWidth(235)
        sl = QVBoxLayout(side); sl.setContentsMargins(16,22,16,16); sl.setSpacing(7)
        brand = QLabel("◈  ONEFLASH"); brand.setObjectName("Brand")
        sub = QLabel("ANDROID REPAIR TOOL"); sub.setObjectName("SubBrand")
        sl.addWidget(brand); sl.addWidget(sub); sl.addSpacing(26)
        self.stack = QStackedWidget()
        self.nav_buttons = []
        pages = [
            ("⌘", "ADB", self.make_adb),
            ("⇧", "Fastboot Flash", self.make_fastboot),
            ("▣", "EDL Flash", self.make_edl),
            ("▤", "OTA Extractor", self.make_ota),
            ("▣", "SCRCPY", self.make_scrcpy),
            ("⚙", "Settings", self.make_settings),
            ("↗", "GitHub", self.make_github),
        ]
        for idx, (ico, title, builder) in enumerate(pages):
            b = QPushButton(f"{ico}    {title}"); b.setObjectName("Nav")
            b.setProperty("active", idx == 0); b.clicked.connect(lambda checked=False, i=idx: self.navigate(i))
            sl.addWidget(b); self.nav_buttons.append(b)
            self.stack.addWidget(builder())
        sl.addStretch()
        foot = QLabel("KORNOXOFF  •  V1.1.0"); foot.setObjectName("SubBrand"); sl.addWidget(foot)

        content = QVBoxLayout(); content.setContentsMargins(0,0,0,0); content.setSpacing(0)
        top = QFrame(); top.setObjectName("Topbar"); top.setFixedHeight(58)
        tl = QHBoxLayout(top); tl.setContentsMargins(24,0,24,0)
        self.crumb = QLabel("ADB"); self.crumb.setStyleSheet("color:#cdb5e9;font-weight:700;")
        self.device_status = QLabel("●  Appareil non vérifié"); self.device_status.setStyleSheet("color:#a49bad;")
        tl.addWidget(self.crumb); tl.addStretch(); tl.addWidget(self.device_status)
        content.addWidget(top); content.addWidget(self.stack)
        root.addWidget(side); root.addLayout(content, 1)
        self.navigate(0)

    def page(self, title, desc):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(30,26,30,24); l.setSpacing(15)
        t = QLabel(title); t.setObjectName("PageTitle")
        d = QLabel(desc); d.setObjectName("Muted"); d.setWordWrap(True)
        l.addWidget(t); l.addWidget(d)
        return w, l

    def group(self, title):
        g = QGroupBox(title); g.setLayout(QVBoxLayout()); g.layout().setSpacing(10); return g

    def log_box(self):
        x = QTextEdit(); x.setReadOnly(True); x.setMinimumHeight(155)
        x.setPlaceholderText("Les résultats des commandes apparaîtront ici…")
        return x

    def append(self, box, text):
        box.append(text.replace("\n", "<br>"))

    def tool_path(self, key, default):
        return self.settings.value(key, default, type=str)

    def adb(self, *args, timeout=20):
        exe = self.tool_path("adb_path", "adb")
        return run_command([exe, *args], timeout)

    def fastboot(self, *args, timeout=30):
        exe = self.tool_path("fastboot_path", "fastboot")
        return run_command([exe, *args], timeout)

    def make_adb(self):
        w,l = self.page("ADB Manager", "Gérer la connexion Android et consulter les informations accessibles via ADB.")
        g = self.group("Connexion ADB")
        row = QHBoxLayout()
        for label, fn in [
            ("Détecter les appareils", self.adb_devices),
            ("Informations appareil", self.adb_info),
            ("Redémarrer", self.adb_reboot),
            ("Recovery", lambda: self.adb_action("reboot", "recovery")),
            ("Bootloader", lambda: self.adb_action("reboot", "bootloader")),
        ]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        g.layout().addLayout(row)
        self.adb_log=self.log_box(); g.layout().addWidget(self.adb_log)
        note=QLabel("Le débogage USB doit être activé et l'ordinateur autorisé sur le téléphone.")
        note.setObjectName("Muted")
        l.addWidget(g); l.addWidget(note); l.addStretch()
        return w

    def adb_devices(self):
        c,o=self.adb("devices","-l"); self.append(self.adb_log, f"$ adb devices -l\n{o}")
        self.device_status.setText("●  Vérification ADB effectuée")
    def adb_info(self):
        lines=[]
        for prop in ["ro.product.model","ro.product.device","ro.build.version.release","ro.build.version.incremental"]:
            c,o=self.adb("shell","getprop",prop); lines.append(f"{prop}: {o}")
        self.append(self.adb_log, "\n".join(lines))
    def adb_reboot(self): self.adb_action("reboot")
    def adb_action(self,*args):
        c,o=self.adb(*args); self.append(self.adb_log, f"$ adb {' '.join(args)}\n{o}")

    def make_fastboot(self):
        w,l=self.page("Fastboot Flash", "Détecter le mode bootloader et flasher une image sur une partition explicitement sélectionnée.")
        g=self.group("Appareil Fastboot")
        row=QHBoxLayout()
        for label,fn in [("Détecter",self.fb_devices),("Variables appareil",self.fb_vars),("Redémarrer",lambda:self.fb_action("reboot")),("Recovery",lambda:self.fb_action("reboot","recovery"))]:
            b=QPushButton(label); b.clicked.connect(fn); row.addWidget(b)
        g.layout().addLayout(row)
        form=QFormLayout()
        self.partition=QComboBox(); self.partition.setEditable(True)
        self.partition.addItems(["boot","vendor_boot","recovery","vbmeta","dtbo","init_boot"])
        self.image_path=QLineEdit(); self.image_path.setPlaceholderText("Sélectionner un fichier .img")
        pick=QPushButton("Parcourir…"); pick.clicked.connect(self.pick_image)
        rr=QHBoxLayout(); rr.addWidget(self.image_path,1); rr.addWidget(pick)
        form.addRow("Partition",self.partition); form.addRow("Image",rr)
        g.layout().addLayout(form)
        flash=QPushButton("Flasher la partition sélectionnée"); flash.setObjectName("Primary"); flash.clicked.connect(self.flash_image)
        g.layout().addWidget(flash)
        self.fb_log=self.log_box(); g.layout().addWidget(self.fb_log)
        warn=QLabel("Attention : un mauvais fichier ou une mauvaise partition peut rendre le téléphone inutilisable. Vérifie la compatibilité exacte du firmware avant tout flash.")
        warn.setWordWrap(True); warn.setStyleSheet("color:#e6b56c;")
        l.addWidget(g); l.addWidget(warn); l.addStretch()
        return w
    def pick_image(self):
        p,_=QFileDialog.getOpenFileName(self,"Choisir une image Android","","Images (*.img);;Tous les fichiers (*)")
        if p:self.image_path.setText(p)
    def fb_devices(self):
        c,o=self.fastboot("devices"); self.append(self.fb_log,f"$ fastboot devices\n{o}")
    def fb_vars(self):
        c,o=self.fastboot("getvar","all",timeout=30); self.append(self.fb_log,f"$ fastboot getvar all\n{o}")
    def fb_action(self,*args):
        c,o=self.fastboot(*args); self.append(self.fb_log,f"$ fastboot {' '.join(args)}\n{o}")
    def flash_image(self):
        img=self.image_path.text().strip(); part=self.partition.currentText().strip()
        if not img or not Path(img).is_file():
            QMessageBox.warning(self,"Image manquante","Sélectionne un fichier image .img valide."); return
        if not part or not part.replace("_","").isalnum():
            QMessageBox.warning(self,"Partition invalide","Indique un nom de partition valide."); return
        ans=QMessageBox.warning(self,"Confirmation de flash",
            f"Tu vas flasher :\nPartition : {part}\nImage : {img}\n\nUne erreur peut bloquer le démarrage du téléphone. Continuer ?",
            QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if ans != QMessageBox.Yes:return
        c,o=self.fastboot("flash",part,img,timeout=180)
        self.append(self.fb_log,f"$ fastboot flash {part} {img}\nCode : {c}\n{o}")

    def make_edl(self):
        w,l=self.page("EDL Flash", "Outils de diagnostic Qualcomm Emergency Download Mode (9008).")
        g=self.group("Détection Qualcomm")
        b=QPushButton("Actualiser les ports série"); b.clicked.connect(self.edl_detect); g.layout().addWidget(b)
        self.edl_log=self.log_box(); g.layout().addWidget(self.edl_log)
        note=QLabel("Le flash EDL n'est pas automatisé dans cette version : il nécessite un programmer Firehose compatible, des fichiers propres au modèle et, selon l'appareil, une autorisation constructeur. OneFlash affiche uniquement les ports détectés pour éviter une écriture risquée avec un mauvais fichier.")
        note.setWordWrap(True); note.setStyleSheet("color:#e6b56c;")
        l.addWidget(g); l.addWidget(note); l.addStretch()
        return w
    def edl_detect(self):
        try:
            from serial.tools import list_ports
            ports=list(list_ports.comports())
            if not ports: msg="Aucun port série détecté."
            else: msg="\n".join(f"{p.device} — {p.description} [{p.hwid}]" for p in ports)
            self.append(self.edl_log,msg)
        except ImportError:
            self.append(self.edl_log,"Module pyserial absent. Installe les dépendances avec : pip install -r requirements.txt")
        except Exception as e:self.append(self.edl_log,str(e))

    def make_ota(self):
        w,l=self.page("OTA Extractor", "Extraire un paquet OTA contenant payload.bin avec payload-dumper-go.")
        g=self.group("Fichier OTA")
        self.ota_path=QLineEdit(); self.ota_path.setPlaceholderText("Sélectionner un fichier .zip OTA")
        b=QPushButton("Parcourir…"); b.clicked.connect(self.pick_ota)
        r=QHBoxLayout(); r.addWidget(self.ota_path,1); r.addWidget(b); g.layout().addLayout(r)
        self.ota_out=QLineEdit(); self.ota_out.setPlaceholderText("Dossier de destination")
        bo=QPushButton("Choisir dossier"); bo.clicked.connect(self.pick_ota_out)
        r2=QHBoxLayout(); r2.addWidget(self.ota_out,1); r2.addWidget(bo); g.layout().addLayout(r2)
        self.payload_path=QLineEdit(); self.payload_path.setPlaceholderText("Chemin de payload-dumper-go.exe (configurable dans Settings)")
        g.layout().addWidget(self.payload_path)
        ex=QPushButton("Extraire le paquet OTA"); ex.setObjectName("Primary"); ex.clicked.connect(self.extract_ota); g.layout().addWidget(ex)
        self.ota_log=self.log_box(); g.layout().addWidget(self.ota_log)
        l.addWidget(g); l.addStretch(); return w
    def pick_ota(self):
        p,_=QFileDialog.getOpenFileName(self,"Choisir OTA","","Paquets OTA (*.zip);;Tous les fichiers (*)")
        if p:self.ota_path.setText(p)
    def pick_ota_out(self):
        p=QFileDialog.getExistingDirectory(self,"Dossier de destination")
        if p:self.ota_out.setText(p)
    def extract_ota(self):
        src=self.ota_path.text().strip(); out=self.ota_out.text().strip()
        exe=self.payload_path.text().strip() or self.tool_path("payload_dumper_path","payload-dumper-go")
        if not Path(src).is_file(): QMessageBox.warning(self,"OTA","Sélectionne un fichier OTA existant."); return
        if not out: QMessageBox.warning(self,"Destination","Choisis un dossier de destination."); return
        Path(out).mkdir(parents=True,exist_ok=True)
        c,o=run_command([exe,"-o",out,src],timeout=1800)
        self.append(self.ota_log,f"$ {exe} -o {out} {src}\nCode : {c}\n{o}")

    def make_scrcpy(self):
        w,l=self.page("SCRCPY", "Afficher et contrôler ton téléphone Android depuis Windows via USB ou TCP/IP.")
        g=self.group("Lancer SCRCPY")
        self.scrcpy_path=QLineEdit(); self.scrcpy_path.setPlaceholderText("Chemin de scrcpy.exe (ou scrcpy si dans PATH)")
        g.layout().addWidget(self.scrcpy_path)
        row=QHBoxLayout()
        b=QPushButton("Lancer"); b.setObjectName("Primary"); b.clicked.connect(self.launch_scrcpy)
        d=QPushButton("Vérifier ADB"); d.clicked.connect(self.adb_devices)
        row.addWidget(b); row.addWidget(d); g.layout().addLayout(row)
        note=QLabel("SCRCPY et ADB doivent être installés. Active le débogage USB et autorise cet ordinateur sur le téléphone.")
        note.setObjectName("Muted"); note.setWordWrap(True)
        l.addWidget(g); l.addWidget(note); l.addStretch(); return w
    def launch_scrcpy(self):
        exe=self.scrcpy_path.text().strip() or self.tool_path("scrcpy_path","scrcpy")
        try:
            subprocess.Popen([exe], creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            QMessageBox.information(self,"SCRCPY","SCRCPY a été lancé.")
        except Exception as e: QMessageBox.critical(self,"Erreur SCRCPY",str(e)+"\nConfigure scrcpy.exe dans Settings.")

    def make_settings(self):
        w,l=self.page("Settings", "Configurer les exécutables externes utilisés par OneFlash Tool.")
        g=self.group("Chemins des outils")
        form=QFormLayout()
        self.adb_setting=QLineEdit(self.tool_path("adb_path","adb"))
        self.fb_setting=QLineEdit(self.tool_path("fastboot_path","fastboot"))
        self.scrcpy_setting=QLineEdit(self.tool_path("scrcpy_path","scrcpy"))
        self.payload_setting=QLineEdit(self.tool_path("payload_dumper_path","payload-dumper-go"))
        form.addRow("ADB",self.adb_setting); form.addRow("Fastboot",self.fb_setting)
        form.addRow("SCRCPY",self.scrcpy_setting); form.addRow("Payload Dumper",self.payload_setting)
        g.layout().addLayout(form)
        save=QPushButton("Enregistrer les paramètres"); save.setObjectName("Primary"); save.clicked.connect(self.save_settings)
        test=QPushButton("Tester ADB"); test.clicked.connect(self.test_adb)
        row=QHBoxLayout(); row.addWidget(save); row.addWidget(test); g.layout().addLayout(row)
        note=QLabel("Tu peux laisser les noms simples si les outils sont ajoutés au PATH Windows, ou indiquer leur chemin complet.")
        note.setObjectName("Muted"); note.setWordWrap(True)
        l.addWidget(g); l.addWidget(note); l.addStretch(); return w
    def save_settings(self):
        self.settings.setValue("adb_path",self.adb_setting.text().strip())
        self.settings.setValue("fastboot_path",self.fb_setting.text().strip())
        self.settings.setValue("scrcpy_path",self.scrcpy_setting.text().strip())
        self.settings.setValue("payload_dumper_path",self.payload_setting.text().strip())
        QMessageBox.information(self,"Settings","Paramètres enregistrés.")
    def test_adb(self):
        self.save_settings(); c,o=self.adb("version")
        QMessageBox.information(self,"Test ADB",o)

    def make_github(self):
        w,l=self.page("GitHub", "Retrouver le projet, suivre les mises à jour et consulter les sources.")
        g=self.group("KornoxOff")
        lab=QLabel("Développé pour les opérations de diagnostic et de maintenance Android.")
        lab.setWordWrap(True); lab.setObjectName("Muted")
        link=QPushButton("Ouvrir github.com/KornoxOff"); link.setObjectName("Primary")
        link.clicked.connect(lambda: __import__("webbrowser").open(GITHUB_URL))
        g.layout().addWidget(lab); g.layout().addWidget(link)
        l.addWidget(g); l.addStretch(); return w

    def navigate(self, idx):
        self.stack.setCurrentIndex(idx)
        for i,b in enumerate(self.nav_buttons): b.setProperty("active",i==idx); b.style().unpolish(b); b.style().polish(b)
        self.crumb.setText(self.nav_buttons[idx].text().strip())

def main():
    app=QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyleSheet(DARK_STYLE)
    splash=Splash()
    splash.show()
    screen=app.primaryScreen().availableGeometry()
    splash.move(screen.center()-splash.rect().center())
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
