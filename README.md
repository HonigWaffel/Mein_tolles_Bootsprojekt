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
Die GUI-Anwendung wurde mit dem Kivy-Framework in Python entwickelt. Die Anwendung bietet Echtzeit-Anzeigen von Bootsdaten, Konfigurationsmöglichkeiten und einen Nachtmodus.
Das System basiert auf einer modularen Architektur, die eine einfache Erweitbarkeit garaniert. Den Kern bildet eine Basisklasse (BaseView), von der alle Haupt-Views entstehen. Diese gemeinsame Basis sorgt für einheiltiche Ansichten und vereinfacht die Code-Wiederverwendung. Außerdem organisiert ein ScreenManager den Wechsel zwischen verschiedenen Ansichten und eine globale Konfigurationsinstanz (AnzeigeKonfiguration) sorgt dafür, dass Benutzereinstellungen, wie zum Beispiel die Helligkeit oder die Anordnung von Anzeigeelementen, über alle Views hinweg erhalten bleiben.

Die Hauptansicht (HomeView) ist das zentrale Dashbord des Systems. Im oberen Bereich auf der linken Seite lässt sich das Schiffslogo platzieren, während oben rechts die aktuelle Uhrzeit mit Datum angezeigt wird. Diese Funktion ist nur durch eine bestehende WLAN-Verbindung echtzeitfähig. Das Herzstück bilden acht frei konfigurierbare Anzeigebereiche. Davon sind 6 Große mittig positioniert und zwei kleine im unteren Bereich. Jeder dieser Anzeigenbereiche kann individuell mit verschiedenen Messwerten belegt werden. Somit hat der Benutzer eine freie Entscheidung wo zum Beispiel die Wassertiefe oder die Geschwindigkeit durchs Wasser angezeigt werden soll. Nicht benötigte Anzeigefelder können auch einfach ausgestellt und somit aus der Ansicht entfernt werden. Zwischen den beiden kleinen Anzeigebereichen im unterem Teil befindet sich eine Animation, die visuell den Neigungswinkel des Bootes anzeigt. Ein bewegender Rumpf mit drehenden Mast und farbige Skalenbereiche, sowie halbtransparente Wasserflächen sorgen für eine realistische und einfach abzulesende Darstellung. 
Ein Menü-Button in der rechten unteren Ecke öffnet den Zugang zu weiteren Funktionen. 

Über den Menü-Button gelangt der Benutzer zur MenuView, die als zentrale Steuerseite fungiert. Ein Dropdown-Menü bietet die Möglichkeiten das System Neuzustarten & Herunterzufahren. Außerdem kann die Helligkeit über einen Schieberegler eingestellt werden und man kann die GUI verlassen, um zum Beispiel den Pi anderseitig zu nutzen. Zusätzlich lässt sich in dem Dropdown-Menü die oben erwähnte Animations vergrößert darstellen. Die letzte, aber auch spannendste, Auswahl im Dropdown-Menü ist die Anzeige Konfiguration. Zwei weitere Buttons ermöglichen die Rückkehr zur Hauptansicht oder Wechsel in einen Nachtmodus.

Die Configview stellt die Konfigurationoberfläche für die Anzeigebereiche dar. Durch eine klare Gliederung, die identisch zur Hauptansicht aufgebaut ist, können alle acht Positionen individuell mit einem Messwert belegt werden. Jeder Bereich besteht aus einem Dropdown-Menü, im dem der entsprechende Wert ausgewählt werden kann. Zusätzlich wird der aktuell ausgewählte Wert in live angezeigt, um somit ein besseres Verständnis für die Konfiguration zu schaffen. Anschließend dann über den "Speichern & Zurück"-Button die geänderte Konfiguration übernommen werden oder durch einen weiteren Button verworfen werden. Die einmalige Einrichtung der Anzeigebereiche ermöglicht somit eine personalisierte Darstellung, die auch beim Neustarten des Systems erhlaten bleibt.

Der Nachtmodus-Button öffnet die NightView, die für nächtliche Einsätze des Systems implementiert wurde. Hierbei ist das identische Layout der HomeView beibehalten wurden, jedoch wurde ein schwarzer Hintergrund mit weißer Schrift verwendet. Diese Farbumkehrung reduziert die Blendwirkung bei Dunkelheit, während alle funktionalen Elemente erhalten bleiben. Die Konfiguration wird automatisch von der Tagesansicht übernommen, sodass der Wechsel zwischen den Modi keiner manuellen Anpassung bedarf. Der Nachtmodus sorgt für ein augenschonendes Navigieren durch die Nacht.

