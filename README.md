# Informationsauswertung für Bussysteme auf Booten

### Auswertung und Darstellung von N2K-Busdaten über einen Raspberry-Pi

Paul Lecke, Marco Hintz


## Hintergrund
Im Bereich der Fortbewegung auf dem Wasser und insbesondere beim Segelsport werden messtechnische Systeme benötigt, um Daten über die Wind- und Bootsgeschwindigkeit, sowie die Wassertiefe zu ermitteln. Solche Systeme werden in den meisten Fällen von großen Herstellern zu sehr hohen Preisen angeboten. Die Systeme sind nicht sehr flexibel und benutzerspezifisch erweiterbar.

## Zielsetzung
Das Ziel dieser Arbeit ist die Konzeption und Implementierung einer Visualisierung für Sensordaten auf Basis des N2K Bussystems im maritimen Anwendungsbereich. Es sollen die Messdaten von verschiedenen Gebern (z.B. Geschwindigkeit, Tiefe, Wind) aus dem Bus ausgelesen, verarbeitet und anschließend auf individuell konfigurierbare Displays visualisiert und ausgegeben werden. 

## Methodik
### Datenverarbeitung:
Die Kommunikation mit dem Bussystem erfolgt über ein Serial-Peripheral-Interface (SPI). Dazu wird das MCP2515-Modul verwendet, es empfängt die CAN-Nachrichten und sendet diese via SPI zum Pi.
Die empfangenen Nachrichten werden in dem bus_read.py Modul empfangen und aufgeschlüsselt. Die Daten werden nach ihren Parameter Group Numbers (PGN) aufgeteilt, sortiert und weiter an das parser.py Modul versendet. Das Parser-Modul übernimmt die Entnahme der Daten und die Verwaltung dieser. Die Daten liegen zuerst in einem rohen Zustand vor. Diese müssen noch in die gewünschten physikalischen Werte umgewandelt werden. So wird die Geschwindigkeit durch das Wasser in cm/s und die gemessene Tiefe in cm empfangen. Durch eine Formatierung der Daten werden diese in die typischen nautischen Einheiten transformiert und an das Display weitergegeben.
Um einen neuen Datensatz einzulesen muss an dem read_bus.py nichts angepasst werden, da dieser nur die Daten entnimmt und aus der CAN-ID die PGN Nummer ließt. Eine Anpassung in dem Parser-Modul ist jedoch nötig. Hier muss das neue PGN in die IF-ELSE-Struktur mit eingebunden werden und die Transformation der Daten eingearbeitet werden. Dies erweist sich als etwas komplexer, da jeder Hersteller sein eigenes Datenformat verwendet. Als Beispiel wie Nachrichten versendet werden, dient beispielhaft die empfangene Nachricht einer Logge. Hier wird die zurückgelegte Distanz versendet. Da diese sehr lang werden kann, werden hier drei Telegramme versendet, die im Zielsystem zusammengesetzt werden müssen. Die abgebildeten Bytes sind die, die Informationen für das System beinhalten. Diese Nachrichten können mit einem PC und einer Software wie PCAN-View ausgelesen werden. 

```text
    ID (hex) 
    |     Data Length 
    |     |   Data Bytes (hex) 
    |     |   | 
----+---  +  -+ -- -- -- -- -- -- -- 
19F51323  8  20 0E FF FF FF FF FF FF 
19F51323  8  21 69 00 00 00 00 00 00 
19F51323  8  22 00 FF FF FF FF FF FF 
```

Die ID enthält das PGN, die ersten zwei Bytes sind hierfür nicht von Relevanz, weswegen acht Bit shifts durchgeführt werden. Von der verbleibenden ID sind danach nur noch die ersten 16 Bits relevant. Mit der folgenden Rechnung erhält man die PGN:
```text
0x19F51323 >> 8 & 0x1FFFF = 128275
```

Die Datenlänge ist für den CAN-Treiber relevant, weswegen diese keine weitere Beachtung benötigt.

