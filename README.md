# Badminton und Volleyball in Tsuzuki-ku

Dieser Crawler prüft öffentliche Hallen in Yokohamas Bezirk 都筑区. Er zeigt Montag bis Freitag ausschließlich Buchungsblöcke mit Start um 18:00 Uhr oder später sowie Samstag und Sonntag alle Zeiten. Alle Angaben gelten in Japan Standard Time (JST).

| Einrichtung | Was geprüft wird |
|---|---|
| [Kitayamata 北山田地区センター](https://www.tsuzuki-koryu.org/kitayamata/) | Drei Hallendrittel im NexRes-Belegungsplan |
| [Nakamachidai 仲町台地区センター](https://www.tsuzuki-koryu.org/nakamachidai/) | Drei Hallendrittel im NexRes-Belegungsplan |
| [Nakagawa Nishi 中川西地区センター](https://www.tsuzuki-koryu.org/nakagawanishi/) | Drei Hallendrittel im NexRes-Belegungsplan |
| [Tsuzuki 都筑地区センター](https://www.yokohamashakyo.jp/tsuzuki-c/) | Drei Hallendrittel im NexRes-Belegungsplan. Die Halle liegt im selben Gebäude wie つづき緑寿荘. |
| [Tsuzuki Sports Center 都筑スポーツセンター](https://yokohama-sport.jp/tsuzuki-sc-ysa/pickup/5380/) | Gruppenbelegung für heute und morgen in Halle 1 und 2. Der Bericht verlinkt die Zeitpläne für Einzelspiel. |
| [Higashiyamada 東山田スポーツ会館](https://www.tsuzuki-koryu.org/higashiyamatasp/) | Öffentliche Aushänge und Nutzungszeiten. Aktuelle freie Zeiten telefonisch. |
| [Okuma 大熊スポーツ会館](https://www.tsuzuki-koryu.org/okumasp/) | Öffentliche Aushänge und Nutzungszeiten. Aktuelle freie Zeiten beim Betreiber prüfen. |
| [Yokohama International Pool 横浜国際プール](https://yokohama-sport.jp/waterarena/subarena/) | Drei Badmintonfelder und ein Volleyballfeld in der Sub-Arena. Der Bericht verlinkt das Buchungsportal für die aktuelle Belegung. |

Für Volleyball in den vier Bezirkszentren zeigt der Bericht einen Termin, wenn alle drei Hallendrittel für denselben Block frei ausgewiesen werden. Das ist ein konservativer Filter. Die zulässige Hallengröße und Gruppenvoraussetzungen stehen in den Nutzungsregeln des Betreibers. Allgemeine Einzelspielzeiten werden als solche angezeigt. Sportart und freie Plätze sind an der Rezeption zu bestätigen. Der Crawler speichert keine Gruppennamen und führt keine Buchungen durch.

Der Abgleich mit dem [Einrichtungsverzeichnis von Tsuzuki-ku](https://www.city.yokohama.lg.jp/tsuzuki/kusei/shiteikanrisha/siteikanri-houkoku.html) erfasst die Hallen der Bezirkszentren und Sportvereinsheime. Für das [Tsuda-Bezirkszentrum](https://cgi.city.yokohama.lg.jp/shimin/chikucenter/center.php?d=c10500) ist kein Spielfeld belegt. [Schulhallen](https://www.city.yokohama.lg.jp/kurashi/kyodo-manabi/shogaigakushu/gakushu/kaiho/koutei.html) laufen über ein eigenes Programm und sind hier nicht auf Feldebene erfasst.

## Lokal starten

Python 3.10 oder neuer verwenden.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m playwright install chromium
    python crawler.py --days 7

Unter Linux installiert der Zusatz `--with-deps` bei Playwright bei Bedarf die Systembibliotheken für Chromium. Mit `--venue kitayamata --venue nakamachidai` können einzelne Einrichtungen ausgewählt werden. Der Zeitraum kann auf 1 bis 14 Tage eingestellt werden. Der Standard sind sieben Tage.

Die Berichte enthalten einen direkten Link zum jeweiligen Buchungsportal oder die Telefonnummer der Halle. Der Markdown-Bericht und die JSON-Daten stehen im Verzeichnis `reports/`. Bei Teilfehlern bleiben die erfolgreichen Ergebnisse erhalten, und der Prozess endet mit einem Fehlerstatus. Mit `python -m unittest -v` lassen sich die Tests ausführen.

## GitHub Actions

Der Workflow **Scan Tsuzuki courts** ist für 10:25 und 18:25 Uhr JST konfiguriert und lässt sich manuell starten. Der lesbare Bericht erscheint in der Zusammenfassung des Laufs. Beide Dateien stehen zusätzlich 14 Tage als Artefakt bereit.