Die Architektur ist bewusst erweiterbar aufgebaut, um zusätzliche Daten visualisieren zu können. Zusätzliche Views für zum Beispiel Navigation, Motorüberwachung oder Tankstände lassen sich bei Bedarf einfach ergänzen. 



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



### Gehäuse:
Für die finale Nutzung der Komponenten sind noch Gehäuse nötig, um die Technik vor äußeren Einflüssen zu schützen. Hierbei wird zwischen einem Gehäuse für das 10,1 inch Touch-Display, sowie einem Gehäuse für den Raspberry, den CAN-Transceiver und einem DC/DC-Wandler unterschieden.
Das Displaygehäuse sollte mit ASA-CF-Filament gedruckt werden, um gegenüber UV-Einstrahlung und Feuchtigkeit beständig zu sein. Im Rahmen befindet sich eine Nut, in die eine EPDM-Rundschlauch-Dichtung mit einem Durchmesser von 2mm eingeklebt wird. Zusätzlich befindet sich auf dem Deckel ein Loch für die Kabeldurchführung, welches durch einen eingelassenen Bereich umschlossen ist. Hier kann entweder eine kreisrunde EPDM-Gummimatte mit einer Stärke von 2mm eingeklebt oder es kann auch der Rundschlauch verwendet werden. Diese Entscheidung variiert je nach Einbaubedingungen. Der Rahmen ist passgenau für dieses Display entworfen worden, und kann mit einem Kleber aus der maritimen Anwendung (Sikaflex o.Ä.) eingeklebt werden. Für das Verbinden von Rahmen und Deckel werden M4 Einschmelzgewinde von Ruthex verwendet, welche im Rahmen für die dafür vorgesehenden Löcher eingelassen werden. Zusätzlich können vier von den Einschmelzgewinden in den Deckel eingelassen werden, die als Montagehalterung des gesamten Gehäuses dienen.

Das Gehäuse für die weiteren Komponenten wird im PETG-Filament gedruckt, da dies geschützt innerhalb des Bootes verbaut werden sollte und somit nicht so hohen Ansprüchen ausgesetzt ist. In den Rahmen des Gehäuses werden wieder M4 Einschmelzgewinde eingesetzt, um eine Schraubverbindung mit dem Deckel einzugehen. Außerdem werden M3 Einschmelzgewinde von Ruthex verwendet, um die weiteren Komponenten im Gehäuse zu verschrauben. Darunter fällt der Raspberry Pi, der CAN-Transceiver, die Kabel-Befestigungssockel und der DC/DC-Wandler, der die Bordspannung von 12 Volt auf die benötigte Spannung von 5 Volt heruntersetzt. Zwischen den beiden Entwicklerboards und den Einschmelzgewinden sollten M3-Muttern mit verschraubt werden, damit die Komponenten etwas Luft zum Gehäuse gewinnen. Dieses Gehäuse ist zusätzlich an zwei Positionen mit Lüftungsschlitzen ausgestattet, damit die produzierte Wärme entweichen kann. Außerdem ist nach unten hin ein Durchlass für die Kabel vorhanden. Hierdurch wird das Kabel für die 12V Spannungseinspeisung und das Datenkabel vom Bus hineingeführt. Außerdem werden die 3 Kabel hin zum Display (Spannungsversorgung, HDMI & Touch) hier rausgeführt. Dieses Gehäuse wird mit keinen Dichtungen versehen und kann durch die im Gehäuse eingelassenen Löcher direkt im Schiff verschraubt werden. Dies sollte vor Einbau der Komponenten geschehen, da sonst nicht mehr alle Befestigungslöcher erreichbar sind.  
Es werden für beide Gehäuse 16mm M4 Schrauben für die Deckel-Rahmen-Verbindung verwendet und zusätzlich 10mm M3 Schrauben für das Gehäuse der weiteren Komponenten.

Die entsprechenden STL-Dateien sind diesem Projekt angehängt.

### Verwendete Komponenten: 
Raspberry Pi 5 8GB (Reichelt) \
Entwicklerboards - Spannungsregler, DC/DC-Wandler, LM2596 (Reichelt) \
Entwicklerboards - CAN-Modul, MCP2562 (Reichelt) \
Waveshare 10,1 Zoll Display 1280x800 (Amazon)

## Schlusswort
Dieses Projekt ist ein einbaufertiges System und kann so übernommen werden. Außerdem bildet es die Grundlage für viele Weiterentwicklungen und eingenständige Anpassungen. Somit sind der eigenen Kreativität keine Grenzen gesetzt und das System lässt sich für jeden Nutzer individuell anpassen.

Wir wünschen viel Spaß und Freude bei der Umsetzung und natürlich immer eine handbreit Wasser unterm Kiel!
