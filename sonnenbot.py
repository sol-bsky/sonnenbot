#!/usr/bin/env python3
"""
SONNENZEITEN-BOT  –  Version 4.0 (Stand 28.11.2026)
====================================================

WAS MACHT DIESES PROGRAMM?
    Es berechnet für beliebig viele Orte die Sonnenzeiten und veröffentlicht
    sie als Post auf Bluesky. Jeder Ort hat dafür sein eigenes Bluesky-Konto.
    Jeder Ort bekommt zwei Posts pro Tag:
      * MORGENPOST um 07:00 Uhr Ortszeit: die Zeiten für HEUTE
      * ABENDPOST  um 17:00 Uhr Ortszeit: die Zeiten für MORGEN
    Ein Post enthält:
      * Sonnenaufgang, Sonnenmittag, Sonnenuntergang und Tageslänge
      * die drei Dämmerungsarten (bürgerlich, nautisch, astronomisch),
        jeweils morgens und abends
      * um wie viele Sekunden Sonnenaufgang und Sonnenuntergang später oder
        früher liegen als am Tag davor (Morgenpost: als gestern,
        Abendpost: als heute)
      * in der ersten Zeile das passende Datum mit dem Wort "today" oder
        "tomorrow" und die Zeitzone, z. B. "(UTC+1)"
    Der Text ist immer ENGLISCH und höchstens 300 Zeichen lang.

WAS IST NEU IN VERSION 4.0?
    Bisher brauchte jeder Ort eine eigene Programmdatei, ein eigenes
    GitHub-Repository und eigene Secrets. Jetzt gibt es EIN Programm für
    alle Orte:
      * Die Orte stehen in der Tabelle orte.csv (Name, Koordinaten und
        Zeitzone). Einen Ort ergänzen oder ändern heißt: eine Zeile der
        Tabelle ändern. Am Programm selbst ändert sich nichts.
      * Die Zugangsdaten aller Konten stehen in EINEM GitHub-Secret namens
        BSKY_KONTEN: eine Zeile je Ort mit Kurzname, Handle und App-Passwort.
      * Die Zeitzonen bleiben richtig. Der Zeitplan startet das Programm
        jede Stunde um :55 Uhr (UTC). Das Programm schaut dann, bei welchen
        Orten zur nächsten vollen Stunde gerade 07:00 oder 17:00 Uhr
        Ortszeit ist, und postet nur für diese. Sommerzeit und unterschied-
        liche Zeitzonen sind dabei von selbst berücksichtigt.
      * Doppelposts werden verhindert: Das Programm prüft vor jedem Post,
        ob es ihn auf dem Konto schon gibt. Fällt ein Lauf bei GitHub aus,
        holt der nächste Lauf den Post etwa eine Stunde später nach.
      * Ein Fehler bei einem Ort (z. B. ein falsches Passwort) hält die
        anderen Orte nicht auf. Am Ende steht eine Zusammenfassung.
      * Mitteilungen: Mit --modus mitteilung --text "..." veröffentlichst du
        einen frei formulierten englischen Text auf allen (oder ausgewählten)
        Konten, z. B. die Ankündigung eines Testlaufs.

SO LIEST DU DIESE DATEI:
    * Zeilen, die mit # beginnen, sind Kommentare. Sie erklären den Code
      und werden von Python ignoriert.
    * Text zwischen dreifachen Anführungszeichen, so wie dieser hier ganz
      oben oder direkt unter dem Namen einer Funktion, ist ebenfalls eine
      Erklärung (Fachwort: Docstring).
    * Python liest die Datei von oben nach unten. Die Abschnitte 1 bis 8
      legen Einstellungen und Werkzeuge ("Funktionen") bereit. Erst das
      Hauptprogramm (Abschnitt 9) setzt sie nacheinander ein.
    * Die Rechenformeln in Abschnitt 3 musst du nicht verstehen. Wichtig
      sind nur die Einstellungen in Abschnitt 2 und die Tabelle orte.csv.

ZUGANGSDATEN (stehen NICHT in dieser Datei und nicht in der Tabelle):
    Das Programm liest sie aus der Umgebungsvariablen BSKY_KONTEN. Bei
    GitHub kommt sie aus dem Secret gleichen Namens. Der Inhalt hat eine
    Zeile je Ort, alles durch Leerzeichen getrennt:
        kurzname  handle  app-passwort
    Beispiel:
        konstanz  konstanz-sonne.bsky.social  abcd-efgh-ijkl-mnop
    Der Kurzname ist derselbe wie in der Tabelle orte.csv. Das App-Passwort
    legst du in Bluesky an (Einstellungen -> Datenschutz und Sicherheit ->
    App-Passwörter). Es ist NICHT dein normales Passwort.
    Optional: BSKY_PDS_URL (Standard: https://bsky.social). Das ist die
    Adresse des Bluesky-Servers. Du brauchst sie nur für Tests.

AUFRUF (in der Kommandozeile):
    python3 sonnenbot.py                  planmäßiger Lauf (so ruft GitHub ihn
                                          auf): postet für alle Orte, bei
                                          denen es gleich 07:00 bzw. 17:00 Uhr
                                          Ortszeit ist
    python3 sonnenbot.py --dry-run        nur anzeigen, nichts posten
    python3 sonnenbot.py --modus plan     dasselbe wie ohne Angabe
    python3 sonnenbot.py --modus heute    Posts für HEUTE sofort bauen/posten
    python3 sonnenbot.py --modus morgen   Posts für MORGEN sofort bauen/posten
    python3 sonnenbot.py --modus auto     je Ort: vor 12:00 Uhr Ortszeit
                                          heute, danach morgen
    python3 sonnenbot.py --modus pruefen  Tabelle, Konten und Logins prüfen
                                          (postet nie etwas)
    python3 sonnenbot.py --modus mitteilung --text "Test run tomorrow, 07:00 local time."
                                          denselben englischen Text (höchstens 300
                                          Zeichen) auf allen gewählten Konten
                                          posten. Im Text wird {ort} durch den
                                          Ortsnamen ersetzt und \n durch einen
                                          Zeilenumbruch. Zuerst mit --dry-run
                                          ansehen!
    python3 sonnenbot.py --orte konstanz,berlin   nur diese Orte (alle Modi)
    python3 sonnenbot.py --date 2026-12-21        für ein bestimmtes Datum
    python3 sonnenbot.py --heute 2026-12-20       so tun, als wäre heute
                                                  dieser Tag (nur Tests)
    python3 sonnenbot.py --jetzt 2026-12-20T05:55:00Z   so tun, als wäre es
                                          jetzt diese Weltzeit (nur Tests)
    python3 sonnenbot.py --nicht-warten   nicht bis zur vollen Stunde warten
    python3 sonnenbot.py --erzwingen      auch posten, wenn es den Post auf dem
                                          Konto schon gibt (Doppelpost-Schutz
                                          aus)
    python3 sonnenbot.py --tabelle ORTE.csv --konten-datei KONTEN.txt
                                          andere Dateien statt orte.csv und
                                          BSKY_KONTEN (nur Tests)
    python3 sonnenbot.py --version        Versionsnummer anzeigen

VERSIONSVERLAUF:
    4.0 (28.11.2026)  Ein Programm für alle Orte: Orte-Tabelle orte.csv, ein
                      Secret BSKY_KONTEN für alle Konten, stündlicher Lauf mit
                      Zeitzonen-Prüfung je Ort, Doppelpost-Schutz mit
                      Nachholen verpasster Posts, Fehler je Ort getrennt,
                      Prüfmodus (--modus pruefen), Mitteilungen an alle Konten
                      (--modus mitteilung).
                      Die Texte der Posts sind unverändert gegenüber 3.3.
    3.3 (23.11.2026)  Polartag und Polarnacht: Geht die Sonne den ganzen Tag
                      weder auf noch unter, steht bei der Tageslänge
                      "24 h 00 min (midnight sun)" bzw. "0 h 00 min
                      (polar night)" statt eines Strichs. Für Orte ohne
                      Polartag ändert sich nichts. Die Dateien sind außerdem
                      auf Orte in anderen Zeitzonen vorbereitet.
    3.2 (20.11.2026)  Kürzere Vergleiche bei Sonnenaufgang und Sonnenuntergang:
                      "(63 s later)" statt "(63 s later than today)". Damit
                      bleiben auch lange Sommer-Posts unter 300 Zeichen und
                      behalten ihre Erklärzeile "(+1) = next day".
    3.1 (19.11.2026)  Automatischer Wechsel zwischen Winterzeit (UTC+1) und
                      Sommerzeit (UTC+2): Das Programm rechnet jetzt mit
                      Zeitzonen-Regeln. Die erste Zeile des Posts nennt
                      die gültige Zeitzone. Die Sekunden-Vergleiche bleiben
                      auch an Tagen der Zeitumstellung richtig. Die Zeile
                      "(+1) = next day" ist kürzer als früher, damit auch
                      lange Sommer-Posts unter 300 Zeichen bleiben.
    3.0 (19.11.2026)  Zwei Posts pro Tag: Morgenpost (heute) und Abendpost
                      (morgen). Datum mit "today"/"tomorrow" in der ersten
                      Zeile. Vergleich mit gestern (Morgenpost) bzw. heute
                      (Abendpost). Neue Optionen --modus und --heute.
    2.0 (19.11.2026)  Post jetzt auf Englisch. Neu: Sonnenaufgang und
                      Sonnenuntergang mit Sekunden-Vergleich zu heute.
                      Ausführliche deutsche Kommentare. Option --version.
    1.0 (18.11.2026)  Erste Fassung: Sonnenzeiten für Konstanz in UTC+1,
                      Post auf Deutsch.
"""

# ==========================================================================
# ABSCHNITT 1: Werkzeuge laden (Imports)
# --------------------------------------------------------------------------
# Python bringt viele fertige Werkzeuge mit, die man erst "importieren"
# muss, bevor man sie benutzen kann. Wir brauchen nur Werkzeuge aus der
# Standardbibliothek. Du musst also nichts extra installieren.
# ==========================================================================
from __future__ import annotations  # erlaubt moderne Typangaben auch in älteren Python-Versionen

import argparse        # liest Optionen wie --dry-run aus der Kommandozeile
import json            # wandelt Daten ins JSON-Format um (die "Sprache" von Bluesky)
import math            # Rechenfunktionen: sin, cos, acos, radians, ...
import os              # liest Umgebungsvariablen (hier: die Zugangsdaten)
import re              # "reguläre Ausdrücke": Muster für Textprüfungen
import sys             # Programmende und Ausgabekanäle
import time            # Pausen (warten bis zur vollen Stunde, zwischen Posts)
import urllib.error    # Fehlerarten bei Zugriffen aufs Internet
import urllib.parse    # baut Internetadressen mit Parametern zusammen
import urllib.request  # schickt Anfragen ins Internet (hier: an Bluesky)

