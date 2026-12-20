# HA100 und der Wechsel vom Proxy

[Einrichtung](../README.de.md) · [English](README.md) · [FAQ · Schaltflächen, Diagnose und Fehlerbehebung](FAQ.de.md)

## Warum zeigt WSLink die Home-Assistant-Funktion nicht an?

**Diese Integration nutzt eine bislang undokumentierte Funktion der Wetterstation.** Bei der getesteten Bresser-Station vom Typ `001B` zeigt die Android-App WSLink 2.1.25 im Wetterserver-Menü keinen Eintrag für Home Assistant an. Im App-Code gibt es jedoch bereits eine eigene Seite mit dem Titel „Home Assistant“ und Befehle für ein separates Upload-Ziel.

Die Station selbst unterstützt diese Befehle. Im Test mit der Diagnose-App Wetterprobe ließ sich die zunächst leere Konfiguration auslesen, aktivieren und durch erneutes Auslesen bestätigen. Anschließend sendete die Station unter der Modellkennung `HA100` Wetterdaten als JSON per HTTP POST an den lokalen Testempfänger. Die Zeitstempel der fünf aufgezeichneten Pakete lagen jeweils zwölf Sekunden auseinander. Einzelne Sensoren können ihre Messwerte seltener aktualisieren.

Warum der Menüpunkt fehlt, ist offen. **Möglicherweise bereitet Bresser eine offizielle Home-Assistant-Anbindung vor.** Eine Ankündigung oder Zusage des Herstellers ist uns dazu nicht bekannt. Dieses Projekt ist unabhängig. Andere Modelle und Firmwareversionen können sich anders verhalten, und ein Firmwareupdate kann die Funktion verändern.

## Welche Vorteile hat der direkte Upload gegenüber einem Proxy?

Das [WSLink-Proxy-Add-on](https://github.com/schizza/wslink-addon) nimmt HTTPS-Anfragen der Station entgegen und leitet sie per HTTP an eine passende Integration in Home Assistant weiter. Beim direkten HA100-Upload empfängt Home Assistant die JSON-Daten selbst. Beide Wege können vollständig im Heimnetz laufen.

| Bereich | Mit WSLink-Proxy | Mit Bresser WSLink Local |
|---|---|---|
| Betrieb | Proxy-Add-on und empfangende Integration verwalten | Eine Integration empfängt die Daten und stellt 25 Sensoren bereit. Das zusätzliche Add-on und dessen Zertifikat entfallen. |
| Einrichtung | Das reguläre Upload-Ziel in WSLink auf den Proxy richten | Home Assistant erzeugt den Webhook-Pfad, überträgt das Ziel auf Knopfdruck und prüft die gespeicherten Werte. |
| Bestehender Wetterserver | Der Proxy belegt das dafür verwendete Serverziel. | Die Integration ändert nur das separate HA-Ziel. Ob beide Uploads parallel laufen, sollte am eigenen Gerät geprüft werden. |
| Rückkehr | Das vorherige Ziel bei Bedarf manuell eintragen | Die Integration sichert die ursprüngliche HA-Konfiguration und kann sie auf Knopfdruck wiederherstellen. |

**Wann lohnt es sich, den Proxy zu behalten?** Beim direkten Upload überträgt die Station Messwerte und Gerätekennungen unverschlüsselt. Wer HTTPS zwischen Station und Empfänger benötigt, Home Assistant ausschließlich über HTTPS betreibt oder eine Station ohne HA100-Unterstützung hat, sollte die bestehende Proxy-Lösung beibehalten. Für einen Wechsel empfiehlt sich ein [schrittweiser Test](#umstieg-und-rückkehr).

## Umstieg und Rückkehr

Vor dem Abschalten des Add-ons die neuen Entitäten in Dashboards und Automationen zuweisen. Alte IDs und Historien werden nicht automatisch übernommen. Bei erfolgreichem Test das Add-on zunächst nur stoppen und den Empfang erneut prüfen. Die Station kann weiterhin Uploads zum alten Ziel versuchen. Das reguläre Ziel bei Bedarf separat in WSLink abschalten. Nur dann den alten Dienst entfernen, wenn keine weiteren Geräte ihn benötigen.

Für einen anderen Port, ein anderes Intervall oder eine neue IP im Menü des Integrationseintrags „Neu konfigurieren“ wählen und danach erneut „Ziel auf Station speichern“ drücken. Bei Fehlern zunächst die Verbindung prüfen und die gleiche Aktion erneut ausführen. Eine inzwischen extern geänderte Konfiguration wird nicht ungefragt überschrieben.

Vor dem Löschen des Eintrags „Ursprüngliches Ziel wiederherstellen“ drücken. Dies stellt das HA-Ziel vom Zeitpunkt der ersten Einrichtung wieder her. Löschen allein ändert die Station nicht und entfernt die lokale Sicherung. Ein separat abgeschaltetes reguläres Upload-Ziel und das Proxy-Add-on gegebenenfalls wieder aktivieren.

## Technik

Der Webhook liest HTTP-POST-Daten als JSON unabhängig vom Content-Type. Nur der HA-Block wird geschrieben. 0x10 prüft Typ und Identität, 0x30 liest Firmware, 0x70 liest den HA-Block, 0x72 setzt ihn. Nach einem Neustart wird kein Schreibbefehl gesendet. Der Pfad und die Sicherung im HA-Konfigurationseintrag sind vertraulich.

25 Sensoren einschließlich letztem Empfang. Die Einheit für Wind (m/s), Niederschlag (mm), Strahlung (W/m²) und die Batteriecodes sind aus der regulären WSLink-API abgeleitet. Vor Verwendung in Automationen mit Anzeige und Referenzdaten vergleichen. Empfangsintervall und Messintervall sind unabhängig.

## Ziel nach einer manuellen Änderung übernehmen

WSLink und Wetterprobe schließen. In **Einstellungen → Geräte & Dienste → Bresser WSLink Local** am Eintrag **⋮ → Neu konfigurieren** wählen. Stations-IP, Home-Assistant-IP, HTTP-Port und Intervall prüfen. Bei einer Abweichung **Aktuelle Einstellungen als Vergleich übernehmen** bestätigen. Auch bei gleicher IP kann der Webhook-Pfad abweichen. Dann auf der Geräteseite **Ziel auf Station speichern** drücken. Die Integration liest vor dem Schreiben nochmals den aktuellen Stand. Die erste Sicherung bleibt erhalten.

## Manuelles Ziel bei abweichenden Werten

Am Integrationseintrag **Konfigurieren → Privaten Webhook-Pfad anzeigen** wählen. Die Ansicht zeigt nur die in Home Assistant gespeicherten Werte. Den Pfad vertraulich behandeln. In Wetterprobe **HA-Konfiguration laden**, dann IP, Port, Pfad und Intervall aus Home Assistant übernehmen, HA-Upload aktivieren und speichern. Den Testempfänger ausgeschaltet lassen. Anschließend den Empfang in Home Assistant prüfen. Bei späteren Änderungen zuerst den aktuellen Stand wie oben beschrieben übernehmen.
