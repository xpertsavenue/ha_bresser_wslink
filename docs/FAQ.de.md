# Häufige Fragen zu Bresser WSLink Local

[Einrichtung](../README.de.md) · [Technik und Proxy](README.de.md) · [English](FAQ.md)

## Die Daten kommen an. Muss ich nach dem Update etwas speichern?

Nein. Bei einem funktionierenden System genügt **Stationsziel prüfen**. Ein Neustart schreibt keine Einstellungen. Die bisherigen Schaltflächen behalten ihre eindeutigen Kennungen. Selbst vergebene Anzeigenamen können weiter sichtbar sein.

## Welche Funktion verändert was?

| Ort und Funktion | Wirkung |
|---|---|
| Integrationseintrag → **⋮ → Neu konfigurieren** | Ändert die gewünschten Werte in Home Assistant. Liest die Station, schreibt noch nichts auf sie. |
| Gerät → Konfiguration → **Ziel auf Station speichern** | Früher „HA-Upload einrichten“. Aktiviert den separaten HA-Upload und überträgt IP, Port, Pfad und Intervall. |
| Gerät → Konfiguration → **Ursprüngliches Ziel wiederherstellen** | Früher „HA-Sicherung wiederherstellen“. Schreibt die bei der ersten Einrichtung ausgelesenen HA-Einstellungen auf die Station zurück. |
| Gerät → Diagnose → **Stationsziel prüfen** | Liest den aktuellen Stand. Ändert weder Station noch Sicherung oder Vergleichswerte. |
| Integrationseintrag → **Konfigurieren → Privaten Webhook-Pfad anzeigen** | Zeigt das in Home Assistant hinterlegte Ziel für eine manuelle Übertragung. Kein Kontakt zur Station. |

Zum Integrationseintrag gelangst du über **Einstellungen → Geräte & Dienste → Bresser WSLink Local**. Das Gerät erreichst du über den dortigen Gerätelink. Für die normale Einrichtung ist keine zusätzliche App nötig.

## Wie lese ich den Diagnosebericht?

Drücke **Stationsziel prüfen** und öffne die Benachrichtigungen über die Glocke. Jede Prüfung ersetzt den vorherigen Bericht für diese Station. Ein Bericht ist eine Momentaufnahme. Die Sprache richtet sich nach der Systemsprache von Home Assistant.

- **Station** zeigt die per TCP gelesenen Werte. **Home Assistant** zeigt die gewünschten Werte. Vergleiche Aktivierung, IPv4-Adresse, Port und Intervall. Ein Strich steht für eine leere oder nicht als IPv4 darstellbare Adresse. Unbekannte Intervallcodes erscheinen hexadezimal.
- **Webhook-Pfad** zeigt nur das Vergleichsergebnis. Auch bei gleicher IP und gleichem Port kann der Pfad falsch sein. Der private Schlüssel bleibt verborgen.
- **Alle 164 Byte** vergleicht den vollständigen HA-Block einschließlich Füllbytes. „Gleich“ bestätigt die Konfiguration. Ob Daten ankommen, zeigt der Sensor **Letzter Empfang**.
- **Vergleich mit erster Sicherung** vergleicht die Station mit ihrem Zustand vor der ersten Einrichtung. „Abweichend“ ist nach einer erfolgreichen Umstellung normal. Das ist kein Grund für eine Wiederherstellung.

Zeigt die Station Port 8080 und Home Assistant 8123, prüfe zuerst den tatsächlichen HTTP-Port deines Home Assistant. Stimmt das gewünschte Ziel, drücke **Ziel auf Station speichern** und prüfe erneut.

## Welche Adresse und welches Intervall wähle ich?

Die Stations-IP gehört der Wetterstation. Die Empfänger-IP gehört dem im LAN erreichbaren Home-Assistant-Rechner. Nutze feste Adressen oder DHCP-Reservierungen. TCP 9000 dient der Konfiguration. Auf dem HTTP-Port von Home Assistant, meist 8123, kommen die Messwerte an. Ein HTTPS-Port allein reicht nicht. Keine Portfreigabe ins Internet anlegen.

12, 60 und 300 Sekunden bestimmen den Abstand der Uploads. Die Sensoren können langsamer messen. Auch bei identischen Messwerten sollte **Letzter Empfang** fortschreiten.

## Was bedeutet „Externe Änderung prüfen“?

Eine App oder ein anderer Client hat seit dem letzten bestätigten Stand Werte geändert. Prüfe beide Ziele. Falls du die Änderung erkennst, bestätige **Aktuelle Einstellungen als Vergleich übernehmen**. Damit aktualisierst du nur die Vergleichsbasis. Drücke anschließend die gewünschte Schreibaktion. Die Station wird unmittelbar davor erneut geprüft. Bei unbekannten Änderungen abbrechen und die Stations-IP prüfen.

## Warum bleibt ein Sensor nicht verfügbar?