Die Daten müssen nun aus den Data Bytes entnommen werden. Hier handelt es sich um drei Nachrichten die zusammengesetzt werden müssen. Dazu muss auch herausgefunden werden, welches Byte für was benötigt wird. Dies kann aus einem Manual des Herstellers entnommen werden, wenn dieser die Daten Zusammensetzung veröffentlicht. Anderenfalls müssen die Daten genau untersucht werden.

#### Pinbelegung
Auf dem MCP2515 stehen die Signale neben den Pins. \
Pinbelegung unseres Pis: 
```text
MCP2512 |       Pi      |       Signal
--------|---------------|-----------------------------------
INT     |       22      |       Interrupt 
SCK     |       23      |       Serial Clock 
SI      |       19      |       MOSI (Master out, Slave in) 
SO      |       21      |       MISO (Master in, Slave out) 
CS      |       24      |       Chip select 
GND     |       6       |       Ground 
VCC1    |       2       |       5V 
VCC     |       1       |       3.3V 
```

### Softwarestruktur: 
Der Code wird ausschließlich in Python programmiert ebenso die GUI. Dafür werden verschieden Bibliotheken verwendet. Für den Download aller benötigten Bibliotheken, kann die Textdatei "requirements.txt" auf dem Pi aufgerufen werden. Das Skript wird über die main.py gestartet, diese muss in einer Autostartroutine eingebunden werden, um den automatischen Start des Systems nach dem booten zu gewährleisten.

Alle Einstellungen werden in einer config.py vorgenommen und dort abgespeichert. 
Das Skript startet verschiedene Tasks die periodisch aufgerufen werden. Die Aufrufszeit kann über die Datei config.py eingestellt werden. Hierbei sollte die Zeit so gewählt werden, dass ein flüssiges Bild für den Beobachter entsteht. 

Die main.py initialisiert alle Module und startet diese nacheinander. Sobald der Display-Task gestoppt wird, werden auch die anderen Tasks gestoppt.

Die CAN-Nachrichten werden von dem read_bus.py Modul empfangen und in PGNs mit ihren Daten abgespeichert und an den Parser weitergegeben. Der Parser sucht die benötigten PGNs, verarbeitet dessen Daten zu den physikalischen Größen und speichert die Werte in die dafür vorgesehenen Variablen ab. Das Display Modul greift zyklisch auf diese Variablen zu und erhält somit immer die neusten Daten. Diese Vorgehensweise ermöglicht eine Entkopplung der Module, innerhalb dieser können Änderungen vorgenommen werden, ohne dass weitere Anpassungen in den anderen notwendig sind. Weitere Größen lassen sich durch einfaches Ergänzen der Variablen und der Datenverarbeitung in der IF-ELSE-Struktur ergänzen, ohne Einschränkungen für das bestehende System zu erzeugen. Um sicherzustellen, dass die ausgewählte Struktur der Daten auf dem Display nach dem Neustart auch genau so wieder aufgerufen wird, werden die ausgewählten Elemente und deren Position die Datei config_save.json abgespeichert. Im Startup-Prozess wird überprüft ob diese Datei existiert und dann ausgelesen. In dem Fall dass die Datei nicht existiert da das System neu aufgebaut wurde oder die Datei gelöscht wurde, werden die Default-Einstellungen geladen. 

### Visualisierung (GUI): 
Die GUI-Anwendung wurde mit dem Kivy-Framework in Python entwickelt. Die Anwendung bietet Echtzeit-Anzeigen von Bootsdaten, Konfigurationsmöglichkeiten und einen Nachtmodus.
Das System basiert auf einer modularen Architektur, die eine einfache Erweiterbarkeit garantiert. Den Kern bildet eine Basisklasse (BaseView), von der alle Haupt-Views entstehen. Diese gemeinsame Basis sorgt für einheitliche Ansichten und vereinfacht die Code-Wiederverwendung. Außerdem organisiert ein ScreenManager den Wechsel zwischen verschiedenen Ansichten und eine globale Konfigurationsinstanz (AnzeigeKonfiguration) sorgt dafür, dass Benutzereinstellungen, wie zum Beispiel die Helligkeit oder die Anordnung von Anzeigeelementen, über alle Views hinweg erhalten bleiben.