# Aus dem Modul "dataclasses" brauchen wir @dataclass: eine bequeme Art,
# kleine "Datenbehälter" zu bauen (hier: ein Ort mit Name, Position usw.).
# "field" brauchen wir, um beim Konto das Passwort aus Ausgaben herauszuhalten.
from dataclasses import dataclass, field

# Aus dem Modul "datetime" brauchen wir vier Bausteine:
#   date      = ein Kalendertag ohne Uhrzeit (z. B. 19.11.2026)
#   datetime  = ein genauer Zeitpunkt mit Datum und Uhrzeit
#   timedelta = eine Zeitspanne (z. B. 1 Tag oder 30 Sekunden)
#   timezone  = eine feste Zeitzone (wir brauchen nur die Weltzeit UTC)
from datetime import date, datetime, timedelta, timezone

# "Path" ist ein Werkzeug für Dateipfade (hier: wo liegt orte.csv?).
from pathlib import Path

# Aus dem Modul "zoneinfo" brauchen wir ZoneInfo: eine Zeitzone MIT Regeln.
# Sie kennt die Termine der Sommerzeit und rechnet deshalb im Sommer und im
# Winter jeweils richtig.
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


# ==========================================================================
# ABSCHNITT 2: Einstellungen (hier darfst du etwas ändern)
# --------------------------------------------------------------------------
# Hier stehen alle Werte, die du anpassen kannst. Die Namen in GROSS-
# BUCHSTABEN sind "Konstanten": Werte, die sich während des Programmlaufs
# nicht mehr ändern. Die ORTE selbst stehen nicht hier, sondern in der
# Tabelle orte.csv.
# ==========================================================================

# Versionsnummer dieses Programms (wird bei --version angezeigt).
VERSION = "4.0"

# UTC ist die Weltzeit. Sie dient im Programm als gemeinsame Grundlage.
UTC = timezone.utc

# Zu welcher Ortszeit soll gepostet werden? Angabe in vollen Stunden.
#   MORGEN_STUNDE = 7   -> Morgenpost um 07:00 Uhr Ortszeit (Zeiten für heute)
#   ABEND_STUNDE  = 17  -> Abendpost um 17:00 Uhr Ortszeit (Zeiten für morgen)
MORGEN_STUNDE = 7
ABEND_STUNDE = 17

# Nachholen: Fällt ein Lauf bei GitHub aus oder kommt er viel zu spät, holt
# der nächste Lauf den Post nach. Diese Zahl sagt, wie viele volle Stunden
# nach der Postzeit noch nachgeholt wird. 1 bedeutet: Ein Lauf, der bis etwa
# 08:50 Uhr Ortszeit beginnt, holt den Morgenpost noch nach (Abendpost: bis
# etwa 18:50 Uhr). 0 schaltet das Nachholen aus. Ein Post, den es auf dem
# Konto schon gibt, wird NIE doppelt gepostet.
NACHHOLEN_STUNDEN = 1

# Der Zeitplan startet das Programm um :55 Uhr UTC, also fünf Minuten VOR der
# vollen Stunde. Beginnt ein Lauf in einer Minute ab dieser Zahl, gilt die
# NÄCHSTE volle Stunde als Zielzeit (das Programm wartet dann bis dahin).
# Beginnt er früher in der Stunde, hat GitHub ihn verspätet gestartet. Dann
# gilt die laufende volle Stunde als Zielzeit und es wird sofort gepostet.
ZIEL_AB_MINUTE = 50

# So lange wartet das Programm höchstens auf die volle Stunde (in Sekunden).
MAX_WARTEN_SEKUNDEN = 20 * 60

# Kleine Pause zwischen zwei Konten (in Sekunden), um Bluesky zu schonen.
PAUSE_ZWISCHEN_POSTS = 1.0

# Wo liegt die Tabelle der Orte? Standard: Die Datei orte.csv im selben
# Ordner wie dieses Programm.
TABELLE_STANDARD = Path(__file__).resolve().with_name("orte.csv")

# Standardadresse von Bluesky. Der "PDS" ist der Server, bei dem die Konten
# liegen. Über ihn melden wir uns an, lesen die letzten Posts eines Kontos
# (Doppelpost-Schutz) und legen neue Posts an.
BSKY_STANDARD_PDS = "https://bsky.social"

# Wie viele der letzten Posts eines Kontos prüft der Doppelpost-Schutz?
# Pro Tag erscheinen höchstens zwei Posts, 25 reichen also bei Weitem.
POSTS_PRUEFEN = 25

# Sonnenhöhe in Grad, bei der das jeweilige Ereignis eintritt. Minus heißt:
# die Sonne steht UNTER dem Horizont.
H_SONNE = -0.833      # Auf-/Untergang: Mitte der Sonne liegt 0,833° unter dem Horizont
                      # (Lichtbrechung der Luft 34' + halber Sonnendurchmesser 16')
H_BUERGERLICH = -6.0  # bürgerliche Dämmerung
H_NAUTISCH = -12.0    # nautische Dämmerung
H_ASTRONOMISCH = -18.0  # astronomische Dämmerung

# Bluesky erlaubt höchstens 300 Zeichen pro Post.
BSKY_MAX_ZEICHEN = 300

# Sprache des Posts. Bluesky merkt sich das, damit Leser nach Sprache
# filtern können. "en" steht für Englisch.
POST_SPRACHE = "en"

# Nur für Handtests im Modus "auto": VOR dieser Stunde (Ortszeit) wird der
# Morgenpost (Zeiten für heute) gebaut, ab dieser Stunde der Abendpost
# (Zeiten für morgen). 12 bedeutet 12:00 Uhr.
MORGENPOST_BIS_STUNDE = 12

# Zeichen am Anfang des Posts: eine Sonne für den heutigen Tag (Morgenpost)
# und ein Mond für den morgigen Tag (Abendpost). So erkennt man beide
# Posts auf einen Blick.
SYMBOL_HEUTE = "☀️"
SYMBOL_MORGEN = "🌙"

# Englische Namen für Wochentage und Monate. Wir schreiben sie selbst auf,
# damit der Text auf jedem Rechner gleich aussieht (egal, welche Sprache der
# Rechner eingestellt hat). Listen werden ab 0 gezählt: Montag ist Nummer 0.
WOCHENTAGE_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONATE_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# Deutsche Wochentage nur für die Meldungen des Prüfmodus.
WOCHENTAGE_DE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


@dataclass(frozen=True)
class Ort:
    """Ein Ort aus der Tabelle orte.csv. Neu in Version 4.0.

    Früher standen Name, Position und Zeitzone fest im Programm (je Ort eine
    eigene Datei). Jetzt trägt jeder Ort diese Angaben selbst mit sich, und
    alle Rechenfunktionen bekommen "ihren" Ort übergeben.
      kurzname  Schlüssel in Kleinbuchstaben, z. B. "konstanz". Er verbindet
                die Tabelle mit dem Secret BSKY_KONTEN.
      name      Name im Post (englisch), z. B. "Konstanz" oder "Munich"
      lat, lon  Breiten- und Längengrad in Grad (Nord/Ost positiv)
      zone      Name der Zeitzone, z. B. "Europe/Berlin"
      tz        dieselbe Zeitzone als fertiges Rechenobjekt
    """
    kurzname: str
    name: str
    lat: float
    lon: float
    zone: str
    tz: ZoneInfo

# ==========================================================================
# ABSCHNITT 3: Die Astronomie-Rechnung (vom Sonnenstand zur Uhrzeit)
# --------------------------------------------------------------------------
# Dieser Abschnitt ist das "Herz" des Programms. Er rechnet nach den
# frei verfügbaren Formeln der US-Wetterbehörde NOAA aus, wann die Sonne
# an einem Ort eine bestimmte Höhe über oder unter dem Horizont erreicht.
#
# Der Ablauf in drei Gedanken:
#   1. Wo steht die Sonne am Himmel? Das hängt vom Datum ab (Jahreszeit).
#      Dafür berechnen wir "Deklination" und "Zeitgleichung" (siehe unten).
#   2. Wann steht die Sonne am Ort am höchsten? Das hängt vom Längengrad ab.
#      Pro Grad Länge verschiebt sich der Sonnenmittag um 4 Minuten.
#   3. Wie weit vor oder nach dem Mittag erreicht die Sonne eine bestimmte
#      Höhe? Das hängt vom Breitengrad und von der Deklination ab.
# Die Genauigkeit liegt bei etwa einer Minute.
# ==========================================================================

# Der Bezugspunkt der Astronomen: 1. Januar 2000, 12:00 Uhr Weltzeit.
_J2000 = datetime(2000, 1, 1, 12, tzinfo=UTC)


def _julianisches_datum(zeitpunkt: datetime) -> float:
    """Wandelt einen Zeitpunkt in das "Julianische Datum" um.

    Das ist eine fortlaufende Tageszählung mit Nachkommastellen. Astronomen
    rechnen damit, weil sie keine Monate, Schaltjahre oder Zeitzonen kennt.
    Der Wert 2451545.0 entspricht dem 1.1.2000, 12:00 Uhr UTC.
    """
    return 2451545.0 + (zeitpunkt - _J2000) / timedelta(days=1)


def _sonnenstand(jd: float) -> tuple[float, float]:
    """Berechnet zwei Werte, die den Stand der Sonne am gegebenen Tag beschreiben.

    Ergebnis (Rückgabe):
      * Deklination (in Bogenmaß): Wie weit steht die Sonne nördlich oder
        südlich vom Himmelsäquator? Im Sommer ist sie positiv und groß, im
        Winter negativ. Sie bestimmt, wie hoch die Sonne steigt.
      * Zeitgleichung (in Minuten): Wie weit geht die Sonnenuhr gegenüber
        einer gleichmäßigen Uhr vor oder nach? Der Grund: Die Erdbahn ist
        oval und die Erdachse ist geneigt. Die Abweichung beträgt im Laufe
        des Jahres zwischen etwa -14 und +16 Minuten.

    Die vielen Zahlen sind feste Konstanten der Astronomie. Du musst sie
    nicht verstehen.
    """
    # Schritt 1: Zeit seit dem Jahr 2000 in Jahrhunderten (t).
    t = (jd - 2451545.0) / 36525.0

    # Schritt 2: Grundgrößen der Sonnenbahn.
    #   l0_deg = mittlere Länge der Sonne (in Grad)
    #   m      = mittlere Anomalie (wie weit die Erde auf ihrer Bahn ist)
    #   e      = Exzentrizität (wie oval die Erdbahn ist)
    l0_deg = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = math.radians(357.52911 + t * (35999.05029 - 0.0001537 * t))
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)

    # Schritt 3: Korrektur, weil die Erdbahn oval ist (Mittelpunktsgleichung).
    # Daraus ergibt sich die "wahre Länge" der Sonne.
    mittelpunktsgleichung = (
        math.sin(m) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2 * m) * (0.019993 - 0.000101 * t)
        + math.sin(3 * m) * 0.000289
    )
    wahre_laenge = l0_deg + mittelpunktsgleichung

    # Schritt 4: Winzige Korrekturen für Schwankungen der Erdachse und die
    # Lichtlaufzeit. Ergebnis: die "scheinbare Länge" der Sonne.
    omega = math.radians(125.04 - 1934.136 * t)
    scheinbare_laenge = wahre_laenge - 0.00569 - 0.00478 * math.sin(omega)

    # Schritt 5: Neigung der Erdachse (rund 23,4 Grad, ändert sich minimal).
    sekunden = 21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))
    mittlere_schiefe = 23.0 + (26.0 + sekunden / 60.0) / 60.0
    schiefe = math.radians(mittlere_schiefe + 0.00256 * math.cos(omega))

    # Schritt 6: Deklination der Sonne aus Achsneigung und Sonnenlänge.
    deklination = math.asin(math.sin(schiefe) * math.sin(math.radians(scheinbare_laenge)))

    # Schritt 7: Zeitgleichung (in Minuten).
    y = math.tan(schiefe / 2.0) ** 2
    l0 = math.radians(l0_deg)
    zeitgleichung = 4.0 * math.degrees(
        y * math.sin(2 * l0)
        - 2 * e * math.sin(m)
        + 4 * e * y * math.sin(m) * math.cos(2 * l0)
        - 0.5 * y * y * math.sin(4 * l0)
        - 1.25 * e * e * math.sin(2 * m)
    )
    return deklination, zeitgleichung


