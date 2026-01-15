# Informationsauswertung für Bootsbussysteme

### Auswertung und Darstellung von N2K-Busdaten über einen Raspberry-Pi

Paul Lecke, Marco Hintz


## Hintergrund:
Im Bereich der Fortbewegung auf dem Wasser und insbesondere beim Segelsport
werden messtechnische Systeme benötigt, um Daten über die Wind- und
Bootsgeschwindigkeit sowie die Wassertiefe zu ermitteln. Solche Systeme werden in
den meisten Fällen von großen Herstellern zu sehr hohen Preisen angeboten. Die
Systeme sind nicht sehr flexibel und benutzerspezifisch erweiterbar.

## Zielsetzung:
Das Ziel dieser Arbeit ist die Entwicklung eines Bussystems zur zuverlässigen Übertragung von 
Messdaten verschiedener Geber (Wind, Geschwindigkeit und Tiefe) sowie GPS-Daten. Mit Hilfe 
entsprechender Protokolle sollen diese Daten verarbeitet und über individuell 
konfigurierbare Displays visualisiert und ausgegeben werden.

### Datenverarbeitung
Der Pi kommuniziert über ein MCP2515 via SPI mit dem N2K-Datenbus.
Die Parameter Group Numbers (PGN) werden in dem parser.py Modul verwaltet. Die empfangenen 
Nachrichten werden in dem Modul nach ihrem PGN sortiert und deren Daten ausgelesen.

## Visualisierung (GUI) 

## Vorgehen:
Dieses Projekt wird auf einem Raspberry-Pi 5 mit 8GB umgesetzt. Ein Display wird via HDMI mit 
dem Raspberry-Pi verbunden und wird zur grafischen Darstellung und zur Steuerung der GUI verwendet.

### Skript
Der Code wird ausschließlich in Python programmiert ebenso die GUI. Dafür werden verschieden
Bibliotheken verwendet. Für den Download aller benütigten Bibliotheken, kann die Textdatei 
"requirements.txt" auf dem Pi aufgerufen werden. Das Skript wird über die main.py gestartet,
diese muss in einer Autostartroutine eingebunden werden, um den automatischen Start des 
Systems nach dem booten zu gewährleisten.

Alle Einstellungen werden in einer config.py vorgenommen und dort abgespeichert.


### Gehäuse

## Schlussworte