Die Hauptansicht (HomeView) ist das zentrale Dashboard des Systems. Im oberen Bereich auf der linken Seite lässt sich das Schiffslogo platzieren, während oben rechts die aktuelle Uhrzeit mit Datum angezeigt wird. Diese Funktion ist nur durch eine bestehende WLAN-Verbindung echtzeitfähig. Das Herzstück bilden acht frei konfigurierbare Anzeigebereiche. Davon sind 6 Große mittig positioniert und zwei kleine im unteren Bereich. Jeder dieser Anzeigenbereiche kann individuell mit verschiedenen Messwerten belegt werden. Somit hat der Benutzer eine freie Entscheidung wo zum Beispiel die Wassertiefe oder die Geschwindigkeit durchs Wasser angezeigt werden soll. Nicht benötigte Anzeigefelder können auch einfach ausgestellt und somit aus der Ansicht entfernt werden. Zwischen den beiden kleinen Anzeigebereichen im unterem Teil befindet sich eine Animation, die visuell den Neigungswinkel des Bootes anzeigt. Ein bewegender Rumpf mit drehendem Mast und farbige Skalenbereiche, sowie halbtransparente Wasserflächen sorgen für eine realistische und einfach abzulesende Darstellung. 
Ein Menü-Button in der rechten unteren Ecke öffnet den Zugang zu weiteren Funktionen. 

Über den Menü-Button gelangt der Benutzer zur MenuView, die als zentrale Steuerseite fungiert. Ein Dropdown-Menü bietet die Möglichkeiten das System Neuzustarten & Herunterzufahren. Außerdem kann die Helligkeit über einen Schieberegler eingestellt werden und man kann die GUI verlassen, um zum Beispiel den Pi anderseitig zu nutzen. Zusätzlich lässt sich in dem Dropdown-Menü die oben erwähnte Animation vergrößert darstellen. Die letzte, aber auch spannendste, Auswahl im Dropdown-Menü ist die Anzeige Konfiguration. Zwei weitere Buttons ermöglichen die Rückkehr zur Hauptansicht oder den Wechsel in einen Nachtmodus.

Die Configview stellt die Konfigurationsoberfläche für die Anzeigebereiche dar. Durch eine klare Gliederung, die identisch zur Hauptansicht aufgebaut ist, können alle acht Positionen individuell mit einem Messwert belegt werden. Jeder Bereich besteht aus einem Dropdown-Menü, im dem der entsprechende Wert ausgewählt werden kann. Zusätzlich wird der aktuell ausgewählte Wert live angezeigt, um somit ein besseres Verständnis für die Konfiguration zu schaffen. Anschließend dann über den "Speichern & Zurück"-Button die geänderte Konfiguration übernommen werden oder durch einen weiteren Button verworfen werden. Die einmalige Einrichtung der Anzeigebereiche ermöglicht somit eine personalisierte Darstellung, die auch beim Neustarten des Systems erhalten bleibt.

Der Nachtmodus-Button öffnet die NightView, die für nächtliche Einsätze des Systems implementiert wurde. Hierbei ist das identische Layout der HomeView beibehalten wurden, jedoch wurde ein schwarzer Hintergrund mit weißer Schrift verwendet. Diese Farbumkehrung reduziert die Blendwirkung bei Dunkelheit, während alle funktionalen Elemente erhalten bleiben. Die Konfiguration wird automatisch von der Tagesansicht übernommen, sodass der Wechsel zwischen den Modi keiner manuellen Anpassung bedarf. Der Nachtmodus sorgt für ein augenschonendes Navigieren durch die Nacht.

Die Architektur ist bewusst erweiterbar aufgebaut, um zusätzliche Daten visualisieren zu können. Zusätzliche Views für zum Beispiel Navigation, Motorüberwachung oder Tankstände lassen sich bei Bedarf einfach ergänzen. 



### Vorgehen:
Dieses Projekt wird auf einem Raspberry-Pi 5 mit 8 GB umgesetzt, wobei auch 2-4 GB ausreichen. Es wurde ein 10,1 inch Touch-Display von Waveshare verwendet und dieses via HDMI mit dem Raspberry-Pi verbunden. Das Display wird zur grafischen Darstellung und zur Steuerung der GUI verwendet.