def _utc_aus_minuten(tag: date, minuten: float) -> datetime:
    """Macht aus "Minuten nach 00:00 Uhr UTC dieses Tages" einen Zeitpunkt.

    Die Rechnung liefert Zeiten als Minutenzahl. Diese Hilfsfunktion
    übersetzt sie zurück in ein echtes Datum mit Uhrzeit. Negative Werte
    (vor Mitternacht) und Werte über 1440 (nach Mitternacht) sind erlaubt.
    """
    return datetime(tag.year, tag.month, tag.day, tzinfo=UTC) + timedelta(minutes=minuten)


def sonnenmittag(ort: Ort, tag: date) -> datetime:
    """Berechnet den Sonnenmittag: den Moment, in dem die Sonne am höchsten steht.

    Rechenidee: In Greenwich (Länge 0) ist Sonnenmittag um 12:00 Uhr UTC,
    korrigiert um die Zeitgleichung. Pro Längengrad nach Osten kommt der
    Mittag 4 Minuten früher. Die Zeitgleichung hängt selbst von der Uhrzeit
    ab. Deshalb verbessern wir das Ergebnis dreimal nacheinander
    (Iteration), bis es genau genug ist.
    """
    # Startwert: der Mittag ohne Zeitgleichung.
    minuten = 720.0 - 4.0 * ort.lon  # 720 Minuten = 12:00 Uhr
    for _ in range(3):
        # Zeitgleichung für den bisher geschätzten Zeitpunkt holen und
        # damit den Mittag neu berechnen.
        _, zeitgleichung = _sonnenstand(_julianisches_datum(_utc_aus_minuten(tag, minuten)))
        minuten = 720.0 - 4.0 * ort.lon - zeitgleichung
    return _utc_aus_minuten(tag, minuten)


def ereignis(ort: Ort, tag: date, hoehe_grad: float, morgens: bool) -> datetime | None:
    """Berechnet, wann die Sonne eine bestimmte Höhe erreicht.

    Eingabe:
      * ort        der Ort aus der Tabelle
      * tag        der Kalendertag
      * hoehe_grad die Sonnenhöhe (z. B. -0.833 für Auf-/Untergang)
      * morgens    True = die Sonne steigt gerade (Aufgang, Morgendämmerung)
                   False = die Sonne sinkt gerade (Untergang, Abenddämmerung)
    Ergebnis: der Zeitpunkt, oder None, falls die Sonne diese Höhe an dem Tag
    nie erreicht (zum Beispiel Polartag oder Polarnacht).
    Position und Zeitzone kommen aus dem Ort (ort.lat, ort.lon).
    """
    lat = math.radians(ort.lat)       # Breitengrad im Bogenmaß
    h = math.radians(hoehe_grad)      # gewünschte Sonnenhöhe im Bogenmaß
    minuten = 720.0 - 4.0 * ort.lon       # Startwert: Sonnenmittag ohne Korrektur

    # Die Sonnendaten ändern sich im Laufe des Tages leicht. Darum rechnen
    # wir mehrmals und nehmen jedes Mal die Daten vom zuletzt gefundenen
    # Zeitpunkt (Iteration). Nach 5 Runden ist der Wert stabil.
    for _ in range(5):
        deklination, zeitgleichung = _sonnenstand(
            _julianisches_datum(_utc_aus_minuten(tag, minuten))
        )

        # Kugelgeometrie: Wie weit ist die Sonne vom Mittagspunkt entfernt,
        # wenn sie die gewünschte Höhe hat? Dieser Winkel heißt
        # "Stundenwinkel". Zuerst dessen Kosinus:
        cos_ha = (math.sin(h) - math.sin(lat) * math.sin(deklination)) / (
            math.cos(lat) * math.cos(deklination)
        )

        # Liegt der Wert außerhalb von -1 bis +1, erreicht die Sonne diese
        # Höhe an dem Tag nicht (Polartag oder Polarnacht).
        if not -1.0 <= cos_ha <= 1.0:
            return None

        # Stundenwinkel in Grad. 1 Grad entspricht 4 Minuten Zeit.
        ha = math.degrees(math.acos(cos_ha))

        # Morgens liegt das Ereignis VOR dem Sonnenmittag, abends danach.
        # Länge und Zeitgleichung verschieben den Zeitpunkt wie beim Mittag.
        minuten = 720.0 - 4.0 * (ort.lon + (ha if morgens else -ha)) - zeitgleichung
    return _utc_aus_minuten(tag, minuten)


def sonnendaten(ort: Ort, tag: date) -> dict:
    """Berechnet alle neun Zeitpunkte eines Tages und gibt sie gesammelt zurück.

    Das Ergebnis ist ein "Wörterbuch" (dict): Zu jedem Namen gehört ein
    Zeitpunkt. Die Namen verwenden wir später beim Bauen des Posts.
    """
    return {
        "astro_morgens": ereignis(ort, tag, H_ASTRONOMISCH, True),   # Beginn astronomische Dämmerung
        "nauti_morgens": ereignis(ort, tag, H_NAUTISCH, True),       # Beginn nautische Dämmerung
        "buerger_morgens": ereignis(ort, tag, H_BUERGERLICH, True),  # Beginn bürgerliche Dämmerung
        "aufgang": ereignis(ort, tag, H_SONNE, True),                # Sonnenaufgang
        "mittag": sonnenmittag(ort, tag),                            # Sonnenmittag
        "untergang": ereignis(ort, tag, H_SONNE, False),             # Sonnenuntergang
        "buerger_abends": ereignis(ort, tag, H_BUERGERLICH, False),  # Ende bürgerliche Dämmerung
        "nauti_abends": ereignis(ort, tag, H_NAUTISCH, False),       # Ende nautische Dämmerung
        "astro_abends": ereignis(ort, tag, H_ASTRONOMISCH, False),   # Ende astronomische Dämmerung
    }


# ==========================================================================
# ABSCHNITT 4: Vergleich mit dem Vortag (Sekunden früher oder später)
# --------------------------------------------------------------------------
# Neu in Version 2.0, erweitert in Version 3.0. Der Post nennt, um wie viele
# Sekunden Sonnenaufgang und Sonnenuntergang gegenüber dem Tag davor
# verschoben sind. Beim Abendpost (Zieltag morgen) ist der Tag davor
# "heute", beim Morgenpost (Zieltag heute) ist es "gestern".
#
# Beispiel (Abendpost): Heute geht die Sonne um 07:33:10 auf, morgen um
# 07:34:24. Dann ist der Aufgang morgen 74 Sekunden SPÄTER als heute.
#
# Wichtig: Wir vergleichen die Uhrzeit, nicht die Zeitpunkte. Zwischen
# "heute 07:33:10" und "morgen 07:34:24" liegt ein Tag plus 74 Sekunden.
# Den vollen Tag (86400 Sekunden) ziehen wir deshalb ab.
#
# Neu in Version 3.1: Alle Zeitpunkte werden intern in Weltzeit (UTC)
# gerechnet. Die Umstellung zwischen Sommer- und Winterzeit ändert nur die
# ANZEIGE. Die Zahl der Sekunden bleibt deshalb auch am Tag der Umstellung
# klein und richtig, obwohl die Uhr an diesem Tag eine Stunde springt.
# ==========================================================================
def sekunden_gegenueber_vortag(vortag: datetime | None, zieltag: datetime | None) -> int | None:
    """Gibt zurück, um wie viele Sekunden die Uhrzeit am Zieltag später (+)
    oder früher (-) liegt als am Vortag. None, falls ein Wert fehlt.

    "Zieltag" ist der Tag, für den der Post gilt. "Vortag" ist der Tag
    davor: beim Abendpost also "heute", beim Morgenpost "gestern".
    """
    if vortag is None or zieltag is None:
        return None  # ohne Zeitpunkt (Polartag/-nacht) gibt es keinen Vergleich
    # Schritt 1: Abstand der beiden Zeitpunkte in Sekunden.
    # Schritt 2: genau einen Tag (86400 Sekunden) abziehen. Der Rest ist die
    #            Verschiebung der Uhrzeit.
    # Schritt 3: auf ganze Sekunden runden.
    return round((zieltag - vortag).total_seconds() - 86400)


# ==========================================================================
# ABSCHNITT 5: Den Post-Text bauen (auf Englisch)
# --------------------------------------------------------------------------
# Hier werden aus den berechneten Zeitpunkten die Zeilen des Posts. Der
# Text ist immer Englisch. Zeiten werden auf volle Minuten gerundet, die
# Verschiebung zum Vortag wird in Sekunden angegeben. Neu in Version 3.0:
# Die erste Zeile nennt das Datum mit "today" (Morgenpost) oder "tomorrow"
# (Abendpost). Der Vergleich in Sekunden steht seit Version 3.2 ohne
# Bezugstag da ("(63 s later)"). Verglichen wird die Morgenpost mit gestern
# und die Abendpost mit heute.
# ==========================================================================
def _auf_minute(zeitpunkt: datetime) -> datetime:
    """Rundet einen Zeitpunkt auf die nächste volle Minute.

    Trick: 30 Sekunden dazuzählen und dann die Sekunden abschneiden. So wird
    aus 07:33:29 die Zeit 07:33 und aus 07:33:30 die Zeit 07:34.
    """
    return (zeitpunkt + timedelta(seconds=30)).replace(second=0, microsecond=0)


