# Beispiel-Bericht (erfunden, gekürzt)

Erfundenes Projekt „Ticketladen“ (Next.js + FastAPI), Stufe `ultra`. So sieht das Ergebnis eines Laufs aus.

---

Geprüft: 8 Segmente, 187 Dateien, alle Schichten, Stufe `ultra` mit Cluster. Angenommene Last: 4 Server-Prozesse, Postgres live, SQLite in Tests.

**Zahlen:** 61 gemeldet · 34 bestätigt · 27 verworfen · 22 behoben · 12 zur Entscheidung. Tests 412 → 431, vorher 2 rot, jetzt 0.

**Noten (vorher → nachher)**

| Segment | Note | Grund |
|---|---|---|
| 2 Bestellung | **F → C** | Jeder angemeldete Nutzer konnte fremde Bestellungen lesen. Behoben. Der letzte Platz kann weiter doppelt verkauft werden (Punkt 1). |
| 4 Zahlung | **D → C** | Webhook ohne Schutz gegen Wiederholung, behoben. Erstattung bleibt ohne Test. |
| 6 Admin | **C → C** | Export lädt alle Zeilen in den Speicher. Entscheidung offen. |
| übrige | **B** | Nur Mittleres und Kleines. |
| **Projekt** | **F → C** | Nicht live-tauglich vor dem Lauf. Jetzt tragbar, Zahlung braucht noch Arbeit. |

## Behoben

**Segment 2 – Bestellung** (Commit `3f9c2aa`)
- `S2-01` Fremde Bestellung lesbar: `GET /api/orders/{id}` prüfte nur die Anmeldung, nicht den Besitzer. Test `test_audit02.py::test_fremde_bestellung_403` rot → grün. Geschwister: dieselbe Lücke in `/invoices/{id}` und `/tickets/{id}/pdf`, mit behoben.
- `S2-04` Menge 0 erzeugte eine Bestellung über 0,00 € mit gültigem Ticket.

**Segment 4 – Zahlung** (Commit `81d04be`)
- `S4-02` Derselbe Webhook zweimal → zwei Tickets für eine Zahlung. Jetzt eindeutiger Schlüssel auf der Ereignis-Nummer.

## Deine Entscheidung

### Muss

**1. Zwei Käufer bekommen den letzten Platz** — `orders.py:142` · hoch · hergeleitet
- **Was das ist:** Die Prüfung „noch Plätze frei?“ und das Abziehen sind zwei getrennte Schritte.
- **Problem:** Zwei Prozesse lesen beide „1 frei“ und verkaufen beide. Lokal mit SQLite nicht nachstellbar, am Code hergeleitet (Zeilen 142–151).
- **Korrektur:** Ein `UPDATE … WHERE frei > 0` statt Lesen und Schreiben. Etwa 6 Zeilen. Nicht behoben, weil es das Verhalten beim Ausverkauf ändert.
- **Wenn wir es lassen:** Bei gefragten Terminen überbuchte Plätze und Erstattungen von Hand.
- **Empfehlung:** Machen, vor dem nächsten großen Verkauf.

### Sollte

**2. Erstattung ohne Test** — `billing.py:210` · mittel …

### Kann

Klein, nicht gegengeprüft, nicht behoben: „Jetzt Bestellen“ gegen „Jetzt kaufen“; Datum auf der Quittung im US-Format; …

**Muster:** Besitzprüfung fehlte an 3 Stellen, jedes Mal bei Routen mit einer ID im Pfad. Maßnahme: eine gemeinsame Funktion `get_owned(model, id, user)` und ein Test, der alle Routen mit ID gegen einen fremden Nutzer aufruft.

`Urteil:` Vor dem Lauf nicht live-tauglich. Jetzt tragbar; Punkt 1 vor dem nächsten großen Verkauf beheben.

`Schlanker: −310 Zeilen, −2 Pakete möglich.`

**Verdacht, nicht belegt:** Sitzung bleibt nach Passwort-Wechsel gültig (`auth.py:88`).

**Nicht geprüft:** Docker-Bau, echte Zahlungen, Mail-Zustellung.
