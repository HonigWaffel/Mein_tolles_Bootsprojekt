# Informationsauswertung für Bussysteme auf Booten

### Auswertung und Darstellung von N2K-Busdaten über einen Raspberry-Pi

Paul Lecke, Marco Hintz


## Hintergrund
Im Bereich der Fortbewegung auf dem Wasser und insbesondere beim Segelsport
werden messtechnische Systeme benötigt, um Daten über die Wind- und
Bootsgeschwindigkeit sowie die Wassertiefe zu ermitteln. Solche Systeme werden in
den meisten Fällen von großen Herstellern zu sehr hohen Preisen angeboten. Die
Systeme sind nicht sehr flexibel und benutzerspezifisch erweiterbar.

## Zielsetzung
Das Ziel dieser Arbeit ist die Konzeption und Implementierung einer Visualisierung für Sensordaten auf Basis des N2K Bussystems im maritimen Anwendungsbereich. Es sollen die Messdaten von verschiedenen Gebern (z.B. Geschwindigkeit, Tiefe, Wind) aus dem Bus ausgelesen, verarbeitet und anschließend auf individuell konfigurierbare Displays visualisiert und ausgegeben werden. 

## Methodik
### Datenverarbeitung:
Der Pi kommuniziert über ein MCP2515 via SPI mit dem N2K-Datenbus.
Die Parameter Group Numbers (PGN) werden in dem parser.py Modul verwaltet. Die empfangenen 
Nachrichten werden in dem Modul nach ihrem PGN sortiert und deren Daten ausgelesen.

(Wo steht was drin, wie kann was angepasst oder erweitert werden z.B. neues PGN für GPS-Daten einfügen)
(Pinbelegung zwischen Can_modul und Raspberry)

### Softwarestruktur/Skript:
Der Code wird ausschließlich in Python programmiert ebenso die GUI. Dafür werden verschieden
Bibliotheken verwendet. Für den Download aller benütigten Bibliotheken, kann die Textdatei 
"requirements.txt" auf dem Pi aufgerufen werden. Das Skript wird über die main.py gestartet,
diese muss in einer Autostartroutine eingebunden werden, um den automatischen Start des 
Systems nach dem booten zu gewährleisten.

Alle Einstellungen werden in einer config.py vorgenommen und dort abgespeichert.

### Visualisierung (GUI): 
Hier steht drin, was die GUI alles cooles kann :)

### Vorgehen:
Dieses Projekt wird auf einem Raspberry-Pi 5 mit 8 GB umgesetzt, wobei auch 2-4 GB ausreichen. Es wurde ein 10,1 inch Touch-Display von Waveshare verwendet und dieses via HDMI mit 
dem Raspberry-Pi verbunden. Das Display wird zur grafischen Darstellung und zur Steuerung der GUI verwendet.

Im folgenden Abschnitt ist eine Schritt für Schritt Anleitung für die Inbetriebnhame des Raspberry-Pi und die Umsetzung dieses Projektes gegeben.

#### <ins>Aktivierung des SPIs auf dem PI:</ins>
Der SPI wird benötigt, um die Kommunikation zwischen dem Pi und dem N2K-Bus aufzubauen, da der Pi CAN nicht selbst empfangen kann.

**Im Terminal:**\
sudo nano /boot/firmware/config.txt **(auf unserem Pi, auf einem anderen kann auch:** /boot/config.txt **reichen)** 

**In die config.txt:**\
dtparam=spi=on \
dtoverlay=mcp2515-can0,oscillator=16000000,interrupt=25 \
dtoverlay=spi-bcm2835 

**Schießen und ins Terminal:**\
sudo apt update\
sudo apt install can-utils python3-can\
sudo nano /etc/systemd/system/can0.service

**In can0.service:** \
[Unit] \
Description=CAN0 interface \
Wants=network.target \
After=network.target
 
[Service] \
Type=oneshot \
ExecStart=/sbin/ip link set can0 up type can bitrate 250000 \
RemainAfterExit=yes
 
[Install] \
WantedBy=multi-user.target

**Im Terminal:** \
pip3 install python-can \
sudo systemctl daemon-reload \
sudo systemctl enable can0.service \
sudo systemctl start can0.service \
sudo reboot

**Prüfen, ob CAN-Interface existierert (im Terminal):**
ip link show can0 \
**Interface aktivieren:** \
sudo ip link set can0 up type can bitrate 250000 \
**Prüfen: muss state UP haben:** \
ip link show can0 \
**Interface wieder aussschalten (wird beim booten wieder aktiviert):** \
sudo ip link set can0 down


#### KIVY auf Pi installieren: \
sudo apt update && sudo apt install python3-kivy



#### Weitere nützliche Befehle:
<ins>Aktuellen Git Stand auf den PI ziehen:</ins> \
cd ~ /Desktop/Master_Code 	  **(in der Ordner gehen)** \
git fetch \
git status \
git rebase \
git checkout -b <BRANCHNAME> origin/<REMOTEBRANCHNAME>     **(bei neuem Branch)** \
git checkout  <BRANCHNAME>     **(bei bestehenden Branch)** \
git pull     **(aktuellen Stand von dem Branch holen)** \
sudo reboot 

<ins>Fehlersuche:</ins> \
journalctl –user -u display.service -n50 –no-pager 

<ins>Routine starten:</ins> \
systemctl –user restart display.service 

<ins>Routine stoppen:</ins> \
pkill -f display.py \
**oder** \
pkill -f python3 \
**Mit Tastenkombination Strg + T wird ein Terminal bei laufender GUI geöffent** 





### Gehäuse :
Wie wurde das Gehäuse gemacht? Verlinkung zu den Dateien einfügen!

## Schlusswort
Dieses Projekt ist ein einbaufertiges System und kann so übernommen werden. Außerdem bildet es die Grundlage für viele Weiterentwicklungen und eingenständige Anpassungen. Somit sind der eigenen Kreativität keine Grenzen gesetzt und das System lässt sich für jeden Nutzer individuell anpassen.

Wir wünschen viel Spaß und Freude bei der Umsetzung und natürlich immer eine handbreit Wasser unterm Kiel!