def _hm(ort: Ort, zeitpunkt: datetime | None, tag: date) -> tuple[str, bool]:
    """Formt einen Zeitpunkt in Text der Form "HH:MM" um.

    Ergebnis: der Text und die Angabe, ob ein Zusatz "(+1)" nötig war.
    Das passiert, wenn der Zeitpunkt in Ortszeit erst nach Mitternacht, also
    schon am Folgetag liegt. Gibt es keinen Zeitpunkt, steht ein Strich.
    """
    if zeitpunkt is None:
        return "–", False
    # In Ortszeit umrechnen. Je nach Datum ist das UTC+1 oder UTC+2.
    lokal = _auf_minute(zeitpunkt).astimezone(ort.tz)
    abweichung = (lokal.date() - tag).days          # 0 = am selben Tag
    zusatz = "" if abweichung == 0 else f" ({abweichung:+d})"
    return lokal.strftime("%H:%M") + zusatz, abweichung != 0


def zonenname(ort: Ort, tag: date) -> str:
    """Nennt die Zeitzone, die an einem Tag gilt: "UTC+1" oder "UTC+2". Neu in Version 3.1.

    Wir fragen den Abstand zur Weltzeit für 12:00 Uhr mittags ab. An einem
    Tag der Zeitumstellung (nachts um 02:00 oder 03:00 Uhr) gilt ab Mittag
    sicher schon die neue Zeit. Im Winter kommt "UTC+1" heraus, im Sommer
    "UTC+2". Das "+g" im Format schreibt das Vorzeichen und lässt unnötige
    Nachkommastellen weg.
    """
    mittag = datetime(tag.year, tag.month, tag.day, 12, tzinfo=ort.tz)
    stunden = mittag.utcoffset().total_seconds() / 3600
    return f"UTC{stunden:+g}"


def _bezug(tag: date, heute: date) -> tuple[str | None, str]:
    """Findet heraus, wie sich der Zieltag zu "heute" verhält. Neu in Version 3.0.

    Ergebnis: (Kennwort für die erste Zeile, Bezugswort für den Vergleich)
      * Zieltag ist heute   ->  ("today", "yesterday")     Morgenpost
      * Zieltag ist morgen  ->  ("tomorrow", "today")      Abendpost
      * jeder andere Tag    ->  (None, "the day before")   nur bei --date
    """
    if tag == heute:
        return "today", "yesterday"
    if tag == heute + timedelta(days=1):
        return "tomorrow", "today"
    return None, "the day before"


def _vergleich_text(unterschied: int | None, bezug: str) -> str:
    """Macht aus der Sekundenzahl einen englischen Zusatz für die Zeile.

    Beispiele: " (74 s later)", " (63 s earlier)". Ist die Zeit identisch,
    heißt es " (same as today)" (bzw. "yesterday"). Gibt es keinen
    Vergleichswert, bleibt der Zusatz leer.
    Neu in Version 3.2: Bei "later" und "earlier" steht der Bezugstag nicht
    mehr im Text, damit der Post kürzer bleibt. Er ergibt sich aus der ersten
    Zeile: Die Morgenpost vergleicht mit gestern, die Abendpost mit heute.
    Das Bezugswort kommt weiterhin aus _bezug() und wird nur noch bei
    "same as" verwendet.
    """
    if unterschied is None:
        return ""
    if unterschied > 0:
        return f" ({unterschied} s later)"
    if unterschied < 0:
        return f" ({-unterschied} s earlier)"
    return f" (same as {bezug})"


def _polartext(ort: Ort, mittag: datetime) -> str:
    """Sagt, ob an einem Tag ohne Aufgang und Untergang Polartag oder Polarnacht ist. Neu in Version 3.3.

    Fehlen sowohl Sonnenaufgang als auch Sonnenuntergang, gibt es nur zwei
    Möglichkeiten: Die Sonne bleibt den ganzen Tag über dem Horizont
    (Polartag, "Mitternachtssonne") oder den ganzen Tag darunter
    (Polarnacht). Um das zu entscheiden, rechnen wir aus, wie hoch die
    Sonne am Sonnenmittag steht. Das ist ihr höchster Punkt des Tages.
    Dort gilt: Höhe = 90 Grad - Abstand zwischen Breitengrad und Deklination.
    Liegt dieser höchste Punkt über der Auf-/Untergangshöhe, ist Polartag.
    """
    deklination, _ = _sonnenstand(_julianisches_datum(mittag))
    hoehe_mittag = 90.0 - abs(ort.lat - math.degrees(deklination))
    if hoehe_mittag > H_SONNE:
        return "24 h 00 min (midnight sun)"
    return "0 h 00 min (polar night)"


def baue_text(ort: Ort, tag: date, heute: date, mit_erklaerung: bool = True) -> str:
    """Baut den kompletten Post-Text für den Zieltag.

    Eingabe:
      * ort    der Ort aus der Tabelle (Name, Position, Zeitzone)
      * tag    der Tag, für den die Zeiten gelten
      * heute  der Kalendertag, an dem der Post erscheint (in Ortszeit)
    "heute" entscheidet über das Kennwort in der ersten Zeile ("today" oder
    "tomorrow") und über das Vergleichswort ("same as yesterday" oder
    "same as today"), das nur bei identischer Zeit im Text auftaucht.
    "mit_erklaerung" steuert die Zeile "(+1) = next day" am Ende. Normal
    steht sie da, wenn eine Zeit nach Mitternacht liegt. Nur im Notfall (Text
    zu lang) lässt main() sie weg.
    """
    # Schritt 1: alle Zeitpunkte des Zieltags berechnen.
    d = sonnendaten(ort, tag)

    # Schritt 2: Aufgang und Untergang des Vortags berechnen und die
    # Verschiebung in Sekunden bestimmen. Außerdem klären, ob der Post für
    # heute oder morgen gilt (steuert Kopfzeile und Vergleichswort).
    kennwort, bezug = _bezug(tag, heute)
    vortag = tag - timedelta(days=1)
    diff_aufgang = sekunden_gegenueber_vortag(ereignis(ort, vortag, H_SONNE, True), d["aufgang"])
    diff_untergang = sekunden_gegenueber_vortag(ereignis(ort, vortag, H_SONNE, False), d["untergang"])

    # Schritt 3: Hilfsfunktion z() holt einen Zeitpunkt aus d und formt ihn
    # in Text um. Sie merkt sich außerdem, ob irgendwo "(+1)" nötig war.
    marker_benutzt = False

    def z(schluessel: str) -> str:
        nonlocal marker_benutzt
        text, hat_marker = _hm(ort, d[schluessel], tag)
        marker_benutzt = marker_benutzt or hat_marker
        return text

    # Schritt 4: Tageslänge = Zeit zwischen Aufgang und Untergang.
    # Seit Version 3.3: Fehlen beide (Polartag oder Polarnacht), sagt
    # _polartext(), welcher der beiden Fälle vorliegt. Fehlt nur einer
    # von beiden (das gibt es nur an den Übergangstagen), bleibt es
    # bei einem Strich.
    if d["aufgang"] and d["untergang"]:
        minuten = round((d["untergang"] - d["aufgang"]).total_seconds() / 60)
        laenge = f"{minuten // 60} h {minuten % 60:02d} min"
    elif d["aufgang"] is None and d["untergang"] is None:
        laenge = _polartext(ort, d["mittag"])
    else:
        laenge = "–"

    # Schritt 5: die Zeilen des Posts zusammensetzen (Englisch).
    # Das Zeichen "f" vor einem Text bedeutet: Inhalte in {geschweiften
    # Klammern} werden eingesetzt.
    # Die erste Zeile nennt Datum und Kennwort, z. B. "today, Thu 19 Nov 2026",
    # und die Zeitzone des Zieltags, z. B. "(UTC+1)" im Winter oder "(UTC+2)"
    # im Sommer. Für den morgigen Tag steht statt der Sonne ein Mond davor.
    datum = f"{WOCHENTAGE_EN[tag.weekday()]} {tag.day} {MONATE_EN[tag.month - 1]} {tag.year}"
    wann = f"{kennwort}, {datum}" if kennwort else datum
    symbol = SYMBOL_MORGEN if kennwort == "tomorrow" else SYMBOL_HEUTE
    zeilen = [
        f"{symbol} {ort.name} – {wann} ({zonenname(ort, tag)})",
        "",
        f"🌅 Sunrise {z('aufgang')}{_vergleich_text(diff_aufgang, bezug)}",
        f"🕛 Solar noon {z('mittag')}",
        f"🌇 Sunset {z('untergang')}{_vergleich_text(diff_untergang, bezug)}",
        f"⏱ Day length {laenge}",
        "",
        "Twilight morning / evening",
        f"civil: {z('buerger_morgens')} / {z('buerger_abends')}",
        f"nautical: {z('nauti_morgens')} / {z('nauti_abends')}",
        f"astronomical: {z('astro_morgens')} / {z('astro_abends')}",
    ]
    # Schritt 6: Falls eine Zeit nach Mitternacht liegt, die Erklärung anfügen.
    # Neu in Version 3.1: kürzer als früher ("next day" statt "after
    # midnight"). Im Sommer liegt der Abend der astronomischen Dämmerung oft
    # nach Mitternacht, und der Post wäre sonst über 300 Zeichen lang.
    if marker_benutzt and mit_erklaerung:
        zeilen.append("(+1) = next day")

    # Schritt 7: alle Zeilen mit Zeilenumbrüchen zu einem Text verbinden.
    return "\n".join(zeilen)



# ==========================================================================
# ABSCHNITT 6: Eingaben lesen (Tabelle der Orte und Liste der Konten)
# --------------------------------------------------------------------------
# Neu in Version 4.0. Das Programm braucht zwei Quellen:
#   1. Die Tabelle orte.csv: WO soll gepostet werden (Name, Position, Zeitzone)?
#   2. Die Liste der Konten (Secret BSKY_KONTEN): WOHIN soll gepostet werden
#      (Handle und App-Passwort)?
# Beide werden hier gelesen und gründlich geprüft. Fehler in einer Zeile
# werden mit der Zeilennummer gemeldet, damit du sie schnell findest.
# WICHTIG: Passwörter erscheinen nie in einer Meldung, auch nicht in
# Fehlermeldungen.
# ==========================================================================
def log(*teile) -> None:
    """Schreibt eine Meldung ins Protokoll (Fehlerkanal) und zeigt sie sofort an."""
    print(*teile, file=sys.stderr, flush=True)


# Kurznamen bestehen aus Kleinbuchstaben, Ziffern, "-" und "_" (höchstens 40 Zeichen).
_KURZNAME_MUSTER = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")
# Ein Bluesky-Handle ist ein Domainname, z. B. "konstanz-sonne.bsky.social".
_HANDLE_MUSTER = re.compile(r"^[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)+$")
# Ein App-Passwort hat vier Blöcke zu je vier Zeichen: xxxx-xxxx-xxxx-xxxx.
_APP_PASSWORT_MUSTER = re.compile(r"^[a-z0-9]{4}(?:-[a-z0-9]{4}){3}$", re.IGNORECASE)