Im folgenden Abschnitt ist eine Schritt für Schritt Anleitung für die Inbetriebnahme des Raspberry-Pi und die Umsetzung dieses Projektes gegeben.
Die folgende Anleitung führt die Schritte so aus, wie wir sie in dem Projekt durchgeführt haben. Sollte der Code in einem anderen Bereich abgespeichert werden, so müssen alle absoluten Pfade angepasst werden.

#### <ins<Installation von Kivy und CAN<\ins>
Für den Betrieb wird ein Treiber zum Auslesen der CAN-Nachrichten benötigt und das Software-Paket Kivy, welches benötigt wird um die GUI zu erstellen.
Für die Installation wird das System vorbereitet und der CAN-Treiber installiert. \
**Im Terminal:**
```text
sudo apt update
```
```text
sudo apt upgrade -y
```
```text
sudo apt install -y \
  python3-pip python3-venv python3-dev \
  build-essential git \
  libgl1-mesa-dev libgles2-mesa-dev \
  libmtdev-dev libjpeg-dev libpng-dev \
  libffi-dev libssl-dev \
  can-utils
```
Es wird eine virtuelle Umgebung aktiviert
```text
python3 -m venv ~/venv
source ~/venv/bin/activate
```
Weiter wird ein Upgrade durchgeführt, falls der Installer diese benötigt
```text
pip install --upgrade pip setuptools wheel
```
Abschließend wird Kivy installiert
```text
pip install kivy
```

#### <ins>Übertragung des Codes auf das Zielsystem</ins>
Für die Übertragung kann der Code mittels dem git clone Befehl durchgeführt werden.
Dazu wird das Terminal mit Ctrg + T geöffnet. Jetzt muss der Ordner erstellt werden und der Code hinein geklont werden.\
**Im Terminal:**
```text
cd ~Desktop/Master_Code                                               (Ordner erstellen; Master_Code ist der in unserem Fall gewählte Ordner)
git clone https://github.com/HonigWaffel/Mein_tolles_Bootsprojekt.git (Klonbefehl von Git)
```

#### <ins>Aktivierung des Autostarts</ins>
Für den Autostart wird eine Konfiguration in dem Betriebssystem des Pis angelegt. Dazu wird ein Ordner angelegt und eine Servicefunktion eingefügt. \
**Im Terminal:**
```text
mkdir -p ~/.config/systemd/user               (mkdir = Erstelle Ordner; p = Wenn noch nicht existiert)
```
```text
nano ~/.config/systemd/user/display.service   (Erstelle und öffne den Dienst Display)
```

Dort wird folgendes eingetragen:

```text
[Unit] 
Description=Bootsdisplay GUI 
After=graphical-session.target graphical.target can0.service 
Wants=graphical-session.target

[Service] 
Type=simple 
Environment=DISPLAY=:0 
Environment=XAUTHORITY=/home/Indy/.Xauthority 
Environment=XDG_RUNTIME_DIR=/run/user/1000 
ExecStartPre=/bin/bash -c ‘for i in {1..10}; do [-n “DSIPLAY” ] && exit 0; echo “Warte auf Display...”; sleep1; done’ 
WorkingDirectory=/home/Indy/Desktop/Master_Code/src 
ExecStart=/usr/bin/python3 -m services.main 
Restart=on-failure

[Install] 
WantedBy=default.target
```

Speichern und beenden mit: "ctrl+S", "crtl+X"
Zum Aktivieren müssen diese Befehle nacheinander in das Terminal eingegeben werden: \
**Im Terminal:** 
```text
systemctl --user daemon-reload
```
```text
systemctl --user enable display.service
```
```text
systemctl --user start display.service
```
```text
systemctl --user status display.service 
```


#### <ins>Aktivierung des SPIs auf dem PI:</ins>
Der SPI wird benötigt, um die Kommunikation zwischen dem Pi und dem N2K-Bus aufzubauen, da der Pi CAN nicht selbst empfangen kann. Dazu wird das MCP2515 Modul eingesetzt. \
**Im Terminal:**
```text
sudo nano /boot/firmware/config.txt (auf unserem Pi, auf einem anderen kann auch: /boot/config.txt reichen)
```

