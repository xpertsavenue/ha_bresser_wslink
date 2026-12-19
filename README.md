# Bresser WSLink Local

[![Validate](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml/badge.svg)](https://github.com/xpertsavenue/ha_bresser_wslink/actions/workflows/validate.yml)

Diese unabhängige Integration empfängt Wetterdaten per HTTP POST im Heimnetz. Home Assistant legt 25 Sensoren an und kann das Upload-Ziel der Station über TCP konfigurieren. Die Integration kann neben AWEKAS verwendet werden.

## Installation über HACS

1. [Repository in HACS öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=xpertsavenue&repository=ha_bresser_wslink&category=integration) oder unter HACS → ⋮ → Benutzerdefinierte Repositories die Adresse `https://github.com/xpertsavenue/ha_bresser_wslink` als Integration hinzufügen.
2. Bresser WSLink Local herunterladen und Home Assistant neu starten.
3. Unter Einstellungen → Geräte & Dienste die Integration hinzufügen und der Einrichtung unten ab Schritt 3 folgen.

## Kompatibilität

Lokale Custom Integration für Home Assistant ab 2024.12. Getestet mit Core 2024.12.5, simulierten TCP-Antworten und fünf aufgezeichneten HA100-Paketen eines Geräts vom Typ 001B. Andere Firmwarestände und der Betrieb an echter Hardware sind ungeprüft.

## Voraussetzungen

* Station und Home Assistant im vertrauenswürdigen LAN mit festen privaten IPv4-Adressen oder DHCP-Reservierungen. Station zur HA-Adresse über HTTP, HA zur Station über TCP 9000. Keine Portfreigaben ins Internet.
* Die Station sendet unverschlüsseltes HTTP mit Gerätekennungen. Ein reiner HTTPS-Port funktioniert nicht. Bei HA-Direktbetrieb mit TLS ist ein lokaler HTTP-Eingang erforderlich. Keine TLS-Einstellungen für den Test abschalten. Der Empfänger prüft die Quell-IP, das Modell und die MAC-Adresse. NAT oder ein Proxy mit abweichender Quell-IP kann den Empfang verhindern.
* Vorher HA sichern. Vorhandenes Proxy-Add-on und bisherige Sensoren vorerst behalten. WSLink und Wetterprobe schließen. Ein früheres YAML-Testpaket ist nicht erforderlich.

## Manuelle Installation und Einrichtung

1. ZIP entpacken und den enthaltenen Ordner custom_components/bresser_wslink nach /config/custom_components/bresser_wslink kopieren. manifest.json muss direkt darin liegen. Andere Integrationen im Ordner custom_components behalten.
2. Home Assistant neu starten. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach Bresser WSLink Local suchen. Bei Bedarf Browser neu laden.
3. Stations-IP, LAN-IP von Home Assistant, dessen HTTP-Port (meist 8123) und Intervall in Sekunden eingeben. Die Empfänger-IP muss von der Station aus erreichbar sein. Bei HA OS die Adresse des HA-Rechners verwenden. Der Port des Handytests gehört nicht hierher.
4. Die Einrichtung liest Geräteinfo, Firmware und die bisherigen 164 Byte HA-Konfiguration. Der Eintrag speichert diese Sicherung lokal. Das kann noch das Ziel des Handytests sein. Die Sicherung aus Wetterprobe wird nicht importiert.
5. Auf der Geräteseite unter Konfiguration einmal „HA-Upload einrichten“ drücken. Die Integration erzeugt den lokalen Webhook-Pfad selbst. Sie schreibt nur bei Bedarf den HA-Block und vergleicht nach dem Schreiben alle 164 Byte. Der reguläre WSLink-Upload bleibt unverändert.
6. Bei 12 Sekunden Intervall etwa eine Minute warten. „Letzter Empfang“ muss regelmäßig fortschreiten. Temperatur und Feuchte mit der Anzeige vergleichen. Die Zustände werden nach drei ausgebliebenen Intervallen, frühestens nach 75 Sekunden, als nicht verfügbar markiert. Der letzte Zeitstempel bleibt sichtbar.

## Umstieg und Rückkehr

Vor dem Abschalten des Add-ons die neuen Entitäten in Dashboards und Automationen zuweisen. Alte IDs und Historien werden nicht automatisch übernommen. Bei erfolgreichem Test das Add-on zunächst nur stoppen und den Empfang erneut prüfen. Die Station kann weiterhin Uploads zum alten Ziel versuchen. Das reguläre Ziel bei Bedarf separat in WSLink abschalten. Nur dann den alten Dienst entfernen, wenn keine weiteren Geräte ihn benötigen.

Für einen anderen Port, ein anderes Intervall oder eine neue IP im Menü des Integrationseintrags „Neu konfigurieren“ wählen und danach erneut „HA-Upload einrichten“ drücken. Bei Fehlern zunächst die Verbindung prüfen und die gleiche Aktion erneut ausführen. Eine inzwischen extern geänderte Konfiguration wird nicht ungefragt überschrieben.

Vor dem Löschen des Eintrags „HA-Sicherung wiederherstellen“ drücken. Dies stellt das HA-Ziel vom Zeitpunkt der ersten Einrichtung wieder her. Löschen allein ändert die Station nicht und entfernt die lokale Sicherung. Ein separat abgeschaltetes reguläres Upload-Ziel und das Proxy-Add-on gegebenenfalls wieder aktivieren.

## Technik

Der Webhook liest HTTP-POST-Daten als JSON unabhängig vom Content-Type. Nur der HA-Block wird geschrieben. 0x10 prüft Typ und Identität, 0x30 liest Firmware, 0x70 liest den HA-Block, 0x72 setzt ihn. Nach einem Neustart wird kein Schreibbefehl gesendet. Der Pfad und die Sicherung im HA-Konfigurationseintrag sind vertraulich.

25 Sensoren einschließlich letztem Empfang. Die Einheit für Wind (m/s), Niederschlag (mm), Strahlung (W/m²) und die Batteriecodes sind aus der regulären WSLink-API abgeleitet. Vor Verwendung in Automationen mit Anzeige und Referenzdaten vergleichen. Empfangsintervall und Messintervall sind unabhängig.