1. Prüfe **Letzter Empfang**. Ohne gültiges Paket bleibt der Sensor nicht verfügbar. Nach drei ausgebliebenen Intervallen, frühestens nach 75 Sekunden, werden die Messwerte als nicht verfügbar markiert. Der letzte Zeitstempel bleibt stehen.
2. Prüfe das Stationsziel. Bei „Station belegt“ WSLink und Wetterprobe schließen. Bei Verbindungsfehlern TCP 9000 vom Home-Assistant-Rechner zur Station prüfen.
3. Sind alle 164 Byte gleich, prüfe die Gegenrichtung von der Station zum lokalen HTTP-Port. Firewall, WLAN-Isolation, NAT und Proxy können die Zustellung oder Quell-IP beeinflussen. Home Assistant prüft Absender-IP, Modell HA100 und MAC-Adresse.
4. Aktualisiert sich der Zeitstempel, fehlt aber ein einzelner Wert, kann das zugehörige Feld im Paket fehlen. Die Diagnose ruft keine aktuellen Messwerte über TCP ab.

## Was tun bei abweichenden Werten nach dem Schreiben?

Die Integration sendet den Schreibbefehl einmal und liest bis zu dreimal nach. ON steht für Aktivierung, INTERVAL für das Intervall, PORT für den Port, IP für die Adresse und PATH für den Pfad. Prüfe die Station erneut, bevor du den Schreibvorgang wiederholst. Eine verlorene Bestätigung bedeutet nicht zwangsläufig, dass die Station nichts gespeichert hat.

## Wann brauche ich den privaten Pfad?

Nur wenn du die Station manuell einrichtest. In **Konfigurieren** kannst du das private Ziel separat anzeigen. Übernimm IP, Port, Intervall und den vollständigen Pfad einschließlich des ersten Schrägstrichs. In Wetterprobe den HA-Upload aktivieren und speichern. Den Testempfänger ausgeschaltet lassen. Teile weder den Pfad noch Screenshots davon. Danach mit **Stationsziel prüfen** vergleichen.

## Was wird wiederhergestellt? Was passiert beim Entfernen?

Die Sicherung gehört zum Integrationseintrag und enthält nur die ursprünglichen 164 Byte des HA-Ziels. Das kann ein leeres Ziel, ein deaktivierter Upload oder ein früherer Handytest sein. Die Wiederherstellung ist kein Werksreset. Sie verändert weder WLAN noch Kalibrierung, AWEKAS oder den regulären WSLink-Server. Der Empfang in Home Assistant kann dadurch enden.

Vor dem Entfernen bei Bedarf **Ursprüngliches Ziel wiederherstellen** drücken und den Vergleich mit der Sicherung prüfen. Das Löschen des Eintrags entfernt die Sicherung und den Webhook, lässt aber die Station unverändert. Ein früheres Proxy-Add-on musst du gegebenenfalls separat starten.

## Wie bleiben Monat und Jahr nach einem Stromausfall erhalten?

„Regen Monat“ und „Regen Jahr“ starten beim ersten Empfang mit dem jeweiligen Stationswert. Home Assistant speichert pro Station den letzten Rohwert und die lokale Summe. Zwei aufeinanderfolgende Werte unter dem letzten bestätigten Stand gelten als Reset. Bei 124,6 → 0 → 3 mm zeigt Home Assistant deshalb 127,6 mm. Am Monats- bzw. Jahreswechsel gilt wieder der neue Stationswert (Zeitzone von Home Assistant). Ein unveränderter positiver Stand kann in den ersten fünf Minuten des neuen Zeitraums kurz als nicht verfügbar erscheinen. Stelle die Stationsuhr passend ein.

**Bereits fehlende Mengen ergänzen**

1. Warte auf aktuelle Daten. Öffne in Home Assistant **Entwicklerwerkzeuge → Aktionen → Bresser WSLink Local → Niederschlagssumme setzen** (`bresser_wslink.set_precipitation_total`).
2. Wähle die Station und `month` (Monat) oder `year` (Jahr).
3. Gib den vollständigen heutigen Gesamtstand des gewählten Zeitraums in mm ein, einschließlich Regen seit dem Ausfall. Führe die Aktion bei Bedarf für den zweiten Zeitraum separat aus.

Die Aktion ändert nur den aktuellen lokalen Stand. Sie schreibt weder auf die Station noch rückwirkend in die Statistik. Home Assistant kann Korrekturen als Zuwachs oder Zählerreset verbuchen. Beim Entfernen des Integrationseintrags werden die lokalen Zähler gelöscht. Ein Neustart erhält sie.

Fehlende Messungen, ein bereits vor Installation verlorener Stand oder ein Reset ohne sichtbaren Rückgang lassen sich nicht rekonstruieren. Mehrere fehlerhafte niedrige Meldungen können einen Reset vortäuschen. Prüfe dann den Gesamtstand.