**In die config.txt in den Bereich vom SPI (oder neu erstellen):**
```text
dtparam=spi=on 
dtoverlay=mcp2515-can0,oscillator=16000000,interrupt=25 
dtoverlay=spi-bcm2835 
```

**Schließen und ins Terminal:**
```text
sudo apt update
```
```text
sudo apt install can-utils python3-can
```
```text
sudo nano /etc/systemd/system/can0.service
```

**In can0.service:** 
```text
[Unit] 
Description=CAN0 interface 
Wants=network.target 
After=network.target
 
[Service] 
Type=oneshot 
ExecStart=/sbin/ip link set can0 up type can bitrate 250000 
RemainAfterExit=yes
 
[Install] 
WantedBy=multi-user.target
```

**Im Terminal:** 
```text
pip3 install python-can
```
```text
sudo systemctl daemon-reload
```
```text
sudo systemctl enable can0.service
```
```text
sudo systemctl start can0.service
```
```text
sudo reboot
```

**Prüfen, ob CAN-Interface existierert (im Terminal):**
```text
ip link show can0
```
**Interface aktivieren:** 
```text
sudo ip link set can0 up type can bitrate 250000
```
**Prüfen: muss state UP haben:** 
```text
ip link show can0
```
**Interface wieder aussschalten (wird beim booten wieder aktiviert):** 
```text
sudo ip link set can0 down
```


#### KIVY auf Pi installieren: 
sudo apt update && sudo apt install python3-kivy



#### Weitere nützliche Befehle: 
<ins>Aktuellen Git Stand auf den PI ziehen:</ins> 
```text
cd ~ /Desktop/Master_Code         (in der Ordner gehen)
```
```text
git clone <CLONE LINK>            (klont das Projekt)
```
```text
git fetch                         (aktuellen Stand aus git ziehen)
```
```text
git status                        (ueberpruefe den Status des aktuellen Branches)
```
```text
git rebase                        (Setzte aktuellen Branch auf neuste Version)
```
```text
git checkout -b <BRANCHNAME> origin/<REMOTEBRANCHNAME>     (bei neuem Branch)
```
```text
git checkout  <BRANCHNAME>        (bei bestehenden Branch)
```
```text
git pull                          (aktuellen Stand des Branches vom Server holen)
```
```text
sudo reboot                       (Neustart des Systems)
```

<ins>Fehlersuche:</ins> 
```text
journalctl –user -u display.service -n50 –no-pager 
```

<ins>Routine starten:</ins> 
```text
systemctl –user restart display.service 
```

<ins>Routine stoppen:</ins> 
```text
pkill -f display.py
```
**oder** 
```text
pkill -f python3
```
**Mit Tastenkombination Ctrg + T wird ein Terminal bei laufender GUI geöffent** 



### Gehäuse:
Für die finale Nutzung der Komponenten sind noch Gehäuse nötig, um die Technik vor äußeren Einflüssen zu schützen. Hierbei wird zwischen einem Gehäuse für das 10,1 inch Touch-Display, sowie einem Gehäuse für den Raspberry, den CAN-Transceiver und einem DC/DC-Wandler unterschieden.
Das Displaygehäuse sollte mit ASA-CF-Filament gedruckt werden, um gegenüber UV-Einstrahlung und Feuchtigkeit beständig zu sein. Im Rahmen befindet sich eine Nut, in die eine EPDM-Rundschlauch-Dichtung mit einem Durchmesser von 2mm eingeklebt wird. Zusätzlich befindet sich auf dem Deckel ein Loch für die Kabeldurchführung, welches durch einen eingelassenen Bereich umschlossen ist. Hier kann entweder eine kreisrunde EPDM-Gummimatte mit einer Stärke von 2mm eingeklebt oder es kann auch der Rundschlauch verwendet werden. Diese Entscheidung variiert je nach Einbaubedingungen. Der Rahmen ist passgenau für dieses Display entworfen worden, und kann mit einem Kleber aus der maritimen Anwendung (Sikaflex o.Ä.) eingeklebt werden. Für das Verbinden von Rahmen und Deckel werden M4 Einschmelzgewinde von Ruthex verwendet, welche im Rahmen für die dafür vorgesehenen Löcher eingelassen werden. Zusätzlich können vier von den Einschmelzgewinden in den Deckel eingelassen werden, die als Montagehalterung des gesamten Gehäuses dienen.

