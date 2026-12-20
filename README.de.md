# Bresser WSLink Local

[English](README.md) · [Technik und Umstieg](docs/README.de.md) · [FAQ · Schaltflächen, Diagnose und Fehlerbehebung](docs/FAQ.de.md)

[![Validate](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml/badge.svg)](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml)

Diese unabhängige Integration empfängt Wetterdaten per HTTP POST im Heimnetz. Home Assistant legt 25 Sensoren an und kann das Upload-Ziel der Station über TCP konfigurieren. Die Integration kann neben AWEKAS verwendet werden.

Die Integration nutzt eine bislang undokumentierte Funktion. WSLink 2.1.25 für Android zeigt beim getesteten Gerät vom Typ `001B` kein Home-Assistant-Ziel an. Die Station kann trotzdem JSON direkt an Home Assistant senden. Bei lokalem HTTP-Zugang entfällt der zusätzliche HTTPS-Proxy. [Details, Grenzen und Rückkehr zum Proxy](docs/README.de.md).

## Installation über HACS

1. [Repository in HACS öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=xpertsavenue&repository=ha_bresser_wslink&category=integration) oder unter HACS → ⋮ → Benutzerdefinierte Repositories die Adresse `https://github.com/xpertsavenue/ha_bresser_wslink` als Integration hinzufügen.
2. Bresser WSLink Local herunterladen und Home Assistant neu starten.
3. Unter Einstellungen → Geräte & Dienste die Integration hinzufügen und der Einrichtung unten ab Schritt 3 folgen.

## Kompatibilität

Lokale Custom Integration für Home Assistant ab 2024.12. Getestet mit Core 2024.12.5, simulierten TCP-Antworten und fünf aufgezeichneten HA100-Paketen eines Geräts vom Typ 001B. Für v0.1.3 hat ein Nutzer mit einer realen Station vom Typ 001B bestätigt, dass die Integration das Ziel schreibt und Home Assistant Wetterdaten empfängt. Andere Modelle und Firmwarestände können abweichen.

## Voraussetzungen

* Station und Home Assistant im vertrauenswürdigen LAN mit festen privaten IPv4-Adressen oder DHCP-Reservierungen. Station zur HA-Adresse über HTTP, HA zur Station über TCP 9000. Keine Portfreigaben ins Internet.
* Die Station sendet unverschlüsseltes HTTP mit Gerätekennungen. Ein reiner HTTPS-Port funktioniert nicht. Bei HA-Direktbetrieb mit TLS ist ein lokaler HTTP-Eingang erforderlich. Keine TLS-Einstellungen für den Test abschalten. Der Empfänger prüft die Quell-IP, das Modell und die MAC-Adresse. NAT oder ein Proxy mit abweichender Quell-IP kann den Empfang verhindern.
* Vorher HA sichern. Vorhandenes Proxy-Add-on und bisherige Sensoren vorerst behalten. WSLink und Wetterprobe schließen. Ein früheres YAML-Testpaket ist nicht erforderlich.

## Manuelle Installation und Einrichtung

1. [Release](https://github.com/xpertsavenue/ha_bresser_wslink/releases/latest) als ZIP herunterladen und entpacken und den enthaltenen Ordner custom_components/bresser_wslink nach /config/custom_components/bresser_wslink kopieren. manifest.json muss direkt darin liegen. Andere Integrationen im Ordner custom_components behalten.
2. Home Assistant neu starten. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach Bresser WSLink Local suchen. Bei Bedarf Browser neu laden.
3. Stations-IP, LAN-IP von Home Assistant, dessen HTTP-Port (meist 8123) und Intervall in Sekunden eingeben. Die Empfänger-IP muss von der Station aus erreichbar sein. Bei HA OS die Adresse des HA-Rechners verwenden. Der Port des Handytests gehört nicht hierher.
4. Die Einrichtung liest Geräteinfo, Firmware und die bisherigen 164 Byte HA-Konfiguration. Der Eintrag speichert diese Sicherung lokal. Das kann noch das Ziel des Handytests sein. Die Sicherung aus Wetterprobe wird nicht importiert.
5. Auf der Geräteseite unter Konfiguration einmal „Ziel auf Station speichern“ drücken. Die Integration erzeugt den lokalen Webhook-Pfad selbst. Sie schreibt nur bei Bedarf den HA-Block und vergleicht nach dem Schreiben alle 164 Byte. Der reguläre WSLink-Upload bleibt unverändert.
6. Bei 12 Sekunden Intervall etwa eine Minute warten. „Letzter Empfang“ muss regelmäßig fortschreiten. Temperatur und Feuchte mit der Anzeige vergleichen. Die Zustände werden nach drei ausgebliebenen Intervallen, frühestens nach 75 Sekunden, als nicht verfügbar markiert. Der letzte Zeitstempel bleibt sichtbar.

## Stationsziel prüfen

Unter **Diagnose → Stationsziel prüfen** liest Home Assistant die Station aus. Öffne anschließend die Glocke in Home Assistant. Die Benachrichtigung vergleicht Ziel, Aktivierung, Intervall und Pfad. Bei einem funktionierenden System genügt diese Prüfung nach dem Update. [Alle Schaltflächen und Ergebnisse erklärt](docs/FAQ.de.md).

## Sprache und Updates

Home Assistant zeigt die Namen der Sensoren, den Batteriestatus und die Schaltflächen auf Deutsch oder Englisch an. Die eindeutigen Kennungen bleiben erhalten. **Update von 0.1.0** — Bei direkten Vergleichen der Batteriezustände in Automationen bitte `Normal` durch `normal` und `Schwach` durch `low` ersetzen. Die deutschen Anzeigen bleiben unverändert.

[Umstieg, Wiederherstellung und technische Hinweise](docs/README.de.md)