@dataclass(frozen=True)
class Konto:
    """Zugangsdaten eines Bluesky-Kontos. Das Passwort steht nie in Ausgaben."""
    kurzname: str
    handle: str
    # repr=False: Würde jemand ein Konto versehentlich ausgeben (print), bliebe
    # das Passwort trotzdem verborgen.
    passwort: str = field(repr=False)


def _zahl(text: str) -> float:
    """Wandelt Text wie "47.6606" oder "47,6606" (deutsches Komma) in eine Zahl um."""
    return float(text.strip().replace(",", "."))


def lese_orte(pfad: Path) -> tuple[dict[str, Ort], list[str], list[str]]:
    """Liest die Tabelle der Orte und prüft jede Zeile.

    Aufbau der Tabelle (Trennzeichen ist das Semikolon, so speichert es auch
    Excel in Deutschland):
        kurzname;ort;breite;laenge;zeitzone;hinweis
    Beispiel:
        konstanz;Konstanz;47.6606;9.1756;Europe/Berlin;Altstadt (Marktstätte)
    Zeilen mit # am Anfang und leere Zeilen werden übersprungen. Die Spalte
    "hinweis" ist nur für dich gedacht (z. B. der Bezugspunkt der Position).

    Ergebnis (Rückgabe): (Orte nach Kurzname, Fehlermeldungen, Hinweise)
      * Fehlermeldungen gibt es für Zeilen, die nicht benutzt werden können.
      * Hinweise sind Warnungen für Zeilen, die benutzt werden, aber
        verdächtig aussehen (z. B. Zeitzone passt nicht zum Längengrad).
    """
    try:
        # "utf-8-sig" ignoriert das unsichtbare Startzeichen, das Excel anhängt.
        text = pfad.read_text(encoding="utf-8-sig")
    except OSError as fehler:
        sys.exit(f"Fehler: Die Tabelle {pfad} lässt sich nicht lesen ({fehler}).")

    orte: dict[str, Ort] = {}
    fehler_liste: list[str] = []
    hinweise: list[str] = []
    for nr, roh in enumerate(text.splitlines(), start=1):
        zeile = roh.strip()
        if not zeile or zeile.startswith("#"):
            continue
        felder = [f.strip() for f in zeile.split(";")]
        if felder[0].lower() == "kurzname":
            continue  # Kopfzeile der Tabelle
        ort_info = f"{pfad.name} Zeile {nr}"

        # Zu wenige Felder: meist falsches Trennzeichen (Komma statt Semikolon).
        if len(felder) < 5:
            tipp = " Als Trennzeichen gilt das Semikolon (;)." if ";" not in zeile else ""
            fehler_liste.append(f"{ort_info}: erwartet kurzname;ort;breite;laenge;zeitzone, "
                                f"gefunden {len(felder)} Angaben.{tipp}")
            continue

        kurzname = felder[0].lower()
        name = felder[1]
        if not _KURZNAME_MUSTER.match(kurzname):
            fehler_liste.append(f"{ort_info}: Kurzname \"{felder[0]}\" ist ungültig "
                                f"(erlaubt: Kleinbuchstaben a-z, Ziffern, - und _).")
            continue
        if kurzname in orte:
            fehler_liste.append(f"{ort_info}: Kurzname \"{kurzname}\" kommt doppelt vor.")
            continue
        if not name:
            fehler_liste.append(f"{ort_info} ({kurzname}): Der Ortsname ist leer.")
            continue
        try:
            breite = _zahl(felder[2])
            laenge = _zahl(felder[3])
        except ValueError:
            fehler_liste.append(f"{ort_info} ({kurzname}): Breite/Länge sind keine Zahlen "
                                f"(\"{felder[2]}\" / \"{felder[3]}\").")
            continue
        if not -89.9 <= breite <= 89.9:
            fehler_liste.append(f"{ort_info} ({kurzname}): Breite {breite} liegt nicht zwischen -89.9 und 89.9. "
                                f"Sind Breite und Länge vertauscht?")
            continue
        if not -180.0 <= laenge <= 180.0:
            fehler_liste.append(f"{ort_info} ({kurzname}): Länge {laenge} liegt nicht zwischen -180 und 180.")
            continue
        try:
            tz = ZoneInfo(felder[4])
        except (ZoneInfoNotFoundError, ValueError, OSError):
            fehler_liste.append(f"{ort_info} ({kurzname}): Die Zeitzone \"{felder[4]}\" gibt es nicht. "
                                f"Erlaubt sind Namen wie Europe/Berlin, America/Guatemala oder UTC.")
            continue

        # Plausibilitätsprüfung: Die Zeitzone sollte ungefähr zum Längengrad
        # passen (15 Grad Länge entsprechen einer Stunde). Weicht sie um mehr
        # als 4 Stunden ab, ist wahrscheinlich etwas vertauscht. Das ist nur
        # eine Warnung, kein Fehler.
        winter = datetime(2027, 1, 15, 12, tzinfo=tz).utcoffset().total_seconds() / 3600
        sommer = datetime(2027, 7, 15, 12, tzinfo=tz).utcoffset().total_seconds() / 3600
        erwartet = laenge / 15.0
        if min(abs(winter - erwartet), abs(sommer - erwartet)) > 4.0:
            hinweise.append(f"{ort_info} ({kurzname}): Die Zeitzone {felder[4]} passt nicht zum "
                            f"Längengrad {laenge}. Bitte prüfen.")

        orte[kurzname] = Ort(kurzname, name, breite, laenge, felder[4], tz)
    return orte, fehler_liste, hinweise


def lese_konten(text: str) -> tuple[dict[str, Konto], list[str], list[str]]:
    """Liest die Liste der Konten aus dem Secret BSKY_KONTEN.

    Aufbau: eine Zeile je Ort, drei Angaben, getrennt durch Leerzeichen
    (Semikolon oder Komma gehen auch):
        kurzname  handle  app-passwort
    Zeilen mit # am Anfang und leere Zeilen werden übersprungen. Ein @ vor
    dem Handle, Windows-Zeilenenden und überzählige Leerzeichen sind egal.

    Ergebnis (Rückgabe): (Konten nach Kurzname, Fehlermeldungen, Geheimnisse)
      * Die Fehlermeldungen nennen nur Zeilennummer und Kurzname, nie das
        Passwort.
      * "Geheimnisse" sind alle Angaben außer dem Kurznamen. Sie werden im
        Protokoll von GitHub unkenntlich gemacht.
    """
    konten: dict[str, Konto] = {}
    fehler_liste: list[str] = []
    geheimnisse: list[str] = []
    handle_zu_kurzname: dict[str, str] = {}
    for nr, roh in enumerate(text.splitlines(), start=1):
        zeile = roh.replace("﻿", "").strip()
        if not zeile or zeile.startswith("#"):
            continue
        teile = [t for t in re.split(r"[\s;,]+", zeile) if t]
        # Alles außer dem Kurznamen gilt als geheim (auch bei fehlerhaften Zeilen).
        geheimnisse.extend(t for t in teile[1:] if len(t) >= 6)
        zeilen_info = f"Konten Zeile {nr}"
        if len(teile) != 3:
            fehler_liste.append(f"{zeilen_info}: erwartet \"kurzname handle app-passwort\" "
                                f"(3 Angaben), gefunden {len(teile)}.")
            continue
        kurzname = teile[0].lower()
        handle = teile[1].lstrip("@").strip().lower()
        passwort = teile[2].strip()
        if not _KURZNAME_MUSTER.match(kurzname):
            fehler_liste.append(f"{zeilen_info}: Der Kurzname ist ungültig "
                                f"(erlaubt: Kleinbuchstaben a-z, Ziffern, - und _).")
            continue
        zeilen_info = f"{zeilen_info} ({kurzname})"
        if kurzname in konten:
            fehler_liste.append(f"{zeilen_info}: Dieser Kurzname kommt in den Konten doppelt vor.")
            continue
        if not (_HANDLE_MUSTER.match(handle) or handle.startswith("did:")):
            fehler_liste.append(f"{zeilen_info}: Das Handle sieht nicht aus wie ein Bluesky-Handle "
                                f"(Beispiel: name.bsky.social).")
            continue
        if not _APP_PASSWORT_MUSTER.match(passwort):
            fehler_liste.append(f"{zeilen_info}: Das App-Passwort hat nicht das Format xxxx-xxxx-xxxx-xxxx. "
                                f"Ist hier das normale Passwort eingetragen? Das darf nicht sein.")
            continue
        # Platzhalter aus der Vorlage (konten_vorlage.txt) wurden nicht ersetzt.
        if len(set(passwort.replace("-", "").lower())) == 1 or "dein-handle" in handle:
            fehler_liste.append(f"{zeilen_info}: Handle oder App-Passwort sind noch die Platzhalter aus der Vorlage.")
            continue
        # Jeder Ort hat sein eigenes Bluesky-Konto. Dasselbe Handle zweimal ist fast
        # immer ein Kopierfehler.
        if handle in handle_zu_kurzname:
            fehler_liste.append(f"{zeilen_info}: Dasselbe Handle steht schon bei \"{handle_zu_kurzname[handle]}\". "
                                f"Jeder Ort braucht ein eigenes Bluesky-Konto.")
            continue
        handle_zu_kurzname[handle] = kurzname
        konten[kurzname] = Konto(kurzname, handle, passwort)
    return konten, fehler_liste, geheimnisse