Das Gehäuse für die weiteren Komponenten wird mit PETG-Filament gedruckt, da dies geschützt innerhalb des Bootes verbaut werden sollte und somit nicht so hohen Ansprüchen ausgesetzt ist. In den Rahmen des Gehäuses werden wieder M4 Einschmelzgewinde eingesetzt, um eine Schraubverbindung mit dem Deckel einzugehen. Außerdem werden M3 Einschmelzgewinde von Ruthex verwendet, um die weiteren Komponenten im Gehäuse zu verschrauben. Darunter fällt der Raspberry Pi, der CAN-Transceiver, die Kabel-Befestigungssockel und der DC/DC-Wandler, der die Bordspannung von 12 Volt auf die benötigte Spannung von 5 Volt heruntersetzt. Zwischen den beiden Entwicklerboards und den Einschmelzgewinden sollten M3-Muttern mit verschraubt werden, damit die Komponenten etwas Luft zum Gehäuse gewinnen. Dieses Gehäuse ist zusätzlich an zwei Positionen mit Lüftungsschlitzen ausgestattet, damit die produzierte Wärme entweichen kann. Außerdem ist nach unten hin ein Durchlass für die Kabel vorhanden. Hierdurch wird das Kabel für die 12V Spannungseinspeisung und das Datenkabel vom Bus hineingeführt. Außerdem werden die 3 Kabel hin zum Display (Spannungsversorgung, HDMI & Touch) hier rausgeführt. Dieses Gehäuse wird mit keinen Dichtungen versehen und kann durch die im Gehäuse eingelassenen Löcher direkt im Schiff verschraubt werden. Dies sollte vor Einbau der Komponenten geschehen, da sonst nicht mehr alle Befestigungslöcher erreichbar sind.  
Es werden für beide Gehäuse 16mm M4 Schrauben für die Deckel-Rahmen-Verbindung verwendet und zusätzlich 10mm M3 Schrauben für das Gehäuse der weiteren Komponenten.

Die entsprechenden STL-Dateien sind diesem Projekt angehängt.

### Verwendete Komponenten: 
Raspberry Pi 5 8GB (Reichelt) \
Entwicklerboards - Spannungsregler, DC/DC-Wandler, LM2596 (Reichelt) \
Entwicklerboards - CAN-Modul, MCP2562 (Reichelt) \
Waveshare 10,1 Zoll Display 1280x800 (Amazon)


## Weiteres
Im Zuge dieses Projektes wurde auch eine Software für Embedded Displays von Riverdi, welche auf Basis eines STM32U5 operieren, programmiert. Diese Software mitsamt der Softwarebeschreibung ist im folgenden GitHub Projekt hinterlegt: \
https://github.com/HonigWaffel/SmallN2KDisplay \
Hierbei handelt es sich um Displays mit einer Größe von 5 Zoll, einem On-Board Mikrocontroller und einem CANFD-Treiber, welcher direkt an den Bus angeschlossen werden kann. Ebenfalls beinhaltet das Display einschaltbare Abschlusswiderstände und kann somit als letzter Teilnehmer im Bus verwendet werden, ohne dass ein zusätzlicher Widerstand eingefügt wird.
Ein Gehäuse für diese Anzeige ist bis zum jetzigen Zeitpunkt jedoch noch nicht ausgearbeitet.

## Schlusswort
Dieses Projekt ist ein einbaufertiges System und kann so übernommen werden. Außerdem bildet es die Grundlage für viele Weiterentwicklungen und eigenständige Anpassungen. Somit sind der eigenen Kreativität keine Grenzen gesetzt und das System lässt sich für jeden Nutzer individuell anpassen.

Wir wünschen viel Spaß und Freude bei der Umsetzung und natürlich immer eine handbreit Wasser unterm Kiel!
