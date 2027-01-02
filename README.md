<p align="center">
  <img src="docs/hero.svg" alt="Netzfreunde Tsuzuki — Badminton und Volleyball in Yokohama" width="1040">
</p>

<p align="center">
  <a href="https://github.com/Somamill/tsuzuki-badminton-crawler/actions/workflows/scan.yml"><img alt="Status des Hallenscans" src="https://github.com/Somamill/tsuzuki-badminton-crawler/actions/workflows/scan.yml/badge.svg"></a>
</p>

<p align="center">
  <a href="https://github.com/Somamill/tsuzuki-badminton-crawler/actions/workflows/scan.yml"><strong>Scanberichte</strong></a> ·
  <a href="https://github.com/Somamill/tsuzuki-badminton-crawler/issues/2"><strong>Neue Freigaben</strong></a> ·
  <a href="#hallen-und-buchungsportale"><strong>Hallen und Portale</strong></a>
</p>

Der Hallenfinder für Badminton und Volleyball im Yokohamaer Bezirk **Tsuzuki-ku (都筑区)**. Er sammelt Belegungsdaten und Betreiberhinweise, sofern die Quellen automatisierte Abrufe erlauben.

| Wann | Welche Zeiten im Bericht erscheinen |
| --- | --- |
| Montag–Freitag | Buchungsblöcke mit Start ab **18:00 Uhr** |
| Samstag und Sonntag | Alle veröffentlichten Blöcke |

Alle Zeiten sind in **Japan Standard Time (JST)**.

## Hallen und Buchungsportale