def maskiere_geheimnisse(geheimnisse: list[str]) -> None:
    """Sagt GitHub, welche Texte im Protokoll unkenntlich gemacht werden sollen.

    GitHub versteckt ein Secret im Protokoll nur dann zuverlässig, wenn das
    ganze Secret auf einmal ausgegeben würde. Unser Secret hat mehrere Zeilen,
    deshalb melden wir jede Angabe einzeln an. Der Befehl "::add-mask::" ist
    ein Steuerzeichen für GitHub Actions. Er wirkt nur dort.
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    for geheimnis in dict.fromkeys(geheimnisse):  # jede Angabe nur einmal
        print(f"::add-mask::{geheimnis}", flush=True)


def unkenntlich(text: str, geheimnisse: list[str]) -> str:
    """Ersetzt in einer Meldung alle geheimen Angaben durch ***.

    Eine zweite Sicherung neben GitHub: So bleibt auch bei Tests auf dem
    eigenen Rechner nichts Geheimes in Fehlermeldungen stehen.
    """
    for geheimnis in geheimnisse:
        text = text.replace(geheimnis, "***")
    return text



# ==========================================================================
# ABSCHNITT 7: Mit Bluesky sprechen (anmelden, prüfen, posten)
# --------------------------------------------------------------------------
# Bluesky arbeitet mit dem "AT Protocol". Für uns heißt das: Wir schicken
# Anfragen im JSON-Format an den Bluesky-Server.
#   1. "createSession": Wir melden uns mit Handle und App-Passwort an und
#      bekommen eine Berechtigung (Token) für die nächsten Anfragen.
#   2. "listRecords": Wir lesen die letzten Posts des Kontos. So erkennen
#      wir, ob der Post schon da ist (Doppelpost-Schutz, neu in Version 4.0).
#   3. "createRecord": Wir legen einen neuen Post an.
# ==========================================================================
class BlueskyFehler(RuntimeError):
    """Ein Fehler bei der Verbindung zu Bluesky.

    "status" ist die HTTP-Nummer der Antwort (z. B. 401 bei falschem
    Passwort). Bei Verbindungsproblemen ohne Antwort ist sie None.
    """
    def __init__(self, nachricht: str, status: int | None = None):
        super().__init__(nachricht)
        self.status = status


def _xrpc(pds: str, methode: str, payload: dict | None = None,
          token: str | None = None, params: dict | None = None) -> dict:
    """Schickt eine Anfrage an den Bluesky-Server und gibt die Antwort zurück.

    Eingabe:
      * pds      Adresse des Servers, normalerweise https://bsky.social
      * methode  Name der Anfrage, z. B. "com.atproto.server.createSession"
      * payload  die Daten, die wir mitschicken (dann ist es eine POST-Anfrage,
                 "etwas senden"). Ohne payload ist es eine GET-Anfrage
                 ("etwas abfragen").
      * token    die Berechtigung vom Login (bei der Anmeldung selbst leer)
      * params   Zusatzangaben für eine Abfrage (GET), z. B. {"limit": 25}
    Bei einem Fehler des Servers (z. B. falsches Passwort) bricht die
    Funktion mit einer verständlichen Fehlermeldung ab.
    """
    # Kopfzeilen der Anfrage: Wir senden JSON, und ggf. unsere Berechtigung.
    kopf = {"Content-Type": "application/json"}
    if token:
        kopf["Authorization"] = f"Bearer {token}"

    adresse = f"{pds}/xrpc/{methode}"
    if params:
        adresse += "?" + urllib.parse.urlencode(params)

    # Die Anfrage zusammenbauen. Die Daten werden in JSON-Text umgewandelt.
    anfrage = urllib.request.Request(
        adresse,
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        headers=kopf,
        method="POST" if payload is not None else "GET",
    )

    # Abschicken und die Antwort lesen (höchstens 30 Sekunden warten).
    try:
        with urllib.request.urlopen(anfrage, timeout=30) as antwort:
            return json.load(antwort)
    except urllib.error.HTTPError as fehler:
        # Der Server hat die Anfrage abgelehnt. Wir zeigen Nummer und Text.
        text = fehler.read().decode(errors="replace")[:300]
        raise BlueskyFehler(f"{methode}: HTTP {fehler.code} – {text}", fehler.code) from fehler
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as fehler:
        raise BlueskyFehler(f"{methode}: Verbindungsproblem ({fehler})") from fehler


def _mit_wiederholung(aufgabe, was: str):
    """Führt eine unschädliche Anfrage aus und versucht sie bei Problemen erneut.

    Bis zu dreimal. Wiederholt wird nur bei Verbindungsproblemen, Überlastung
    (HTTP 429) und Serverfehlern (HTTP 5xx). Ein falsches Passwort (HTTP 4xx)
    wird sofort gemeldet. Wiederholungen mit falschem Passwort würden nur
    Zeit kosten und Bluesky unnötig belasten.
    """
    for versuch in range(1, 4):
        try:
            return aufgabe()
        except BlueskyFehler as fehler:
            wiederholbar = fehler.status is None or fehler.status == 429 or fehler.status >= 500
            if versuch == 3 or not wiederholbar:
                raise
            log(f"{was} fehlgeschlagen ({fehler}); neuer Versuch …")
            time.sleep(5 * versuch)  # kurz warten, dann nochmal


def anmelden(pds: str, konto: Konto) -> dict:
    """Meldet das Konto bei Bluesky an. Ergebnis: die Sitzung (mit Token und DID)."""
    return _mit_wiederholung(
        lambda: _xrpc(pds, "com.atproto.server.createSession",
                      {"identifier": konto.handle, "password": konto.passwort}),
        "Login",
    )


def schon_gepostet(pds: str, sitzung: dict, text: str, ganzer_text: bool = False) -> bool:
    """Prüft, ob unter den letzten Posts des Kontos schon dieser Post steht.

    Normale Sonnenzeiten-Posts erkennt das Programm an der ersten Zeile. Sie
    enthält Ort, "today"/"tomorrow" und das Datum und ist damit für jeden Post
    eindeutig. Bei einer Mitteilung (ganzer_text=True) muss der gesamte Text
    übereinstimmen. Neu in Version 4.0.
    """
    gesucht = text if ganzer_text else text.split("\n", 1)[0]
    antwort = _mit_wiederholung(
        lambda: _xrpc(pds, "com.atproto.repo.listRecords",
                      token=sitzung["accessJwt"],
                      params={"repo": sitzung["did"], "collection": "app.bsky.feed.post",
                              "limit": POSTS_PRUEFEN}),
        "Abfrage der letzten Posts",
    )
    for eintrag in antwort.get("records", []):
        vorhanden = str(eintrag.get("value", {}).get("text", ""))
        if (vorhanden if ganzer_text else vorhanden.split("\n", 1)[0]) == gesucht:
            return True
    return False


def poste(pds: str, sitzung: dict, text: str) -> str:
    """Veröffentlicht den Text als Post. Ergebnis: die Adresse (URI) des neuen Posts.

    Das Posten wird bewusst NICHT wiederholt, denn sonst könnte derselbe
    Post doppelt erscheinen.
    """
    ergebnis = _xrpc(
        pds,
        "com.atproto.repo.createRecord",
        {
            "repo": sitzung["did"],                  # eindeutige Kennung des Kontos
            "collection": "app.bsky.feed.post",      # Art des Eintrags: ein Post
            "record": {
                "$type": "app.bsky.feed.post",
                "text": text,                        # der Inhalt des Posts
                "createdAt": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z"),  # Zeitstempel
                "langs": [POST_SPRACHE],             # Sprache des Posts (Englisch)
            },
        },
        token=sitzung["accessJwt"],                  # unsere Berechtigung vom Login
    )
    return ergebnis["uri"]



# ==========================================================================
# ABSCHNITT 8: Der Zeitplan (welcher Ort ist jetzt dran?)
# --------------------------------------------------------------------------
# Neu in Version 4.0, und der wichtigste Teil für die Zeitzonen. GitHub
# startet das Programm jede Stunde, kurz vor der vollen Stunde (UTC). Das
# Programm fragt dann für jeden Ort: "Wie spät ist es bei dir zur nächsten
# vollen Stunde?" Ist es dort 07:00 Uhr, ist der Morgenpost dran. Ist es
# dort 17:00 Uhr, ist der Abendpost dran. Sonst passiert für den Ort nichts.
# Sommerzeit und Zeitzonen regelt dabei die Zeitzonen-Datenbank von selbst.
#
# Beispiel: Es ist 05:55 UTC an einem Sommertag.
#   Die nächste volle Stunde ist 06:00 UTC.
#   Konstanz:   06:00 UTC = 08:00 Uhr (UTC+2)  -> nicht dran
#   Guatemala:  06:00 UTC = 00:00 Uhr (UTC-6)  -> nicht dran
#   Montevideo: 06:00 UTC = 03:00 Uhr (UTC-3)  -> nicht dran
# Eine Stunde früher, um 04:55 UTC, ist die Zielstunde 05:00 UTC = 07:00 Uhr
# in Konstanz. Dann ist Konstanz dran und postet seinen Morgenpost.
# ==========================================================================
@dataclass(frozen=True)
class Aufgabe:
    """Ein Post, der gebaut (und gepostet) werden soll.

      ort         für welchen Ort
      modus       "heute" (Morgenpost), "morgen" (Abendpost), "datum" oder
                  "mitteilung" (frei formulierter Text statt Sonnenzeiten)
      tag         der Tag, für den die Zeiten gelten (Zieltag)
      heute       der Kalendertag am Ort, an dem der Post erscheint
      soll        die planmäßige Postzeit (UTC, volle Stunde) oder None bei
                  einem Start von Hand
      nachgeholt  True, wenn die Postzeit schon vorbei ist und der Post nur
                  nachgeholt wird
      text        nur bei einer Mitteilung: der Text, der gepostet werden soll
    """
    ort: Ort
    modus: str
    tag: date
    heute: date
    soll: datetime | None = None
    nachgeholt: bool = False
    text: str | None = None


def ziel_stunde(jetzt: datetime) -> datetime:
    """Bestimmt die volle Stunde (UTC), für die dieser Lauf zuständig ist.

    Der Zeitplan startet das Programm kurz VOR der vollen Stunde. Beginnt der
    Lauf ab Minute ZIEL_AB_MINUTE (z. B. um 05:55), ist die NÄCHSTE volle
    Stunde gemeint (06:00). Beginnt er früher in der Stunde (z. B. um 06:12,
    weil GitHub sich verspätet hat), ist die LAUFENDE volle Stunde gemeint
    (06:00), und es kann sofort gepostet werden.
    """
    jetzt = jetzt.astimezone(UTC)
    volle_stunde = jetzt.replace(minute=0, second=0, microsecond=0)
    if jetzt.minute >= ZIEL_AB_MINUTE:
        return volle_stunde + timedelta(hours=1)
    return volle_stunde


def aufgabe_zur_stunde(ort: Ort, stunde: datetime, nachgeholt: bool = False) -> Aufgabe | None:
    """Prüft, ob ein Ort zu dieser vollen Stunde (UTC) einen Post hat.

    Ergebnis: eine Aufgabe oder None. Die Ortsuhr entscheidet:
      * Ortszeit 07 Uhr -> Morgenpost: Zieltag ist der Ortstag selbst
      * Ortszeit 17 Uhr -> Abendpost:  Zieltag ist der Tag danach
    """
    lokal = stunde.astimezone(ort.tz)
    if lokal.hour == MORGEN_STUNDE:
        return Aufgabe(ort, "heute", lokal.date(), lokal.date(), stunde, nachgeholt)
    if lokal.hour == ABEND_STUNDE:
        return Aufgabe(ort, "morgen", lokal.date() + timedelta(days=1), lokal.date(), stunde, nachgeholt)
    return None


def faellige_aufgaben(orte: list[Ort], jetzt: datetime, nachholen: int = NACHHOLEN_STUNDEN) -> list[Aufgabe]:
    """Sucht alle Posts, die bei diesem Lauf fällig sind.

    Geprüft werden die Zielstunde und die "nachholen" Stunden davor. Was aus
    den früheren Stunden stammt, ist normalerweise schon gepostet (der
    Doppelpost-Schutz in main() erkennt das). Es fehlt nur, wenn ein früherer
    Lauf ausgefallen ist. Die ältesten Aufgaben stehen vorn.
    """
    ziel = ziel_stunde(jetzt)
    aufgaben: list[Aufgabe] = []
    for stunden_zurueck in range(nachholen, -1, -1):
        stunde = ziel - timedelta(hours=stunden_zurueck)
        for ort in orte:
            aufgabe = aufgabe_zur_stunde(ort, stunde, nachgeholt=stunden_zurueck > 0)
            if aufgabe:
                aufgaben.append(aufgabe)
    return aufgaben


def aufgaben_von_hand(orte: list[Ort], modus: str, jetzt: datetime,
                      datum: date | None, heute_vorgabe: date | None) -> list[Aufgabe]:
    """Baut die Aufgaben für einen Start von Hand (ohne Zeitplan).

    Eingabe:
      * modus          "heute", "morgen" oder "auto" (vor 12 Uhr Ortszeit
                       heute, sonst morgen, je Ort)
      * datum          bestimmtes Zieldatum (überschreibt den Modus)
      * heute_vorgabe  so tun, als wäre heute dieser Tag (nur für Tests)
    "Heute" ist dabei für jeden Ort der Kalendertag vor Ort.
    """
    aufgaben = []
    for ort in orte:
        lokal = jetzt.astimezone(ort.tz)
        heute = heute_vorgabe or lokal.date()
        if datum:
            aufgaben.append(Aufgabe(ort, "datum", datum, heute))
            continue
        art = modus
        if art == "auto":
            art = "heute" if lokal.hour < MORGENPOST_BIS_STUNDE else "morgen"
        tag = heute if art == "heute" else heute + timedelta(days=1)
        aufgaben.append(Aufgabe(ort, art, tag, heute))
    return aufgaben


def aufgaben_mitteilung(orte: list[Ort], text: str, jetzt: datetime) -> list[Aufgabe]:
    """Baut die Aufgaben für eine Mitteilung: derselbe Text für jeden gewählten Ort.

    Neu in Version 4.0. Mit einer Mitteilung kannst du auf allen Konten (oder
    nur auf einigen) einen frei formulierten englischen Text veröffentlichen,
    z. B. die Ankündigung eines Testlaufs. Steht im Text {ort}, setzt das
    Programm dafür den Ortsnamen des jeweiligen Kontos ein.
    """
    return [Aufgabe(ort, "mitteilung", jetzt.astimezone(ort.tz).date(),
                    jetzt.astimezone(ort.tz).date(), text=text) for ort in orte]


def naechste_postzeiten(ort: Ort, jetzt: datetime) -> tuple[datetime, datetime]:
    """Nennt die nächsten beiden Postzeiten eines Ortes (Morgenpost, Abendpost) in UTC.

    Sucht Stunde für Stunde in den nächsten zwei Tagen. Dient dem Prüfmodus,
    damit du die Zeitzone eines Ortes auf einen Blick kontrollieren kannst.
    """
    start = jetzt.astimezone(UTC).replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    morgen = abend = None
    for stunden in range(0, 49):
        stunde = start + timedelta(hours=stunden)
        aufgabe = aufgabe_zur_stunde(ort, stunde)
        if aufgabe and aufgabe.modus == "heute" and morgen is None:
            morgen = stunde
        if aufgabe and aufgabe.modus == "morgen" and abend is None:
            abend = stunde
    return morgen, abend



# ==========================================================================
# ABSCHNITT 9: Das Hauptprogramm (hier läuft alles zusammen)
# --------------------------------------------------------------------------
# Die Funktion main() ist der "Dirigent": Sie ruft die Werkzeuge aus den
# Abschnitten davor in der richtigen Reihenfolge auf. Der Ablauf:
#   1. Optionen lesen, Tabelle der Orte und Liste der Konten einlesen
#   2. Aufgaben bestimmen: planmäßig (wer ist jetzt dran?) oder von Hand
#   3. Gegebenenfalls bis zur vollen Stunde warten
#   4. Für jede Aufgabe: Text bauen, anmelden, Doppelpost prüfen, posten.
#      Ein Fehler bei einem Ort hält die anderen nicht auf.
#   5. Zusammenfassung ausgeben. Gab es Fehler, endet das Programm mit
#      Fehlercode 1. GitHub zeigt den Lauf dann rot an.
# ==========================================================================
def baue_post(aufgabe: Aufgabe) -> str:
    """Baut den Text für eine Aufgabe und stellt sicher, dass er in einen Post passt.

    Sicherheitsnetz (seit Version 3.1): Wäre der Text länger als erlaubt,
    wird er noch einmal ohne die Erklärungszeile "(+1) = next day" gebaut.
    So fällt ein Post lieber etwas knapper aus, als dass er gar nicht
    erscheint. Passt er auch dann nicht, bricht die Funktion mit einem
    Fehler ab.
    """
    # Eine Mitteilung ist ein fertiger Text. {ort} wird durch den Ortsnamen ersetzt.
    if aufgabe.text is not None:
        text = aufgabe.text.replace("{ort}", aufgabe.ort.name)
        if len(text) > BSKY_MAX_ZEICHEN:
            raise RuntimeError(f"Der Text hat {len(text)} Zeichen (Limit {BSKY_MAX_ZEICHEN}).")
        return text

    text = baue_text(aufgabe.ort, aufgabe.tag, aufgabe.heute)
    if len(text) > BSKY_MAX_ZEICHEN:
        text = baue_text(aufgabe.ort, aufgabe.tag, aufgabe.heute, mit_erklaerung=False)
        log(f"Hinweis ({aufgabe.ort.kurzname}): Text war zu lang, die Erklärungszeile wurde weggelassen.")
    if len(text) > BSKY_MAX_ZEICHEN:
        raise RuntimeError(f"Der Text hat {len(text)} Zeichen (Limit {BSKY_MAX_ZEICHEN}).")
    return text


def _zeit_aus_text(text: str) -> datetime:
    """Liest einen Zeitpunkt wie 2026-12-20T05:55:00Z (nur für Tests). Ohne Angabe gilt UTC."""
    try:
        zeitpunkt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        raise argparse.ArgumentTypeError(f"\"{text}\" ist kein Zeitpunkt. Beispiel: 2026-12-20T05:55:00Z")
    return zeitpunkt.replace(tzinfo=UTC) if zeitpunkt.tzinfo is None else zeitpunkt.astimezone(UTC)


def _waehle_orte(alle_orte: dict[str, Ort], auswahl: str) -> list[Ort]:
    """Wählt die Orte aus, die mit --orte genannt wurden (leer oder "alle" = alle).

    Die Reihenfolge entspricht der Tabelle. Ein unbekannter Kurzname ist ein
    Fehler, damit sich ein Tippfehler nicht unbemerkt auswirkt.
    """
    namen = [n.strip().lower() for n in auswahl.split(",") if n.strip()]
    if not namen or namen == ["alle"]:
        return list(alle_orte.values())
    unbekannt = [n for n in namen if n not in alle_orte]
    if unbekannt:
        sys.exit(f"Fehler: Unbekannte Orte: {', '.join(unbekannt)}. "
                 f"In der Tabelle stehen: {', '.join(alle_orte)}.")
    return [ort for kurzname, ort in alle_orte.items() if kurzname in namen]


def _lese_konten_text(datei: Path | None) -> str | None:
    """Holt die Kontenliste: aus einer Datei (Tests) oder aus der Umgebungsvariablen BSKY_KONTEN."""
    if datei:
        try:
            wert = datei.read_text(encoding="utf-8-sig")
        except OSError as fehler:
            sys.exit(f"Fehler: Die Kontendatei {datei} lässt sich nicht lesen ({fehler}).")
    else:
        wert = os.environ.get("BSKY_KONTEN", "")
    return wert if wert.strip() else None


def _position_text(ort: Ort) -> str:
    """Formt die Position als Text, z. B. "47.6606 N, 9.1756 E"."""
    return (f"{abs(ort.lat):.4f} {'N' if ort.lat >= 0 else 'S'}, "
            f"{abs(ort.lon):.4f} {'E' if ort.lon >= 0 else 'W'}")


def pruefe(orte: list[Ort], alle_orte: dict[str, Ort], konten: dict[str, Konto],
           konten_text: str | None, konten_fehler: list[str], geheimnisse: list[str],
           jetzt: datetime, pds: str) -> int:
    """Prüfmodus: kontrolliert Tabelle, Konten und Anmeldung. Postet NIE etwas.

    Für jeden Ort zeigt er Position, Zeitzone, die nächsten Postzeiten (in
    Weltzeit UND Ortszeit, damit du die Zeitzone kontrollieren kannst), die
    Länge der beiden Posts und das Ergebnis der Anmeldung.
    Ergebnis: die Zahl der gefundenen Probleme.
    """
    probleme = 0
    log(f"=== Prüfung am {jetzt:%Y-%m-%d %H:%M} UTC ===")
    if konten_text is None:
        probleme += 1
        log("✗ Das Secret BSKY_KONTEN ist leer oder fehlt. Die Anmeldungen können nicht geprüft werden.")
    for meldung in konten_fehler:
        probleme += 1
        log(f"✗ {meldung}")

    for ort in orte:
        lokal = jetzt.astimezone(ort.tz)
        log(f"{ort.kurzname}: {ort.name}, {_position_text(ort)}, {ort.zone} "
            f"(jetzt {lokal:%H:%M} Ortszeit, {zonenname(ort, lokal.date())})")
        morgen, abend = naechste_postzeiten(ort, jetzt)
        for bezeichnung, zeit in (("Morgenpost", morgen), ("Abendpost", abend)):
            if zeit is None:
                probleme += 1
                log(f"  ✗ {bezeichnung}: in den nächsten 2 Tagen nicht gefunden")
            else:
                ortszeit = zeit.astimezone(ort.tz)
                log(f"  {bezeichnung}: {zeit:%d.%m. %H:%M} UTC = {ortszeit:%H:%M} Ortszeit")
        # Beide Posts bauen und die Länge prüfen.
        try:
            tag = lokal.date()
            laengen = [len(baue_post(Aufgabe(ort, "heute", tag, tag))),
                       len(baue_post(Aufgabe(ort, "morgen", tag + timedelta(days=1), tag)))]
            log(f"  Textlänge: {laengen[0]} / {laengen[1]} Zeichen (Limit {BSKY_MAX_ZEICHEN})")
        except Exception as fehler:  # noqa: BLE001 - jeder Fehler gehört ins Protokoll
            probleme += 1
            log(f"  ✗ Text: {type(fehler).__name__}: {fehler}")
        # Konto prüfen: vorhanden, und klappt die Anmeldung?
        if konten_text is None:
            continue
        konto = konten.get(ort.kurzname)
        if konto is None:
            probleme += 1
            log(f"  ✗ Konto: kein gültiger Eintrag für \"{ort.kurzname}\" in BSKY_KONTEN")
            continue
        try:
            anmelden(pds, konto)
            log("  ✓ Konto: Anmeldung hat geklappt")
        except Exception as fehler:  # noqa: BLE001
            probleme += 1
            log(f"  ✗ Konto: Anmeldung fehlgeschlagen – {unkenntlich(str(fehler), geheimnisse)}")
        time.sleep(PAUSE_ZWISCHEN_POSTS)

    # Konten ohne Ort sind fast immer ein Tippfehler im Kurznamen.
    for kurzname in konten:
        if kurzname not in alle_orte:
            probleme += 1
            log(f"✗ Konto \"{kurzname}\" hat keinen passenden Ort in der Tabelle.")
    log(f"=== Prüfung beendet: {probleme} Problem(e) ===")
    return probleme


def fuehre_aus(aufgaben: list[Aufgabe], konten: dict[str, Konto], geheimnisse: list[str],
               pds: str, nur_anzeigen: bool, erzwingen: bool) -> tuple[int, int, list[str]]:
    """Arbeitet die Aufgaben der Reihe nach ab.

    Für jede Aufgabe: Text bauen und anzeigen. Wenn gepostet werden soll:
    anmelden, prüfen, ob es den Post schon gibt, und sonst posten. Jede
    Aufgabe läuft für sich in einem Schutzblock (try/except): Geht bei einem
    Ort etwas schief, wird der Fehler gemeldet und es geht mit dem nächsten
    Ort weiter.
    Ergebnis (Rückgabe): (Zahl gepostet, Zahl schon vorhanden, Orte mit Fehler)
    """
    gepostet = vorhanden = 0
    fehlerorte: list[str] = []
    for nummer, aufgabe in enumerate(aufgaben):
        marke = aufgabe.ort.kurzname
        zusatz = " (nachgeholt)" if aufgabe.nachgeholt else ""
        try:
            text = baue_post(aufgabe)
            if aufgabe.modus == "mitteilung":
                log(f"=== {marke}: Mitteilung, {len(text)} Zeichen ===")
            else:
                log(f"=== {marke}: {aufgabe.modus}, Zieltag {aufgabe.tag}{zusatz}, {len(text)} Zeichen ===")
            print(text, flush=True)
            print(flush=True)
            if nur_anzeigen:
                continue

            konto = konten.get(marke)
            if konto is None:
                raise RuntimeError("Kein gültiger Eintrag für diesen Ort in BSKY_KONTEN.")
            sitzung = anmelden(pds, konto)
            if not erzwingen and schon_gepostet(pds, sitzung, text, ganzer_text=aufgabe.modus == "mitteilung"):
                vorhanden += 1
                log(f"– {marke}: Diesen Post gibt es schon, nichts zu tun.")
            else:
                uri = poste(pds, sitzung, text)
                gepostet += 1
                log(f"✓ {marke}: gepostet {uri}")
        except Exception as fehler:  # noqa: BLE001 - ein Ort darf die anderen nicht stoppen
            fehlerorte.append(marke)
            log(f"✗ {marke}: {type(fehler).__name__}: {unkenntlich(str(fehler), geheimnisse)}")
        if not nur_anzeigen and nummer < len(aufgaben) - 1:
            time.sleep(PAUSE_ZWISCHEN_POSTS)
    return gepostet, vorhanden, fehlerorte


def main() -> None:
    # Schritt 1: Die Optionen der Kommandozeile festlegen und einlesen.
    parser = argparse.ArgumentParser(description="Sonnenzeiten für viele Orte auf Bluesky posten")
    parser.add_argument("--modus", choices=["plan", "auto", "heute", "morgen", "pruefen", "mitteilung"], default="plan",
                        help="plan = planmäßiger Lauf (Standard): postet für alle Orte, bei denen es "
                             "zur nächsten vollen Stunde 07:00 bzw. 17:00 Uhr Ortszeit ist; "
                             "heute = Morgenpost, morgen = Abendpost, auto = je Ort nach Uhrzeit; "
                             "pruefen = Tabelle, Konten und Anmeldung prüfen (postet nie); "
                             "mitteilung = den Text aus --text auf allen gewählten Konten posten")
    parser.add_argument("--text", default="", metavar="TEXT",
                        help="Text der Mitteilung (Modus mitteilung), englisch, höchstens 300 Zeichen. "
                             "{ort} wird durch den Ortsnamen ersetzt, \\n durch einen Zeilenumbruch")
    parser.add_argument("--orte", default="", metavar="KURZNAMEN",
                        help="nur diese Orte, durch Komma getrennt (leer oder 'alle' = alle)")
    parser.add_argument("--date", type=date.fromisoformat, metavar="JJJJ-MM-TT",
                        help="bestimmtes Zieldatum (Test); überschreibt --modus heute/morgen/auto")
    parser.add_argument("--heute", type=date.fromisoformat, metavar="JJJJ-MM-TT",
                        help="so tun, als wäre heute dieser Tag (nur für Tests)")
    parser.add_argument("--jetzt", type=_zeit_aus_text, metavar="JJJJ-MM-TTThh:mm:ssZ",
                        help="so tun, als wäre es jetzt diese Weltzeit (nur für Tests)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Texte nur ausgeben, nicht posten")
    parser.add_argument("--nicht-warten", action="store_true",
                        help="im Modus plan nicht bis zur vollen Stunde warten")
    parser.add_argument("--erzwingen", action="store_true",
                        help="posten, auch wenn es den Post auf dem Konto schon gibt")
    parser.add_argument("--tabelle", type=Path, default=TABELLE_STANDARD, metavar="DATEI",
                        help=f"Tabelle der Orte (Standard: {TABELLE_STANDARD.name})")
    parser.add_argument("--konten-datei", type=Path, metavar="DATEI",
                        help="Kontenliste aus dieser Datei statt aus BSKY_KONTEN (nur für Tests)")
    parser.add_argument("--version", action="version", version=f"sonnenbot {VERSION}")
    args = parser.parse_args()

    jetzt = args.jetzt or datetime.now(UTC)
    pds = os.environ.get("BSKY_PDS_URL", BSKY_STANDARD_PDS).rstrip("/")

    # Schritt 2: Die Tabelle der Orte lesen. Fehlerhafte Zeilen werden gemeldet
    # und übersprungen. Sie lassen den Lauf am Ende rot enden, damit man sie bemerkt.
    alle_orte, ort_fehler, hinweise = lese_orte(args.tabelle)
    for meldung in hinweise:
        log(f"Hinweis: {meldung}")
    for meldung in ort_fehler:
        log(f"✗ {meldung}")
    if not alle_orte:
        sys.exit("Fehler: In der Tabelle steht kein gültiger Ort.")
    orte = _waehle_orte(alle_orte, args.orte)

    # Schritt 3: Die Konten lesen und sofort vor dem Protokoll verstecken.
    konten_text = _lese_konten_text(args.konten_datei)
    konten, konten_fehler, geheimnisse = ({}, [], []) if konten_text is None else lese_konten(konten_text)
    maskiere_geheimnisse(geheimnisse)

    # Schritt 4a: Prüfmodus. Er zeigt alles und beendet das Programm.
    if args.modus == "pruefen":
        probleme = pruefe(orte, alle_orte, konten, konten_text, konten_fehler, geheimnisse, jetzt, pds)
        sys.exit(1 if probleme or ort_fehler else 0)

    for meldung in konten_fehler:
        log(f"Warnung: {meldung}")

    # Schritt 4b: Aufgaben bestimmen.
    ziel = None
    if args.modus == "plan":
        ziel = ziel_stunde(jetzt)
        aufgaben = faellige_aufgaben(orte, jetzt)
        log(f"Lauf um {jetzt:%Y-%m-%d %H:%M} UTC, Zielstunde {ziel:%H:%M} UTC: "
            f"{len(aufgaben)} Post(s) fällig.")
    elif args.modus == "mitteilung":
        # Den Text vor dem Posten für ALLE gewählten Orte prüfen, damit nicht erst
        # nach der Hälfte der Konten auffällt, dass er zu lang ist.
        mitteilung = args.text.replace("\\n", "\n").strip()
        if not mitteilung:
            sys.exit("Fehler: Für eine Mitteilung fehlt der Text (--text).")
        zu_lang = [f"{o.kurzname} ({len(mitteilung.replace('{ort}', o.name))} Zeichen)"
                   for o in orte if len(mitteilung.replace("{ort}", o.name)) > BSKY_MAX_ZEICHEN]
        if zu_lang:
            sys.exit(f"Fehler: Die Mitteilung ist zu lang (Limit {BSKY_MAX_ZEICHEN}): {', '.join(zu_lang)}. "
                     f"Es wurde nichts gepostet.")
        aufgaben = aufgaben_mitteilung(orte, mitteilung, jetzt)
        log(f"[Modus: mitteilung] {len(aufgaben)} Konto/Konten: {', '.join(a.ort.kurzname for a in aufgaben)}")
    else:
        aufgaben = aufgaben_von_hand(orte, args.modus, jetzt, args.date, args.heute)
        log(f"[Modus: {args.modus}] {len(aufgaben)} Post(s) für Ort(e): "
            f"{', '.join(a.ort.kurzname for a in aufgaben)}")

    # Schritt 5: Zugangsdaten nötig? Nur, wenn wirklich gepostet wird.
    if aufgaben and not args.dry_run and konten_text is None:
        sys.exit("Fehler: Das Secret BSKY_KONTEN (Umgebungsvariable) ist leer oder fehlt.")

    # Schritt 6: Im planmäßigen Lauf bis zur vollen Stunde warten. Der Lauf
    # beginnt absichtlich vor der vollen Stunde, damit GitHub-Verspätungen
    # den Post nicht verzögern. Ist die Zeit schon vorbei, geht es sofort los.
    wartet = (ziel is not None and not args.dry_run and not args.nicht_warten and args.jetzt is None
              and any(not a.nachgeholt for a in aufgaben))
    if wartet:
        rest = (ziel - datetime.now(UTC)).total_seconds()
        if 0 < rest <= MAX_WARTEN_SEKUNDEN:
            log(f"Warte {rest:.0f} Sekunden bis {ziel:%H:%M} UTC …")
            time.sleep(rest)

    # Schritt 7: Abarbeiten und zusammenfassen.
    gepostet, vorhanden, fehlerorte = fuehre_aus(
        aufgaben, konten, geheimnisse, pds, args.dry_run, args.erzwingen)
    if args.dry_run:
        log(f"[Dry-Run] {len(aufgaben)} Text(e) gezeigt, nichts gepostet.")
    elif aufgaben:
        log(f"Zusammenfassung: {gepostet} gepostet, {vorhanden} schon vorhanden, "
            f"{len(fehlerorte)} mit Fehler{': ' + ', '.join(fehlerorte) if fehlerorte else ''}.")
    if fehlerorte or ort_fehler:
        sys.exit(1)


# ==========================================================================
# ABSCHNITT 10: Startpunkt
# --------------------------------------------------------------------------
# Diese Zeile sorgt dafür, dass main() nur dann startet, wenn du die Datei
# direkt ausführst (python3 sonnenbot.py), nicht wenn sie von einem anderen
# Programm importiert wird.
# ==========================================================================
if __name__ == "__main__":
    main()
