# Informationsauswertung für Bussysteme auf Booten

### Auswertung und Darstellung von N2K-Busdaten über einen Raspberry-Pi

Paul Lecke, Marco Hintz


## Hintergrund:
Im Bereich der Fortbewegung auf dem Wasser und insbesondere beim Segelsport
werden messtechnische Systeme benötigt, um Daten über die Wind- und
Bootsgeschwindigkeit sowie die Wassertiefe zu ermitteln. Solche Systeme werden in
den meisten Fällen von großen Herstellern zu sehr hohen Preisen angeboten. Die
Systeme sind nicht sehr flexibel und benutzerspezifisch erweiterbar.

## Zielsetzung:
Das Ziel dieser Arbeit ist die Konzeption und Implementierung einer Visualisierung für Sensordaten auf Basis des N2K Bussystems im maritimen Anwendungsbereich. Es sollen die Messdaten von verschiedenen Gebern (z.B. Geschwindigkeit, Tiefe, Wind) aus dem Bus ausgelesen, verarbeitet und anschließend auf individuell konfigurierbare Displays visualisiert und ausgegeben werden. 

## Methodik:
### Datenverarbeitung
Der Pi kommuniziert über ein MCP2515 via SPI mit dem N2K-Datenbus.
Die Parameter Group Numbers (PGN) werden in dem parser.py Modul verwaltet. Die empfangenen 
Nachrichten werden in dem Modul nach ihrem PGN sortiert und deren Daten ausgelesen.

(Wo steht was drin, wie kann was angepasst oder erweitert werden z.B. neues PGN für GPS-Daten einfügen)
(Pinbelegung zwischen Can_modul und Raspberry)

### Softwarestruktur/Skript
Der Code wird ausschließlich in Python programmiert ebenso die GUI. Dafür werden verschieden
Bibliotheken verwendet. Für den Download aller benütigten Bibliotheken, kann die Textdatei 
"requirements.txt" auf dem Pi aufgerufen werden. Das Skript wird über die main.py gestartet,
diese muss in einer Autostartroutine eingebunden werden, um den automatischen Start des 
Systems nach dem booten zu gewährleisten.

Alle Einstellungen werden in einer config.py vorgenommen und dort abgespeichert.

### Visualisierung (GUI) 
Hier steht drin, was die GUI alles cooles kann :)

### Vorgehen:
Dieses Projekt wird auf einem Raspberry-Pi 5 mit 8 GB umgesetzt, wobei auch 2-4 GB ausreichen. Es wurde ein 10,1 inch Touch-Display von Waveshare verwendet und dieses via HDMI mit 
dem Raspberry-Pi verbunden. Das Display wird zur grafischen Darstellung und zur Steuerung der GUI verwendet.

Im folgenden Abschnitt ist eine Schritt für Schritt Anleitung für die Inbetriebnhame des Raspberry-Pi und die Umsetzung dieses Projektes gegeben.


### Gehäuse
Wie wurde das Gehäuse gemacht? Verlinkung zu den Dateien einfügen!

## Schlussworte
Dieses Projekt ist ein einbaufertiges System und kann so übernommen werden. Außerdem bildet es die Grundlage für viele Weiterentwicklungen und eingenständige Anpassungen. Somit sind der eigenen Kreativität keine Grenzen gesetzt und das System lässt sich für jeden Nutzer individuell anpassen.

Wir wünschen viel Spaß und Freude bei der Umsetzung und natürlich immer eine handbreit Wasser unterm Kiel!