| Halle | Wo du nachsiehst |
| --- | --- |
| [Kitayamata · 北山田地区センター](https://www.tsuzuki-koryu.org/kitayamata/) | [Gemeinsames NexRes-Portal](https://portal.tsuzukikoryu-nexres.com/) und Betreiberhinweise |
| [Nakamachidai · 仲町台地区センター](https://www.tsuzuki-koryu.org/nakamachidai/) | [Gemeinsames NexRes-Portal](https://portal.tsuzukikoryu-nexres.com/) und Betreiberhinweise |
| [Nakagawa Nishi · 中川西地区センター](https://www.tsuzuki-koryu.org/nakagawanishi/) | [Gemeinsames NexRes-Portal](https://portal.tsuzukikoryu-nexres.com/) und Betreiberhinweise |
| [Tsuzuki · 都筑地区センター](https://www.yokohamashakyo.jp/tsuzuki-c/) | [Eigenes NexRes-Portal](https://portal.tsuzukicenter-nexres.com/) und Betreiberhinweise |
| [Tsuzuki Sports Center · 都筑スポーツセンター](https://yokohama-sport.jp/tsuzuki-sc-ysa/pickup/5380/) | Kurzfristige Gruppenbelegung für Halle 1 und 2. Längerfristig über das [Stadtportal](https://www.shisetsu.city.yokohama.lg.jp/user/Home). |
| [Higashiyamada · 東山田スポーツ会館](https://www.tsuzuki-koryu.org/higashiyamatasp/) | Aushänge und telefonische Auskunft |
| [Okuma · 大熊スポーツ会館](https://www.tsuzuki-koryu.org/okumasp/) | Aushänge und Auskunft beim Betreiber |
| [Yokohama International Pool · 横浜国際プール](https://yokohama-sport.jp/waterarena/subarena/) | Drei Badmintonfelder und ein Volleyballfeld in der Sub-Arena. Gruppenbuchung über das [Stadtportal](https://www.shisetsu.city.yokohama.lg.jp/user/Home). |

> [!IMPORTANT]
> **Live-Belegung kann manuelle Prüfung erfordern.** NexRes schließt automatisierte Kalenderabrufe aus. Beim Sportportal konnte der GitHub-Runner die Crawler-Regeln nicht abrufen (HTTP 403). In beiden Fällen verweist der Bericht auf den Betreiber. Eine nicht abrufbare Halle gilt als unbekannt.

Für Volleyball in den vier Bezirkszentren zählt ein Block erst als frei, wenn alle drei Hallendrittel für dieselbe Zeit verfügbar sind. Allgemeine Einzelspielzeiten stehen gesondert im Bericht. Die Buchung selbst erfolgt beim Betreiber.

Grundlage ist das [Einrichtungsverzeichnis des Bezirks](https://www.city.yokohama.lg.jp/tsuzuki/kusei/shiteikanrisha/siteikanri-houkoku.html). [Schulhallen](https://www.city.yokohama.lg.jp/kurashi/kyodo-manabi/shogaigakushu/gakushu/kaiho/koutei.html) haben ein eigenes Vergabesystem. Für [Tsuda](https://cgi.city.yokohama.lg.jp/shimin/chikucenter/center.php?d=c10500) ist kein Spielfeld belegt.

## Vergabe und Lotterie

| Einrichtung | Lotterie | Freie Termine nach der Auslosung |
|---|---|---|
| [Kitayamata, Nakamachidai, Nakagawa Nishi](https://www.tsuzuki-koryu.org/nakamachidai/use_guide/) | 1.–10. für den übernächsten Monat, bis zu vier Blöcke pro Halle und Monat | Am 15. ab 10:00 online und am Schalter, ab 13:00 telefonisch. Ab sechs Tagen vor Nutzung telefonisch oder am Schalter ab 10:00, am Nutzungstag ab 09:00. |
| [Tsuzuki-Bezirkszentrum](https://www.yokohamashakyo.jp/tsuzuki-c/riyou/tourok/) | 1.–10. für den übernächsten Monat, bis zu zwei Blöcke. Ergebnis am 15. ab 10:00. | Am 16. ab 10:00 online, am 17. telefonisch und am 18. am Schalter. Ab sechs Tagen vor Nutzung am Schalter oder telefonisch. Abweichungen werden im Portal angekündigt. |
| [Tsuzuki Sports Center](https://yokohama-sport.jp/tsuzuki-sc-ysa/userguide/#dantai) | Vom 15. bis Monatsende zwei Monate vorher. Gewinn vom 3. bis 10. des Vormonats bestätigen. | Ab 11. des Vormonats um 07:00. Am Vortag und am Nutzungstag beim Sportzentrum anrufen. |
| [Higashiyamada](https://www.tsuzuki-koryu.org/higashiyamatasp/use_guide/) | 1.–15. des Vormonats persönlich. Ergebnis am 20., mit abweichender Frist bei Ruhetagen. | Aushang und Telefon. Am Nutzungstag ab 09:00, für den Folgetag ab 12:00. |
| [Okuma](https://www.tsuzuki-koryu.org/okumasp/use_guide/) | Gruppenantrag persönlich bis zum 15. des Vormonats. | Aktuelle Regelung in den Aushängen des Betreibers. |
| [Yokohama International Pool](https://yokohama-sport.jp/waterarena/subarena/) | Städtisches Portal für Gruppenbuchungen. | Im städtischen Portal prüfen. |

## Scans und Meldungen

| Lauf | Abdeckung |
| --- | --- |
| Alle 30 Minuten, 09:07–20:37 | Heute und morgen |
| Täglich 09:19 und manuell | Sieben Tage |
| Am 15. und 16. jeweils 10:02, 10:12 und 10:22 | Übernächster Monat bei den Bezirkszentren mit Freigabe am jeweiligen Tag |

Der erste erfolgreiche Scan je Halle und Datum setzt den Ausgangspunkt. Neu freigewordene Zeiten erscheinen unter [Court alerts](https://github.com/Somamill/tsuzuki-badminton-crawler/issues/2). Fällt eine Quelle aus, bleibt der letzte bekannte Stand erhalten. Den Markdown-Bericht und die JSON-Datei findest du 14 Tage lang als Artefakt im [jeweiligen Lauf](https://github.com/Somamill/tsuzuki-badminton-crawler/actions/workflows/scan.yml). Geplante GitHub-Läufe können sich verzögern.

## Lokal starten

Voraussetzung ist Python 3.10 oder neuer.

```bash
git clone https://github.com/Somamill/tsuzuki-badminton-crawler.git
cd tsuzuki-badminton-crawler
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python crawler.py --days 7
```

Die Ergebnisse liegen in `reports/`. Mit `--venue kitayamata --venue nakamachidai` lässt sich der Scan eingrenzen. `--days` akzeptiert 1 bis 31 Tage. Unter Linux installiert `python -m playwright install --with-deps chromium` bei Bedarf auch die Systembibliotheken.

<details>
<summary>Projektprüfungen</summary>

```bash
python -m unittest -v
ruff check .
actionlint
```

</details>

## Optionale Kalenderdatei (keine Buchung)

`python calendar_export.py reports/availability.json reports/court-options.ics` exportiert ausschließlich beobachtete, noch nicht begonnene freie Hallenblöcke aus einem frischen JSON-Bericht (standardmäßig maximal 120 Minuten alt). Fehlerhafte, nicht überprüfte, manuelle und Einzelspiel-Zeiten bleiben ausgeschlossen. Beide Sportarten für denselben Hallenblock werden in einem Eintrag zusammengefasst. Die Datei ist eine lokale, unverbindliche Momentaufnahme (`TENTATIVE`, transparent; stabile UID), keine Reservierung, kein abonnierter Kalender und keine automatische Kalenderänderung. Importiere sie bewusst in einen separaten Options-Kalender und prüfe vor einer Buchung die Betreiberseite. Bei einem neuen Export ersetzt du die frühere Momentaufnahme; das Skript löscht keine alten Einträge in einem Kalenderkonto. Mit `--max-age-minutes` kannst du die zulässige Aktualität innerhalb eines Tages wählen. Tests: `python -m unittest -v test_calendar_export`.
