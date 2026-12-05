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

Unter Linux installiert der Zusatz `--with-deps` bei Playwright bei Bedarf die Systembibliotheken für Chromium. Mit `--venue kitayamata --venue nakamachidai` können einzelne Einrichtungen ausgewählt werden. Der Zeitraum kann auf 1 bis 31 Tage eingestellt werden. Der Standard sind sieben Tage.

Die Berichte enthalten einen direkten Link zum jeweiligen Buchungsportal oder die Telefonnummer der Halle. Der Markdown-Bericht und die JSON-Daten stehen im Verzeichnis `reports/`. Bei Teilfehlern bleiben die erfolgreichen Ergebnisse erhalten, und der Prozess endet mit einem Fehlerstatus. Mit `python -m unittest -v` lassen sich die Tests ausführen.

## GitHub Actions

Der Workflow **Scan Tsuzuki courts** prüft kurzfristige Belegungspläne für heute und morgen zwischen 09:07 und 20:37 JST im Abstand von 30 Minuten. Um 09:19 JST und bei einem manuellen Start prüft er sieben Tage. Am 15. wird die Online-Freigabe für Kitayamata, Nakamachidai und Nakagawa Nishi geprüft, am 16. die Freigabe für Tsuzuki. Die drei Läufe starten jeweils um 10:02, 10:12 und 10:22 Uhr JST und prüfen den übernächsten Monat. GitHub kann geplante Starts verzögern. Der Bericht erscheint in der Workflow-Zusammenfassung. Beide Dateien stehen zusätzlich 14 Tage als Artefakt bereit.

## Vergabe und Lotterie

| Einrichtung | Lotterie | Freie Termine nach der Auslosung |
|---|---|---|
| [Kitayamata, Nakamachidai, Nakagawa Nishi](https://www.tsuzuki-koryu.org/nakamachidai/use_guide/) | 1.–10. für den übernächsten Monat, bis zu vier Blöcke pro Halle und Monat | Am 15. ab 10:00 online und am Schalter, ab 13:00 telefonisch. Ab sechs Tagen vor Nutzung telefonisch oder am Schalter ab 10:00, am Nutzungstag ab 09:00. |
| [Tsuzuki-Bezirkszentrum](https://www.yokohamashakyo.jp/tsuzuki-c/riyou/tourok/) | 1.–10. für den übernächsten Monat, bis zu zwei Blöcke. Ergebnis am 15. ab 10:00. | Am 16. ab 10:00 online, am 17. telefonisch und am 18. am Schalter. Ab sechs Tagen vor Nutzung am Schalter oder telefonisch. Abweichungen werden im Portal angekündigt. |
| [Tsuzuki Sports Center](https://yokohama-sport.jp/tsuzuki-sc-ysa/userguide/#dantai) | Vom 15. bis Monatsende zwei Monate vorher. Gewinn vom 3. bis 10. des Vormonats bestätigen. | Ab 11. des Vormonats um 07:00. Am Vortag und am Nutzungstag beim Sportzentrum anrufen. |
| [Higashiyamada](https://www.tsuzuki-koryu.org/higashiyamatasp/use_guide/) | 1.–15. des Vormonats persönlich. Ergebnis am 20., mit abweichender Frist bei Ruhetagen. | Aushang und Telefon. Am Nutzungstag ab 09:00, für den Folgetag ab 12:00. |
| [Okuma](https://www.tsuzuki-koryu.org/okumasp/use_guide/) | Gruppenantrag persönlich bis zum 15. des Vormonats. | Aktuelle Regelung in den Aushängen des Betreibers. |
| [Yokohama International Pool](https://yokohama-sport.jp/waterarena/subarena/) | Städtisches Portal für Gruppenbuchungen. | Im städtischen Portal prüfen. |

Zeiten in JST. Der Nutzer meldet sich zur Lotterie im Buchungsportal an. Der regelmäßige Crawler verwendet öffentliche Belegungspläne, soweit deren Betreiber automatisierte Abrufe erlauben. NexRes schließt derzeit automatische Kalenderabrufe aus. Das Sportportal lieferte der GitHub-Umgebung für die Crawler-Regeln HTTP 403. Der Bericht zeigt dann den direkten Link zur manuellen Prüfung und veröffentlicht verfügbare Aushänge auf den Betreiberseiten. Ein fehlender automatischer Zugriff ist kein Hinweis auf ausgebuchte Plätze.

## Projektprüfungen

Der Runner nutzt aktuelle Versionen von GitHub Checkout, Setup Python und Upload Artifact. Ruff prüft Python-Code bei Änderungen auf main. Lokal lassen sich die Prüfungen mit folgenden Befehlen ausführen:

    ruff check .
    actionlint
    python -m unittest -v

Die Quellenprüfung respektiert robots.txt. Ein externer Änderungsmonitor würde an denselben Quellengrenzen arbeiten. Konten und Zugangsdaten bleiben im Browser.


## Meldungen bei neuen Freigaben

Der Workflow vergleicht bestätigte Spielzeiten pro Halle und Datum mit dem vorherigen erfolgreichen Abruf dieses Datums. Er nutzt den ersten Abruf als Ausgangspunkt. Erst eine neu freigewordene Zeit löst eine Meldung unter [Court alerts](https://github.com/Somamill/tsuzuki-badminton-crawler/issues/2) aus. Bei Ausfällen bleibt der letzte bekannte Stand erhalten. Allgemeine Einzelspielzeiten und manuell zu prüfende Quellen lösen keine Freiplatzmeldung aus.
