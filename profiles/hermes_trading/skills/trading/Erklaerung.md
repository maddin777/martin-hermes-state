# Änderungshistorie — Trading Skill

**Stand:** Paketen A–D + Sprints 1–7 + Bugfix-Sprint + Screener-Source + Watchlist-Performance-Fix + Rollen-Sprint R1–R4 + **Turtle-Konfluenz-Sprint** + **Phase 1+2 Fix (09.08.2026)** + **Watchlist-Cleanup-Archivierung (09.08.2026)** + **UK-Microcap-Gate (14.08.2026)** + **DQ-Isolation + Alarm-Crons (16.08.2026)** + **Drawdown-15-25-Zone auf 6 Pos (17.08.2026)** + **DQ-.L-Aufräumung im Cleanup + täglicher Cleanup (19.08.2026)** + **DQ-Deaktivierungs-Verifikation + Cleanup 1c (24.08.2026)** + **DQ-Root-Clause-Fix: keine Reaktivierung gedroppter .L + Dry-Run read-only (26.08.2026)** + **Selection Momentum-/Liquiditäts-Gate (27.08.2026)** + **Drawdown-Heilungs-Beschleunigung 15-25%: Size 65% + Conf 75% (01.09.2026)** + **Grok entfernt, twitterapi.io Standard (01.09.2026)** + **Alternative Momentum-Swing-Strategie dokumentiert (06.09.2026)** + **Volume-Backtest: NICHT übernommen (06.09.2026)** + **Sektor-abhängige Regime (07.09.2026)** + **Overlay-Bug Fix (07.09.2026)** + **Analyse-Sprint: 7 Defekte behoben (08.09.2026)** + **Messbarkeit: Gates, Quellen-Taxonomie, Beneficiary-Lifecycle, Video-Retry (08.09.2026)** + **Sizing entkoppelt, Momentum-Faktor repariert, Schattenbuecher (08.09.2026)** + **Kanonik-Mirror-Fix (.SG/.MU/ISIN) + Attributions-Oszillation Root-Cause (10.09.2026)** + **Pre-Delivery-Verification-Gate (14.09.2026)** + **Pfadgenaue Exit-Simulation + Optimizer-Fix + Exit-Profil-Leiter (18.09.2026)** + **Mentions-Gate + Factor-Ranker US-only (19.09.2026)** + **Pipeline-Kopplung + LLM-Abschneidungs-Fix (21.09.2026)** + **Reasoning-Tuning Scout/Analyst, gemessen (22.09.2026)** + **Robustheits-Gate, Vorab-Kriterien Schattenbuch, YT-Fade (28.09.2026)** + **Jobs wieder eingeplant + LLM-/Polymarket-Reparaturen (28.09.2026)** + **DB-Backup wieder eingeplant (29.09.2026)** + **Schattenspur h_tv_screener (29.09.2026)** + **Jev-Veto-Probe TV-Screener (29.09.2026)** + **Jev-Veto-Annotation h_tv_screener (29.09.2026)** + **Drawdown-Notbremse: Cash-Fix K1 (30.09.2026)** + **Depotwert einheitlich Cash + Marktwert, N11 (30.09.2026)** + **Wiedereinstieg nach Notbremse mit neuem Referenzwert, K1b (30.09.2026)** + **Teil-TP-Gewinne im Ledger, K3 (30.09.2026)** + **Teil-TP-Altfälle nachgebucht, K3b (30.09.2026)** + **Entry-Kommission und Teil-TP-Kosten verbucht, N12 (30.09.2026)** + **Dashboard-Zugriffsschutz, K2 Code-Teil (30.09.2026)** + **Social Scanner, Quellen-Gewichte, Extraktor (K5, K6, M16, M9, M13, M14, N5, N6; 30.09.2026)** + **Watchlist-Status, Dedup, Alias-Prüfung, PEAD, Alias-Bereinigung (K4, M11, M12, M10, M15; 30.09.2026)** + **Gates repariert: VIX, SHORT-Thesis, Overnight-Gap 0,8 ATR, Conviction beim Entry (M1, M3, M2, M4; 30.09.2026)** + **Auswertung: nightly_eval, Benchmark, Quellen-Lifecycle, Replay-/Time-Stop-Schalter (M6, M7, M8, M5, N9, N4; 30.09.2026)** + **Externe Datenquellen: Tavily, Polymarket, thesis_monitor, factor_ranker (M17, M18, M19, M20; 30.09.2026)** + **Hygiene: atomare Writes, technical_validator abschaltbar, Währungen, Rauchtest (N3, N1, N2, N7, N8, N21; 30.09.2026)** + **thematic und Randbereiche: setup_thematic.sh gesperrt, briefing, Theme-Merge, Lifecycle, Screener (N13–N20; 30.09.2026)** + **Restpunkte: Sektor-Sperrliste in der DB, Fill-Schalter an, Crabel-Shadow mit Live-Exit, Optimizer nur Vorschlag (N10, M5, N9, N21; 30.09.2026)** + **Nachprüfung: Positionslimits im Entry-Loop, ein Regime für Größe und Stop, Heimatbörse vor OTC-ADR (P1–P3; 30.09.2026)** + **Nachprüfung: LLM-Validator wirksam, Committee ohne Token-Abbrüche, ehrliche Kennzahlen, Sektor-Probation erreichbar, Quellen-Bewertung im 90-Tage-Fenster (P5–P9; 30.09.2026)** + **Nachprüfung: Wechselkurse SAR/TWD, belastbares Dashboard, Drawdown-Monitor mit echtem ATH, Notbremse mit Slippage/Teil-TP (P10–P13; 30.09.2026)**

## 10.09.2026 — Kanonik-Mirror-Fix + Attributions-Oszillation (Vault-Insights-Vorschläge 1–3)

Umgesetzt aus dem vault-insights-daily-Report vom 10.09.2026 (Abschnitt C).
Beide Vorschläge hatten dieselbe Ursache-Klasse: **Spiegel-Listings und
eingefrorene Felder verzerrten Statistiken, ohne dass sich real etwas verschob.**

### Vorschlag 1+3 — `.SG`/`.MU`/ISIN-Spiegel-Ticker als Pseudo-Shorts

**Symptom:** NetApp stand als `NTA.SG` in der Watchlist (Sektor `Other`,
kein `tech_score`), Short-C 82 % > Long-C 77 % → zählte als Bärensignal.
Analog Snowflake (`US8334451098.SG`), Swatch (`UHRN.SG`), Chevron (`CHV.SG`),
XPeng (`8XPA.SG`), Seagate (`IE00BKVD2N49.SG`), MicroStrategy (`MIGA.MU`),
Evercore (`QGJ.MU`).

**Root Cause:** `technical_validator.resolve_ticker()` Schritt 3 (yfinance-Suche)
bevorzugte **explizit** eine DE-Börse:
`if q.get("exchange") in ("GER","XETRA","FRA","STU","MUN"): return q.get("symbol")`.
`STU` = Stuttgart = `.SG`. Damit wurde systematisch das Nebenboersen-Spiegel-
Symbol genommen statt des Primärlistings. Folgen: yfinance liefert für diese
Symbole KEINEN Sektor (→ `Other`) und zu wenig Liquidität/Bars für einen
`tech_score` → die Zeile fiel ohne Filterung als Sentiment-Short in die Statistik.

**Fix:**
1. `technical_validator.resolve_ticker()` — DE-Bevorzugung entfernt; es gilt
   jetzt dieselbe Priorität wie in `company_validator._exchange_priority`
   (US-Primär > `.DE` > Sonstige > `.SG/.MU/.F/.DU/.HM/.BE`). Zusätzlich wird
   das DB-Kanonik-Mapping auf jedes Ergebnis angewendet.
2. **DB-First (kein Hardcode):** 18 neue Regeln in `canonical_tickers`
   (NTA.SG→NTAP, US8334451098.SG→SNOW, UHRN.SG→UHRN.SW, CHV.SG→CVX,
   8XPA.SG→XPEV, IE00BKVD2N49.SG→STX, MIGA.MU→MSTR, QGJ.MU→EVR, NYT.SG→NYT,
   PFE.F→PFE, ISIN-Varianten ohne Suffix …). Seed-Listen in `signal_manager.py`
   und `watchlist_manager.py` mitgezogen (greifen nur bei leerer Tabelle).
3. **Einmal-Migration `scripts/canonicalize_watchlist.py`** (Dry-Run default,
   `--apply` schreibt, `--auto` löst zusätzlich Nebenboersen-Mirror ohne Score
   per yfinance-Namenssuche auf). 9 Zeilen umbenannt, 2 gemerged
   (MIGA.MU→MSTR, YDX.MU→NBIS). Danach `refresh_tech_scores.py`.
   **Guard:** `resolve_primary()` verlangt Namensähnlichkeit ≥ 0.6 und
   Priorität vor Ähnlichkeit — sonst wurde "Contemporary Amperex Technology"
   (CATL) auf `TSM` (TSMC, sim 0.45) bzw. Galaxy Digital auf `0P0.DE` statt
   `GLXY` gemappt. Ergebnis: CATL → `3750.HK` (sim 1.00).
4. Sektoren der neuen Primär-Zeilen aus yfinance nachgezogen (EVR, GLXY, NYT,
   SNOW, STX, UHRN.SW, XPEV waren leer geerbt).
5. `watchlist_cleanup.py` Stufe 1b erweitert: `.L` → auch `.F/.MU/.SG/.DU/.HM/.BE`
   ohne `tech_score` werden auf `dropped` / `notes='no-liquidity-gate'` gesetzt
   (Sicherheitsgurt; verhindert Wiederauferstehung via Resurrection-Guard).
6. Zombie entfernt: `WDI.HM` (Wirecard AG, insolvent seit 2020, 0,015 €,
   aber `tech_score` 0.825) → `dropped`.

**Verifikation:** 0 aktive Nicht-Primär-Ticker im Export; NTAP hat jetzt
`tech_score` 0.85 / Technology, SNOW 0.825, CVX 0.80, DELL 0.85, GTLB 0.875.

### Vorschlag 2 — Attributions-Oszillation (Tag 11): Root Cause gefunden

**Symptom:** Die Quellen-Attribution (Kanal-Zählung über die exportierte
Watchlist) schwankte täglich um ±5–15 pro Quelle, Summe 221 → 302 → 383.

**Root Cause (gemessen, nicht vermutet):** Der Aggregations-UPDATE in
`watchlist_manager.py` schreibt `channels` nur für
`status IN ('watching','dropped')`. **Bought-Zeilen (82 von 110 exportierten
Zeilen = 75 %) behielten damit ihren Kanal-Stand vom KAUFDATUM.**

Reconciliation gegen `watchlist_mentions` (14-Tage-Fenster, `WATCHLIST_DAYS=14`):

| Status | Zeilen | Abweichung gespeichert vs. Live-Fenster |
|---|---|---|
| bought | 82 | **78** |
| watching | 28 | 7 (Alias-Artefakt der Prüfung) |

Beispiele: AAPL hatte 16 Kanäle gespeichert, aber nur 6 im Fenster; CRWD war
seit 04.06. eingefroren (7 statt 3).

**Wirkung:** Die Metrik mischte zwei Zeitbasen — 28 täglich aktualisierte
`watching`-Zeilen + 82 eingefrorene `bought`-Zeilen. Dadurch sprangen die
Tageszählungen, obwohl sich real nichts verschoben hatte. Der Report
protokollierte das seit 11 Tagen als „Oszillation".

**Fix:**
1. `watchlist_manager.py` zieht `channels` auch für `status='bought'` nach —
   **bewusst nur das Attributions-Feld**; Status, Entry-Daten, Conviction und
   `last_seen` bleiben unangetastet (keine Exit-/Reaktivierungslogik kippt).
2. `bought`-Zeilen **ohne** aktuelle Mentions bekommen `channels='[]'`
   (sonst steht der Kaufdatum-Stand für immer in der Statistik; 32 Zeilen).
3. `watchlist.channels`-Normalisierung nutzte `WHERE id=?` — 942 von 1781 Zeilen
   haben `id IS NULL` (Dedup arbeitet mit `rowid`) → griff ins Leere. Jetzt `rowid`.
4. Einmal-Backfill der 78 abweichenden bought-Zeilen.

**Verifikation:** Attributionen 384 → **167**, Mismatch-Zeilen 85 → 7
(verbleibende 7 sind `watching` und ausschließlich ein Alias-Artefakt der
Prüfprozedur, kein Datenfehler). Die Quelle ist jetzt eine **einzige Zeitbasis**.

**Sekundärbefund:** Der Sprung 221 → 302 → 383 ist teilweise auf die
08.09.-Änderung zurückzuführen (Export zeigte vorher nur die Top-3-Kanäle pro
Zeile via `list(set(x))[:3]`, danach die volle Liste). Zahlen vor und nach dem
08.09. sind daher **nicht direkt vergleichbar**.

## 14.09.2026 — Pre-Delivery-Verification-Gate (Vault-Insights-Vorschlag 2)

Umgesetzt aus dem vault-insights-daily-Report vom 14.09.2026 (Abschnitt C,
Punkt 2): **Signal-Outputs vor der Delivery gegen feste Kriterien laufen
lassen** (proof-of-work statt Selbstbestätigung). Grundlage: Anthropic
"Methode 4" — der erste Blick des Operators soll nicht der 4./5. Blick des
Agenten sein.

### Was gebaut wurde

**Neues Script `scripts/pre_delivery_gate.py`:**
- `_fetch_candidates(con, limit)` — identische Shortlist-Query wie
  `nightly_eval.calc_top_signals` (status='watching', sortiert nach
  conviction_score_aged DESC).
- `verify_candidate(row, threshold)` — geprüfte Kriterien:
  1. `conviction_score_aged >= min_confidence` (aus config, Default 0.60)
  2. `tech_score` vorhanden (NOT NULL)
  3. `tech_direction == 'LONG'` (Entry braucht LONG; NEUTRAL/SHORT sind
     trotz hoher Conviction NICHT long-entry-fähig)
  4. Kein DQ-Fall: `.L`-Microcap ohne tech_score → block
  - Zusätzlich Warnung bei `mention_count <= 1` (Einzel-Mention-Hit fragil)
- `build_gate_line(con, limit=5)` — kompakte HTML-Zeile: `✅` entry-fähig,
  `⚠️` gewarnt, `🚫` blockiert, mit Schwelle im Header.

**Verdrahtung in `scripts/nightly_eval.py`:**
- `build_gate_line()` wird vor der Message-Konstruktion gerufen.
- Die Gate-Zeile wird BOTH in Tages-Report und Wochen-Report eingefügt,
  direkt nach dem Top-Signale-Block.
- Fehler beim Gate → graceful Degradation: die Zeile zeigt "❌ nicht
  verfügbar", der Report geht trotzdem raus (Gate blockiert NIE die Zustellung).

### Verhalten
- Der Report zeigt jetzt pro Top-Signal sofort, ob es das Entry-Gate besteht.
- Beispiel-Output (14.09.2026, live): "⚠️ 3 gewarnt (Schwelle 60%)" —
  Diageo/CAKE/BMY je nur 1 Mention → ⚠️, Allianz/Chevron → ✅.
- Das senkt den manuellen Review-Aufwand: Der Operator sieht beim ersten
  Blick, welche Top-Signale tatsächlich entry-fähig sind.

### Verifikation
- `python3 -c "import ast; ast.parse(...)"` → Syntax OK.
- `PYTHONPATH=. python3 scripts/pre_delivery_gate.py` → Gate läuft live gegen DB.
- Trockenlauf von `nightly_eval.main()` mit gemocktem `send_telegram` →
  Message enthält die Gate-Zeile, `main()` läuft komplett durch.

## 08.09.2026 — Sizing entkoppelt, Momentum-Faktor repariert, Schattenbücher

Dritter Teil des Analyse-Sprints. Adressiert den Verstärker (Sizing) und macht die
Selektionsfrage messbar (Schattenbücher), statt sie zu erraten.

### Sizing — die Conviction bestimmt nicht mehr die Größe

Gegenrechnung auf denselben 84 Trades (`P&L = pnl_pct × Größe`, keine Annahme über
andere Entries):

| Regel | P&L | Median | Max |
|---|---|---|---|
| **IST** (conviction-skaliert) | **−1.196 €** | 997 € | 3.006 € |
| Gleiche Größe 875 € (budgetkonform) | **−148 €** | 875 € | 875 € |
| Gleiches Risiko, Cap 1.200 € | −86 € | 1.200 € | 1.200 € |
| IST, hart auf 1.200 € gedeckelt | −494 € | 997 € | 1.200 € |

**Rund 1.050 der 1.196 € gingen auf die Conviction-Skalierung zurück, nicht auf die
Signalauswahl.** Ursache: die Conviction ist am oberen Ende gegenläufig (Band 1.00 =
29 Trades, WR 34 %, −1.168 €), und `max_position_pct_high` = 20 % setzte dort das
meiste Geld ein. Positionen ≥ 1.800 € (Ø-Conviction 0.95): 25 Trades, WR 24 %,
−1.659 €. Positionen 800–1.200 € (Ø-Conviction 0.87): 25 Trades, WR 52 %, +566 €.

Drei zusammenhängende Änderungen:

1. **Basisgröße für alle.** `max_position_pct` = 0.125 (1/8 des 70 %-Rahmens) als
   einziger Deckel. `max_position_pct_high/_low` bleiben als deprecated stehen und
   werden nicht mehr gelesen. Conviction entscheidet weiterhin, OB ein Trade genommen
   wird und in welcher Reihenfolge (`priority_score`) — nur nicht mehr, wie groß.
2. **`risk_pct_per_trade` 1.5 % → 0.8 %.** Der alte Wert war unerreichbar und damit
   wirkungslos: 1.5 % × 8 Positionen = 12 % Portfoliorisiko, der Allokationsrahmen
   erlaubt aber nur ~875 € pro Position ≈ 0.6 % Risiko. Gemessen: Median-Ist-Risiko
   **71 €** gegen 150 € Ziel. `min(vol_size, pct × portfolio, …)` wählte deshalb fast
   immer den pct-Deckel — die Risk-Parity war dekorativ. Bei 0.8 % bindet sie
   innerhalb des Rahmens, der pct-Deckel wird zur Sicherheitsgrenze.
3. **Bremskaskade additiv statt multiplikativ** (`combine_size_brakes()`, Floor 0.40).
   Vorher: Drawdown × Sektor-Regime × VIX × Probation = 0.65 × 0.5 × 0.5 = **16 %** der
   Basisgröße — ein valider Kandidat fiel unter die 200-€-Mindestgröße und wurde stumm
   verworfen (das neue Gate `size-below-minimum` zeigt genau das). Jetzt werden die
   Reduktionen addiert und am Floor abgeschnitten: mehrere Bremsen verstärken sich,
   können den Trade aber nicht rechnerisch auslöschen. Wer in einer Lage gar nicht
   handeln will, soll das über ein Gate entscheiden, nicht über eine Multiplikation
   gegen null.

### Momentum-Faktor — war für jeden Ticker identisch

`factor_scores.momentum_score` stand in **allen 4.844 Zeilen auf 1.0**. Ursache in
`_compute_momentum_score()`: der Default `idx = -1` ließ die Bedingung `if idx >= 0`
immer fehlschlagen, beide Returns wurden auf `0` gesetzt, die Funktion gab `0 − 0 = 0`
zurück — für jeden Ticker. `_percentile()` einer Liste aus lauter Nullen liefert für
jedes Element 1.0. Der mit 30 % höchstgewichtete Faktor trug damit exakt null
Querschnitts-Information; das Composite-Ranking lief allein auf
Quality/Value/Revision/LowVol.

- Negativer Index wird korrekt in eine Position übersetzt; zu kurze Historie liefert
  `None` und fällt aus dem Ranking, statt es mit einem erfundenen Neutralwert zu
  verwässern.
- `_percentile()` gibt bei Eingaben ohne Streuung jetzt 0.5 plus Warnung zurück statt
  1.0 — genau diese Rückgabe hatte den Bug unsichtbar gemacht („toter Faktor" sah aus
  wie „alle maximal stark").
- Universum: `us_universe.csv` (600 liquide US-Titel) wird dazugemischt, Limit von 200
  auf 400 angehoben (`factor_max_tickers`). 136 Ticker sind für ein Top-Dezil zu dünn.

Verifiziert an synthetischen Kursverläufen: Aufwärtstrend +0.566, Seitwärts −0.002,
Abwärts −0.254, Trend-mit-Spike +0.157 (der jüngste Monat wird korrekt abgezogen).

### PEAD — Fenster und Schwelle kalibriert

Befund: nur **9 von 1.038** Cache-Einträgen hatten überhaupt einen Boost ≠ 0 (0,9 %).
Das ist nicht kaputt, sondern strukturell — aber zwei Parameter passten nicht zum
Effekt, den sie abbilden sollen:

- **Fenster 4 → 10 Tage.** Post-Earnings-Announcement-Drift läuft über Wochen *nach*
  der Meldung; ein 4-Tage-Fenster misst die Ankündigungs-Reaktion, also gerade das,
  was der Effekt nicht ist.
- **Mindest-Überraschung 2 % (relativ).** Vorher zählte `diff > 0` jede Abweichung als
  BEAT, auch +0,0001 EPS. Ein Vorzeichentest auf verrauschten Schätzungen ist nahe an
  einem Münzwurf. `surprise_pct` wird jetzt mitgeschrieben, damit die Schwelle später
  aus Daten kalibriert statt geraten wird.

Beides per Environment übersteuerbar (`PEAD_WINDOW_DAYS`, `PEAD_MIN_SURPRISE_PCT`).

### Schattenbücher — `scripts/shadow_selection.py` (neu)

Vier Selektions-Regeln laufen täglich parallel, jede mit eigenem Buch und eigenem P&L.
Das Skript trifft **keine** Entscheidung: es ändert weder Config noch `positions`.

| Buch | Regel |
|---|---|
| `live_baseline` | Was der Live-Entry heute wählen würde — dieselbe Klausel wie `signal_manager`, inklusive der quellenabhängigen Mindest-Mentions. Ohne diese Referenz sind die anderen Zahlen bedeutungslos. |
| `h1_momentum` | Cross-sectional: Top-N nach `factor_scores.composite_score` mit Momentum-Perzentil ≥ 0.60. Kein absoluter Schwellenwert → hungert nie, flutet nie. Überspringt sich selbst mit Begründung, wenn `factor_scores` älter als 7 Tage ist. |
| `h2_pead` | PEAD als Primärquelle statt als +2 %-Aufschlag. |
| `h3_crowding` | Sentiment invertiert: unter den preisbestätigten Kandidaten die mit der *niedrigsten* Conviction — im **Band 0.30–0.65**. Die Untergrenze ist wesentlich: rankt man einfach aufsteigend, gewinnen Einträge mit conv≈0.12, und das ist kein leises Signal, sondern gar keines. |

Alle Bücher bekommen Levels aus derselben Quelle wie der Live-Entry
(`get_exit_config` über den Sektor-Regime-Schlüssel) und werden mit derselben
Simulation bewertet (`crabel_shadow_eval.simulate_forward`, per Import statt Nachbau) —
sonst wäre der Vergleich durch unterschiedliche Exit-Parameter verzerrt. Alle Bücher
nennen gleich viele Kandidaten (TOP_N = 5), sonst misst man Selektivität statt
Signalgüte.

Eingehängt als Schritt 7 der `trading_pipeline` (nach dem Signal Manager, damit das
Baseline-Buch denselben Watchlist-Zustand sieht wie der Live-Entry) und als kompakte
Zeile im täglichen Telegram-Report (`nightly_eval.build_shadow_line()`).

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/signal_manager.py` | Sizing von der Conviction entkoppelt; `combine_size_brakes()` |
| `data/strategy_config.json` | `max_position_pct` 0.15→0.125, `risk_pct_per_trade` 0.015→0.008, `size_brake_floor` neu |
| `thematic/factor_ranker.py` | Momentum-Index-Bug, `_percentile`-Guard, Universums-Merge, Limit 200→400 |
| `scripts/pead_signal.py` | Fenster 4→10 Tage, relative Mindest-Überraschung, `surprise_pct` im Info-Dict |
| `scripts/shadow_selection.py` (neu) | Vier Selektions-Bücher, Vorwärtsbepreisung, Bericht |
| `scripts/trading_pipeline.py` | Schritt 7 „Shadow Selection" |
| `scripts/nightly_eval.py` | `build_shadow_line()` in beiden Report-Formaten |

### Verifikation
Test-Suite 29 grün, AST über 21 Dateien. Bremskaskade gegen Referenzwerte geprüft
(Drawdown+Sektor+VIX: alt 16 % → neu 40 %). Momentum-Score an vier synthetischen
Kursverläufen. Schattenbücher gegen DB-Kopie: Auswahl idempotent (zweiter Lauf am
selben Tag erzeugt keine Duplikate), `positions` unberührt. Bewertungspfad mit echten
`exit_rules` und synthetischen Verläufen: steigend → TIME_STOP nach 7 d bei +4,80 %,
fallend → SL_HIT nach 4 d bei exakt −3,75 % (= 1,5 × ATR), seitwärts → TIME_STOP 0 %.

### Offen
`h1_momentum` liefert erst Kandidaten, wenn `factor_ranker` wieder läuft — die
Thematic-Pipeline steht seit 13.07. Das Buch meldet das selbst und übergeht sich,
statt stillzuschweigen. Und die Bücher entscheiden nichts: erst ab N≈30 je Hypothese
ist der Vergleich mit `live_baseline` belastbar.

## 08.09.2026 — Messbarkeit: Gate-Protokollierung, Quellen-Taxonomie, Beneficiary-Lifecycle, Video-Retry

Nachtrag zum Analyse-Sprint. Die vier als „offen" markierten Punkte sind umgesetzt.
Auslöser war eine Auswertung der 84 Trades nach Dimensionen, die einen Befund lieferte,
der die Priorisierung verändert hat.

### Vorbefund — die Conviction ist am oberen Ende gegenläufig

| Conviction beim Entry | n | WR | P&L | Ø Size |
|---|---|---|---|---|
| **= 1.00** | 29 | 34 % | **−1.168 €** | 1.402 € |
| 0.90–0.99 | 19 | 37 % | −193 € | 1.496 € |
| **unter 0.90** | 36 | 44 % | **+100 €** | 1.058 € |

93 % des Gesamtverlusts steckt im Top-Band des eigenen Scores; alles unterhalb 0.90 ist
zusammen leicht profitabel. Ursache in der Formel: `sentiment_score` ist der Bull-Anteil
der Mentions und wird bei **einer** bullishen Mention 1.0 — maximale Einigkeit ohne jede
Bestätigung. Verifiziert: 69 % aller Einträge mit Conviction 1.00 haben genau eine Mention.

Das Sizing verstärkt genau das: Positionen ≥ 1.800 € (Ø-Conviction 0.95) machen 25 Trades,
WR 24 %, **−1.659 €**; Positionen 800–1.200 € (Ø-Conviction 0.87) machen 25 Trades,
WR 52 %, **+566 €**. Ergänzend: 43 % der Trades sterben unter 4 Tagen und kosten −1.884 €,
die übrigen 48 Trades machen +623 €.

### Punkt 1 — Gate-Protokollierung an jedem Abbruch (`signal_manager.py`)
Von ~20 `continue`-Pfaden im Entry-Loop protokollierten drei. In der Live-DB stand deshalb
ausschließlich `gate='crabel'`, und es war nicht feststellbar, **wo** der Kandidatenstrom
versiegt. Jetzt schreibt ein Closure `_skip(gate)` an jedem Abbruch eine Zeile; 22 von 23
Pfaden sind angeschlossen (`already-open` bewusst nicht — das ist ein Duplikat, kein
geblockter Entry, und würde die Tabelle täglich fluten). Neue Gate-Namen u.a.
`cooldown-24h`, `no-price-data`, `sector-regime-bull`, `correlation`, `earnings-blackout`,
`macro-event-day`, `segment-history`, `size-below-minimum`, `sector-exposure`.

`size-below-minimum` ist dabei der diagnostisch wichtigste: die multiplikative Bremskaskade
(Drawdown × Sektor-Regime × VIX × Probation) kann einen validen Kandidaten unter 200 €
drücken — im Log sah das bisher aus wie „kein Kandidat".

`log_blocked_entry()` verträgt jetzt fehlende Preis-/ATR-Daten (Gates vor der Preisabfrage
schreiben NULL-Levels), und `crabel_shadow_eval.py` filtert Zeilen ohne `would_entry` aus
der Vorwärtsbepreisung — sie zählen für die Häufigkeitsstatistik, nicht für den
Counterfactual.

### Punkt 2 — Quellen-Taxonomie statt globaler Schwellen (`config.py`)
`min_mentions >= 2` war das bindende Entry-Kriterium (23 Kandidaten mit Conviction ≥ 0.65 →
2 → 0). Die Schwelle galt für alle Quellen gleich, obwohl der Screener genau eine Zeile pro
Ticker und Tag schreibt und sie strukturell nie erreichen konnte.

Neu in `config.py`: `DETERMINISTIC_CHANNELS`, `is_deterministic_source()`,
`confirmation_factor()`. Zwei Regeln bauen darauf auf:

1. **Mindest-Mentions quellenabhängig** — deterministische Quelle: 1 Mention genügt,
   Meinungsquellen: unverändert ≥ 2. Gemessen: **0 → 6 Kandidaten**. Bewusst nicht
   `min_mentions=1` global — das ergäbe 13 und ließe genau das Verlustband wieder herein.
2. **Bestätigungs-Faktor auf dem Sentiment-Term** — der Bull-Anteil wird mit der Zahl
   *unabhängiger Kanäle* skaliert (1 Kanal → ×0.5, ab 2 → ×1.0). Deterministische Quellen
   sind ausgenommen: eine reproduzierbare Messung gewinnt durch Wiederholung keine
   Information. Wirkung: Screener-Kandidat behält 0.763, Einzelmeinung fällt 0.763 → 0.443
   (unter `min_conviction`), „2 Mentions aus einem Kanal" 0.835 → 0.515. Das HIGH-Sizing-Band
   (≥ 0.80, 20 % Position) schrumpft von 2 auf 1 Kandidaten.

### Punkt 3 — Beneficiary-Lifecycle (`beneficiary_mapper.py`, beide `thesis_monitor.py`)
Zwei Befunde: `theme_beneficiaries.status` wurde von **keiner** Codestelle je geändert
(alle 220 auf `candidate`, die Filter `status != 'archived'` überall wirkungslos), und
208 davon sind älter als 60 Tage — jüngstes `last_updated` ist der 13.07. Trotzdem bekamen
33 Ticker daraus dauerhaft Conviction-Boost.

- **Schreibseite**: beide `thesis_monitor`-Writer setzen jetzt `beneficiary_id` (aufgelöst
  über `theme_id` + `ticker`). Die Spalte war in allen 81 Zeilen NULL — der Lookup lief
  immer leer, deshalb griff auch der Case-Fix vom selben Tag ins Nichts.
- **Lifecycle**: `sync_beneficiary_status()` leitet den Status bei jedem Mapper-Lauf neu ab —
  `archived` bei nicht-aktivem Theme, gebrochener These oder Mapping > 60 Tage; `active` bei
  aktivem Theme + INTACT; sonst `candidate`. Rein ableitend, damit kein fehlgeschlagener
  Lauf einen Zustand dauerhaft verfälscht. Verifiziert gegen DB-Kopie: 208 archiviert,
  Boost-Kreis **33 → 12 Ticker**, zweiter Lauf 0 Änderungen.
- **Zweites Netz**: `get_thesis_conviction_boost()` prüft zusätzlich das Alter, damit ein
  ausgefallener Mapper-Lauf keinen Boost aus monatealten Mappings durchlässt.

### Punkt 4 — Video-Retry und Quarantäne (`signal_extractor.py`)
Die Retry-Logik („nach 3 Fehlversuchen dauerhaft skippen") war **toter Code**: die Abfrage
holte ausschließlich `status='pending'`, ein auf `error` gesetztes Video kam nie wieder in
die Schleife. Beweis: alle 36 Fehler-Videos standen auf `error_count=1` — kein einziges hat
je einen zweiten Versuch bekommen. Jeder transiente Fehler war endgültiger Signalverlust.

- Auswahl umfasst jetzt `status='error' AND error_count < MAX_ERROR_ATTEMPTS` (Default 3,
  per Env übersteuerbar).
- Neuer Endzustand `failed` statt weiter `error` — nur so ist unterscheidbar, was noch
  wiederholt wird und was aufgegeben wurde.
- Neuer Endzustand `transcript_expired`: `cleanup_db()` leert Transkripte älter als 7 Tage;
  ein in diesem Fenster gescheitertes Video ist nicht nachholbar und kreist sonst endlos
  im Retry-Pool. Von den 36: **11 echt wiederholbar, 25 ohne Transkript**.
- Lauf-Bilanz und DB-Bestand werden am Ende ausgegeben, ab 10 endgültig gescheiterten
  Videos zusätzlich eine Log-Warnung. Bisher lief der Ausfall vollständig stumm.

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/signal_manager.py` | `_skip()`-Closure an 22 Gate-Pfaden; `log_blocked_entry` verträgt NULL-Levels; quellenabhängige `MENTIONS_CLAUSE` in beiden Kandidaten-Abfragen |
| `config.py` | `DETERMINISTIC_CHANNELS`, `is_deterministic_source()`, `confirmation_factor()`, `MIN_MENTIONS_DETERMINISTIC`, `MIN_CONFIRM_CHANNELS` |
| `scripts/watchlist_manager.py` | Bestätigungs-Faktor in beiden Conviction-Funktionen; Altersgrenze beim Thesis-Boost |
| `scripts/crabel_shadow_eval.py` | filtert Zeilen ohne `would_entry` aus der Vorwärtsbepreisung |
| `thematic/beneficiary_mapper.py` | `sync_beneficiary_status()` + Aufruf am Ende von `main()` |
| `scripts/thesis_monitor.py`, `thematic/thesis_monitor.py` | `beneficiary_id` wird geschrieben |
| `scripts/signal_extractor.py` | Retry-Auswahl, `MAX_ERROR_ATTEMPTS`, Zustände `failed`/`transcript_expired`, Lauf-Bilanz + Backlog-Warnung |

### Verifikation
Test-Suite 29 grün, AST-Check über 16 geänderte Dateien. Gegen DB-Kopien verifiziert:
`log_blocked_entry` mit und ohne Preisdaten inkl. Dedup über
`UNIQUE(ticker, direction, block_date, gate)`; die neue Kandidaten-Klausel liefert 6 statt 0;
`sync_beneficiary_status` ist idempotent; `watchlist_manager --dry-run` lässt die
Watchlist-Tabelle bit-identisch.

### Weiterhin offen — und bewusst nicht entschieden
Die Selektionsfrage selbst. Die obigen Fixes machen sie **messbar**, sie beantworten sie
nicht. Aus der Datenlage folgen drei Kandidaten, die als eigene Schattenbücher gegen den
Status quo laufen müssten, bevor eines davon live geht:
Cross-sectional Momentum (12-1 + SMA200-Filter, `screener_source.setup_metrics()` liefert
die Inputs bereits), PEAD als Primärquelle statt +2 %-Nudge (`pead_signal.py` vollständig
vorhanden), und Sentiment als Crowding-Malus statt als Selektor — die einzige Lesart, die
die 84 Trades stützen. Ebenfalls offen: SHORT (9 Trades, 22 % WR, −251 €, kein
Borrow-/Kostenmodell) und das Sizing, das noch immer mit der Conviction skaliert.

## 08.09.2026 — Analyse-Sprint: 7 Defekte aus Code-Review + DB-Auswertung

Vollständige Analyse von Codebasis, fachlichen Prozessen und **Live-DB** (84 geschlossene
Trades, 62 Pipeline-Läufe 28.07.–08.09.). Kernbefund: das System handelt nicht mehr
(79 % Cash, 2/8 Positionen, Log meldet täglich "Keine Watchlist-Kandidaten"). Sieben
Defekte behoben — bewusst OHNE neue Gates, ohne Exit-Umbau, ohne Änderung an
`get_exit_config()` / `check_drawdown()` / den Entry-Schwellen.

### Fix 1 — Mention-Aggregation je Ticker statt je Rohname (`watchlist_manager.py`)
`GROUP BY name` über die Rohnamen, aber `UPDATE ... WHERE ticker=?` — bei mehreren
Namensvarianten pro Ticker lief das UPDATE mehrfach und der **zuletzt verarbeitete
Variant gewann**. `mention_count` war dadurch systematisch zu klein, ausgerechnet bei
den meistgenannten Titeln. Jetzt zwei Phasen: (A) Rohname → Ticker via
`validate_and_register`, (B) EINE kombinierte Aggregation über alle Namen eines Tickers,
EIN INSERT/UPDATE. Neu: `--dry-run` stellt alt/neu gegenüber, ohne zu schreiben.
Verifiziert (Live-DB, 14d-Fenster): 13 Ticker mit mehreren Varianten, z.B. GOOGL
1 → 22 Mentions, Conviction 0.12 → 0.78; HOOD 6 → 9; CRM 2 → 9; DBK.DE 2 → 8.

> ⚠️ **Wichtig — das behebt die Entry-Starvation NICHT allein.** Gemessen an der
> Live-DB bleibt `mention_count >= 2` das bindende Kriterium: von 23 Kandidaten mit
> Conviction ≥ 0.65 passieren nur **2**. Der hochbewertete Pool besteht überwiegend aus
> **Screener-Signalen mit genau einer Mention** (eine Zeile pro Ticker und Tag, ein
> Name, keine Varianten) — für die ändert die Aggregation nichts. Ob `min_mentions`
> für deterministische Quellen gelockert wird, ist eine Strategieentscheidung und
> wurde hier bewusst NICHT getroffen.

### Fix 2 — Thesis-Boost griff nie bei gebrochenen Thesen (`watchlist_manager.py`)
Zwei überlagerte Fehler: (a) `thesis_status_log.status` wird in GROSSSCHREIBUNG
geschrieben, der Vergleich lief case-sensitiv gegen Kleinschreibung; (b) **`beneficiary_id`
ist in allen 81 Zeilen NULL** — weder `scripts/thesis_monitor.py` noch
`thematic/thesis_monitor.py` schreiben die Spalte, der Lookup lief also immer leer.
Jede Position mit Beneficiary-Eintrag bekam dadurch +0.02, auch bei BROKEN. Jetzt
normalisierter Vergleich + Lookup zusätzlich über den Ticker; WEAKENING → 0.0.

### Fix 3 — `source_registry`-Zähler (`source_lifecycle.py` + `fix_source_counters.py` NEU)
`evaluate_active_sources()` schrieb `total_bought = total_bought + SUM(rollierende
30d-Snapshots über 90d)`. Jeder Trade steckte in ~30 Snapshots, und die Summe wurde
**wöchentlich erneut addiert** → exponentielle Inflation (`der aktionaer` = 6358 bei
84 Trades im ganzen System); `total_mentions` wurde nie geschrieben. Aus diesen Feldern
speisen sich `adjust_weights()` und `get_channel_calibration()` — das Sentiment-Signal
wurde also doppelt gedämpft (0.3 × 0.3) auf Basis einer Statistik, die etwas anderes
misst, als ihr Name sagt. Jetzt werden alle Kennzahlen absolut aus `positions` /
`watchlist_mentions` berechnet und per SET geschrieben (idempotent verifiziert).
`scripts/fix_source_counters.py` korrigiert die Bestandswerte einmalig
(Dry-Run-Default, read-only per DB-Hash verifiziert; `--apply`, `--reset-weights`).
Nach der Korrektur: max. 32 Trades je Quelle, `techaktien` avg_pnl −19.1 € → **+3.1 €**.

### Fix 4 — Portfolio-Report zeigte falsche Zahlen (`signal_manager.py`, `dashboard.py`)
Report meldete "54 Trades / 35 % WR", die DB sagt **84 / 39 %**. `cfg["total_trades"]`
und `winning_trades` werden nur im SL/TP-Pfad hochgezählt — nicht bei `TECH_BROKEN`,
`TIME_STOP`, `DRAWDOWN_EMERGENCY` oder Exits aus `active_exit_check.py`. Beide Reports
lesen jetzt aus `positions`; `adapt_strategy()` ebenso für die Win-Rate.

### Fix 5 — `tech_score`-Wertebereich (`utils.py`, `watchlist_manager.py`, `refresh_tech_scores.py`)
Neuer Helfer `clamp_tech_score()` auf [0,1] an beiden Schreibstellen. Eine Bestandszeile
stand auf **5.0** (IQV) und passierte damit jeden `tech_score >= X`-Entry-Filter
automatisch. Zusätzlich schreibt `refresh_tech_scores.py` jetzt `weekly_trend` mit —
vorher wurde er dort nur gecleart, nie aktualisiert, sodass ein Refresh einen frischen
`tech_score` neben einen veralteten `weekly_trend` setzte. Beide bilden zusammen das
Momentum-Gate in `entry_gate_reason()` und müssen aus demselben Aufruf stammen.

### Fix 6 — Committee-Fehlerquote 45 % (`roles/committee.py`)
5 von 11 Checks endeten in `ERROR_FAIL_OPEN`; Logmarker `Committee/committee_bull:
Parse-Fehler`. Die eigene Regel vom 20.07. ("JSON-Repair ab >5 % Ausreißerquote")
war deutlich überschritten. Jetzt: `max_tokens` pro Rolle (Bull 800 → 1600, Bear/Risk
1000) und eine Repair-Stufe vor dem Fail-Open, die den gehärteten `_try_parse()` aus
`signal_extractor.py` wiederverwendet. Getestet gegen die realen Fehlermuster: trailing
commas, Steuerzeichen und Mehrfach-Objekte werden gerettet, hart abgeschnittenes JSON
bleibt Fail-Open (dagegen hilft nur der höhere Token-Deckel). Zusätzlich wird die
Rohantwort bei Parse-Fehler in `committee_log` persistiert — bisher ging genau die
Payload verloren, die man zur Diagnose braucht.

### Fix 7 — toter Parameter `min_confidence` entfernt
Der Key wurde vom Entry-Pfad **nie gelesen**: die wirksame Tech-Score-Schwelle liefert
die Drawdown-Matrix (0.70/0.75). `adapt_strategy()` verstellte ihn trotzdem laufend und
verschickte Telegram-Zeilen wie "Min. Konfidenz erhöht auf 80 %", der
`strategy_optimizer` durchsuchte 6 Stufen im Grid und schrieb das Ergebnis zurück.
Entfernt statt scharfgeschaltet — eine zweite, konkurrierende Quelle für dieselbe
Schwelle wäre genau das Muster, das die Exit-Matrix am 09.08. beseitigt hat.
Grid dadurch 6× kleiner. Die Drawdown-Matrix liegt jetzt als reine Funktion
`drawdown_params()` in `config.py` (SSOT neben `get_exit_config()`); Report und
Dashboard zeigen die tatsächlich wirksame Schwelle.

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/watchlist_manager.py` | Zwei-Phasen-Aggregation je Ticker + `--dry-run`; Thesis-Boost case-insensitiv + Ticker-Lookup; `clamp_tech_score` |
| `scripts/source_lifecycle.py` | `evaluate_active_sources` rechnet absolut aus `positions`/`watchlist_mentions`; `channel_variants()`/`_channel_match_sql()` neu |
| `scripts/fix_source_counters.py` (neu) | Einmalige Bestandskorrektur, Dry-Run-Default |
| `scripts/signal_manager.py` | Trade-Zähler + Win-Rate aus DB; `min_confidence`-Mutationen raus; `drawdown_params` aus config |
| `config.py` | `drawdown_params()` (Drawdown-Matrix als SSOT) |
| `utils.py` | `clamp_tech_score()` |
| `scripts/refresh_tech_scores.py` | Clamping + `weekly_trend` mitschreiben |
| `scripts/strategy_optimizer.py`, `scripts/backtester.py` | `min_confidence` aus Grid/Write-Back/Reports entfernt |
| `scripts/dashboard.py` | Trades/WR aus DB; "Min. Konfidenz" → wirksamer "Min. Tech-Score" |
| `roles/committee.py` | Token-Budget je Rolle, JSON-Repair vor Fail-Open, Rohantwort im Audit-Log |

### Verifikation
Test-Suite **29 passed** (`PYTHONUTF8=1 python -m pytest tests/ -q`; ohne das Flag
scheitert `test_exit_asymmetry` unter Windows an cp1252 — die Tests öffnen Dateien ohne
`encoding=`, auf dem Server ist UTF-8 Default). AST-Check aller 11 geänderten Dateien
grün. `watchlist_manager --dry-run` gegen eine DB-Kopie durchlaufen: Watchlist-Tabelle
bit-identisch (Hash vor/nach gleich). `fix_source_counters.py` Dry-Run read-only
(DB-Hash unverändert), `--apply` idempotent (2. Lauf = 0 Änderungen).

### Offen (bewusst nicht angefasst)
- `min_mentions >= 2` blockt weiterhin fast alle Kandidaten (siehe Kasten bei Fix 1).
- `theme_beneficiaries`: 220 Einträge, **alle** im Status `candidate` — keiner wurde je
  promoted. Die Thematic-Pipeline läuft täglich mit LLM-Kosten und wirkt über genau
  einen Pfad in den Handel (Conviction-Boost), der bis heute defekt war (Fix 2).
- `blocked_entries` enthält nur `gate='crabel'` — die Gates vom 27.08. (`momentum-gate`,
  `liquidity-gate`) und 06.09. (Sektor-Regime) haben in 62 Läufen keine Zeile erzeugt.
- 36 Videos hängen dauerhaft auf `status='error'`.
- `watchlist` hat nach dem Table-Swap keinen PRIMARY KEY und `id INT` nullable — die
  Ursache des `rowid`-vs-`id`-Pitfalls vom 09.08.

## 27.08.2026 — Selection-Rebuild: Momentum ist Gate, Sentiment ist Stärke

Long-Entries benötigen jetzt zwingend `weekly_trend='bullish'` UND `tech_direction='LONG'`; Shorts analog `bearish` UND `SHORT`. News-Sentiment (`conviction_score` bzw. `conviction_score_bear`) bleibt erhalten und sortiert bzw. gewichtet ausschließlich Kandidaten, die dieses Preis-Momentum-Gate passiert haben. Es kann keinen Entry allein auslösen.

`get_technical_score()` verlangt für alle Listings mindestens 200 Bars und mindestens 500.000 EUR durchschnittlichen 20-Tage-Turnover. Nicht kanonisch gemappte Nebenbörsen-Ticker mit `.F`, `.MU` oder `.SG` werden zusätzlich hart abgewiesen; bestehende `canonical_tickers`-Mappings bilden die Whitelist. Momentum- und Liquiditätsblockaden werden als `momentum-gate` bzw. `liquidity-gate` in `blocked_entries` protokolliert. Die Top-Watchlist enthält nur technisch bestätigte LONG-Kandidaten und sortiert diese danach per News-Conviction.

## 26.08.2026 — DQ-Root-Clause-Fix: keine Reaktivierung + Cleanup-Dry-Run read-only

### Problem (Root-Cause der wiederkehrenden DQ-Akkumulation)
Seit dem 19.08.-Cleanup (Stufe 1b/1c) wurde jeder `.L`-Microcap (ohne tech_score) bzw. jeder `.L` aus deaktivierten Quellen nachts vom Cleanup (22:30) auf `dropped` gesetzt — aber **am nächsten Morgen waren dieselben `.L` wieder `watching`** (last_seen blieb alt, 08.12.–08.18, also keine frischen Zuflüsse). `dq_alarm` (22:40) feuerte dann täglich (DQ 14 + deakt 28 = 42 ≥ 10). Live-Befund 26.08.: alle 14 DQ-Einträge waren zu 100% aus `rss:share talk` (enabled=0) und hingen seit der Deaktivierung fest.

**Root-Cause:** `watchlist_manager.py` (Pipeline 03:30) reaktivierte in der Mention-Verarbeitung **jede `dropped`-Zeile** zurück auf `watching`:
```sql
UPDATE watchlist SET ... status='watching'
WHERE ticker=? AND status IN ('watching', 'dropped')
```
Die historischen Share-Talk-Mentions liegen weiter in den Mention-Tabellen. Jede Nacht holte der Manager die gedroppten `.L` daraus zurück → Cleanup droppt 22:30, Pipeline reaktiviert 03:30 → DQ akkumulierte trotz Cleanup.

### Fix
1. **`scripts/watchlist_manager.py`** — DQ-Reaktivierung blockiert: die Aufweck-`WHERE`-Clause schließt `no-liquidity-gate` und `source-deactivated` aus. Solche Drops sind per Definition untradable (Liquidity-Gate / tote Quelle) und dürfen nie wieder zum Signal werden. Benigne Drops (stale>60d, merge, dedup, notes NULL) bleiben reaktivierbar.
   ```sql
   WHERE ticker=? AND status IN ('watching', 'dropped')
     AND (notes IS NULL OR notes NOT IN ('no-liquidity-gate','source-deactivated'))
   ```
2. **`~/.hermes/scripts/watchlist_cleanup.py`** — Dry-Run-Fußangel gefixt: Vorher führte das Script die UPDATE-Stufen (Stufe 1/1b/1c + Stale) und den `commit()` **immer** aus, nur die Archivierung war an `--apply` gebunden → ein "Dry-Run" hat die Live-DB verändert (hat bei der Diagnose ungewollt die 14 `.L` live gedroppt). Jetzt: Zählung per `SELECT COUNT(*)`, Schreiben NUR mit `--apply`. Dry-Run ist echt read-only (verifiziert: DB-Hash vor/nach identisch).

### Verifikation (26.08., Live-DB)
- `dq_alarm.py`: DQ 14→**0**, Deaktivierungs-Check 28→**0** → **silent** (keine Regression)
- `watchlist_cleanup.py` dry-run bei 0 `.L` ohne Score + read-only (DB-Hash `040381c0…` unverändert)
- watchlist_manager.py parst sauber; ASI+AST-Check ok; in State-Backup synchronisiert

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/watchlist_manager.py` | Reaktivierungs-WHERE: `notes NOT IN ('no-liquidity-gate','source-deactivated')` |
| `~/.hermes/scripts/watchlist_cleanup.py` | Alle Stufen-1-UPDATEs + commit gated auf `--apply`; Zählung per SELECT; Dry-Run read-only |

**Nachfolge-Purge (26.08.):** Nach dem Root-Clause-Fix wurden die historischen Share-Talk-Mentions an der Quelle entfernt, damit der Manager sie nie wieder verarbeitet — nicht nur downstream blockiert:
- `watchlist_mentions` `channel='rss:share talk'`: **225 Zeilen** gelöscht
- `external_mentions` `source_name='Share Talk'`: **528 Zeilen** gelöscht
- Verifiziert: DQ 0/0 silent; 0 `.L` ohne tech_score; 0 `.L`-channels enthalten `share talk`.
- **Backup:** `data/share_talk_backup_20260826.db` (Tabelle `watchlist_mentions_backup` + `external_mentions_backup`).
- **Warum beide:** social_scanner `inject_into_watchlist` liest `external_mentions` nur `published_at >= jetzt-2d` (Share-Talk endet 18.08. → würde nicht re-injizieren), aber `watchlist_manager`-Aggregation liest ALLE `watchlist_mentions` (kein Channel-Filter) → die 225 `watchlist_mentions`-Zeilen waren die eigentliche Wiedergeburtsquelle. Quelle ist `enabled=0/removed` → kein neuer Zufluss.

## 24.08.2026 — DQ-Deaktivierungs-Verifikation + Cleanup Stufe 1c

### Problem
Der vault-insights-daily mahnte wiederholt an, die **share-talk-Deaktivierung** (19.08.) zu verifizieren. Der Check ergab: Der bestehende `dq_alarm.py` zählte nur `.L` **ohne** tech_score — aber **8 `.L`-Einträge MIT tech_score** (AET, AMRQ, ANTO, ATYM, FRAS, GEX, MPAL, 80M) blieben aus `rss:share talk` (enabled=0) im Watchlist-Hauptteil, weil Cleanup Stufe 1b nur `tech_score IS NULL` droppte. Dazu zählte `dq_alarm` als "exklusiv deaktiviert" auch Large-Caps (STLA/patrick boyle, AEM/urban jäkle, KKR/meet kevin) — False-Positives, weil der Check nicht auf `.L` begrenzt war.

### Fix
1. **`dq_alarm.py`** (Cron `37d505cbc47b`, Mo–Fr 22:40): neue Kennzahl `count_deactivated_only()` — zählt `.L`-Ticker in watching/bought, deren EINZIGE Quelle deaktiviert ist (enabled=0, aus `source_registry`). Bewusst nur `.L` (die DQ-Flut-Quelle), damit Large-Caps mit einzelnem toten Kanal nicht falsch alarmen. Kombiniert mit dem DQ-Count; Regression ab Schwelle 10 → Telegram-Alarm.
2. **`~/.hermes/scripts/watchlist_cleanup.py`** (Cron `7e364ce47b69`, Mo–Fr 22:30): neue **Stufe 1c** — `.L`-Einträge MIT tech_score, die zu 100% aus deaktivierten Quellen stammen, werden auf `dropped/notes='source-deactivated'` gesetzt. Bought-Positionen unangetastet. Lädt deaktivierte Quellen dynamisch aus `source_registry`, parst `channels` (JSON).

### Verifikation (24.08., Live-DB)
- `dq_alarm.py`: DQ 16→0, Deaktivierungs-Check 0 → silent (kein Alarm)
- Cleanup: 27 `.L` ohne tech_score (Stufe 1b) + 8 mit Score aus share talk (Stufe 1c) → dropped
- Nach dem Lauf: **0** `.L` aus share talk in watching/bought; übrig bleiben nur legitime `.L` (the motley fool uk, pensioncraft)
- dq_alarm.py in State-Backup `martin-hermes-state` synchronisiert

## 19.08.2026 — DQ-.L-Aufräumung in watchlist_cleanup + Cleanup täglich

### Problem
Der UK-Liquidity-Gate (14.08.) blockierte korrekt neue tech_scores für `.L`-AIM/Nano-Caps, aber die Bestands-Einträge blieben als `watching` mit hoher Conviction dauerhaft in der DB (last_seen bleibt durch tägliche RSS-Zuflüsse frisch → 60d-Stale-Regel greift nie). DQ akkumulierte 1→8→14→17. Allein die Quelle **`rss:share talk`** lieferte **100% der DQ-Fälle** (67 von 81 Share-Talk-Einträgen sind `.L`), obwohl `signal_manager` **nie** eine `.L`-Position eröffnet hat (0 Trades) — die Quelle ist für das System faktisch wertlos.

### Fix
1. **`~/.hermes/scripts/watchlist_cleanup.py`** — neue Stufe 1b: `.L`-Ticker ohne tech_score (status `watching`) werden sofort auf `status='dropped', notes='no-liquidity-gate'` gesetzt. Bought-Positionen werden NICHT angefasst. Gedroppte wandern konservativ erst nach 180d ins Archiv (kein Datenverlust).
2. **Cron `7e364ce47b69`** (Name jetzt `watchlist-cleanup-daily`) — von wöchentlich (So 07:30) auf **Mo–Fr 22:30** umgestellt: nach dem Export (22:15), vor dem DQ-Alarm (22:40). Verhindert Akkumulation statt sie wöchentlich einmal zu räumen.

### Verifikation (19.08., Live-DB)
- DQ-Count vorher **17** (über Schwelle 10) → nachher **0**
- 34 `.L`-Einträge auf `dropped/no-liquidity-gate` gesetzt, davon 33 als Restbestand, keiner als bought
- `--apply`-Pfad sauber: 7 Artefakte archiviert, keine Fehler

### Hinweis
Die Quelle `rss:share talk` (weight 0.5, probation) bleibt aktiv und speist weiter neue `.L`-Caps ein — der Cleanup räumt sie jetzt täglich weg. Falls die Quelle langfristig nur Rauschen liefert, sollte sie auf `enabled=0`/`removed` geprüft werden (Source-Lifecycle 07.07.-Prinzip: lieber penalisieren als komplett rausschmeissen — aktuell nicht angefasst).

## 19.08.2026 — Quelle `rss:share talk` DEAKTIVIERT (0% Erfolgsquote)

### Hintergrund
Ergänzung zum DQ-Cleanup-Fix. Verifiziert am 19.08.: Die Quelle Share Talk (source_registry id=55, `https://www.share-talk.com/feed/`) hat über ihren gesamten Lebenszyklus (seit 07.06.) **keinen einzigen Trade generiert** — `total_mentions=0`, `total_bought=0`, `win_rate=0.0`, `avg_pnl_per_trade=0.0`. Sie lieferte 83% non-tradable `.L`-Microcaps und war damit die Wurzel der DQ-Akkumulation (1→8→14→17).

### Fix
`UPDATE source_registry SET enabled=0, status='removed', rejection_reason='0% Erfolgsquote ...' WHERE id=55;` — reversibel in der DB.

### Wirkung
- Stoppt den neuen `.L`-Zufluss an der Wurzel (Scan nur für enabled=1)
- Der watchlist-cleanup-Fix (19.08.) bleibt als Sicherheitsnetz für andere Quellen, die `.L`-Caps liefern (motley fool uk, seeking alpha)
- Cron `53f222b00811` (vault-insights-daily) Prompt nachgeschärft: SHORT sentiment-basiert zählen (bear>long), tech_direction=SHORT bei bought-LONG-Positionen NICHT als neue Bärenwelle darstellen; DQ-Zufluss aus anderen Quellen überwachen



## 01.09.2026 — Drawdown 15-25%-Zone: Größe 65% + Conf 75% (Heilungs-Beschleunigung)

### Problem
Portfolio bei **-18.1% Drawdown** vom ATH (11.208 → 9.211, Cash 82.5%). Es gab zwar **23-34 entry-fähige Kandidaten** (conv≥0.60-0.80 + tech_score + direction), aber die 15-25%-Bremszone (Size 50% + Conf 80%) machte die Heilung mathematisch endlos: Mit ±40-60€ PnL pro Trade brauchte es **10-20 profitable Winner** für die +651€, um die Zone zu verlassen (unter 12% DD). Zusätzlich filterte die 80%-Confidence die meisten der 23 Kandidaten raus (nur conv≥0.80 kamen durch). Resultat: 82% Cash, 2 Positionen, festgefahren.

### Fix
In `check_drawdown()` (signal_manager.py), 15-25%-Zone:
- `size_factor`: **0.50 → 0.65** (Positionen ~30% größer, jeder Winner bringt mehr)
- `min_confidence`: **0.80 → 0.75** (nun 34 statt 23 Kandidaten entry-fähig)
- `max_positions`: 6 (unverändert)

### Drawdown-Matrix (aktuell)
| Drawdown | Size | Conf | Max Pos | Wirkung |
|----------|------|------|---------|---------|
| < 12% | 100% | 70% | 8 | Normalbetrieb |
| 12-15% | 75% | 75% | 6 | Warnzone |
| 15-25% | **65%** | **75%** | **6** | Bremszone, gemildert (01.09.) |
| ≥ 25% | close_all | 100% | 0 | Notbremse + 7d Cooldown |

### Schutz bleibt intakt
`size_factor < 1` (noch nicht volle Größe) + `min_confidence > default 0.60` (noch strenger als Normalbetrieb). Es war eine Milderung der Bremse, kein Aushebeln. Erwartete Wirkung: ~5-8 Trades statt 10-20 zur Heilung.

### Verifiziert
`check_drawdown()` live bei 18.1% → size_factor 0.65, min_confidence 0.75, max_positions 6. Syntax + Funktion OK.

## 17.08.2026 — Drawdown 15-25%-Zone: max_positions 4 → 6

### Problem
Hohe Cashquote (74.7%) trotz Bull-Regime + kein Cooldown. Grund: Portfolio lag bei **-18.5% Drawdown** vom ATH → die 15-25%-Bremszone setzte `max_positions: 4` (aus `check_drawdown()`). Da bereits 4 Positionen offen waren, wurden ALLE neuen Entries mit "Max. Positionen (4) erreicht" geblockt — obwohl 53 Watchlist-Kandidaten investierbar waren und `max_positions` global bei 8 liegt.

### Fix
In `check_drawdown()` (signal_manager.py): 15-25%-Zone `max_positions` von **4 → 6**. Size-Faktor 0.50 + min_confidence 0.80 bleiben unverändert (graduierte Bremse intakt) — es werden nur mehr Slots freigegeben, damit bei -18.5% wieder 2 zusätzliche Trades möglich sind.

### Drawdown-Matrix (aktuell)
| Drawdown | Size | Conf | Max Pos | Wirkung |
|----------|------|------|---------|---------|
| < 12% | 100% | 70% | 8 | Normalbetrieb |
| 12-15% | 75% | 75% | 6 | Warnzone |
| 15-25% | 50% | 80% | **6** (war 4) | Bremszone, aber handlungsfähig |
| ≥ 25% | close_all | 100% | 0 | Notbremse + 7d Cooldown |

### Verifiziert
`check_drawdown()` live bei -18.5% → Size 50%, Conf 80%, MaxPos 6. Syntax OK.

## 16.08.2026 — DQ-Isolation (Export) + DQ-Regressions-Alarm + Weekly-Exit-Review

### Problem
Der vault-insights-daily meldete drei Nächte in Folge DQ-Wachstum (1 → 8 → 14). `.L`-Microcaps (AIM/Nano-Caps) landeten über `rss:share talk` in der Conviction-Watchlist (≥76%) OHNE Tech-Score (der UK-Liquidity-Gate vom 14.08. blockt ihren Score). Sie wurden im Export-Filter-View als normale Signale gezählt und verzerrten Sektor-Verteilung, SHORT-Anteil und das `max 3 pro Sektor`-Constraint.

### Lösung
1. **`export_watchlist.py` — DQ-Isolation:** `.L`-Ticker mit fehlendem Tech-Score werden vor der Statistik-Berechnung in einen separaten **DQ-Block** ausgelagert. Sie zählen NICHT mehr in Gesamt/≥76%/Sektor/SHORT-Statistik und sind keine Entry-Kandidaten. Verifiziert: 11 DQ-Microcaps aussortiert, liquide `.L`-Large-Caps (ANTO, GLEN, AV, TSCO) bleiben korrekt als Signale.
2. **`refresh_tech_scores.py` — veraltete Scores clearen:** Wenn `get_technical_score` jetzt `None` liefert (Gate blockt), wird der ALTE Score `NULL` gesetzt (vorher blieb er stehen → Eintrag sah entry-fähig aus). Doku-Gotcha vom 14.08. behoben.
3. **`dq_alarm.py` (neu) + Cron `dq-alarm-daily` (37d505cbc47b, Mo–Fr 22:40, no_agent):** Watchdog zählt `.L`-Microcaps ohne Tech-Score (≥76%). Alarm NUR bei Regression (Schwelle überschritten ODER Anstieg über Schwelle), silent bei stabil. State-File `data/dq_alarm_state.txt`. Schwelle 10.
4. **`weekly_exit_review.py` (neu) + Cron `weekly-exit-review` (310dfa0df1a6, So 07:00, no_agent):** Offene Positionen vs Exit-Matrix (`get_exit_config`). Prämisse des Insights korrigiert: **0 offene Shorts** (alle 4 offenen = LONG). Zusätzlich Config-Drift-Check zwischen `get_exit_config` und `get_asset_multipliers`.

### ✅ Fix: Config-Drift `trailing_step` STANDARD (behoben 16.08.)
`active_exit_check.py` las den Trailing-Step aus **`get_asset_multipliers` (Legacy)**, wo `STANDARD.trailing_step = 0.5` steht — die Exit-Matrix `get_exit_config` hat `step = 0.75`. Das war exakt das 09.08.-Parallele-Pfad-Muster (signal_manager nutzte bereits get_exit_config, active_exit_check nicht). **Behoben:** `active_exit_check.py` auf `get_exit_config(asset_type, regime)` umgestellt — Regime wird einmal geladen (`get_current_regime` inline), `pos_mult` = Exit-Matrix. Key-Mapping `trailing_step`→`step`, `atr_sl`→`sl`. Verifiziert: STANDARD step jetzt 0.75 (vorher 0.5).

### ✅ Fix: signal_manager + crabel_shadow_eval auf get_exit_config (16.08.)
Der Weekly-Review deckte zusätzlich auf, dass der Skill seit 09.08. behauptete, signal_manager nutze get_exit_config — real nutzte es `get_asset_multipliers` an 4 Stellen. **Komplett migriert:**
- **`signal_manager.py`:** `compute_sl_tp` (Entry-SL/TP) bekommt `regime`-Parameter und nutzt die Matrix (`ec["sl"]`, `ec["tp"]`). Beide Aufrufer (log_blocked_entry, open_new_positions) reichen Regime durch. Zeile 741 Partial-TP `pos_mult` → Matrix (`partial_atr`). Zeile 1921 Sizing `sl_multiplier` → Matrix `["sl"]`. Toter `mult` (1960) entfernt. Import `get_asset_multipliers` entfernt.
- **`crabel_shadow_eval.py`:** `simulate_forward` nutzt Matrix (`step`, `sl`, `profit_lock_atr`) statt Legacy + cfg-Fallback (Default 2.0 → Matrix 1.0). `_get_regime` inline, Regime in main einmal geholt.
- **Wichtig:** Entry-SL/TP («compute_sl_tp») sind jetzt **regime-abhängig** (z.B. STANDARD bull tp=3.5× vs sideways 2.5×) — konsistent zu active_exit_check und adapt_strategy. Regime-Quelle überall: `get_current_regime(con)` (DB), nicht die JSON-Makrodatei.
- **Weekly-Review-Drift-Check** prüft jetzt alle drei Pfade (signal_manager, active_exit_check, crabel_shadow_eval) auf echte Legacy-Aufrufe `get_asset_multipliers(`.

### Verifikation (16.08.2026, Live-Daten)
- Export: `✅ Watchlist exportiert: 116 Einträge … 11 DQ .L-Microcaps aussortiert`
- DQ-Alarm: Count 11 (Schwelle 10) → Alarm bei Regression, silent bei stabil (State getestet)
- Exit-Review: 4 offene Positionen ✅, Drift `trailing_step STANDARD 0.75 vs 0.5` erkannt

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/export_watchlist.py` | DQ-Isolation: `_is_dq()` + DQ-Block im Output, Statistik ohne DQ |
| `scripts/refresh_tech_scores.py` | veraltete Scores werden gecleart (rowcount-gesteuert) |
| `scripts/dq_alarm.py` (neu) | DQ-Regressions-Watchdog (Schwelle 10, State) |
| `scripts/weekly_exit_review.py` (neu) | Positionen vs Exit-Matrix + Config-Drift-Check |
| `scripts/active_exit_check.py` | umgestellt auf `get_exit_config()` (trailing_step 0.5→0.75 Fix, Regime inline) |
| `scripts/signal_manager.py` | `compute_sl_tp`/Partial-TP/Sizing auf `get_exit_config` (Entry-SL/TP regime-abhängig), toter mult entfernt |
| `scripts/crabel_shadow_eval.py` | `simulate_forward` auf Matrix (step/sl/profit_lock statt Legacy+cfg-Fallback) |
| `~/.hermes/scripts/dq_alarm.sh`, `weekly_exit_review.sh` (neu) | Wrapper für Hermes no_agent-Crons |

## 14.08.2026 — UK-Microcap-Gate (Datenqualität `.L`-Ticker)

### Problem
RSS-Quelle `share talk` spült UK-AIM/Nano-Caps (AET.L, BSFA.L, HREE.L, KZG.L, SHOE.L, MAC.L …) in die Watchlist. Diese hatten trotz fehlender/geringer Kurshistorie und minimalem Tagesumsatz potenziell einen Tech-Score → sie tauchten als LONG/SHORT-Entry-Kandidaten auf und verpesteten die Conviction-Verteilung (DQ-Fälle in der Watchlist-Pflege).

### Lösung
Eindeutiges **Historie- + Liquiditäts-Gate** direkt in der einzigen Quelle `get_technical_score()` in `utils.py`:
```python
UK_MIN_BARS         = 200      # ~1 Jahr Handelstage
UK_MIN_TURNOVER_EUR = 500_000  # konsistent mit signal_manager min_liquidity_eur
```
Für `.L`-Ticker gilt: **kein Tech-Score**, wenn `len(df) < 200` **oder** 20-Tage-Ø-Tagesumsatz (aus dem bereits geladenen df, kein Extra-Call) `< 500k€`. Kein Score → kein `tech_score`/`tech_direction` → kein LONG/SHORT-Entry-Kandidat.

### Warum das Gate nicht überflüssig ist
`get_technical_score` verlangte zwar schon `len(df)≥50` und EMA200 (≈200 Bars), aber ein UK-Nano-Cap mit 200+ Bars bekam trotzdem einen Score, obwohl es als AIM-Microcap praktisch unhandelbar ist. Das Turnover-Kriterium ist der eigentliche Differenzierer.

### Verifikation (14.08.2026, Live-Daten)
- **Geblockt (20 `.L` bestätigt):** AET.L, BSFA.L, HREE.L, KZG.L, SHOE.L, MAC.L, 0UKI.L, ECR.L, FCM.L, POLB.L, FMET.L, BOOM.L, KEN.L, ORCP.L, TYM.L, HDD.L, ORR.L, HVO.L, SOU.L, TEK.L → veraltete `tech_score`/`tech_direction` aus der Watchlist gelöscht (refresh_tech_scores leert nicht, wenn `tech` None).
- **Durchgelassen (liquid, korrekt):** GLEN.L, ULVR.L, WISE.L, TATE.L, LGEN.L, RSW.L, AV.L, TSCO.L, ANTO.L, ATYM.L, KGF.L, HSX.L, VOD.L, BARC.L, BP.L u.a.
- **Position-Check:** `signal_manager` hat **0** Paper-Entries gegen sämtliche `.L`-Ticker je eröffnet — Entry-Gates (tech + Liquidität) hatten das bereits verhindert.

### Cron-/Ops-Hinweis
Das Gate wirkt automatisch beim nächsten `technical_validator.py`/`watchlist_manager.py`/`refresh_tech_scores.py`-Lauf. Kein Cron-Neustart nötig.

## 09.08.2026 — Watchlist Cleanup: Dropped-Archivierung

### Problem
`watchlist_cleanup.py` setzte `watching`>60d auf `dropped`, aber `dropped`-Einträge wurden **nie physisch entfernt/archiviert** → die `watchlist`-Tabelle wuchs unbegrenzt (1193 `dropped` bei nur 464 `watching`). Keine FK-Constraints/Trigger verweisen auf `watchlist`, daher war eine Bereinigung sicher.

### Lösung
`watchlist_cleanup.py` (`~/.hermes/scripts/`) erweitert um eine **Archivierungs-Stufe** (Stufe 4) — konservativ, kein Datenverlust:
- Neue Tabelle **`watchlist_archive`** (Migration per `CREATE TABLE IF NOT EXISTS`, alle `watchlist`-Spalten + `archived_at` + `archived_reason`).
- **Artefakte sofort archivieren**: `notes LIKE 'merged into%'` (Dedup-Merges), `'nicht börsennotiert%'` (privat), `'strukturiertes Produkt%'` (Zertifikate).
- **Altersbasiert**: alle übrigen `dropped` mit `last_seen` > 180 Tage (`ARCHIVE_AFTER_DAYS=180`).
- Archivieren = INSERT in `watchlist_archive` + DELETE aus `watchlist` (Rows bleiben als Historie abfragbar).
- Sauberkeit: `watching`/`bought` werden nie angefasst.

### 🔴 Pitfall: DELETE über `rowid`, nicht `id`
Die Dedup (`watchlist_dedup.py`) verwaltet Zeilen via `rowid` (`WHERE rowid=?`), wodurch die `id`-Spalte bei vielen Zeilen **NULL** ist (802 von 1637!). Ein `DELETE ... WHERE id=?` traf bei diesen Zeilen nichts → die Zeile wurde zwar ins Archiv kopiert, aber nicht aus der Watchlist entfernt (Duplikat-Bug, Archiv wuchs fälschlich). **Fix:** `SELECT rowid, *` + `DELETE ... WHERE rowid=?` — konsistent mit dem restlichen System.

### Modi
- `python3 watchlist_cleanup.py` → **Dry-Run** (zeigt nur, was archiviert würde)
- `python3 watchlist_cleanup.py --apply` → tatsächliche Verschiebung. **Cron ruft den Wrapper `watchlist_cleanup_apply.sh` mit `--apply`** (siehe unten), damit die Archivierung automatisch greift.

### Erstlauf (09.08.2026, nach rowid-Fix)
Alle 119 Artefakt-Drops (94 mit gültiger `id` beim ersten Lauf + 25 `id=NULL`-Zeilen via `rowid`) archiviert. Verbleibend: 0 Artefakt-Drops in der Watchlist. Watchlist 1662→**1637** (464 watching, 76 bought, 1097 dropped — die 1097 sind <180d alt, werden in späteren Sonntags-Läufen automatisch archiviert). Offene Positionen (4) unberührt, keine Überlappung zwischen Archiv und offenen Positionen. Lauf ist **idempotent** (2. Lauf = 0 neue).

### Cron
Job `watchlist-cleanup-weekly` (07:30 So) zeigt jetzt auf den Wrapper **`~/.hermes/scripts/watchlist_cleanup_apply.sh`**, der `watchlist_cleanup.py --apply` aufruft → automatische Archivierung.

## 09.08.2026 — Phase 1+2 Fix (Exit-Strategie + Signal-Rauschen)

### Auslöser
Review des Trading-Skills ergab: 77 geschlossene Trades netto -1.230€, 82% SL_HIT, 0% Win Rate über 30 Tage, 100% SL-Exits (0% TP), -8.6% YTD vs SPY +13.1%. 464 Watchlist-Einträge mit Ø 0.27 Conviction = Rauschen. Top-Band (Top 3/5/10) 0 gekauft. 30 Tage lang kein einziger Take-Profit.

### Root Cause #1 — Exit-Strategie mathematisch kaputt
- `signal_manager.py check_open_positions()` zog den Chandelier-Trailing **ohne profit_lock-Gate** nach (Zeile `if atr and not _donchian_primary:`). Der stündliche Check hob den SL bei jedem minimalen Hoch an → Trades wurden vor dem TP gestoppt. Der 15.07.-Fix (`profit_lock_atr`) existierte NUR in `active_exit_check.py`, nicht im stündlichen `signal_manager.py`.
- **Config-Drift:** Die Regime-Adaption (`adapt_strategy()`) schrieb in `trailing_step_atr`, aber der Exit-Check liest `profit_lock_atr` → der Trailing-Delay war komplett wirkungslos.
- `profit_lock_atr = 2.0` > SL (1.5x ATR) → im Sideways war der Wert unerreichbar → 0% TP-Hits.

### Fixes Phase 1
1. **`signal_manager.py`**: profit_lock-Gate in `check_open_positions()` eingebaut (Chandelier-Trailing nur noch ab `pnl_atr >= profit_lock_atr`).
2. **`active_exit_check.py`**: Default `profit_lock_atr` 2.0 → 0.5.
3. **`config.py`**: `ASSET_TYPE_MULTIPLIERS[].profit_lock_atr` alle 2.0/2.5/1.5 → 0.5.
4. **`signal_manager.py` `adapt_strategy()`**: schreibt jetzt in `profit_lock_atr` statt `trailing_step_atr` (Config-Drift behoben).
5. **Donchian-Primary-Exit aktiviert**: `donchian_exit_enabled: true`, `donchian_exit_mode: "primary"` (Turtle-Exit gibt Trends Raum; Initial-SL bleibt harter Floor).
6. `strategy_config.json`: `profit_lock_atr 2.0→0.5`, `trailing_step_atr 2.0→0.75`, `min_confidence 0.8→0.70` (Entry-Starvation behoben), `min_conviction 0.6→0.65`.

### Fixes Phase 2 — Signal-Rauschen
7. **`config.py`**: `MIN_CONVICTION` 0.55 → 0.60.
8. **`watchlist_manager.py`**: Tech-Score-Kandidaten-Schwelle `MIN_CONVICTION*0.5` (0.30) → `MIN_CONVICTION` (0.60) — nur solide Kandidaten bekommen Tech-Scores.
9. **`source_lifecycle.py`**: `min_trades_for_eval` 5→3, `promote_min_trades` 5→3, `remove_no_mention_days` 90→60 (aggressiveres Quellen-Management).
10. **`backtest_gate.py`** (neu): Backtest vor Config-Änderungen — GO/GEDULD/NO-GO basierend auf Sharpe, WR, Trade-Anzahl.

### Erwartung
Exit-Quote von 0% TP auf 20-30% heben. Weniger Rauschen in der Watchlist. Wenn nach 4 Wochen keine Verbesserung → Phase 3 (radikaler Umbau, siehe Cron `phase-3-review-trading` am 06.09.).

## 27.08.2026 — Exit-Asymmetrie: 1R/3R, Zeit-Stopp, Peak-Chandelier

Die Exit-Matrix erzwingt nun in allen neun Asset-/Regime-Kombinationen mindestens 3:1 Ziel/Risiko. `compute_sl_tp()` validiert dies zusätzlich fail-closed. Ein gemeinsames, reines Modul `exit_rules.py` stellt den 7-Handelstage-Zeit-Stopp, den initialen Risikofloor und das monotone Peak-/Trough-Chandelier bereit. `signal_manager.py`, `active_exit_check.py` und `crabel_shadow_eval.py` verwenden diese Regeln zusammen mit `get_exit_config()`; der Trail startet erst ab +1 ATR (`profit_lock_atr=1.0`). Der harte TP-Deckel wurde aus den laufenden Exit-Pfaden entfernt: TP bleibt Ergebnisziel/Backup, der Gewinn-Exit läuft primär über Chandelier beziehungsweise Donchian-Primary. Der Weekly-Drift-Check prüft jetzt zusätzlich `profit_lock_atr=1.0` in JSON, DEFAULT_CONFIG, DEFAULT_EXIT_CONFIG und der vollständigen Matrix.

## 09.08.2026 — glm-5.2-Review: Exit-Matrix + Konsolidierung + Winrate-Messung

### Auslöser
Zweites Review mit dem unabhängigen Modell `z-ai/glm-5.2`. Deckte einen Widerspruch im Phase-1-Fix auf: Der Regime-Override in `adapt_strategy()` trimmte `profit_lock_atr` auf 1.5–2.5 nach oben und machte die 0.5-Senkung (Phase 1A) im Sideways wirkungslos. Außerdem drei überlagerte Trail-/Exit-Quellen mit unklarer Präzedenz.

### Root Cause #2 — Drei überlagerte Exit-Quellen
1. `ASSET_TYPE_MULTIPLIERS` (config.py) — asset-type-spezifisch
2. `regime_configs` (in signal_manager.py) — Regime-Override, überschrieb profit_lock_atr nach oben
3. `strategy_config.json` `profit_lock_atr` — manueller Wert, wurde vom Regime-Override gekillt
Zusätzlich: `active_exit_check.py` kannte Donchian-Primary nicht → zog den ATR-Chandelier parallel zum Donchian-Trail → zwei konkurrierende Stops.

### Fixes
1. **`get_exit_config(asset_type, regime)`** in config.py — deterministische Exit-Matrix (9 Kombinationen STANDARD/TECH/DEFENSIVE × bull/sideways/bear), einzige Quelle für SL/TP/partial/profit_lock.
2. **`adapt_strategy()`** konsolidiert: nutzt die Matrix, entfernt den profit_lock-Tripping-Block (profit_lock_atr bleibt jetzt konstant aus der Matrix = 1.0).
3. **`profit_lock_atr` = 1.0** überall (Matrix + ASSET_TYPE_MULTIPLIERS) — Kompromiss: niedriger als 2.0 (unerreichbar im Sideways), höher als 0.5 (Intraday-Noise).
4. **`active_exit_check.py` AKTION 3**: respektiert Donchian-Primary-Präzedenz (überspringt den Chandelier wenn Donchian fährt), profit_lock aus pos_mult.
5. **`signal_manager.py` `check_open_positions()`**: profit_lock aus pos_mult statt globaler cfg.
6. **`min_confidence` 0.70 → 0.80** — glm hat recht: keine Entry-Starvation (76 bought), die Senkung war fehldiagnostiziert.
7. **`signal_source` beim Entry setzen** (`_derive_signal_source`, aus Kanal-Präfixen rss/x_social/screener/youtube) + **Winrate-nach-Quelle** im nightly_eval-Report (`build_signal_source_line`).

### Wichtige Korrektur zu glm
glm behauptete "10.4% Winrate, Break-Even 21.5%". **FALSCH** — glm verwechselte TARGET_HIT-Zahl (8) mit der Winrate. Reale Winrate: **30/77 = 39%**. Das wahre Problem ist Payoff: Gewinner Ø +62.88€, Verlierer Ø -66.31€ → Payoff 0.95 < 1. Bei 39% WR braucht man Break-Even-WR von 51%. **Die Verluste sind größer als die Gewinne** — fehlende R:R-Asymmetrie in der Durchschnitts-Realisierung (TP 2.5x konfiguriert, aber real nur ~+63€; SL-Verluste bis -364€ durch Gaps/Execution). Das verlagert den Fokus von reiner Winrate auf die Verlustseite verkleinern.

### Erwartung
Exit-Matrix eliminiert die Config-Drift. profit_lock 1.0 erreichbar im Sideways. Winrate-nach-Quelle zeigt ab 09.08. welche Komponente (RSS/X/YouTube/Screener) trägt. min_confidence 0.80 filtert schwache Signale raus (weniger, bessere Trades).

## 09.08.2026 — (a) Gewinner-Exit + (b) Earnings/Makro-Schutz (glm-5.2-Gegencheck)

### Auslöser
Datenanalyse der Verlustseite + Gegencheck durch glm-5.2. Ergebnis: Das Hauptproblem ist NICHT die Winrate (sie ist 39%), sondern dass Gewinner zu früh abgeschnitten werden (Payoff 0.95 statt benötigtem 1.56). Zusätzlich Tag-0-Verluste durch Overnight-Earnings-/Makro-Gaps (05.06.2026: 4 gleichzeitige Tag-0-Stopps = NFP-Tag). WICHTIG: historische Daten liefen mit dem ALTEN Chandelier-System, Turtle-Donchian-Primary ist erst seit heute aktiv.

### Fix (a) — Gewinner-Exit entkoppelt
- **Breakeven-Zug nach Partial-TP entfernt im Donchian-Primary-Modus.** Vorher: nach 50% Partial-TP bei 1.5x ATR wurde der SL auf Breakeven gezogen → der 50%-Rest wurde am BE ausgestoppt bevor der Donchian-Trail/TP greifen konnte. Jetzt: im Donchian-Primary-Modus bleibt der initiale SL stehen, der Donchian-Turtle übernimmt das Stopp-Handling. (Chandelier-Modus behält altes BE-Verhalten.)
- Freigabe zum Laufenlassen: die 8 echten TARGET_HIT-Winner erreichten alle ~100-130% ihres TP — das Ziel ist erreichbar, es wurde nur durch zu enges Trailing/BE abgewürgt.

### Fix (b) — Earnings/Makro-Schutz
1. **`is_macro_event_day()`**: blockt Entries am ersten Freitag (NFP/US-Arbeitsmarkt) — der verlässlichste wiederkehrende Makro-Termin. FOMC/CPI bewusst NICHT per Tageregel (variieren zu stark → falsch-positive Blöcke).
2. **`has_overnight_gap(cur, atr, prev)`**: blockt Entry wenn letzter Close > 60% einer Tages-ATR vom Vortag entfernt ist (Overnight-Earnings-/News-Gap). Fail-open ohne Referenz.
3. **`get_prev_close_ratio(ticker)`**: liefert (current, prev_close) aus dem gecachten df — kein Extra-API-Call.
4. Beide Filter im Entry-Loop integriert (nach Earnings-Blackout, vor Crabel-Gate).

### Wichtige Nuance (Turtle ist erst 1 Tag aktiv)
Historische SL_HIT-„Gewinner" (AMD, NDA, LITE, NVDA) stammen vom defekten Chandelier-System — sie sagen NICHTS über das neue Donchian-Primary-Verhalten aus. Wir dürfen aus alten Daten keine Schlüsse aufs neue System ziehen. Die neuen Exit-Fixes gelten ab heute, die Wirkung zeigt sich erst in den nächsten Wochen.

### Erwartung
- Gewinner laufen weiter (kein BE-Abwürgen im Donchian-Modus) → Payoff steigt Richtung 1.5+
- Keine Tag-0-Entries an NFP + keine Overnight-Gap-Entries → weniger -100€+ Verlusttrades
- Nächster Check nach 4 Wochen (Cron phase-3-review-trading) mit den neuen Daten.

## 09.08.2026 — Top-5-Signale im Tages-Report (Telegram)

### Was
Der `nightly_eval.py` Tages-Report (Mo–Fr 05:00) und Wochen-Report (So 06:00) enthalten jetzt einen **🎯 Top-Signale-Block** mit den 5 besten Watchlist-Kandidaten.

### Implementierung
- `calc_top_signals(con, limit=5)` — Query: `status='watching'` + `ticker IS NOT NULL`, sortiert nach `conviction_score_aged DESC, tech_score DESC, conviction_score DESC`
- `build_top_signals_line(con, limit=5)` — HTML-Formatierung für Telegram: Name, Ticker, Conviction (aged), Tech-Score, tech_direction (📈/📉/➖), Mention-Count
- Integration in beide msg-Formate (täglich + Sonntag) via `signals_line`

### Warum conviction_score_aged
Die rohen `conviction_score`-Werte sind oft 1.0 bei 1 Mention (frisch, aber unbestätigt). `conviction_score_aged` ist alterungsbereinigt (14d-Halbwertszeit) und zeigt etablierte Kandidaten wie Allianz (13x Mentions, 81%) statt 1-Mention-Zufallstreffer.

### Delivery
Kein neuer Cron nötig — nightly_eval sendet bereits täglich. Ziel: `TELEGRAM_HOME_CHANNEL` = `-1003918757178` (Ch_hermster_trade).

## 20.07.2026 — Turtle-Konfluenz-Sprint (Donchian + Asymmetrie)

### Prinzip
Ausgewählte Bausteine des Turtle-Systems (Dennis/Eckhardt 1983) übernommen — bewusst NICHT als Standalone-System. Das Original handelte einen diversifizierten Futures-Korb; Hermes handelt einen korrelierten Aktien-Basket (DAX/MDAX/S&P100), wo der reine Breakout-Edge dünn und diversifikationsschwach ist (Studien: ~5–7% p.a. auf Aktien vs. Futures; Sharpe-Verfall post-2005). Übernommen wurden daher nur die assetklassen-robusten Teile: Donchian-Breakout als Konfluenz-Signal, Donchian-Trailing-Exit (opt-in) und die Asymmetrie-Denkweise im Optimizer. Deterministischer Backbone und bestehende Exit-Pfade bleiben per Default unverändert.

### Punkt 1 — ATR-Risk-Parity-Sizing: bereits vorhanden, NICHT dupliziert
`signal_manager.open_new_positions()` (Vol-Adj-Block) rechnet bereits:
```
risk_amount     = portfolio_value × risk_pct_per_trade   (1.5%)
sl_distance_eur = sl_multiplier(asset_type) × ATR_eur
position_size   = (risk_amount / sl_distance_eur) × price_eur
```
Ein SL-Hit verliert damit exakt `risk_pct_per_trade` des Portfolios — über die ECHTE SL-Distanz (asset-type × ATR), nicht nur „1 ATR". Das ist die korrektere Form der Turtle-N-Idee, FX-aware. Kein Code-Change nötig.

### Punkt 2 — Donchian-Breakout als Konfluenz (`utils.py`)
Neuer Helfer `get_donchian_breakout(ticker, entry_period=20, exit_period=10, slow_period=55)`:
- Nutzt `get_price_data_cached()` → KEINE zusätzlichen API-Calls (df ist nach `get_technical_score` bereits im 5-min-TTL-Cache; gleiche Mechanik wie `get_crabel_patterns`).
- Schließt den laufenden (unfertigen) Tagesbar aus der Kanal-Referenz aus → ein Ausbruch kann sich nicht selbst maskieren.
- Rückgabe: `upper_20/lower_20`, `upper_55/lower_55`, `exit_low/exit_high` (Trailing-Referenz), Breakout-Flags (`breakout_long`, `breakout_short`, `breakout_long_slow`, `breakout_short_slow`).

Integriert als **Score-Komponente 9** in `get_technical_score()`:

| Bedingung | Score |
|---|---|
| 55-Tage-Hoch (S2-Ausbruch) | +1.0 |
| 20-Tage-Hoch (S1-Ausbruch) | +0.5 |
| 20-Tage-Tief (S1-Ausbruch) | −0.5 |
| 55-Tage-Tief (S2-Ausbruch) | −1.0 |

`max_score` bleibt bewusst **10** (wie beim Crabel-Bonus) — sonst würden alle Confidences Richtung 0.5 gestaucht und die kalibrierten `tech_score`-Schwellen im `signal_manager` brechen. Das `donchian`-Dict landet im Return und fließt automatisch in `technical_validator.py`.

### Punkt 3 — Donchian-Trailing-Exit (`signal_manager.py`, `check_open_positions()`)
Config-gated, **Default `off`** (Verhalten unverändert bis manuell aktiviert). Neue Keys in `DEFAULT_CONFIG`:
```python
"donchian_exit_enabled": False,
"donchian_exit_mode":    "off",    # off | ratchet | primary
"donchian_exit_period":  10,       # Turtle S1-Exit: 10-Tage-Gegen-Extrem
```
- **`ratchet`**: Donchian-Extrem als ZUSÄTZLICHER Verengungs-Floor über dem ATR-Chandelier (konservativ; bindet selten, nie riskanter).
- **`primary`**: Donchian-Extrem ERSETZT den Chandelier als Trail (echter Turtle-Exit, gibt Trends Raum). Der Chandelier-Block wird dann übersprungen; der Initial-SL aus `compute_sl_tp` bleibt harter Floor.

Beide Modi **monoton**: heben den Stop für LONG nur an / senken ihn für SHORT nur ab — lockern nie. Damit bleiben Ist-Risiko und Drawdown-Circuit-Breaker (mark-to-market) konsistent. Fixe TP + Partial-TP bleiben unangetastet (Donchian = Zusatz, kein Ersatz). Log-Marker: `🐢 Donchian-Trail`.

### Punkt 4 — Asymmetrie-Denkweise im Optimizer (`strategy_optimizer.py` + `backtester.py`)
**Composite-Score neu** — kein eigenständiger Win-Rate-Term mehr:
```
Expectancy 35% | Payoff-Ratio 20% | Profit Factor 20% | Sharpe 15% | −MaxDD 10%
```
mit `expectancy = WR × avg_win − (1−WR) × avg_loss` und `payoff_ratio = avg_win / avg_loss`. Begründung: ein Trendfolge-Profil (WR ~35–40%, große Winner) darf nicht dafür bestraft werden, oft falsch zu liegen, solange der Erwartungswert stimmt. **BEIDE** `calculate_metrics`-Kopien angepasst — sonst optimiert der Walk-Forward-Pfad (nutzt `backtester`) weiter auf Win-Rate.

**`adjust_from_eval_metrics` entschärft** (zwei anti-asymmetrische Auto-Regeln):

| Alt | Neu |
|---|---|
| WR < 40% → `min_confidence` +5% | nur wenn ZUSÄTZLICH PF < 1.1 (echter Edge-Verlust) |
| TP-Hits < 20% → `atr_tp_multiplier` −0.25 | nur wenn ZUSÄTZLICH PF < 1.2 (weite Ziele zahlen sich nicht aus) |

Bei gesundem Profit Factor ist eine niedrige TP-Hit-Quote ERWARTET — die Gewinne kommen aus dem Trailing, nicht aus dem Fix-TP. `payoff_ratio` + `expectancy` zusätzlich im Metrics-Return und im Optimizer-Log.

**Verifikation** (`verify_turtle.py`, standalone): Turtle-Profil (35% WR, Payoff 3.75, Exp +2.65%/Trade) vs. Mean-Reverter (70% WR, Payoff 0.5, Exp +0.20%/Trade) → NEU-Composite **0.786 vs. 0.221** (alt: 0.503 vs. 0.461, kaum getrennt — der Win-Rate-Term stützte den Mean-Reverter künstlich).

### Deploy-Hinweis
Die erweiterte `get_technical_score`-Rückgabe (`donchian`-Key) + der neue Score-Anteil verschieben die Confidence-Verteilung minimal. Da `max_score` bei 10 bleibt, sollten die Schwellen halten. Nach Deploy einmal `refresh_tech_scores.py` laufen lassen und Watchlist-Confidences gegenprüfen.

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `utils.py` | `get_donchian_breakout()` neu; Score-Komponente 9 + `donchian`-Key in `get_technical_score()` |
| `signal_manager.py` | Donchian-Trailing in `check_open_positions()`; 3 Config-Keys; Import `get_donchian_breakout` |
| `strategy_optimizer.py` | Composite auf Expectancy/Payoff; `adjust_from_eval_metrics` asymmetrie-bewusst; Expectancy/Payoff im Log |
| `backtester.py` | Composite in `calculate_metrics` konsistent umgestellt |

---

## 17.07.2026 — Hedgefonds-Rollen-Sprint (R1–R4)

### Prinzip
Der deterministische Pipeline-Backbone bleibt unangetastet. LLM-Rollen werden ausschließlich an Urteils-Stellen eingefügt — als kontrollierte, geloggte, budgetierte Bausteine mit Fail-Open-Fallback auf das heutige Verhalten. Exit-Pfade (`check_open_positions`, SL/TP, `_emergency_close_all`) wurden NICHT angefasst.

### Neues Paket `roles/` (Trading-Root)

| Datei | Zweck |
|---|---|
| `roles/__init__.py` | `ensure_roles_schema(con)` — idempotente Migration (`llm_budget_log`, `committee_log`), prozessweit gecacht |
| `roles/budget.py` | Harte Tages-Token-Budgets pro Rolle. `check_and_reserve()` / `record_spend()` / `remaining()` |
| `roles/committee.py` | Investment Committee: Bull → Bear → Risk |
| `roles/devils_advocate.py` | Devil's Advocate (Thesis-Monitor Stufe 2) |

Nutzt den bestehenden `thematic/lib/llm_client.py` und `thematic/lib/prompt_loader.py` (DRY — kein zweiter HTTP-Wrapper). Neue Prompts liegen in `thematic/prompts/`.

**Budgets** (Konstanten in `budget.py`, bewusst NICHT in der Strategy-Config — der `strategy_optimizer` soll daran nicht drehen):
```python
DAILY_TOKEN_BUDGET = {
    "committee":       150_000,
    "devils_advocate":  60_000,
    "extractor_analyst": 400_000,
}
```
Überschreitung → `check_and_reserve()` liefert `False` → Aufrufer geht in den Fail-Open-Pfad + `⚠ Budget`-Zeile.

### Modell-Konfiguration (`thematic/config/thematic_config.json`)
```json
"committee_bull":    "deepseek/deepseek-v4-pro",
"committee_bear":    "openai/gpt-5.4-nano",
"committee_risk":    "google/gemini-2.5-flash-lite",
"devils_advocate":   "deepseek/deepseek-v4.1-flash",
"extractor_analyst": "deepseek/deepseek-v4.1-flash"
```
Bull, Bear und Risk sind DREI verschiedene Provider (DeepSeek / OpenAI / Google) — Bull und Bear MÜSSEN verschieden sein, sonst widerlegt sich dasselbe Modell nur mit denselben Biases. `grok-lite` bewusst NICHT fürs Committee (wird vom Breaking-News-Check genutzt, Rate-Limits schonen).

**Modellwahl-Historie (20.07.2026, live per Sonde `probe_model.py` verifiziert):**
- **Bear: Qwen3.5-flash → gpt-5.4-nano.** Qwen ist ein Reasoning-Modell und verbrannte ~5400 nicht-abschaltbare Reasoning-Tokens pro Call — bei `max_tokens=800` lief der Denkprozess voll und lieferte `content=""` (`finish_reason=error`), was jeden Bear-Call in Fail-Open trieb. `reasoning:{exclude:true}` unterdrückt nur die Ausgabe, nicht die Abrechnung. gpt-5.4-nano ist denkfrei (`reasoning_tokens=0`) und liefert die inhaltlich schärfste Gegenanalyse der getesteten Kandidaten (benennt konkrete fehlende Trigger statt höflicher Relativierung).
- **Bull: DeepSeek-flash → DeepSeek-pro.** Bessere Argumentationsqualität, ebenfalls denkfrei.
- Ergebnis: **~3500 Tokens pro 3-Rollen-Check** statt ~9000 mit Qwen. 150k-Committee-Budget trägt damit ~40 Checks/Tag.
- **Verworfen:** tencent/hy3 (nur höfliche Relativierung, kein scharfer Angriff), grok-4-fast (bei OpenRouter deprecated → Grok 4.3), gemini-3.1-flash-lite & deepseek-v4-pro-als-Bear (Provider-Kollision mit Risk bzw. Bull).
- **Bekannter Rest-Ausreißer:** DeepSeek-pro (Bull) läuft in ~1 von 7 Calls in einen Longtail und stößt an den 800er-Deckel → Truncation → Fail-Open. Im Shadow-Mode kosmetisch (Trade läuft durch wie ohne Committee). JSON-Repair-Fallback erst bauen, wenn echte Läufe eine Ausreißerquote >5 % zeigen.

---

### R1 — Investment Committee (Pre-Entry Gate, Shadow-Mode)

**Datei:** `scripts/signal_manager.py`, `open_new_positions()`

**Einbaupunkt:** im Kandidaten-Loop NACH dem Crabel-Gate, VOR dem VIX-Halving-Block. Begründung: das Committee ist das teuerste Gate und darf nur Kandidaten sehen, die alle billigen deterministischen Gates (Weekly Trend, Allokation, Sektor, Korrelation, Liquidität, Earnings, Segment, Breaking News, Crabel) passiert haben. So zahlen wir LLM-Kosten nur für Kandidaten, die sonst tatsächlich gekauft würden.

**Neue Config-Keys** (in `DEFAULT_CONFIG`):
```python
"committee_enabled":            True,
"committee_mode":               "shadow",   # shadow | active
"committee_max_checks_per_run": 6,
```
Der Loop läuft nach `priority_score` absteigend → das Committee prüft automatisch die besten Kandidaten zuerst. Nach Erreichen des Limits laufen weitere Kandidaten OHNE Committee (Fail-Open + Log-Zeile).

**Drei sequenzielle Calls** (Bear braucht Bulls These, Risk braucht beide — kein Threading, kein Async):
1. **Bull Analyst** → `{"thesis", "conviction", "key_assumptions"}`
2. **Bear Analyst** → erhält die Bull-These und MUSS sie angreifen → `{"counter_thesis", "severity", "dealbreaker", "dealbreaker_reason"}`
3. **Risk Officer** → erhält beide Thesen + Portfolio-Kontext, bewertet die POSITION (Klumpenrisiko, Regime-Fit), nicht die Aktie → `{"verdict", "size_factor", "rationale"}`

**Entscheidungsregel — deterministisch im Code, nicht im LLM:**
```python
if risk_verdict == "VETO" and bear_dealbreaker:
    final = "VETO"
elif risk_verdict in ("VETO", "REDUCE"):
    final = "REDUCE"; size_factor = clamp(risk_size_factor, 0.5, 1.0)
else:
    final = "APPROVE"; size_factor = 1.0
```
Ein VETO braucht ZWEI unabhängige Stimmen (Risk + Bear-Dealbreaker) — ein einzelnes Modell darf nie allein einen Trade killen. Ein Risk-VETO ohne Bear-Dealbreaker wird zu REDUCE mit `size_factor=0.5` abgeschwächt. Ein unbekanntes/unparsbares Verdict → APPROVE.

**Shadow-Mode (Default):** ändert NICHTS am Verhalten, schreibt nur `committee_log` (`would_block=1` bei VETO). Aktivierung erst nach 2–4 Wochen Auswertung (R4).

**Kontext-Beschaffung:** Die offenen Positionen werden mit EINER Query VOR dem Loop geladen (`committee_positions_text`), nicht pro Kandidat — zusätzliche Queries unter der äußeren Connection sind in diesem Projekt eine bekannte Lock-Quelle. `regime`, `macro`, `sector_exposure`, `portfolio_value`, `drawdown_pct`, `current_price`, `atr`, `crabel` sind bereits im Scope. News via `tavily_client.fetch_ticker_news(ticker, days=1)`, max. 5 Snippets à 200 Zeichen; Tavily-Fehler → `"Keine News verfügbar."`, kein Abbruch.

**Fail-Open:** Jeder Exception-Pfad in `run_committee()` → `{"final_verdict": "ERROR_FAIL_OPEN", "size_factor": 1.0}` + Log-Eintrag. Es wird NIE eine Exception in den Entry-Loop propagiert. Zusätzlich umschließt der Aufrufer den ganzen Block mit `try/except`.

**Audit-Trail:** `committee_log.entry_happened` wird nach erfolgreichem `INSERT INTO positions` per `mark_entry_happened()` auf 1 gesetzt → Join-Basis für R4.

---

### R2 — Devil's Advocate im Thesis Monitor

**Datei:** `scripts/thesis_monitor.py`

**Problem:** Stufe 1 stellt mit einem einzigen Gemini-Prompt die Frage „ist die These intakt?" — das erzeugt Bestätigungsbias. Verlustpositionen bleiben zu lange INTACT.

**Trigger für Stufe 2** (sonst 0 Zusatzkosten):
- Stufe-1-Verdict ist `INTACT` oder `UNCERTAIN` **UND**
- die Position steht ≥3 % im Minus (`DEVIL_PNL_TRIGGER = -0.03`)

PnL richtungssicher in `_unrealized_pnl_pct()`:
```
LONG:  (price − entry) / entry
SHORT: (entry − price) / entry
```
Preis über `get_price_data_cached()` aus `utils`. Preis nicht ermittelbar → Stufe 2 entfällt. Preis und `entry_price` sind beide in Heimwährung → keine FX-Umrechnung nötig, das Verhältnis ist währungsneutral.

**Merge-Regel — deterministisch, konservativ:**
```python
if kill_probability >= 0.70 and verdict in ("INTACT", "UNCERTAIN"):
    verdict = "WEAKENING"
    rationale = f"[Devil's Advocate p={p:.2f}] " + "; ".join(kill_reasons) + " | " + rationale
```
Bewusst NUR Downgrade auf WEAKENING, nie direkt BROKEN: der bestehende, getestete 3-Tage-WEAKENING-Streak (`_check_weakening_streak`) übernimmt die Eskalation. **Es wird kein neuer Exit-Pfad gebaut** — das minimiert das Risiko neuer Short-/Exit-Bugs auf null.

Ab `kill_probability >= 0.85` zusätzlich sofortige Telegram-Info mit den 3 Gründen (reine Information, keine Aktion).

**Schema:** idempotente Migration `_migrate_devil_columns()` (Muster `PRAGMA table_info`):
```sql
ALTER TABLE thesis_status_log ADD COLUMN devil_kill_prob REAL;
ALTER TABLE thesis_status_log ADD COLUMN devil_reasons TEXT;  -- JSON-Array
```
Beide Felder im bestehenden INSERT mitgeschrieben (NULL wenn Stufe 2 nicht lief). News werden aus Stufe 1 wiederverwendet — kein zweiter Tavily-Call. Budget erschöpft → Stufe 2 entfällt, Stufe-1-Verdict gilt.

Zusätzlich: `busy_timeout=30000` in `main()` gesetzt (`_db_connect()` nutzt raw `sqlite3.connect`).

---

### R3 — 2-Pass-Extractor

**Datei:** `scripts/signal_extractor.py`

**Problem:** EIN Mega-Prompt pro 15k-Chunk erledigte gleichzeitig Firmenerkennung, Namens-Normalisierung, Sentiment, Stärke, Preisziele und Action-Hint. Die Erkennungsleistung ist gut, aber Sentiment/Stärke sind Nebenprodukte eines überladenen Prompts.

**Pass A — „Scout"** (pro Chunk, `deepseek-v4-flash` wie heute): NUR Erkennung. Erkennungsregeln wortgleich zum Legacy-Prompt übernommen — die Erkennungsleistung soll sich durch den Umbau NICHT ändern. Zusätzlich pro Firma `context_snippet` (wörtliches Zitat, max 300 Zeichen) und `rough_sentiment`.

**Pass B — „Analyst"** (EIN Call pro Video, Modell `extractor_analyst`): erhält NICHT das Transkript, sondern nur die deduplizierte Firmenliste mit Snippets (max. 3 pro Firma, `MAX_SNIPPETS_PER_COMPANY`). Liefert das fundierte Urteil.

**Kompatibilität:** Das Ergebnis-Objekt pro Video bleibt feldkompatibel (`name/sentiment/strength/reason/mentioned_price/price_target/action_hint` + `market_outlook`, `key_themes`, `source`). `catalyst` ist rein additiv. **`watchlist_manager.py` wurde NICHT angefasst** — Katalysator-Nutzung in der Conviction ist Out-of-Scope (späterer Sprint, erst wenn Daten vorliegen).

Der Name kommt IMMER aus dem Scout — der Analyst darf ihn nicht umschreiben, sonst bricht das Matching im `company_normalizer`. Ungültige Enum-Werte (sentiment/strength/action_hint/catalyst) werden auf sichere Defaults normalisiert.

**Fallback-Kaskade:**
1. Analyst schlägt fehl (Retries/Parse/Budget/Netzwerk) → Firmen aus Pass A mit `sentiment = rough_sentiment`, `strength = "moderate"`, `reason = context_snippet[:150]`, `action_hint = "watch_for_reversal"`, `catalyst = "none"`. Die Pipeline liefert damit NIE weniger als heute.
2. Auch pro Firma: lässt der Analyst eine Firma aus, kommt sie über den Scout-Fallback rein → die Firmenmenge des 2-Pass-Pfads ist garantiert die des Scouts.
3. Umschalter `EXTRACTOR_MODE` via Environment (Default `two_pass`, `legacy` = heutiger Code-Pfad vollständig erhalten). Rollback ist ein Einzeiler in der Crontab/Env, kein Deploy.

**Refactoring:** `call_api` → generisches `_call(model, system_prompt, user_content)` + `_call_cascade()`, die Legacy-, Scout- und Analyst-Pfad teilen.

> ⚠️ **Wichtiges Detail im Fehlerverhalten von `_call_cascade()`:** Nur ein `json.JSONDecodeError` eskaliert auf die nächste Kaskaden-Stufe. Alle anderen Exceptions (Netzwerk, `KeyError`) propagieren nach oben — genau wie im bisherigen `call_api()`. `main()` setzt das Video dann auf `status='error'` + `error_count+1` → Retry beim nächsten Lauf. Würde die Kaskade sie schlucken, wäre das Video `status='done'` mit 0 Firmen und käme nie wieder → stiller Datenverlust. Einzige Ausnahme: der Analyst-Call fängt selbst ab und fällt auf die Scout-Daten zurück, weil Pass A da bereits gelaufen und bezahlt ist.

---

### R4 — Auswertung & Aktivierung

**Datei:** `scripts/nightly_eval.py` → neue Funktion `calc_committee_shadow(con, days)`

Join `committee_log` × `positions` über (Ticker, Richtung, Entry-Datum). Nur Zeilen mit `entry_happened=1` sind auswertbar. Ausgabe im Tages-Report (14d) bzw. Wochen-Report (30d):
- Checks gesamt, aufgeschlüsselt nach APPROVE / REDUCE / VETO / Fehler
- **`veto_hit_rate`**: Anteil der VETO-Trades, die im Minus endeten. >50 % = das Committee hat überwiegend Verlierer erwischt
- P&L der VETO- und APPROVE-Kohorte, noch offene VETO-Trades

Fehlt `committee_log` (Sprint nicht deployed) → `None`, kein Fehler.

**Aktivierung** nur, wenn die Shadow-Daten zeigen, dass VETOs überwiegend Verlusttrades getroffen hätten: `committee_mode` in der persistierten Strategy-Config auf `active` — über `save_config()`, damit die Config auf Disk landet (bekannte Persistenz-Bug-Klasse).

---

### Explizit Out-of-Scope (unverändert)
- Keine autonome Agenten-Orchestrierung, kein LLM entscheidet über Pipeline-Ablauf
- Keine Änderungen an Exit-Logik, SL/TP, Drawdown-Mechanik, `watchlist_manager`, Dashboard
- Keine neuen Cronjobs, keine neuen Daemons
- Katalysator-Feld fließt NICHT in Conviction/Scoring (nur Datensammlung)
- Kein Multi-Turn-Debattieren zwischen den Rollen (genau eine Runde Bull → Bear → Risk)

---

## 15.07.2026 — Post-Mortem Umbau

### Auslöser
Systematische Analyse der 69 geschlossenen Trades ergab:
- Total P&L: -839,95€, Win Rate: 43,5%
- **75% aller Trades enden im SL** (SL_HIT), **0% erreichen TP** (TARGET_HIT)
- **0-3 Tage Haltedauer: -1.867€** (51% aller Trades, 22,9% WR)
- **8-14 Tage Haltedauer: +363€** (76,9% WR)
- Mai: +1.179€ (70,8% WR) vs Juni: -1.480€ (31,3% WR) — Regime-Wechsel Bull→Sideways

### Änderung 1: Trailing erst ab +2x ATR aktivieren

**Datei:** `scripts/active_exit_check.py` — AKTION 3 (Trailing Stop)

**Vorher:** Trailing wurde ab Entry aktiv — bei jedem normalen Pullback (0.75x ATR) triggert der Trailing Stop, noch bevor der Trade +2x ATR erreicht. Folge: 75% SL_HIT, 0% TP_HIT.

**Nachher:** Trailing wird erst aktiv wenn der Trade mindestens +2x ATR (`profit_lock_atr`) im Plus ist. Bis dahin läuft der Trade ungestört mit dem initialen Stop-Loss.

**Änderung:**
```python
# ALT: Trailing läuft sofort ab Entry
trailing_step = pos_mult["trailing_step"]
if direction == "LONG":
    ...

# NEU: Trailing erst aktiv ab +2x ATR im Plus
trailing_step = pos_mult["trailing_step"]
profit_lock_threshold = cfg.get("profit_lock_atr", 2.0)
if pnl_atr >= profit_lock_threshold:
    if direction == "LONG":
        ...
```

**Erwartung:** SL_HIT von 75% → ~50%, TP_HIT von 0% → ~20%

---

### Änderung 2: Quellen-Weighting nach P&L statt Win Rate

**Datei:** `scripts/source_lifecycle.py` — `adjust_weights()`

**Vorher:** Gewicht wurde basierend auf `win_rate_90d` angepasst. Folge: Quellen mit hoher WR aber negativem P&L (z.B. beating beta: 67% WR, -18€/Trade) wurden hoch gewichtet.

**Nachher:** Gewicht wird basierend auf `avg_pnl_per_trade` angepasst. Quellen mit positivem P&L werden hochgesetzt (≥ +10€ → +15% Weight), Quellen mit negativem P&L runtergesetzt (≤ -10€ → -20% Weight).

**Neue Thresholds:**
| Threshold | Alt (WR) | Neu (P&L) |
|-----------|----------|-----------|
| Boost | `win_rate_90d >= 60%` | `avg_pnl_per_trade >= +10€` |
| Penalize | `win_rate_90d < 35%` | `avg_pnl_per_trade <= -10€` |

**Effekt:** `ticker symbol: you` (+108€/Trade) → hoch, `financial education` (-113€/Trade) → runter.

---

### Änderung 3: Regime-Adaptive Parameter

**Datei:** `scripts/signal_manager.py` — `adapt_strategy()`

**Vorher:** Die Funktion passte nur SL/TP und Confidence an, ohne klare Regime-Basis. Trailing-Step war global 0.75x ATR.

**Nachher:** Die Funktion setzt zuerst eine **Regime-Basis** (überschreibt die Default-Werte aus strategy_config.json), DANN kommen die Trade-basierten Anpassungen.

| Regime | SL Multi | TP Multi | Trailing ab | Min. Confidence |
|--------|----------|----------|-------------|-----------------|
| **Bull** | 1.5x | 3.5x | +1.5x ATR | 0.65 |
| **Sideways** | 1.5x | 2.5x | +2.0x ATR | 0.70 |
| **Bear** | 2.0x | 3.0x | +2.5x ATR | 0.75 |

**Regime-Erkennung:** Läuft bereits in `fundamental_data.py` (US-Regime 60% + EU-Regime 40% Gewichtung) und wird in `regime_history`-Tabelle gespeichert. `get_current_regime()` in `signal_manager.py` liest den letzten Eintrag.

**Regime-Basis-Logik:**
```python
regime_configs = {
    "bull":     {"sl": 1.5, "tp": 3.5, "trailing_atr": 1.5, "confidence": 0.65},
    "sideways": {"sl": 1.5, "tp": 2.5, "trailing_atr": 2.0, "confidence": 0.70},
    "bear":     {"sl": 2.0, "tp": 3.0, "trailing_atr": 2.5, "confidence": 0.75},
}
```

---

### Offene Punkte / Nächste Schritte
- Regime-Erkennung verbessern: aktuell 60/40 US/EU, könnte um VIX-Term-Structure ergänzt werden

---

## 23.07.2026 — PnL-Update für offene Positionen

### Problem
Offene Positionen hatten `pnl_eur = NULL` in der DB, weil das PnL zwar im `check_open_positions`-Loop berechnet (`pnl_pct * position_size - commission`), aber nie zurück in die DB geschrieben wurde. Geschlossene Positionen bekamen ihren PnL beim Exit-Code (Routine 5), offene blieben NULL.

### Fix
`signal_manager.py` Zeile 639–646: Direkt nach der PnL-Berechnung wird jetzt ein UPDATE in die DB geschrieben:

```python
con.execute(
    "UPDATE positions SET pnl_eur=?, pnl_pct=? WHERE id=?",
    (round(pnl_eur, 2), round(pnl_pct * 100, 2), pos["id"])
)
con.commit()
```

Das Update läuft **vor** den Exit-Checks (SL/TP/Trailing/Partial-TP). Wenn ein Exit triggert, überschreibt der Exit den PnL mit dem finalen Wert. Das ist Absicht — der Zwischenstand wird pro Tick erfasst, der finale Wert beim Close.

### Aktuelle Positionen (23.07., nach Fix)
| Ticker | Entry | Jetzt | P&L |
|--------|-------|-------|-----|
| AAPL | 314.47 | 325.89 | +8.60€ (+3.6%) |
| PANW | 326.35 | 335.28 | +19.44€ (+2.7%) |
| ANET | 186.26 | 174.87 | -43.44€ (-6.1%) |
| DIS | 95.85 | 95.87 | -0.20€ (-0.0%) |

### Nächster Pipeline-Lauf
Ab morgen 03:30 aktualisiert der signal_manager das PnL automatisch bei jedem Tick.

---

## 23.07.2026 — Finn-loop (Hermes-Adaption)

### Was ist der Finn-loop?
3-Skill-System von Alex Finn (finna) für deterministische Agent-Workflows:
**Spec → Build → Review, Humans merge.**

Adaptiert von Claude Code + Linear auf Hermes + Obsidian Vault.

### Skills (3 neue)
| Skill | Datei | Zweck |
|-------|-------|-------|
| `finn-spec` | `~/.hermes/skills/meta/finn-spec/SKILL.md` | Interviewt Martin, schreibt Task-Spec mit ACs + NGs |
| `finn-build` | `~/.hermes/skills/meta/finn-build/SKILL.md` | Claimt agent-ready Task, implementiert, reviewed |
| `finn-review` | `~/.hermes/skills/meta/finn-review/SKILL.md` | Reviewt gegen Spec, 3-stufiges Verdict |

### Queue
- Tasks: `/root/obsidian-vault/wiki/tasks/<name>.md`
- Queue: `/root/obsidian-vault/wiki/tasks/README.md`
- Martin setzt `agent-ready: true` im Frontmatter — das ist das Approval-Gate

### Workflow
```
Idee → finn-spec → Spec-Datei → Martin: agent-ready
  → finn-build → Implementierung → needs-review
  → finn-review → Verdict
    → approved → Martin merged
    → changes-requested → Build fix → Re-Review
    → needs-human-review → Martin entscheidet
```
- Wiki-Seite: `wiki/concepts/Finn-loop (Hermes Adaption).md`

---

## 24.07.2026 — Last30days Integration ins Trading

### Was
Zwei Integrationen des Last30days-Skills in den Trading-Agenten:

**Option A: Weekly Cron** `last30days-trading-weekly` (fc93e6e82376)
- Sonntag 08:00, Telegram
- Analysiert Top-5 Watchlist-Kandidaten über Reddit, HN, X, GitHub, Web
- Report mit Sentiment, Risikofaktoren, Kauf-Empfehlung pro Kandidat

**Option B: Pre-Trade Gate** (signal_manager.py, nach Zeile 1582)
- `last30days_gate.py` — Standalone Python-Script, Google News RSS (kein API-Key)
- Keyword-basierte Sentiment-Analyse: 32 negative + 18 positive Keywords
- Drei Stufen: `ok` (exit 0), `warning` (exit 1), `block` (exit 2)
- Nur für HIGH-Conviction Kandidaten (≥0.80)
- Shadow-Validator: block → kein Entry, warning → Log, ok → kein Eingriff
- Fail-Open: Fehler im Gate stoppen den Entry nicht

### Relevante Dateien
- `scripts/last30days_gate.py` — Pre-Trade Gate Script
- `scripts/signal_manager.py` — Integration als letzter Filter vor Entry
- `~/.hermes/skills/meta/last30days/SKILL.md` — Hermes Skill
- Backtest der neuen Parameter auf historischen Daten (Mai vs Juni)
- Short-Trade-Regel: aktuell 28,6% WR — prüfen ob Shorts im Sideways pausiert werden sollen
|
|---
|
|## 30.07.2026 — Sector-Blacklist (Probation-Mechanismus)
|
|### Problem
|Der Industrials-Sektor war 19 Tage geblockt, aber der Probation-Trade wurde nie ausgeführt. Der Blacklist-Mechanismus war nur ein statischer Hinweis in `strategy_config.json` — keine echte Blockade-Logik.
|
|### Lösung
|**Neue DB-Tabelle `sector_blacklist`** (idempotent in `watchlist_manager.py`):
|```sql
|sector TEXT PK, blocked_at, cooldown_days (14), probation_status (NULL/active/success/failed),
|probation_entry_ticker, probation_opened_at, probation_pnl
|```
|
|**Helper `get_sector_blockade_info(con)`** in `watchlist_manager.py`:
|- Berechnet Cooldown-Resttage und Probation-Status
|- Cooldown abgelaufen + kein Probation-Status → Fenster OFFEN
|- Ausgabe im Watchlist Manager Output
|
|**`export_watchlist.py`**: Liest jetzt aus DB statt `strategy_config.json`. Zeigt echten Status: Cooldown-Resttage, Probation-Fenster, aktive Trades.
|
|**Dashboard**: Sektor-Status aus DB statt JSON. Farbcodiert: 🚫 Cooldown, 🟡 Fenster offen, 🟢 aktiv, ✅ bestanden, ❌ fehlgeschlagen.
|
|**Migration**: Alte `sector_blacklist` aus `strategy_config.json` wird einmalig in DB überführt.
|
|**Industrials-Reset**: `blocked_at = 2026-07-11` (vor 19 Tagen) → Cooldown (14d) endete 25.07. → Probation-Fenster ist offen, ein Trade möglich.
|
|### Geänderte Dateien
|| Datei | Änderung |
||---|---|
|| `watchlist_manager.py` | `get_sector_blockade_info()` neu; Migration + Output; Import STRATEGY_CONFIG_PATH |
|| `export_watchlist.py` | DB-Ladung statt JSON; echter Status in Markdown |
|| `dashboard.py` | DB-Ladung statt JSON; farbcodierte Anzeige mit Resttagen |
|
|---
|
|## 30.07.2026 — Signal-Kalibrierung + Top-Band-Validierung
|
|### Auslöser
|Post über Pattern-Detection-Pipeline: zwei Probleme identifiziert — (1) keine Kalibrierung zwischen lauten und leisen Signalquellen, (2) keine separate Validierung der Top-Band-Einträge.
|
|### Punkt 1: Signal-Kalibrierung nach avg_pnl_per_trade
|
|**Neue Funktion `get_channel_calibration(con)`** in `watchlist_manager.py`:
|Liest `avg_pnl_per_trade` aus `source_registry` und wandelt in Faktor [0.3, 2.0]:
|| avg_pnl | Faktor | Bedeutung |
||---------|--------|-----------|
|| ≥ +50€  | 1.5x   | Starke Quelle |
|| ≥ +20€  | 1.2x   | Gute Quelle |
|| ≥ -5€   | 1.0x   | Neutral |
|| ≥ -20€  | 0.7x   | Schwache Quelle |
|| < -20€  | 0.3x   | Schlechte Quelle |
|| Keine Daten | 1.0x | Unbekannt |
|
|**Integration**: `calculate_conviction()`, `calculate_conviction_bear()`, `calculate_conviction_aged()` — alle drei akzeptieren jetzt optionalen `calibration`-Parameter. Der Faktor multipliziert das Channel-Weight pro Mention. Eine Quelle mit +50€/Trade bekommt 1.5x Gewicht, eine mit -30€/Trade nur 0.3x.
|
|**Effekt**: Eine leise, präzise Quelle (z.B. 5 Mentions, +50€/Trade) überstimmt eine laute, mittelmäßige Quelle (100 Mentions, -10€/Trade) nicht mehr.
|
|### Punkt 2: Top-Band-Validierung
|
|**Neue Funktion `calc_top_band_metrics(con)`** in `nightly_eval.py`:
|Validiert separat die Top-3/5/10 der Watchlist (nach conviction_score):
|- Wieviele wurden gekauft (bought_count)
|- Win Rate der gekauften
|- Sum P&L
|- Zeitfenster: 30 Tage
|
|**Migration**: `eval_metrics` Tabelle um Spalten `top3_win_rate`, `top5_win_rate`, `top10_win_rate`, `top3_bought`, `top5_bought`, `top10_bought`, `top3_pnl`, `top5_pnl`, `top10_pnl` erweitert.
|
|**Output**: Tägliche Ausgabe im Nightly Eval — separate Metriken für das Top-Band, nicht nur den Durchschnitt.
|
|### Geänderte Dateien
|| Datei | Änderung |
||---|---|
|| `watchlist_manager.py` | `get_channel_calibration()` neu; Kalibrierung in allen 3 Conviction-Funktionen |
|| `nightly_eval.py` | `calc_top_band_metrics()` neu; Migration + INSERT; Tägliche Ausgabe |
| `social_scanner.py` | `fetch_twitter_grok()`, `fetch_x_search_grok()`, `_call_x_search()`, `_resolve_xai_token()`, `_parse_grok_json()` neu; Grok primär, twitterapi.io Fallback; `get_active_x_search_queries()` für generische X-Searches |

## 31.07.2026 — Grok Twitter Integration

### Problem
Twitter/X-Daten flossen ausschließlich über `twitterapi.io` (Drittanbieter, limitierte Credits). Grok (xAI) hat nativen X-Zugriff via `x_search`-Tool in der Responses API.

### Lösung
- Neue `fetch_twitter_grok()` in `social_scanner.py` — Single-Call: Grok sucht + extrahiert Unternehmen in einem xAI API-Call
- Fallback auf twitterapi.io bei Fehler (Fail-Open) mit Telegram-Benachrichtigung im Trading-Channel
- `_resolve_xai_token()` liest OAuth-Token aus `auth.json` (credential_pool.xai-oauth, sortiert nach `last_refresh` statt nur erstem Eintrag — 3 parallel existierende Tokens möglich)
- `_call_x_search()` nutzt xAI Responses API (`/v1/responses`) mit `x_search`-Tool
  - Antwort-Parsing aus `output[].content[].text` (nicht `output_text` — das ist bei Responses API `None`)
  - Citations aus inline `url_citation`-Annotations
- Model: `grok-4.5` (grok-2-latest existiert nicht mehr auf xAI, nur Responses API Models wie grok-4.5/grok-3 funktionieren)
- `fetch_x_search_grok()` für generische X-Searches (Keyword/Thema, `source_type='x_search'`)
- `_send_telegram_alert()` für Fallback-Benachrichtigungen via `TELEGRAM_CHAT_ID`
- `beneficiary_a` in `thematic_config.json` von `grok-lite` auf `deepseek/deepseek-v4.1-flash` umgestellt

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `scripts/social_scanner.py` | +170 Zeilen: 5 neue Funktionen, `main()` priorisiert Grok, Telegram-Alert bei Fallback |
| `thematic/config/thematic_config.json` | `beneficiary_a: grok-lite` → `deepseek/deepseek-v4.1-flash` |

---

## 2026-08-27 — 6-Monats-Review: profit_lock-Drift, Guardrail, Backtest-Befund

### Problem (Kontext: Bot 6 Monate ohne Profit)
Gesamt-P&L −1.165 € auf 81 geschlossene Trades (Start 10k). Win-Rate 40,7 %,
Payoff 0,91 (<1 = Killer), EV −14,4 €/Trade. 66× SL_HIT vs 9× TARGET_HIT.
Regime-Label durchgehend "bull" obwohl Juni/Juli real Chop waren. Benachteiligung durch
Drawdown-Brake seit 08.07. (≈79 % Cash, August nur 3 Trades). Alpha vs SPY YTD: −20 pp.

### Fix 1 — profit_lock-Drift (Config/Anzeige, kein Execution-Pfad mehr)
Die **Exit-Execution** war bereits konsolidiert (alle 3 Pfade lesen `get_exit_config`,
Matrix = 1.0 — verifiziert per grep: KEINE echten `get_asset_multipliers(`-Aufrufe mehr).
Aber `profit_lock_atr` lebte **verwaist** als `0.5` in `strategy_config.json` UND in
`DEFAULT_CONFIG` (signal_manager Zeile 56) → `backtest_gate.py` und Dashboard zeigten "0.5x".
**Fix:** beide auf `1.0` angeglichen (SSOT = Matrix).

### Fix 2 — operating_mode Guardrail (Punkt 1 des Reviews)
Bot hat **keinen Echtgeld-Pfad** (kein Broker-Modul, schreibt nur in `positions` = Paper).
Guardrail explizit gemacht: `strategy_config.json` → `"operating_mode": "paper_experiment"`.
Regelbasierte Trend-Edge-Systeme (Amumbo-SMA200, FX-Paper-Bot) laufen bereits parallel.

### Backtest-Befund (Variante B & C, `scripts/backtest_variants.py`)
Neues Script: simuliert alternative Exit-/Signal-Logik auf den **realen 81 gehandelten
Positionen** (kein Lookahead — ATR/R am Entry-Tag, OHLC danach).
- **Variante C** (1R/3R + 7d-Zeitstopp + Chandelier 2×ATR vom Peak ab +1R):
  Auf den 46 sauberen Trades (Preisdaten vorhanden) **Verbesserung −2.802 € → −2.088 €**
  (+700 €), Payoff 3.07 (avg_win 3.0R vs avg_loss −1.0R). ABER WR kollabiert auf 7 %:
  **nur 3/46 erreichen +3R, 43× SL** → der Exit ist NICHT das Kernproblem.
- **Variante B** (Crowd-Veto via `mention_count ≥ 5`): hilft nicht — crowded −482 € vs
  quiet −699 €, beide negativ. Crowd-Mention ist nicht der Differenzierer.
- **Caveat:** 36/82 Trades `NO_DATA` (delisted/Exoten-Suffixe), die fehlenden waren
  überproportional Gewinner (+1.620 € real) → C-Ergebnis ist **konservativ**.
  `mention_count` ist AKTUELL, nicht Point-in-Time.
- **Kernaussage:** Weder Exit-Fix noch Crowd-Filter retten dieses Signal. Die Selection
  (LLM-extrahierter Influencer-Sentiment) ist negativ-EV unabhängig vom Exit.
  → Selection-Neuaufbau + ggf. C-Exit-Übernahme laufen als Finn-loop-Task.

### Geänderte Dateien
| Datei | Änderung |
|---|---|
| `data/strategy_config.json` | `profit_lock_atr` 0.5→1.0; `+operating_mode: paper_experiment` |
| `scripts/signal_manager.py` | `DEFAULT_CONFIG.profit_lock_atr` 0.5→1.0 |
| `scripts/backtest_variants.py` | NEU — Varianten-Backtest auf realen Trades |

---

## 2026-08-27 — Wöchentlicher Strategie-Review-Cron

**Neu:** `scripts/weekly_strategy_review.py` — wöchentlicher Report der
Post-Umbau-Kennzahlen (SL_HIT-Quote, Payoff, Win-Rate, EV/Trade,
Momentum-Gate-Blockaden), Vergleich "vor/nach dem 27.08.-Umbau". Sendet
Telegram-Report in `Ch_hermster_trade` (HTTP 200 verifiziert).

- **Hermes-Cron:** `weekly-strategy-review` (b907fdfdba5c), So 09:00, no_agent
- **Wrapper:** `~/.hermes/scripts/weekly_strategy_review.sh` (chdir + PYTHONPATH + .env)
- **Zielmarken:** SL_Quote < 60 % | Payoff > 1.5 | EV > 0
- **Datenquelle:** `positions`-Tabelle live (eval_metrics.avg_r_multiple ist 0.0/unbrauchbar → nicht nutzen)

**Pitfall erneut:** Telegram `parse_mode=HTML` scheitert an nackten `<`/`>`
(z.B. "SL_Quote < 60%") — "Unsupported start tag". Fix: HTML-escape der rohen
Daten + Formulierung "unter/über" statt `<`/`>`. Dasselbe Muster wie die
HTML-Telegram-Nachrichten in nightly_eval.

---

## 2026-08-27 — Nasdaq-Momentum-Screener (Task 3, Finn-loop)

**Neu:** `screener_source.py` scannt jetzt zusätzlich zum Alt-Universum (DAX/MDAX/SP100)
ein breites **US-/Nasdaq-Universum** (Martins Scope: Nasdaq-100 + ~500 liquide
US-Growth/Mid-Caps). `data/us_universe.csv` (600 Zeilen).

**Architektur (2-stufig, review-approved):**
- `_build_universe()` liefert `(ticker, channel)`-Tupel; Alt → `channel='screener'`,
  Nasdaq → `channel='screener_nasdaq'` (eigene Quelle für getrenntes P&L).
- `stage1_prefilter()` — billiger Preis/Volumen-Prefilter OHNE `yf.info`:
  Preis ≥ 2 $, 20-Tage-Ø-Turnover ≥ 500k EUR, Budget `MAX_STAGE2_CANDIDATES=400`
  (passt exakt zu `_PRICE_CACHE_MAX=400`).
- `select_candidates()` teilt das Regime-Limit über beide Quellen.
- Konstanten: `MIN_STAGE1_PRICE_USD=2.0`, `MIN_STAGE1_TURNOVER_EUR=500_000`,
  `LEGACY_STAGE2_MAX=250`.

**Verifikation (Orchestrator):** dry-run Universum 601 (Alt=250, Nasdaq=351),
Stage 1→2: 351→150, 146 long/1 short → 11 emittiert. Echter Lauf → `screener_nasdaq`
in `source_registry` (active) + 4 Nasdaq-Mentions. FX-Check: `price_to_eur()` wandelt
US-Ticker korrekt USD→EUR (kein Bug). Keine Regression der Alt-Quelle.

**Cron:** läuft automatisch in der Nacht-Pipeline (`trading_pipeline.py` Schritt
"screener_source"). Weekly-Review-Cron gewichtet `screener_nasdaq` separat.

**Finn-loop:** Task `screener-nasdaq.md`, review-approved.

---

## 2026-08-27 — KI-Analyse Härtung (Task 4, Finn-loop)

**Problem:** Pipeline 3,5-4,5h (Kollision mit nightly_eval 05:00 / crabel 06:30). Root-Cause:
`signal_extractor.py` → 20 JSON-Fehler-Kaskaden (3-stufige Fallback-Kaskade je Call) + hartes
`timeout=60` + serielle Chunk-Verarbeitung. ~16 min/Video.

**Fix (review-approved):**
- `_try_parse()` gehärtet — Fenced-Code-Block-Erkennung (```json), trailing-comma-Reparatur,
  Steuerzeichen-Säuberung, JSON-Decoder-Locator (raw_decode über `{`/`[`-Starts). Keine
  Apostrophen-Reparatur (Macy's/L'Oréal intakt). 5/5 Problem-Muster geparst.
- `REQUEST_TIMEOUT` 60→120s (env `REQUEST_TIMEOUT`, Default 120, Range 30-300).
- `_run_scout_chunks()`: Scout-Chunks parallel via `ThreadPoolExecutor(max_workers=min(3,total))`,
  `pool.map` = deterministische Reihenfolge; Analyst bleibt seriell nach Merge.
- `_call()` retryt 429/5xx mit Retry-After-Respekt + exp. Backoff, max 3 (REQUEST_MAX_ATTEMPTS≤5).
- WAL-Checkpoint in trading_pipeline.py (DB-Konsistenz bei parallelen Writes).

**Verifikation:** 9/9 Tests, 2.56s. Benchmark: 97k-Zeichen/7-Chunk-Video = 504s; typischer Tag
(~28 Chunks) von 3,5h auf <1h. Output-Struktur unverändert (companies/market_outlook/key_themes).

**Caveat:** AC-7 (DONE vor 05:00) wird beim nächsten echten Pipeline-Lauf (Mo-Fr 03:30) verifiziert —
code-seitig erfüllt, wartet auf Live-Beweis. Erklaerung.md jetzt ergänzt (Reviewer-Should-Fix #1).

**Finn-loop:** Task `pipeline-ki-analyse-haertung.md`, review-approved.

---

## 2026-08-29 — Vault-Insights Vorschläge 1+2 umgesetzt

### Vorschlag 1 — `screener_nasdaq` korrekt im Source-Quality-Tracking

**Problem:** `calc_source_quality()` (nightly_eval.py) speicherte `source_type` nie —
alle Kanäle fielen auf den DB-Default `'youtube'`. Dadurch wurde `screener_nasdaq`
(neuer US-Growth-Kanal, seit 27.08.) im Quality-Tracking/Dashboard als YouTube
klassifiziert statt als eigene Quelle, ebenso alle RSS- und Screener-Quellen.

**Fix (`scripts/nightly_eval.py`):** Pro Channel wird `source_type` aus
`source_registry` aufgelöst (`source_key=? OR source_type=? OR lower(display_name)=lower(?)`),
`rss:`-Prefix wird dabei gestrippt, Fallback bleibt `'youtube'`. Der `source_quality`-INSERT
enthält jetzt die `source_type`-Spalte.

**Verifiziert (Live-Lauf 29.08.):** `screener_nasdaq`→`screener_nasdaq`,
`screener`→`screener`, alle `rss:*`→`rss`, YouTube-Kanäle→`youtube`.
Counter: youtube 15 / rss 10 / screener 1 / screener_nasdaq 1.

**Erwartung:** screener_nasdaq taucht im Dashboard-Sources-Qualitäts-Tab als eigene
Screener-Quelle auf (Q≈0.77, 8 Mentions). Die Gewichtung selbst (weight=1.0, aktiv)
läuft weiter über `source_lifecycle.adjust_weights()` — solange die Quelle <5 Trades
hat, bleibt sie unverändert (korrekt).

### Vorschlag 2 — `conviction_score_bear` im Watchlist-Export

**Problem:** Der vault-insights-daily musste die Zahl der "echten Shorts"
(`conviction_score_bear > conviction_score`) über netto Bear→Bull-Mentions
approximieren, weil `export_watchlist.py` den Bear-Score nicht exportierte.

**Fix (`scripts/export_watchlist.py`):** Neue Spalte **Short-C** (Conviction short/bear)
nach Long-C im Watchlist-Markdown-Export. Wird im Canonical-Merge mitgeführt
(übernommen beim Merge + beim Kampf um den höheren Conviction-Score).

**Verifiziert (Live-Lauf 29.08.):** 105 Einträge exportiert, Spalte `Short-C` mit
Werten (z.B. SK hynix Long-C 100% / Short-C 51%; CAT 100% / 28%; AAPL 100% / 88%).

**Erwartung:** vault-insights-daily kann echte Shorts jetzt direkt aus `Watchlist.md`
zählen (`Short-C > Long-C`), keine Approximation über Bear/Bull-Mentions mehr.
---

## 2026-09-16 — Freshness-Refresh AMD/GOOGL/MSFT + active_exit_check-Verifikation

**Anlass:** Proaktive Vorschläge (Freshness-Pipeline + Exit-Check-Verhalten) umgesetzt.

### Punkt 1 — Freshness-Refresh AMD/GOOGL/MSFT (Datenwert-Risiko)

**Problem:** AMD (last_seen 05-28), GOOGL (05-24), MSFT (05-27) waren die ältesten
`bought`-Einträge (115–117 Tage stale, Marker `stale>60d`) — während NVDA (09-11) und
INGA.AS (09-14) bereits gefrischt waren. Jede Entscheidung auf diesen 3 beruhte auf
monatelten Mentions → größter Datenwert-Risikofaktor.

**Nicht durchgeführt:** Watchlist ist `bought` (keine offenen Positionen — die offenen
sind CRM/HOOD/VRSK/LULU/OKTA/COP/ING). Der 22:30-Cleanup droppt `bought` nicht, daher
blieb `last_seen` veraltet.

**Fix (gezielter Refresh, gleicher Mechanismus wie NVDA):** Tech-Scores via
`get_technical_score` neu berechnet + `last_seen` auf heute (2026-09-16) + Google-News-RSS
(10 Artikel je Ticker, Sentiment neutral) + `stale_refresh_log`-Eintrag. `stale>60d`-Marker
→ `stale-refresh`.

**Ergebnis (verifiziert, read-back):**
- AMD: tech 0.7 LONG bullish, last_seen 2026-09-16
- GOOGL: tech 0.7 LONG bullish, last_seen 2026-09-16
- MSFT: tech 0.725 LONG bullish, last_seen 2026-09-16

**Erwartung:** Analyse-Tools (vault-insights) sehen diese 3 nicht mehr als stale; die
Tech-Richtung ist frisch und LONG-bestätigt.

### Punkt 2 — active_exit_check "Trade-Trigger"-Risiko: Fehlannahme belegt

**Problem (Vorschlag):** Es hieß, 13 "neu-tech-SHORT-geflagte bought-Positionen"
(ASML/AVGO/CAT/TSLA/BCS/RKLB/LULU …) müssten gegen ungewollte Trade-Trigger im
09:30/15:30-Check geprüft werden.

**Verifikation (Code-Read `active_exit_check.py` Zeilen 141–379):**
- Der Check iteriert NUR `positions WHERE status='open'` (aktuell 7), nicht die Watchlist.
- Es existiert KEIN `open_new_positions`/`INSERT INTO positions` im Script → er öffnet
  strukturell KEINE neuen Trades.
- Er nutzt live `get_tech_status()` (intact/broken), nicht die gespeicherte
  `tech_direction`-Spalte.
- Die `tech_direction='SHORT'`-Flags liegen auf 44 **Watchlist**-Einträgen (nicht auf
  offenen Positionen) — klassische Metrik-Verwechslung aus dem Skill (tech_direction ≠
  Sentiment-Short; viele sind bought LONG mit bearish Tech-Warnung).

**Ergebnis:** Kein Code-Fix nötig. Kein ungewollter Trade-Trigger möglich — der Check
kann per Konstruktion nur Exits/SL-Nachziehen/Trailing liefern.

---

## 18.09.2026 — Pfadgenaue Exit-Simulation, Optimizer-Fix, MFE/MAE-Tracking, Exit-Profil-Leiter

**Auslöser:** Strategieprüfung nach mehreren Wochen Live-Betrieb. 88 geschlossene Trades:
YTD -9,6% vs. SPY +12,2% (Alpha -21,9%), Erwartungswert -0,046R. Größenneutral fehlten nur
2,6 Prozentpunkte Trefferquote bis Breakeven — der EUR-Verlust war überwiegend ein
Sizing-Artefakt aus April–Juni (Positionsgrößen 20–30% des Depots), seit Juli bereits auf
~7% korrigiert.

### Fund 1 — `strategy_optimizer.py` bewertete nur den Exit-PREIS, nie den Pfad

**Symptom:** `backtest_params()` prüfte für einen hypothetischen SL/TP nur, ob der
realisierte Exit-Preis jenseits davon liegt — nicht, ob der Stop UNTERWEGS getroffen
worden wäre. `data/optimization_report.json` vom 12.07. hatte deshalb SL 1.0x ATR als
"+101% Verbesserung" empfohlen und mit `"updated": true` in `strategy_config.json`
zurückgeschrieben.

**Beleg:** Pfadgenauer Replay über die realen Trades (82 lokal verfügbare Bar-Serien,
86 mit vollem Server-seitigen yfinance-Zugriff): SL 1.0x war in der alten Logik Platz 1
(+0,64%), im Replay das SCHLECHTESTE (PF 0,77, Erwartungswert -0,65%/Trade). Ursache u.a.
eine zweite, unabhängige Verzerrung in der Score-Formel: `exp_score` war bei JEDEM
negativen Erwartungswert exakt 0 (`max(0, min(exp/2, 1))`) — SL 1,0x landete mit PF 0,77
trotzdem auf Platz 3 von 24, weil nur noch Verhältniszahlen (Payoff, PF) übrigblieben.
`exp_score` ist jetzt monoton über den Bereich [-2%, +2%].

**Fix:**
1. Neue Funktionen `exit_rules.replay_exit_path()` + `donchian_trail_stop()` —
   pfadgenaues Replay über echte OHLC-Bars (Reihenfolge je Bar: Stop zuerst, dann
   Partial-TP, dann Voll-TP, dann Trail nachziehen, dann Time-Stop).
2. Neues Modul `scripts/trade_paths.py` — cached OHLC-Bars je Trade (übernimmt 83
   vorhandene Bar-Serien aus `backtest_variants_result.json`, lädt den Rest per
   yfinance nach).
3. `scripts/strategy_optimizer.py` und `scripts/backtester.py`: `backtest_params()`
   nutzt jetzt `replay_exit_path()`. Zusätzlich gefunden und mitbehoben:
   - `atr_sl_multiplier`/`atr_tp_multiplier` steuern den Live-Pfad GAR NICHT: der SL
     kommt aus `get_exit_config()` (Exit-Matrix), `signal_manager.py:462` überschreibt
     den Konfigwert sogar aus dieser Matrix; das TP feuert nie
     (`hit_tp = False` in `signal_manager.py` UND `active_exit_check.py:349` —
     "TP ist Backup/Ergebnisziel, Chandelier primär"). Das Such-Grid wurde deshalb auf
     `exit_profile` × `time_stop_trading_days` umgestellt — die beiden Parameter, die
     tatsächlich wirken.
   - `backtester.py`: `backtest_params()` hatte ein Pflichtargument `min_conf`, wurde
     aber immer mit 3 Argumenten aufgerufen → `TypeError` bei JEDEM Lauf. Der komplette
     Walk-Forward-Pfad ist seither bei jedem Aufruf in den Except-Zweig
     ("Walk-Forward Fehler ... Grid Search Fallback") gefallen. Fehlender Import von
     `STRATEGY_CONFIG_PATH` ebenfalls behoben.
   - Neue Profitabilitäts-Sperre: eine Parameterkombination mit PF < 1 oder
     Erwartungswert ≤ 0 wird nie automatisch übernommen — unabhängig davon, wie gut ihr
     Composite relativ zur aktuellen Config aussieht.
   - Neues Sprossen-Limit: pro Lauf höchstens eine Stufe der Exit-Profil-Leiter
     (verhindert Überanpassung — bei ~86 Trades sonst ein Sprung auf die beste von
     20 Zellen in einem Schritt).
   - Neues `--dry-run`-Flag: zeigt die Entscheidung, schreibt nichts.
4. `merge_scout_results`/Reasoning-Themen unberührt — dieser Fund betrifft nur die
   Exit-Parameter-Suche.

**Verifikation (Dry-Run auf dem Server, 88 Trades, Analysefenster 60→180 Tage,
`MIN_TRADES` 10→30):** Walk-Forward meldet korrekt "nicht robust" (1 von 3 Folds
profitabel) → Grid-Search-Fallback. Empfehlung `wider_stop` / TimeStop 5 — unabhängig
von der vorherigen manuellen Analyse reproduziert.

### Fund 2 — MFE/MAE: die Gegenbewegung wurde nie erfasst

**Symptom:** `highest_price`/`lowest_price` wurden beim Entry nur für die GÜNSTIGE
Richtung gesetzt (LONG: `highest_price = entry`, `lowest_price = 0`), das jeweils andere
Feld blieb `0` — als Sentinel nicht von einem echten Kurs unterscheidbar. Die maximale
Gegenbewegung (MAE) war damit für keinen der 88 Trades rekonstruierbar.

**Fix:** `scripts/signal_manager.py` (Entry-INSERT + laufender PnL-Update-Block) und
`scripts/active_exit_check.py` (PnL-Berechnung) führen jetzt BEIDE Extremwerte bei jedem
Check, unabhängig von Richtung und Profit-Lock-Gate. Neues Migrationsskript
`scripts/migrate_fix_extremes.py` (Dry-Run per Default, `--apply` schreibt) ersetzt
0-Sentinels durch den Entry-Preis (korrekte untere Schranke zum Entry-Zeitpunkt).
**Angewendet auf dem Server:** 96 Zeilen repariert (8 offen, 88 geschlossen), idempotent
(2. Lauf: 0 Änderungen), P&L-Summe unverändert (-1.344,70 €). Für bereits geschlossene
Trades ist die MAE damit NICHT rekonstruiert, nur der Sentinel entfernt — echte
MAE-Daten entstehen ab jetzt im laufenden Betrieb.

### Fund 3 — Exit-Profil-Leiter statt Einzelwert

`config.py`: neue `EXIT_PROFILES`-Leiter (`tighter` ×0,85 / `current` ×1,00 /
`wider_stop` ×1,15 / `wider_stop_plus` ×1,33 / `wider_stop_aggressive` ×1,50),
`get_exit_profile()` liest `strategy_config.json["exit_profile"]` (mtime-gecacht,
unbekannter/fehlender Wert → `current`). `get_exit_config()` skaliert SL **und** TP
gemeinsam, ratio-erhaltend (`math.ceil`, nicht getrennt gerundet) — nur den Stop zu
skalieren hätte die designte 3:1-Mindest-Asymmetrie verletzt
(`tests/test_exit_asymmetry.py::test_every_matrix_entry_has_minimum_three_to_one_payoff`
schlug beim ersten Versuch fehl; eine zweite Iteration behob zusätzlich ein
Rundungsartefakt bei TECH/bear, das durch getrenntes Runden von SL und TP entstand).
Neues Skript `scripts/verify_exit_profile.py` rechnet einen Profilwechsel vor dem
Scharfschalten durch (Split-Half über die Zeit, Bootstrap-95%-Konfidenzintervall).

**Scharfgeschaltet:** `exit_profile = "wider_stop"` in `strategy_config.json`
(Backup `.bak-20260918-233613-pre-profile`). Effektive Matrix z. B.
STANDARD/sideways: SL/TP 1,50/4,50 → 1,72/5,16 (weiterhin exakt 3,00:1).

### Fund 4 — Time-Stop 7→5 nur bedingt, nicht rückwirkend

**Problem:** `time_stop_trading_days` sofort auf 5 zu setzen hätte am nächsten
Pipeline-Lauf 5 von 8 offenen Positionen SOFORT geschlossen (u. a. OKTA mit +48,81 €),
weil der Backtest TS=5 AB ENTRY simuliert hatte — nie rückwirkend auf Positionen, die
bereits unter der 7-Tage-Regel liefen.

**Fix:** Neues Skript `scripts/apply_time_stop_5.py`, täglich per Cron (04:45 Mo–Fr),
selbstdeaktivierend: prüft `blocking_positions()` (offene Positionen, die TS=5 sofort
schließen würden); setzt `time_stop_trading_days=5` erst, wenn keine mehr betroffen
ist, entfernt danach die eigene Crontab-Zeile.

**Verifikation:** Vorab simuliert (Montag schließt CRM/VRSK regulär über TS=7, Dienstag
keine Blocker mehr → Umschaltung). Tatsächlich gefeuert am 22.09. um 04:45
(Backup `data/strategy_config.json.bak-20260922-044501-pre-ts5`), eigene Crontab-Zeile
danach automatisch entfernt (bestätigt: 0 verbleibende Einträge).

---

## 19.09.2026 — Mentions-Gate + Factor Ranker (US-only, PYTHONPATH-Fix)

### Fund — `mention_count` zählt Erwähnungen, nicht unabhängige Quellen

**Symptom:** `MENTIONS_CLAUSE` ließ Kandidaten mit einem EINZIGEN Kanal durch, sofern
dieser nur oft genug postete — 32 von 76 aktuellen Watchlist-Einträgen passierten das
`mention_count >= 2`-Gate mit genau einem Kanal. 18 realisierte Einzelquellen-Trades:
meanR -0,288 (WR 22%) gegen +0,024 (WR 43%) bei Mehrfachbestätigung, p=0,12
(richtungsweisend, bei n=18 nicht signifikant). Davon 15 LONG, 3 SHORT —
`min_mentions_short` allein hätte nur 3 Trades betroffen.

**Fix:** `scripts/signal_manager.py`: `min_mentions_short` 1→2 (scharfgeschaltet).
Zusätzliche Bedingung in `MENTIONS_CLAUSE`/`_mentions_params()`: mindestens
`min_distinct_channels` VERSCHIEDENE Kanäle (Default 1 = aus; deterministische Quellen
wie Screener bleiben ausgenommen — ein Screener ist eine Regel, keine Meinung, die
bestätigt werden müsste). Gemessene Wirkung auf der aktuellen Watchlist:
reduziert LONG-Kandidaten von 8 auf 7 — kleiner Hebel, deshalb per Default deaktiviert
gelassen (`min_distinct_channels = 1` in `strategy_config.json`), aber verfügbar.

### Fund — `thematic/`-Pipeline lief seit 13.07. ohne Cron-Eintrag

**Symptom:** `factor_scores` und `fundamentals_snapshot` endeten beide exakt am
13.07.2026, `data/thematic.log` ebenso. Eine frühere Annahme (in eigenen
Code-Kommentaren in `shadow_selection.py`/`dq_alarm.py`), `thematic/factor_ranker.py`
existiere nicht, war FALSCH — die Datei existiert und wurde am 08.09. sogar
überarbeitet (Momentum-Faktor repariert); `thematic_pipeline.py` (8 Schritte, u. a.
Factor Ranking) hatte schlicht keinen Cron-Eintrag. Die Falschaussage in beiden
Kommentaren wurde korrigiert.

### Fund — Finnhub-Free-Tier liefert kein `roicTTM`/`freeCashFlowTTM` → Quality-Faktor hätte Banken systematisch benachteiligt

**Symptom:** `quality_score = roic + (1 - min(debt/equity, 1))`; mit `roic = None → 0`
bleibt nur der Verschuldungsterm, der bei JEDEM Titel mit debt/equity ≥ 1 auf exakt 0
fällt (JPM 3,30, ING 3,68 im Test) — 56% (223/397) der Test-Ticker hängen im selben
Perzentil-Block. Mit Gewicht 0,25 hätte das ein Viertel des Composite auf einen nicht
unterscheidenden, sektorverzerrenden Wert gelegt. `value_score` war über das gesamte
Universum konstant (FCF fehlt durchgängig) — harmlos, weil der Code konstante Faktoren
erkennt und neutral auf 0,5 setzt, aber wirkungslos. Zusätzlich liefert Finnhub für
NICHT-US-gelistete Ticker weder Fundamentals noch Recommendations (HTTP 403) —
quality/revision wären dort strukturell 0 gewesen: eine eingebaute Bevorzugung von
US-Titeln.

**Fix (Option C — kostenlos, sofort umsetzbar, da der Ranker aktuell nur ein
Schattenbuch speist, kein Live-Entry):**
1. `thematic/config/universe.json`: 136 → 85 Ticker (51 Nicht-US entfernt, u. a.
   SIE.DE/DTE.DE/ALV.DE/BAS.DE/DBK.DE).
2. `thematic/config/thematic_config.json` `factor_weights`: momentum 0,30→0,60,
   quality 0,25→0, value 0,20→0, revision 0,15 (unverändert), lowvol 0,10→0,25.
   Quality/Value werden weiterhin BERECHNET und in `factor_scores` gespeichert
   (Diagnose), fließen aber mit Gewicht 0 nicht in den Composite ein.
3. `thematic/factor_ranker.py`-Docstring korrigiert: das Modul ist damit aktuell ein
   Momentum-Ranking, kein Multi-Faktor-Ranking (Rückweg dokumentiert, sobald eine
   Fundamentalquelle mit Nicht-US-Abdeckung angebunden ist).
4. `data/us_universe.csv`: Tippfehler `HEIA` (bei yfinance nicht auffindbar) →
   `HEI-A` (HEICO Class A, NYSE) korrigiert.

**Verifikation (voller Lauf, 400 Ticker, 1.406 s):** `momentum_score`/`lowvol_score`/
`revision_score` streuen (sd 0,27–0,29), `rank_in_universe` lückenlos 1..397. Top 10 =
BNY/CPAY/NTRS/UNH/CNC/BAC/MPC/PSX/RVMD/VLO (Financials/Healthcare/Energy statt der
zuvor benachteiligten Sektoren).

### Fund — PYTHONPATH-Falle: Cron erbt nicht dieselbe Umgebung wie die interaktive Session

**Symptom:** `factor_ranker.py` macht ein LAZY `from thematic.lib import
finnhub_client` innerhalb der Faktor-Funktionen (pro Ticker). Die interaktive
SSH-Session hatte `PYTHONPATH=<trading-root>` gesetzt — Cron erbt das NICHT. Ohne
PYTHONPATH wäre der Job sauber gestartet, hätte Kurse geladen und wäre beim ERSTEN
Ticker mit `ModuleNotFoundError` abgestürzt (verifiziert mit `env -i`, bevor der
Cron-Eintrag gesetzt wurde).

**Fix:**
1. `thematic/factor_ranker.py`: `sys.path`-Bootstrap am Modulkopf (Selbstversorgung,
   unabhängig vom Aufrufer).
2. `thematic/thematic_pipeline.py`: neue `child_env()` — reicht `TRADING_ROOT` an ALLE
   8 `subprocess.run()`-Schritte weiter, nicht nur an factor_ranker (betroffen wären
   7 von 8 Schritten gewesen). Die Startzeile protokolliert den verwendeten
   PYTHONPATH.

**Neuer Cron-Eintrag:** `factor_ranker.py`, 05:10 Mo–Fr (Slot bewusst fern von
`fundamental_data`/`social_scanner`, die dieselbe Finnhub-API belasten). Laufzeit real
gemessen: 23,4 Minuten.

---

## 21.09.2026 — Pipeline-Kopplung (nightly_eval) + Watchdog-Korrektur + LLM-Abschneidungs-Kaskade

### Fund — `nightly_eval` feuerte fix um 05:00, unabhängig vom Pipeline-Fortschritt

**Symptom:** Die Pipeline braucht im Median ~140 Minuten ab 03:30 (montags bis 226) —
an 9 von 12 beobachteten Läufen war `nightly_eval` damit FRÜHER fertig als die Daten,
die es auswertet (der Signal Manager ist der vorletzte Pipeline-Schritt). Belegt am
21.09.: `open_positions` stand um 05:00 auf 8, nach Pipelineende auf 6 (CRM/VRSK per
TIME_STOP geschlossen).

**Fix:** `scripts/nightly_eval.py`: neue `wait_for_pipeline()` — wartet auf den
ISO-datierten DONE-Marker der heutigen `trading_pipeline` im `cron.log` (Poll alle 60 s,
Obergrenze 150 Min). Kein Lauf heute/Wochenende → keine Wartezeit. Timeout → trotzdem
auswerten, die Zeile wird in `eval_metrics.notes` als `pipeline=timeout`/`no_run`
markiert statt still falsch zu sein. Erkennung ausschließlich über die ISO-datierten
Logger-Zeilen — der reine Cron-Echo-Marker enthält kein Datum.

**Cron:** Pipeline-Start für Montag auf 02:30 vorgezogen (nicht 02:00 — kollidiert mit
`social_scanner`), Di–Fr bleibt 03:30.

**Folgekorrektur — `scripts/pipeline_timing_check.py`:** `DONE_BY` stand auf "05:00:00",
begründet mit "nightly_eval feuert um 05:00" — diese Kopplung existiert nicht mehr.
Neue Schwelle 08:00 (Börsenöffnung 09:00 minus 1 h Puffer). Zusätzlich gefunden: der
Watchdog druckte ENTGEGEN seinem eigenen Docstring ("silent, sonst") auch im Gutfall
("✅ rechtzeitig") — wäre ab sofort täglich eine Nachricht ohne Aussagewert gewesen.
Meldet jetzt wirklich nur bei Überschreitung; die Schwelle im Text kommt aus `DONE_BY`
statt aus dem hartkodierten "(>05:00)".

### Fund — `signal_extractor`: Reasoning-Modell läuft häufig in die Ausgabegrenze, alte Kaskade wiederholt identisch

**Symptom:** `deepseek-v4-flash` (Scout und Analyst) ist ein Reasoning-Modell; bei
`max_tokens=4000` läuft das Reasoning in ~36% der Scout-Calls (56–63% der
Analyst-Calls) an die Grenze (`finish_reason=length`) → kein `content`. `_call()`
wertete das bislang als "Leeres content-Feld" (KeyError) und wiederholte MIT DERSELBEN
GRENZE — im Schnitt nur 26% Erfolgsquote beim zweiten Versuch, sonst nochmal ~2 Minuten
verbrannt vor dem `gpt-4o-mini`-Fallback.

**Nebenfund:** `raise exc` am Ende der Retry-Schleife in `_call()` griff auf eine
`except ... as exc`-Variable zu, die Python am Blockende löscht → `UnboundLocalError`
überdeckte 49× im Log die eigentliche Ursache (9× als "Analyst-Call fehlgeschlagen →
Fallback auf Scout-Daten", d. h. die gesamte Analyse-Stufe fiel dort komplett aus).
Fix: separate `last_exc`-Variable.

**Fix:** Neue `_Truncated`-Exception (bewusst KEINE Unterklasse von KeyError/
JSONDecodeError) — `_call()` prüft `finish_reason` VOR dem Content-Zugriff und trägt
die verbrauchten Tokens für die Budget-Buchung nach; `_call_cascade()` eskaliert bei
Abschneidung SOFORT auf `gpt-4o-mini`, statt denselben Call mit gleicher Grenze zu
wiederholen. `_try_parse()` konnte eine abgeschnittene Teilantwort zudem als "Erfolg"
fehlinterpretieren (der Rettungspfad "erstes dekodierbares JSON-Objekt" lieferte dann
ein einzelnes Firmenobjekt OHNE `companies`-Schlüssel → eine stille leere Firmenliste
ohne jeden Fehler) — durch die `finish_reason`-Prüfung vor dem Parsen jetzt
ausgeschlossen.

Tests: `tests/test_signal_extractor_hardening.py` um 6 Fälle erweitert (Abschneidung
wird nicht identisch wiederholt, Kaskade eskaliert korrekt auf den Fallback, normale
JSON-Fehler behalten die dreistufige Eskalation, Regressionstest für den
`UnboundLocalError`).

---

## 22.09.2026 — Reasoning-Tuning für Scout und Analyst (gemessen, nicht geraten)

**Vorgehen:** Vor jeder Parameteränderung ein Mess-Skript gegen die ECHTE
`_call_cascade`/`call_scout`/`call_analyst`-Funktion (kein Duplikat der Logik).
Referenz = zwei Läufe mit vollem Reasoning derselben Konfiguration (liefert die
Rauschgrenze zwischen zwei identischen Läufen); jede Variante wird gegen dieses
Rauschen bewertet (Bootstrap-Konfidenzintervall über die Chunks/Videos), nicht gegen
einen einzelnen Referenzwert. Neue Skripte `scripts/scout_quality_probe.py`
(64 Chunks, 9 Konfigurationen inkl. 4 alternativer Modelle) und
`scripts/analyst_quality_probe.py` (27 Videos, 285–348 Firmen, inkl. einer "sauberen"
Referenz mit Grenze 16.000 statt 4.000). Kein Schreibzugriff auf `trading.db` oder
`llm_budget_log` während der Messungen.

### Fund — Scout: `effort=low` vom Rauschen nicht unterscheidbar, schneller als jede Abschneide-Strategie

Ergebnis (Recall/Precision gegen einzelne Referenzläufe; Referenz-Rauschen 0,89/0,89):
Reasoning AUS schneidet klar schlechter ab (Recall 0,49 / Precision 0,65) — verworfen.
Vier alternative günstige Modelle (qwen3-235b-a22b, mistral-small-3.2-24b,
gemini-2.5-flash-lite, llama-3.3-70b) liegen alle unter dem bisherigen Fallback
`gpt-4o-mini` (Precision 0,42–0,66) — nicht gewechselt; der Preis war ohnehin
irrelevant (das Primärmodell ist bereits 4× günstiger als der Fallback).
`reasoning.effort=low` (Precision 0,86, Recall 0,76) ist vom Rauschen NICHT
unterscheidbar, ~44 s/Call inkl. Fallback-Anteil (vorher 65–96 s), Abschneide-Anteil
~20%.

**Fix:** `signal_extractor.py`: neue `_scout_reasoning_extra()` — Standard `effort=low`,
nur an das Primärmodell (nie an den Fallback), Env-Override `SCOUT_REASONING_EFFORT`
(unbekannte Werte fallen bewusst auf "voll" zurück — ein Tippfehler ändert nie still
etwas).

### Fund — Analyst: Reasoning AUS liegt am nächsten an der Referenz, senkt die Ausfallrate deutlich

Nur `sentiment` und `strength` treiben nachgelagerte Entscheidungen (Conviction-
Gewichtung `strong=1.0/moderate=0.6/weak=0.3` in `watchlist_manager.py`); `catalyst`
wird nirgends gelesen, `action_hint`/Kursziele nur durchgereicht
(`technical_validator.py:406f`). `sentiment` ist über alle Varianten praktisch
identisch (Flip-Rate 0,4–0,7%). Bei `strength` bewertet `gpt-4o-mini` systematisch
härter (41% "strong" gegen 12–20% bei vollem DeepSeek-Reasoning, mittleres Gewicht 0,59
gegen 0,45–0,50) — der Produktions-Mix (56–63% Fallback-Anteil VOR dem 21.09.-Fix)
übernahm diese Verzerrung teilweise. Reasoning AUS liegt der Referenz am nächsten
(Gewicht 0,486, 13/33/55% statt 30–41% "strong"), Median 32 s statt 99–221 s, nur 6,6%
Firmen ohne Analyse (Produktion vorher ~10%, `gpt-4o-mini` direkt 14,4%).

**Fix:** neue `_analyst_reasoning_extra()` — Standard "aus" (`reasoning.enabled=False`),
nur wenn `analyst_model == MODEL` (das gemessene Modell; ein anderweitig konfiguriertes
Analyst-Modell bekommt den Parameter NICHT ungeprüft mitgeschickt), Env-Override
`ANALYST_REASONING` mit gleichem Rückfall-Prinzip.

### Fund — große Videos: `max_tokens=4000` reicht bei vielen Firmen nicht fürs JSON allein

**Symptom:** Bei Reasoning AUS produziert der Analyst ~89 Tokens/Firma (Median, Maximum
101) — die feste Grenze 4000 reicht damit nur bis ~44 Firmen. Ein 48-Firmen-Video
(0,6% der Videos im Log, ≥40 Firmen: 3 von 538) wurde abgeschnitten (121 s verbrannt),
der `gpt-4o-mini`-Fallback lieferte nur 28 von 48 Analysen, 20 Firmen fielen auf grobe
Scout-Daten zurück.

**Fix:** `_analyst_max_tokens(n) = clamp(500 + 130·n, 4000, 16000)` — 130 Tokens/Firma
mit ~30% Puffer über dem gemessenen Maximum, Untergrenze 4000 (unverändert für ≤27
Firmen, ≥99% der Videos), gilt auch für den Fallback.

**Verifikation (End-to-End gegen die echte API, dasselbe 48-Firmen-Video):** Grenze
4000 → abgeschnitten nach 121 s, 20/48 Firmen ohne Analyse. Berechnete Grenze 6740 →
`finish=stop` nach 119 s, 4.057 Tokens gebraucht, 0/48 Firmen ohne Analyse.

### Verifikation im echten Pipeline-Lauf (22.09., 03:30–04:41)

Alle drei Änderungen gemeinsam aktiv (Log: `[Modus: two_pass, Scout-Reasoning: low,
Analyst-Reasoning: aus]`). KI-Analyse-Dauer 34 Minuten (Vortag/Montag: 158 Minuten),
Gesamtpipeline 71 Minuten (Montag: 226 Minuten). `llm_budget_log` für
`extractor_analyst`: 955 Tokens/Call im Schnitt (Montag: 4.387). 0 Analyst-Ausfälle,
0 `max_tokens`-Erhöhungen nötig (größtes Video an dem Tag: 23 Firmen). 7
Scout-Abschneidungen bei 25 Chunks (~28%, im erwarteten Rahmen), alle direkt zu
`gpt-4o-mini` eskaliert statt identisch wiederholt.

Die Stichprobe ist mit einem Tag klein, und Montag war ohnehin der ungünstigste
Vergleichstag — die Größenordnung der Verbesserung (v. a. beim Analysten: 955 statt
4.387 Tokens, 0 statt ~10% Ausfälle) deckt sich aber zu genau mit der vorherigen
Messung, um Zufall zu sein. Wird über die nächsten Tage weiterbeobachtet, insbesondere
an einem Montag mit vollem Wochenend-Rückstau.

---

## 23.09.2026 — Jev-Probe (TypeSafe „System One“) und Scout-Buchung im Budget-Log

### Änderung — Scout wird ins `llm_budget_log` gebucht
`call_scout()` gibt jetzt `(parsed, tokens_in, tokens_out)` zurück; `_run_scout_chunks()` bucht die Summe je Video
einmal unter der Rolle `extractor_scout`, **nach** dem `ThreadPoolExecutor` im Haupt-Thread (die sqlite-Connection
aus `db_connect()` ist nicht thread-sicher). Drei bestehende Tests, die `call_scout` faken, wurden an den neuen
Rückgabewert angepasst, drei neue Tests ergänzt. Ab der Nachtpipeline vom 24.09. taucht die Rolle im Log auf.
Backups: `scripts/signal_extractor.py.bak-20260923-082910-pre-scout-budget`.

### Fund — Verifikation der Reasoning-Änderungen in der echten Nacht (22./23.09.)
Analyst-Ausgabe je Call: 4.387 Tokens (21.09.) → 956 (22.09.) → 874 (23.09.). KI-Analyse 23 Minuten, gesamte
Pipeline 38 Minuten (fertig 04:36). Keine „Analyst-Call fehlgeschlagen“-Meldung und kein `gpt-4o-mini`-Fallback
seit 22.09.

### Fund — Jev ist für die Analyst-Klassifikation nicht geeignet (Probe, NO-GO)
**Frage:** Kann Jev (TypeSafe, Decisions-API über OpenRouter, `~typesafe/jev-latest` → `jev-1.13-20260917`) die vier
Auswahlfelder des Analysten (sentiment, strength, action_hint, catalyst) so übereinstimmend befüllen wie ein zweiter
DeepSeek-Lauf?

**Aufbau:** neu `thematic/lib/jev_client.py` (fail-open, gibt bei jedem Fehler `None`, Tests in
`tests/test_jev_client.py`), neu `scripts/jev_analyst_probe.py` (nur lesend, Ergebnisse in `data/jev_probe.jsonl`).
27 Videos, 325 Firmen, je zweimal gefragt (650 Anfragen, 100 % erfolgreich), gegen die sauberen Referenzläufe
REFHI1/REFHI2 (Grenze 16000, kein Fallback). Rauschgrenze = REFHI1↔REFHI2. Kosten 0,025 $, Latenz Median 0,43 s.

**Ergebnis (Übereinstimmung; d = Jev − Rauschgrenze, Bootstrap-95-%-KI über Videos):**

| Feld | Rauschen | Basis | Jev | d [95 %-KI] |
|---|---|---|---|---|
| sentiment | 0,886 | 0,609 | 0,823 | −0,063 [−0,132; +0,006] |
| strength | 0,785 | 0,646 | 0,659 | −0,126 [−0,204; −0,050] |
| action_hint | 0,743 | 0,563 | 0,644 | −0,099 [−0,186; −0,011] |
| catalyst | 0,863 | 0,851 | 0,750 | −0,114 [−0,194; −0,034] |

Go/No-Go (vorab festgelegt): für sentiment und action_hint muss die untere KI-Grenze von d ≥ −0,03 sein **und**
im Konfidenz-Bucket > 0,9 die Übereinstimmung ≥ 95 %. Ergebnis: sentiment (a) verfehlt (−0,132), (b) erfüllt
(97,6 % bei n=165); action_hint (a) verfehlt (−0,186), (b) verfehlt (86,0 % bei n=50). **→ NO-GO.**

**Einordnung:**
- Die Konfidenzwerte sind kalibriert: die Trefferquote steigt in allen vier Feldern monoton mit der Konfidenz
  (sentiment 52,6 → 75,0 → 89,8 → 97,6 %). Das ist die Eigenschaft, die Jev verspricht, und sie stimmt.
- Jev ist stabil (gleiche Antwort bei wiederholter Anfrage in 96,9–98,8 % der Fälle), aber im Mittel schlechter
  als ein zweiter DeepSeek-Lauf. Bei action_hint liegt Jev nur 8 Punkte über dem Raten der häufigsten Klasse.
- Grenzen der Aussage: Referenz ist DeepSeek, keine Wahrheit; die Beschreibungen der Labels in den Jev-Fragen
  (v. a. action_hint) habe ich selbst formuliert, der Produktionsprompt definiert sie nicht. Das kann die
  Übereinstimmung drücken. Die Schwellen wurden nicht nachträglich angepasst.
- Nicht ausgeführt: Stufe 2 (Shadow-Logging, `jev_shadow`, `JEV_ANALYST_MODE`). `jev_client.py` bleibt ungenutzt im Baum.
- Forex Paper Bot: keine Änderung, enthält keinen LLM-Schritt.

Test-Stand: 66 Tests grün (vorher 53).

### Änderung — Shadow-Hypothese `h_jev` (Jev als Kandidaten-Score), 23.09.2026
**Frage:** Ordnet die Jev-Wahrscheinlichkeit „Take-Profit vor Stop-Loss in etwa 3 Wochen“ die späteren simulierten
Ergebnisse besser als `conviction_score` und `tech_score`? Das deckt beide Ideen ab (Jev als Vorfilter vor dem Committee,
Jev als Signalwert). Es gibt kein Ensemble aus Grok, Claude und DeepSeek: das Pre-Entry-Gate ist das Committee
(DeepSeek-v4-pro / gpt-5.4-nano / Gemini-flash-lite), das im Modus `shadow` läuft und ein paar tausend Tokens am Tag
kostet. Ein Vorfilter würde also keine Kosten sparen; getestet wird nur die Informationsgüte.

**Aufbau (`scripts/shadow_selection.py`):**
- Neue Hypothese `h_jev` in `HYPOTHESES`, Auswahl über `select_h_jev()`. Grundmenge ist der GANZE Topf
  (`watchlist`: Status `watching`, LONG, `tech_score >= 0.70`, aktuell 60 Kandidaten, Deckel 150), nicht Top-5, damit die
  Rangkorrelation die Scores der nicht ausgewählten Kandidaten hat. `rank_in_set` = Rang nach Jev (Top-5 = Rang 1 bis 5),
  `score` = P(TP zuerst), `rationale` = `jev=… conv=… tech=… mentions30=…`.
- Zustand in Worten/Stufen ohne rohe Kurse: Nennungen der letzten 30 Tage (Anzahl, Kanalnamen, bullish/bearish/neutral),
  Conviction und Tech-Score als Stufen, Wochentrend, Sektor-Regime, Volatilität, Stop-/Ziel-Abstand in ATR und bis zu 3
  verschiedene frühere Notizen. Es fließen nur Nennungen bis zum Auswahltag ein (Test).
- Schalter `JEV_SHADOW=on` (alles andere = aus), gesetzt in `/root/.hermes/profiles/hermes_trading/.env`
  (Backup `.env.bak-…-pre-jev-shadow`). Fail-open: fällt Jev aus, entfallen nur die betroffenen Kandidaten. Buchung als Rolle
  `jev_shadow` in `llm_budget_log` einmal je Lauf im Haupt-Thread (die sqlite-Connection ist nicht thread-sicher; die
  Jev-Aufrufe laufen parallel ohne DB-Zugriff). Der Bericht blendet `h_jev` aus, solange der Schalter aus ist und keine
  Zeilen existieren.
- `--jev-dry-run` zeigt Zustände, Kostenschätzung und drei echte Jev-Antworten, ohne zu schreiben oder zu buchen.
- Auswertung: der vorhandene `evaluate()` (21 Tage Horizont, `crabel_shadow_eval.simulate_forward`), unverändert.
  Kosten rund 26.000 Eingabetokens am Tag, etwa 0,001 $ pro Tag.

**Fund im Trockenlauf:** Viele Kandidaten haben keine YouTube-Nennungen, sondern tägliche Treffer eines automatischen
Screeners (z. B. 10 „Nennungen“ mit 1 Kanal und wortgleicher Notiz „Tech LONG conf=0.95; 0% unter 52W-Hoch; rel +35 vs SPY“).
Der erste Zustand behauptete „YouTube-Kanäle“. Korrigiert: Prompt nennt Kanäle **oder** Screener und weist darauf hin, dass
wiederholte Treffer eines Screeners keine unabhängigen Meinungen sind; die Kanalnamen stehen im Zustand, gleiche Notizen werden
zusammengefasst. Für die Auswertung heißt das: `mentions30` ist bei Screener-Kandidaten ein Wiederholungszähler.

**Erster Lauf (manuell, 23.09.):** 60/60 Antworten, 38.403 Eingabetokens, 0,0016 $. Jev-Werte der 60 Kandidaten: Spanne 0,17 bis 0,48, Streuung 0,069
(KORREKTUR: die zuerst genannten „0,35 bis 0,50“ waren nur die Werte der Top-5). Rang 1 bis 5: QCOM 0,48, TMO 0,47,
QLYS 0,43, RYCEY 0,41, ALAB 0,40.

**Tests:** 14 neue in `tests/test_shadow_selection_jev.py`; Suite 80 Tests grün (vorher 66).
Backups: `scripts/shadow_selection.py.bak-20260923-223400-pre-h-jev` und `…-223511-pre-h-jev-v2`.

**Wie es weitergeht (noch NICHT umgesetzt):** AC-6, Auswertungsskript `scripts/jev_shadow_eval.py`. Vorab festgelegt:
frühestens ab 150 ausgewerteten Zeilen **und** mindestens 40 verschiedenen Tickern (dieselben Ticker kehren täglich wieder,
die effektive Stichprobe ist kleiner als die Zeilenzahl; Bootstrap nach Ticker und Woche). Kennzahl A: Spearman von `score`
mit `pnl_pct_sim` gegen dieselbe Korrelation für `conviction_score` und `tech_score`; Kennzahl B: oberstes minus unterstes
Jev-Drittel; Kennzahl C: Trefferquote je Score-Bucket. GO nur, wenn die untere KI-Grenze von (Jev − bester vorhandener Score)
bei A über 0 liegt und B eine untere KI-Grenze über 0 hat, sonst `h_jev` abschalten. Erste Zeilen werden am 14.10. reif
(21 Tage Horizont), eine belastbare Antwort ist realistisch nach etwa 6 Wochen zu erwarten. Ausschalten: `JEV_SHADOW` im `.env`
entfernen oder auf `off` setzen.

### Änderung — Auswertung `jev_shadow_eval.py` (AC-6) und automatischer Cron-Job, 23.09.2026
**Skript** `scripts/jev_shadow_eval.py` (nur lesend; schreibt `data/jev_shadow_eval_<datum>.txt`). Regeln vorab festgelegt und im
Kopf des Skripts dokumentiert:
- Stichprobe: mindestens 150 ausgewertete `h_jev`-Zeilen **und** 40 verschiedene Ticker. Darunter gibt das Skript nur den Stand
  aus („NICHT AUSSAGEKRAEFTIG“), ausdrücklich ohne Kennzahlen.
- Kennzahl A: je Auswahltag (mind. 8 ausgewertete Zeilen) Spearman-Korrelation von Score und `pnl_pct_sim`, gemittelt
  (querschnittlich, damit die Marktbewegung des Tages rausfällt), verglichen mit derselben Kennzahl für `conviction` und `tech`
  (aus der Begründung der Zeile). dA = Jev − max(conviction, tech).
- Kennzahl B: mittleres pnl des obersten minus des untersten Jev-Drittels je Tag. Kennzahl C (nur berichtet): TP-Trefferquote je Score-Bucket.
- Unsicherheit: zwei Bootstraps (Blöcke = Kalenderwochen, Cluster = Ticker); es zählt die kleinere untere 95-%-Grenze.
- **GO nur, wenn untere Grenze von dA > 0 und untere Grenze von B > 0**, sonst NO-GO.
- Tests `tests/test_jev_shadow_eval.py` (14): Stichprobengrenzen, eingepflanztes Signal → GO, reines Rauschen → NO-GO, Berichtstexte,
  Cron-Logik (Senden, Selbstabschaltung, Telegram-Fehler, Fehlerfall). Suite jetzt 94 Tests.

**Cron-Job** (Crontab des Servers, Backup `/root/crontab_backup_20260923_pre_jev_eval.txt`), Donnerstags 07:35, nach dem Nachtlauf:
15.10., 29.10., 12.11. und 26.11.2026, Aufruf `venv/bin/python scripts/jev_shadow_eval.py --cron`, Ausgabe in `data/cron.log`.
Jeder Termin sendet den Bericht per Telegram (Bot-Token und Chat aus dem `.env`, wie `weekly_exit_review.py`). Der Job entfernt seine
Cron-Zeilen selbst, sobald ein Urteil (GO oder NO-GO) gesendet wurde oder am 26.11. (dann mit Hinweis „Stichprobe reicht nicht“).
Schlägt das Senden fehl, bleibt der Job aktiv. Ein Fehler in der Auswertung selbst wird ebenfalls per Telegram gemeldet und lässt den
Job aktiv. Geprüft: Lauf unter minimaler Cron-Umgebung (`env -i`), echte Telegram-Testnachricht (HTTP 200, der aktuelle
„nicht aussagekräftig“-Stand), Selbstabschaltung gegen eine Attrappe des `crontab`-Befehls (2 Zeilen entfernt, Rest unverändert).
Das Skript entscheidet nichts am Handel: bei NO-GO ist `JEV_SHADOW` im `.env` von Hand zu entfernen.

### Änderung — Jev-Modellversion festgeschrieben und je Zeile mitgeloggt, 25.09.2026
<!-- jev-pin-20260925 -->
**Warum:** Der Client rief den Alias `~typesafe/jev-latest` auf. Der Shadow-Test `h_jev` sammelt bis Ende November; bringt TypeSafe in
der Zeit eine neue Version heraus, hätte der Alias lautlos gewechselt und die Stichprobe zwei Modelle gemischt, ohne dass es
irgendwo stand (gespeichert wurde nur `jev=… conv=… tech=…`).
- `thematic/lib/jev_client.py`: `JEV_MODEL = "typesafe/jev-1.13-20260917"` statt des Alias (live geprüft: wird akzeptiert, der Alias
  zeigt am 25.09. auf dieselbe Version). Neu `model_of(resp)` liefert die Version, die tatsächlich geantwortet hat.
- `scripts/shadow_selection.py` (`h_jev`): jede Zeile bekommt `model=<Version>` ans Ende von `rationale` (`model=?`, falls die Antwort
  kein Feld hat). Weicht eine Antwort von der festgeschriebenen Version ab, steht `⚠ h_jev: Antwortmodell(e) … statt festgeschrieben …`
  im Log. Die Budget-Buchung nennt die antwortende Version statt des Alias.
- `scripts/jev_shadow_eval.py`: der Bericht zeigt die Zeile „Modellversion(en)“ mit Anzahl je Version und warnt mit „ACHTUNG“, wenn
  mehr als eine bekannte Version in der Stichprobe steckt. **Die Entscheidungsregel (AC-6) ist unverändert.**
- Die 174 Zeilen vom 23.–25.09. haben keine Angabe („ohne Angabe“). Der Alias zeigte am 23.09. (Probe) und am 25.09. auf
  `jev-1.13-20260917`; sie stammen also sehr wahrscheinlich von derselben Version. Belegt ist das nicht, deshalb nicht nachgetragen.
- Tests: 6 neue (Festschreibung, `model_of`, Version in `rationale`, Abweichungswarnung, fehlendes Feld, Berichtszeile mit
  Mischwarnung, `conv`/`tech`-Auswertung trotz Versionsangabe). Suite jetzt 100 Tests grün. Live geprüft mit zwei echten Kandidaten,
  ohne zu schreiben.
- Wechsel auf eine neue Jev-Version nur bewusst: `JEV_MODEL` ändern und die laufende Auswertung neu beginnen.
Backups: `*.bak-20260925-121737-pre-jev-pin`.

## 25.09.2026 — Probe: Kommen die Kanal-Nennungen vor oder nach der Kursbewegung? (NO-GO)
<!-- mention-runup-probe-20260925 -->
**Anlass:** Artikel @leopardracer (21.09.2026): Nennungen, die erst nach einem Anstieg kommen, seien ein negatives Signal;
Gewichte gehoeren aus Daten geschaetzt statt von Hand gesetzt. Beides passt auf uns: `calculate_conviction()` hat Handgewichte,
und hohe Conviction schnitt bisher schlechter ab (`h3_crowding`).

**Skript** `scripts/mention_runup_probe.py` (nur lesend; Ausgaben in `data/mention_runup_probe/`: `prices.pkl`, `events.csv`,
`report_<datum>.txt`). Entscheidungsregeln vorab im Kopf des Skripts festgelegt. Tests `tests/test_mention_runup_probe.py` (13):
Ereignisfindung (30-Tage-Luecke, Screener zaehlt nicht, erste 30 Tage der Datenreihe entfallen), keine Nennung nach dem
Ereignistag im Zustand, Anstieg endet am Vortag der Nennung, Einstieg am Folgetag, Marktbereinigung je Woche, Entscheidungsregel
gegen eingepflanzte Effekte (negativ / positiv / keiner), Logit-Schaetzer, Stichprobengrenzen.

**Aufbau:** Ereignis = erste bullishe Meinungs-Nennung eines Tickers nach 30 Tagen ohne solche. Zustand nur aus Daten bis zum
Ereignistag. Hauptergebnis = 5-Tage-Rendite ab Schlusskurs des Folgetags (Live-Time-Stop an Tag 7), minus Mittel aller Ereignisse
derselben Woche. Nebenbei: 21 Tage und die Live-Exitlogik (`simulate_forward`, Regime aus `regime_history`).

**Ergebnis (743 Ereignisse, 616 Ticker, 18 Wochen, Nennungen 19.05.–23.09.2026):**
- **P2 Hinterherlaufen: KEIN BELEGBARER EFFEKT.** Wochenweise Rangkorrelation Anstieg (20 Tage, z) ~ 5-Tage-Ergebnis −0,013,
  95-%-KI [−0,10; +0,09], Haelften −0,08 / +0,06. Unteres minus oberes Anstiegs-Drittel +0,47 %, KI [−1,15 %; +1,99 %].
  Quintile ohne Muster (Q1 +1,04 %, Q3 −1,26 %, Q5 +0,01 %). Auch 5-Tage-Anstieg, 21-Tage-Horizont und Live-Simulation zeigen nichts.
  Ein Effekt staerker als etwa |0,1| Rangkorrelation ist damit unwahrscheinlich; schwaechere kann die Stichprobe nicht aufloesen.
- **P1 Gewichte aus Daten: NICHT BESSER.** Kein Koeffizient mit KI ohne Null. Ausserhalb der Stichprobe (8 Wochen, n=244)
  Daten-Score −0,037 gegen Handscore +0,052 (Differenz −0,089, untere Grenze −0,21). Der Handscore selbst hat auf der ganzen
  Stichprobe eine Rangkorrelation von +0,004 mit dem 5-Tage-Ergebnis: **fuer frische Nennungen sagt die Conviction nichts voraus,
  weder positiv noch umgekehrt.** (Gilt fuer diese Grundmenge, nicht fuer die live gefilterte Auswahl mit Tech-Gate.)
- **P3 Put/Call-Ratio: NICHT AUSSAGEKRAEFTIG.** Nur 1 von 780 Ereignissen hat eine PCR-Messung in den 3 Tagen davor, weil
  `fetch_pcr()` nur die Top-15 nach Conviction abfragt. **Insider-Daten: unbrauchbar.** `fetch_insider_trades()` sucht den Ticker
  als Freitext in Form-4-Meldungen und speichert nur den Einreicher; Kauf/Verkauf, Stueckzahl und Datum fehlen in allen 2.653 Zeilen,
  das Signal ist fest `neutral`. Keine der beiden Tabellen wird ausserhalb von `fundamental_data.py` gelesen.

**Konsequenz:** Kein Anstiegs-Gate, keine neue Shadow-Hypothese, keine Gewichtsaenderung. Offene Entscheidung fuer den Nutzer:
Insider- und PCR-Abfrage in `fundamental_data.py` entweder richtig bauen oder abschalten (bisher ohne Wirkung).
Kurs-Ausfaelle beim Aufbau: 25 ohne Kurse, 17 zu kurze Historie, 10 ohne Handel (von 832 Ereignissen).

---

## 28.09.2026 — Robustheits-Gate im Optimizer, Vorab-Kriterien im Schattenbuch, YT-Fade (YouTube-Longs werden geshortet)
<!-- robust-gate-yt-fade-20260928 -->
**Anlass:** Artikel @sairahul1 (28.09.2026, gesponsert von Minara): „Claude baut Strategie mit 53 % Rendite“. Inhaltlich
wertlos (Universum im Nachhinein gewählt, 6 Versionen auf denselben Daten, kein Hold-out), aber drei Prüfungen daraus sind
brauchbar: Abnahmekriterien VOR der Optimierung festlegen, Kosten verdoppeln, Ergebnis ohne die besten Trades prüfen.
Diese drei wurden übernommen; die Anwendung auf die eigenen Daten führte zum YT-Fade.

### 1. Optimizer: Kosten im Replay + Robustheits-Gate (`strategy_optimizer.py`, `backtester.py`, `utils.py`)

**Fund:** `replay_exit_path` rechnet brutto; live kostet ein Trade im Mittel ~0,33 % (Slippage 0,1 % je Seite + 1 € auf die
Positionsgröße). Die beste Grid-Zelle (`wider_stop_plus`/10d) lag brutto bei +0,67 %/Trade, netto +0,34 %, mit doppelten
Kosten +0,01 % — und ohne ihre besten 3 Trades (ARM, SNDK, F) bei −0,24 %. Die Profitabilitäts-Sperre prüfte gegen Bruttowerte.

**Fix:**
- `utils.roundtrip_cost_pct(position_size, cost_mult)` (neu); `backtest_params(..., cost_mult=1.0)` in BEIDEN Dateien zieht die
  Kosten ab — alle Replays sind jetzt netto.
- `strategy_optimizer.robustness_gate()`: Übernahme nur, wenn (a) Kosten ×2 noch Exp > 0 und PF ≥ 1 und (b) PF ≥ 1 ohne den
  besten Trade. Gilt für Grid- UND Walk-Forward-Pfad.
- **Walk-Forward „nicht robust“ → Grid Search nur noch als Bericht** (`main(report_only=True)`). Vorher schaltete der
  Grid-Fallback seinen In-Sample-Sieger trotzdem scharf. Dry-Run 28.09.: WF-Folds OOS PF 0,73 / 0,21 / 1,30, der Fallback hätte
  auf `wider_stop_plus`/10d umgestellt (+87 % Composite). Wirft der WF eine Exception, darf die Grid Search weiter schreiben
  (hinter dem Gate).
- WF-Pfad schreibt jetzt `optimization_report.json` (`method: walk_forward_v2`, mit Gate-Ergebnis); der Report war seit
  18.09. nicht mehr aktualisiert worden.
- `backtester.calculate_metrics`: Composite-Fix vom 18.09. (`exp_score` monoton, Sharpe-Term bis −1) war hier nie
  nachgezogen — der WF-Pfad (ab 30 Trades der Hauptpfad) rankte bis heute mit der alten, bei Verlust flachen Formel.
- `--dry-run` schreibt jetzt wirklich nichts: vorher wurden `sources.json`, der Report und Telegram trotzdem geschrieben/gesendet
  (`_DRY_RUN`-Flag, `send_telegram` und `adjust_source_weights` beachten es).

**Stand 28.09.:** Live-Config `wider_stop`/5d fällt im Replay durch das Gate (netto −0,60 %/Trade, Kosten ×2 −0,93 %).
Exit-Tuning ist nicht der Hebel; das Problem liegt bei den Entries.

### 2. Schattenbuch: Vorab-Kriterien + Live-Exit vs. Signal-Horizont (`shadow_selection.py`)

**Fund 1:** Die Alt-Simulation (`simulate_forward` aus `crabel_shadow_eval`) schließt jeden Kandidaten spätestens an Tag 7,
mit Chandelier-Trail und brutto — sie bildet weder den Live-Exit (Donchian, 5d, `wider_stop`) noch den Horizont eines
Momentum-/PEAD-Signals ab. **Fund 2:** h1 wählt täglich dieselben Top-Titel (28.09.: 25 Zeilen, 6 Titel) — „N ≥ 30“ wäre nach
einer Woche erreicht gewesen, ohne dass etwas bewiesen ist.

**Neu:**
- **Vorab-Kriterien** (Konstanten, `CRITERIA_FIXED_ON = 2026-09-28`, festgelegt vor der ersten Bewertung): ≥ 30 unabhängige
  Trades (ein Titel max. 1× je 28 Tage), Ø besser als die Live-Referenz im selben Zeitraum, Ø > 0 bei Kosten ×2, Summe > 0 ohne
  die besten 3 Trades — alles mit Live-Exit, netto. Nicht nachträglich lockern; Änderung nur mit neuem Datum + Neustart der Zählung.
- `evaluate_exits()`: jeder reife Kandidat bekommt `pnl_live_net` (exakt `strategy_optimizer.backtest_params`) und
  `pnl_hold_net` (nur Anfangs-Stop, 20 Handelstage halten), `cost_pct`, `exit_eval_date`. Liegt „halten“ klar über „live“,
  würgt der Exit das Signal ab. Erste Bewertungen ab ~08.10.
- `criteria_report()` im Bericht; die alte Tabelle ist als Alt-Simulation markiert. Guard für Tabellen ohne die neuen Spalten
  (Test-Fixture `test_report_hides_h_jev…` schlug sonst fehl).

### 3. Quellen-Attribution nachgetragen

`positions.signal_source` war nur bei den 81 Trades vor dem 10.08. leer (seitdem wird es korrekt geschrieben). Aus
`source_channel` mit exakt `signal_manager._derive_signal_source` nachgetragen (youtube 64, rss 12, screener 5); Rollback-IDs in
`backups/entry_selection_20260928/backfill_signal_source_ids.json`. Nur Berichte lesen das Feld.

**Ergebnis (alle geschlossenen Trades):** YouTube-LONG 61 Trades, −0,73 %/Trade, PF 0,78, −1.368 € — praktisch der gesamte
Verlust. YouTube-SHORT 10 Trades, PF 0,21. RSS-LONG +4,88 % hängt allein an IONQ + ARM (21.05.), ohne sie leicht negativ.

### 4. Probe: Rettet ein anderer Exit die YouTube-Longs? — Nein

59 YT-Long-Trades, 43 Exit-Varianten (alle Profile, TS 5–40, Chandelier statt Donchian, ohne Partial, andere Profit-Locks,
reines Halten mit/ohne Stop), netto. **Keine Variante besteht alle Tests** (Kosten ×2, ohne Top-3, beide Zeithälften); die
beste (`wider_stop_plus`/TS10, +0,43 %) kippt ohne Top-3 und in der 2. Hälfte. **Gegen den Markt (SPY/DAX):** Überrendite nach
10 Tagen +0,8 %, nach 20 Tagen −3,4 %, nach 40 Tagen −9,2 % (nur 24 % schlagen den Markt). Hype-Umkehr: die Nennung kommt, wenn
die Bewegung gelaufen ist. 40 der 59 Entries stammen aus Mai/Juni.

**Gespiegelt als SHORT** (49 Trades mit 40 Bars): nur „kein Stop, 40 Tage halten“ besteht alle Tests (Ø +5,4 %, Median +6,4 %,
PF 2,39); jede ATR-Stop-Variante verliert, weil die Titel vor dem Abverkauf erst noch 10–25 % steigen (Median max. Anstieg
+10 %, 90 % ≤ +30 %, Max PLTR +51 %).

### 5. YT-Fade im Papier-Depot (`signal_manager.py`, `active_exit_check.py`, `exit_rules.py`, `breaking_news_monitor.py`)

Nutzer-Entscheidung 28.09.: YouTube-Long-Kandidaten werden geshortet (System ist `paper_experiment`, keine Broker-Anbindung).

- **Entry:** LONG-Kandidaten mit `_derive_signal_source(channels) == "youtube"` durchlaufen ALLE LONG-Gates unverändert (= genau
  die untersuchte Menge) und werden erst vor dem Eröffnen zum SHORT: `positions.exit_mode = 'yt_fade_40d'`, Entry mit
  Short-Slippage, `stop_loss = entry × 1,40`, `take_profit = entry × 0,5` (nur Anzeige). Telegram kennzeichnet „YT-Fade“.
- **Notfallstop +40 %** (Nutzerwahl statt anfänglich KO +100 %): geprüft auf dem Kurs zum Check-Zeitpunkt (so arbeitet der
  Live-Check; Intraday-Hoch-Stops unter ~+25 % zerstören den Effekt). Fill zum aktuellen Kurs, gedeckelt bei Totalverlust
  (`FADE_MAX_LOSS_MULT = 2`). Probe: Ø +4,1 %, PF 1,86, 2 von 49 gestoppt; ohne Stop Ø +5,4 %. **Grenze:** Kurslücken begrenzt der
  Stop nicht — PLTR sprang zwischen zwei Checks über +40 % und hätte −44 % gebracht, so viel wie ohne Stop.
- **Exit:** nur `exit_rules.fade_exit_decision()` → `FADE_STOP` oder `FADE_TIME_EXIT` nach 40 Handelstagen, in BEIDEN
  Exit-Engines. Tech-Exit, Trail, Partial, 5d-Time-Stop und Thesis-SL werden übersprungen — ohne den Zweig in
  `active_exit_check` hätte `TECH_BROKEN` jeden Fade-Short beim ersten Check geschlossen (bullishe Technik = SHORT-Abbruch).
  `breaking_news_monitor` zieht bei Positionen mit `exit_mode` keinen Stop nach. Die Drawdown-Notbremse schließt sie weiterhin mit.
- **Budget:** eigene Slots/Allokation (`yt_fade_max_open` 6, `yt_fade_max_allocation` 0,5); zählen nicht gegen die regulären
  SHORT-Slots/`max_short_allocation`. Ablehnung: `blocked_entries.gate = 'allocation-yt-fade'`.
- **Schema:** `positions.exit_mode TEXT` (NULL = Standard-Exit-Matrix), Migration in `init_db`.
- **Optimizer/Backtester** schließen `exit_mode IS NOT NULL` aus (ihr Exit hängt nicht am Exit-Profil).
- **Config** (`data/strategy_config.json`): `yt_fade_enabled` true, `yt_fade_hold_days` 40, `yt_fade_stop_pct` 0,4,
  `yt_fade_max_open` 6, `yt_fade_max_allocation` 0,5. **Abschalten:** `yt_fade_enabled: false`.

**Schattenbuch:** `live_baseline` bildet den Fade ab Auswahltag 29.09. ab (`FADE_SINCE`; Spalte `shadow_selection.exit_mode`,
Bewertung über `exit_rules.simulate_fade_close` auf Schlusskursen). Die 57 Zeilen davor heißen `live_baseline_v1` (alte Logik,
alles LONG). Referenz für die Vorab-Kriterien = beide Baselines, jeweils die Live-Logik am Auswahltag.

### Verifikation
- Optimizer `--dry-run` nach jedem Schritt: läuft durch, Prüfsummen von `strategy_config.json`, `sources.json`,
  `optimization_report.json` unverändert.
- Alle Tests in `test_shadow_selection_jev.py` + `test_jev_shadow_eval.py`: 32 passed.
- Auf DB-Kopien (Telegram und `save_config` gemockt): Fade-Position > 40 HT → `FADE_TIME_EXIT`, über Stop → `FADE_STOP`,
  frische bleibt in `check_open_positions` UND `active_exit_check` offen; Grenzfälle Stop/Lücke/Deckel bei −100 %;
  `open_new_positions` eröffnet SAP.DE (YouTube) als SHORT mit Stop +40 %, Screener-Longs und regulärer SHORT unverändert;
  Budget-Grenze greift bei 6 offenen Fades; Schattenbuch-Fade-Bewertung stimmt mit unabhängiger Rechnung exakt überein.

### Backups
`backups/robust_gate_20260928/`, `backups/entry_selection_20260928/`, `backups/yt_fade_20260928/` (inkl. `trading.db`),
`backups/yt_fade_stop40_20260928/`.

**Obsidian-Systemdoku** (`/root/obsidian-vault/Trading/Erklaerung.md`, sonst Juli-Stand) um die Änderungen ergänzt: Abschnitt 3 (Step 6 Entry/Exit YT-Fade), 9 (Tabellen), 12 (Einschränkungen), neuer Abschnitt 17 (Optimizer-Gate, Schattenbuch-Kriterien). Backup: `backups/yt_fade_stop40_20260928/Obsidian-Erklaerung.md.bak`.

### Betriebsbefund: mehrere Jobs seit Mitte Juli nicht eingeplant
<!-- betriebsbefund-cron-20260928 -->
Bei der Überarbeitung der Obsidian-Systemdoku (s. u.) aufgefallen: `active_exit_check.py` (09:30/15:30),
`signal_manager.py check_only` (stündlich), `strategy_optimizer.py` (sonntags), `breaking_news_monitor.py`,
`llm_validator.py`, `thesis_monitor.py`, `drawdown_monitor.py`, `thematic_pipeline.py`,
`prediction_market_scanner.py` und das DB-Backup nach `obsidian-vault/Projekte/` stehen weder in der
System-Crontab noch im Hermes-Cron (`/root/.hermes/cron/jobs.json`). Im aktuellen `cron.log` (ab 27.07.) gibt
es keinen einzigen Lauf; letzter `TECH_BROKEN`-Exit im Juli, letztes DB-Backup 12.07., letzter Optimizer-Report
18.09. (manueller Lauf). Die Crontab-Sicherung vom 18.09. (`/tmp/crontab.bak-20260918-234155`) enthält sie
bereits nicht mehr; die vom 26.04. enthielt u. a. `check_only` stündlich und den Optimizer sonntags.

**Folgen:** Offene Positionen werden nur einmal pro Nacht geprüft (`signal_manager full` in der Pipeline) — das
gilt auch für YT-Fade-Stops. Das Robustheits-Gate aus Punkt 1 kommt erst zum Tragen, wenn der Optimizer wieder
eingeplant ist. Code unverändert intakt; **nichts neu eingeplant** — Entscheidung beim Nutzer.
*Nachtrag: am selben Abend teilweise wieder eingeplant, siehe folgender Abschnitt.*

### Offen
- `adjust_from_eval_metrics` kann das Exit-Profil weiterhin ohne Gate eine Stufe weiter stellen (SL-Hits > 60 %).
- Erster Live-Lauf des YT-Fade: 29.09. (Prüfung 10:00 eingeplant). Geschlossene Fade-Trades frühestens ~Ende November.
- ~~Fehlende Cron-Einträge wiederherstellen~~ → teilweise erledigt (folgender Abschnitt); offen: `active_exit_check`, ~~DB-Backup~~ (29.09. erledigt), thematische Pipeline.
- Obsidian-Systemdoku am 28.09. komplett auf den Code-Stand gebracht (18 Abschnitte); Backups `Obsidian-Erklaerung.md.bak` (Juli) und `…zwischenstand-28-09.bak`.
- Die Fade-Analyse ist in-sample und stark von Mai/Juni geprägt; Bewertung über `live_baseline` gegen die Vorab-Kriterien.

---

## 28.09.2026 (2) — Jobs wieder eingeplant + drei Reparaturen
<!-- cron-reaktivierung-20260928 -->
**Nutzer-Entscheidung:** `breaking_news_monitor`, `llm_validator`, `thesis_monitor`, `drawdown_monitor`,
`signal_manager check_only` und `strategy_optimizer` wieder einplanen. **Nicht** eingeplant (bewusst):
`active_exit_check` (Tech-Exit, Thesis-SL), DB-Backup, thematische Pipeline, Prediction-Market-Scanner.

### Neue Einträge (System-Crontab, Block „Wieder eingeplant 28.09.2026")
| Zeit | Job | Hinweis |
|---|---|---|
| stündl. 09–20 Mo–Fr | `signal_manager.py check_only` | nur Exits (Stops, Time-Stop, YT-Fade), keine Entries |
| 10:05 Mo–Fr | `thematic/drawdown_monitor.py` | Log + Telegram, blockiert nichts |
| stündl. 10:15–17:15 Mo–Fr | `breaking_news_monitor.py` | Viertelstunde versetzt zu check_only (gemeinsames Depot-Lock) |
| 15:30 Mo–Fr | `scripts/thesis_monitor.py` | Version mit Devil's Advocate (nicht `thematic/`) |
| So 08:00 | `strategy_optimizer.py` | mit Robustheits-Gate (Abschnitt oben) |
| Pipeline-Schritt | `llm_validator.py` („LLM Validator") | zwischen `technical_validator` und `signal_manager` — der Watchlist Manager setzt `conviction_score` jede Nacht zurück, ein eigener Cron-Termin nach der Pipeline wäre wirkungslos |

Alle Zeilen im Format der übrigen Jobs (`=== … START ===` / `✅ … DONE`) für `cron_health`, `/usr/bin/python3`,
`PYTHONPATH` gesetzt. Crontab vorher/nachher: `backups/cron_reactivate_20260928/crontab_{vorher,nachher}.txt`.

### Reparaturen (gefunden beim Testlauf gegen eine DB-Kopie)
- **`llm_validator.py` und `breaking_news_monitor.py`:** riefen das Reasoning-Modell `deepseek-v4-flash` mit
  `max_tokens=200` auf — das Reasoning verbrauchte das Limit, `content` blieb leer oder brach ab. Testlauf: Validator
  10/10 `UNCERTAIN` (davon 3 durch leere/kaputte Antworten), Breaking News 3/3 Positionen exakt 0,50 (stiller
  Fallback). Fix: `"reasoning": {"enabled": false}`, `max_tokens=400` — wie beim Analysten im Signal Extractor
  (gemessen 22.09.). Danach: Breaking News liefert echte Scores mit Begründung; Validator-Urteile sind begründet
  (heutige Kandidaten meist 1 Nennung ohne Begründung → zu Recht `UNCERTAIN`).
- **`thematic/lib/polymarket_client.py`:** Pfad zur Polymarket-Bibliothek zeigte in den hermes-agent-Ordner, der
  nach einem Agent-Update nicht mehr existiert → `ModuleNotFoundError: polymarket`, `thesis_monitor` (und der
  Prediction-Market-Scanner) starteten nicht. Jetzt erster vorhandener Pfad aus einer Kandidatenliste
  (Profil-Skill zuerst).
- **`thematic/drawdown_monitor.py`:** zählte offene Gewinne doppelt (`cash + Marktwert + open_pnl`, der Marktwert
  enthält den PnL bereits) → jetzt `cash + Marktwert` wie `signal_manager.check_drawdown`. Die Telegram-Texte
  behaupteten „Alle neuen Käufe blockiert" bzw. „Briefings pausiert" — `system_paused` liest aber nur
  `dashboard_thematic`; wirksam ist allein `config.drawdown_params`. Texte entsprechend korrigiert.
  **Hinweis:** Bei ≥ 15 % Drawdown kommt die Meldung täglich (aktuell −19,4 %).

### Verifikation
Jeder Job einmal mit `/usr/bin/python3` gegen eine DB-Kopie, Telegram global abgefangen: check_only, llm_validator,
breaking_news, thesis_monitor (setzt die 3 offenen Positionen korrekt auf `no_thesis` — ohne laufende thematische
Pipeline hat keine Position eine These), drawdown_monitor (9.035 €, −19,4 %, „hard"), strategy_optimizer
`--dry-run` (nur Bericht, Prüfsummen unverändert). Echte DB und `strategy_config.json` unverändert. Alle neuen
Cron-Zeilen per `sh -n` syntaxgeprüft. Backups der geänderten Dateien: `backups/cron_reactivate_20260928/`.

### Wirkung auf den YT-Fade
Der Notfallstop wird jetzt stündlich 09–20 Uhr geprüft statt nur nachts — näher am Intraday-Verlauf. Laut Probe ist
das etwas ungünstiger (Stop +40 % auf Intraday-Hoch: Ø +3,4 %/Trade, auf Schlusskurs: Ø +4,1 %); stündliche
Stichproben liegen dazwischen.

---

## 29.09.2026 — DB-Backup wieder eingeplant
<!-- dbbackup-20260929 -->
**Nutzer-Entscheidung:** das tägliche DB-Backup wieder einplanen (fehlte seit 12.07., s. Betriebsbefund 28.09.).

**Crontab (System), täglich 22:00:** `sqlite3 data/trading.db ".backup '/root/obsidian-vault/Projekte/trading_db_backup_YYYYMMDD.db'"`,
mit `=== … db_backup START ===` / `✅ db_backup DONE` im `cron.log` (für `cron_health`).
- **Gleiches Ziel und Dateinamensschema wie bis Juli** (`Projekte/trading_db_backup_YYYYMMDD.db`, dort 42 Dateien bis 12.07.).
- **`.backup` statt `cp`:** die DB läuft im WAL-Modus; ein `cp` der Hauptdatei kann Änderungen aus `trading.db-wal`
  verpassen oder eine halb geschriebene Seite erwischen. Die SQLite-Online-Sicherung ist konsistent und blockiert
  keine Schreiber. Probe 29.09. nach `/tmp`: 20,3 MB, `integrity_check` ok, 100 Positionen, danach gelöscht.
- **22:00 kollidiert mit nichts:** letzter `check_only` 20:00, Hermes-Watchlist-Jobs ab 22:15, Pipeline 02:30/03:30.
- **Keine Rotation (bewusst):** ~20 MB/Tag ≈ 600 MB/Monat; auf `/` frei 20 GB (74 % belegt). Eine Rotation würde beim
  ersten Lauf auch die Juli-Backups löschen — Entscheidung beim Nutzer.

Crontab vorher/nachher und Doku-Backups: `backups/cron_dbbackup_20260929/`.
Hinweis: `crontab <datei>` meldete hier fälschlich „No such file or directory“ — installiert über `crontab - < datei`.

---

## 29.09.2026 (2) — Schattenspur `h_tv_screener`: TradingView-Scanner als Stage 1
<!-- tv-screener-20260929 -->
**Frage:** Liefert dieselbe Screener-Logik bessere Kandidaten, wenn Stage 1 den ganzen US-Markt sieht statt des
festen Universums (546 Ticker: 250 Alt + 296 aus `data/us_universe.csv`, davon nachts 150 in Stage 2)?
Anlass: Prüfung des MCP-Servers `atilaahmettaner/tradingview-mcp`. Übernommen wurde nicht der MCP-Server (Pipeline ist
deterministisches Python, kein LLM-Agent; die Sentiment-/BUY-SELL-Tools wären nur weiteres Conviction-Rauschen),
sondern das zugrunde liegende Paket **`tradingview-screener` 3.2.2** (MIT, inoffizieller Scanner-Endpoint, kein
Login). Installiert für `/usr/bin/python3` (pyenv 3.12, Pipeline) und `venv/` (Tests); keine anderen Pakete geändert.

**Live unverändert.** Nur ein neues Schattenbuch; bewertet gegen die Vorab-Kriterien vom 28.09.

### Ablauf (`scripts/shadow_selection.py`)
- **Stage 1** (`tv_fetch_universe`, `tv_stage1`): ein Scanner-Aufruf, primär gelistete US-Stammaktien
  (NASDAQ/NYSE/AMEX) ab 2 $ — am 29.09. **4.193 Titel in ~2 s**. Grob vorgefiltert, bewusst lockerer als Stage 2
  (TradingView rechnet das 52W-Hoch intraday, `Perf.3M` ≈ 63 Tage): Umsatz ≥ 600 k$ (Ø-Volumen 30 T × Kurs);
  Long ≤ 20 % unter 52W-Hoch und rel. Stärke ≥ −5 pp; Short 3–20 % über 52W-Tief und rel. ≤ +5 pp. Je Pool nach
  Umsatz sortiert, max. 300 Long + 100 Short (= 400er Kurs-Cache). Kürzel `BRK.B` → `BRK-B`.
- **Stage 2** = `screener_source.screen_stage2`, **unverändert** — die Schleife aus `screener_source.main` wurde dazu
  nur in eine Funktion ausgelagert (Tech-Score, 52W ≤ 15 %, rel. Stärke, Quality-Gate, QmJ-Short-Regel).
- **Auswahl:** Regime-Caps wie der Live-Screener (`select_candidates`), dann Top-5 nach Composite. Sektor aus
  `yf.info` (Titel außerhalb von `companies` bekämen sonst „Other“ und falsche Exit-Levels).
- **Fail-open:** Scanner weg/leer oder Stage-2-Fehler → Warnung, 0 Kandidaten, Rest läuft. `_source_health`
  meldet die Spur als tot, wenn sie > 7 Tage nichts geliefert hat.
- Trockenlauf: `python3 scripts/shadow_selection.py --tv-dry-run` (schreibt nichts).

### Verifikation (29.09.)
- `screener_source.py --dry-run` vor/nach dem Umbau: dieselben 7 Titel; Abweichungen nur Kursbewegung im laufenden
  XETRA-Handel (DB1.DE comp 4,62→4,61, ZAL.DE 14→13 % über Tief). Ausgaben in `backups/tv_screener_20260929/`.
- Trockenlauf: 4.193 → Stage 1 300 L / 100 S → Stage 2 **137 L / 7 S** (Alt-Universum am selben Tag: 58 L / 2 S)
  → EHC, MSFT, NVDA, NTAP, TWLO. Laufzeit ~106 s (Pipeline-Schritt Shadow Selection entsprechend länger).
- Auswahl-Lauf gegen DB-Kopie: 5 Zeilen, Levels/Asset-Typ korrekt (EHC Healthcare → DEFENSIVE), Bericht zeigt
  die Spur; echte DB-Prüfsumme unverändert.
- Tests: `tests/test_shadow_selection_tv.py` (9 neue); Suite **122 passed** (vorher 113).

### Grenzen
- Inoffizieller Endpoint (TradingView-Nutzungsbedingungen verbieten automatisiertes Abgreifen): Formatänderung
  oder IP-Sperre möglich → Spur fällt aus, Live unberührt.
- Keine historischen Scanner-Stände → nur vorwärts bewertbar; Urteil nach ≥ 30 unabhängigen Trades.
- Verglichen wird gegen `live_baseline` (alle Quellen), nicht gegen den Live-Screener allein. Die Screener-Spalte
  im Live-Buch (`screener`/`screener_nasdaq`, 13 geschlossene Trades) bleibt als grober Zusatzvergleich.
- Pool-Cap 300 Long greift (Stage 1 lässt mehr durch); sortiert nach Umsatz, also Large-Cap-lastig.

Backups: `backups/tv_screener_20260929/` (`screener_source.py`, `shadow_selection.py`, Doku).


## 29.09.2026 — Jev-Veto-Probe für den TradingView-Screener (Häufigkeit, nur lesend)

**Frage:** Steckt hinter Screener-Kandidaten oft ein Ereignis, das das Kurs-Setup entwertet (Übernahme vereinbart,
Kapitalerhöhung, Ermittlungen/Short-Report, Prognosesenkung)? Kann Jev das aus Schlagzeilen so gut erkennen wie
DeepSeek, oder reicht eine Stichwortsuche? Anlass: Jev ist laut Hersteller ein billiger Entscheider vor dem LLM
(„LLM creates → Jev decides → code executes“), nicht ein Prognosemodell. Die bisherigen Jev-Tests (23.09.) prüften
Jev als Ersatz im Durchschnitt bzw. als Marktprognose.

**Aufbau:** `scripts/jev_veto_probe.py` (neu, nur lesend, keine Buchung in `llm_budget_log`). Menge = die 400
Stage-1-Titel des TradingView-Screeners vom 29.09. (300 L / 100 S), davon 144 in Stage 2 (137 L / 7 S), 10 in der
Auswahl nach Regime-Cap. Nachrichten: Finnhub `company-news`, 14 Tage, max. 12 je Titel (400/400 mit Nachrichten).
Je Titel: Stichwort-Regex, Jev `choice` zweimal, `deepseek-v4.1-flash` zweimal (Referenz = beide DS-Läufe gleich;
13 Titel „unklar“). Kategorien: acquisition_pending, offering_dilution, legal_accounting, guidance_cut, none.
Jev bekommt nur Schlagzeilen und Zusammenfassungen, keine Kurszahlen. 1.600 Anfragen, 0 Fehler, **0,098 $**
(Jev ≈ 0,016 $, DeepSeek ≈ 0,082 $).

**Ergebnis:**

| | Referenz | Jev | Stichwort |
|---|---|---|---|
| Veto-Anteil Stage 2 | 10/144 = 6,9 % [3,8; 12,3] | 12/144 | 29/144 |
| Recall gegen Referenz (27 Vetos) | – | 85,2 % [67,5; 94,1] | 44,4 % |
| Precision gegen Referenz | – | 79,3 % [61,6; 90,2] | 18,8 % |
| Übereinstimmung Kategorie mit DS1 | DS1↔DS2 96,8 % | 95,0 % | 81,0 % |

- Jev ist praktisch deterministisch (JEV1↔JEV2 99,8 %).
- **Kalibrierung sehr gut:** P(Veto) < 0,1 → 1/331 Referenz-Veto; > 0,9 → 16/16. Als Kaskade würde Jev 351 von 400 Titeln (88 %)
  allein entscheiden, nur die 49 Titel mit 0,1–0,9 bräuchten DeepSeek.
- Stichwortsuche unbrauchbar: Marktberichte über andere Firmen („offering“, „acquired by“) lösen Fehlalarme aus.
- Stichprobe inhaltlich geprüft (10 Stage-2-Vetos): ROKU (Fox-Übernahme, Kurs am Angebotspreis), QRVO (Skyworks),
  BWIN (Take-Private), HALO (1,3 Mrd. $ Wandelanleihe), JXN (Short-Reports) sind echte Treffer. AAPL
  (Patenturteil 5,7 Mrd. $), BDX und CPAY (abgeschlossene SEC-/FTC-Vergleiche), FIVE (Crocs-Klage) sind formal
  richtig, für den Trend aber kaum relevant. LH: DeepSeek sagt „guidance_cut“, das Unternehmen hat den Ausblick
  jedoch bestätigt — Jev („none“) liegt hier richtig.

**Entscheidung nach den vorab festgelegten Regeln:** F (≥ 5 % in Stage 2) erfüllt, J (Jev: Recall ≥ 0,80,
Precision ≥ 0,70, ≥ 15 Referenz-Vetos) erfüllt, K (Stichwort) verfehlt → formal **GO für eine Schattenspur mit Jev**.

**Einschränkung, die das GO relativiert:** Keiner der 10 Veto-Titel in Stage 2 war in der Auswahl. Ihr Composite liegt
bei 2,8–4,25, die Top-5 am 29.09. bei 4,52–4,67. Übernahmekandidaten fallen im Composite offenbar schon von selbst
zurück. Am Stichtag hätte das Veto also **keinen einzigen Pick** verändert. Eine eigene Schattenspur würde fast
immer dieselben Titel wie `h_tv_screener` wählen und käme kaum zu unabhängigen, abweichenden Trades. Nur ein
Stichtag; wie oft ein Veto die Top-5 trifft, ist offen.

**Nicht umgesetzt:** keine Schattenspur, keine Änderung am Screener, an `shadow_selection.py` oder am Live-Handel.
Dateien: `data/jev_veto_probe_inputs.jsonl`, `data/jev_veto_probe.jsonl`.


## 29.09.2026 — Jev-Veto als Annotation auf die `h_tv_screener`-Picks

**Warum:** Die Veto-Probe vom selben Tag (Abschnitt davor) zeigte: Jev erkennt Ereignisse wie Übernahme,
Kapitalerhöhung, Short-Report oder Prognosesenkung zuverlässig, am Stichtag lag aber kein solcher Titel in den
Top-5. Statt einer eigenen Schattenspur (die fast immer dieselben Titel hätte) wird deshalb nur **mitgeschrieben**,
wie oft ein Veto einen echten Pick trifft und wie diese Picks laufen.

**Live unverändert. Auswahl und Reihenfolge von `h_tv_screener` unverändert.**

### Änderung (`scripts/shadow_selection.py`)
- Neu `tv_screener_picks_annotated(con)`: ruft `tv_screener_picks()` auf und hängt bei `JEV_TV_VETO=on` an jede
  Begründung `veto=<kategorie>;p=<P(Veto)>;m=<modell>` an (P(Veto) = 1 − P(none)). Ohne Nachrichten
  `veto=no_news`, bei Fehlern `veto=n/a`.
- Nachrichten: Finnhub `company-news`, 14 Tage, max. 12, ohne Dubletten (`_veto_news`; `BRK-B` → `BRK.B`).
  Jev bekommt nur Firma und Schlagzeilen, keine Kurse oder Scores (`_veto_state`).
- Kategorien und Fragetext sind **identisch zur Probe** (`JEV_VETO_CATS`, `JEV_VETO_QUESTIONS`) — nicht ändern, sonst
  gelten die Messwerte der Probe nicht mehr. Modell festgeschrieben über `jev_client.JEV_MODEL`.
- Schalter `JEV_TV_VETO=on|off` (Default aus, unbekannte Werte = aus); in `/root/.hermes/profiles/hermes_trading/.env`
  auf `on` gesetzt (Backup `.env.bak-…-pre-jev-tv-veto`).
- Fail-open: jeder Fehler → Picks ohne Annotation, die Pipeline läuft weiter.
- Buchung als Rolle `jev_tv_veto` in `llm_budget_log`, im Haupt-Thread, nur im echten Lauf (der Trockenlauf
  `--tv-dry-run` zeigt die Annotation, bucht aber nichts). Kosten ~0,0003 $/Tag.

### Verifikation (29.09.)
- Tests: `tests/test_shadow_selection_tv_veto.py` (12 neue: Schalter, Reihenfolge/Scores unverändert, Format,
  keine Nachrichten, Fail-open, Buchung nur mit Connection, Zustand nur Text, Finnhub-Parsing). Suite **134 passed**
  (vorher 122).
- Trockenlauf mit Pipeline-Python: 5/5 Antworten, 0 markiert — EHC 0,00, MSFT 0,06, NVDA 0,00, NTAP 0,06, TWLO 0,00.

### Auswertung (später, nur lesend)
```sql
SELECT select_date, ticker, rationale, pnl_live_net, pnl_hold_net FROM shadow_selection
WHERE hypothesis='h_tv_screener' AND rationale LIKE '%veto=%' ORDER BY select_date;
```
Frage: Wie oft liegt P(Veto) ≥ 0,5 bei einem Pick, und laufen markierte Picks schlechter als unmarkierte? Erst bei
genügend markierten Picks (Richtwert ≥ 10 unabhängige) lohnt eine eigene Schattenspur mit Nachrücken.

Backups: `scripts/shadow_selection.py.bak-20260929-112434-pre-jev-tv-veto`.

## 30.09.2026 — Drawdown-Notbremse: Cash wird nicht mehr überschrieben (Befund K1)
<!-- k1-notbremse-20260930 -->

Umgesetzt als Ralph-Loop K1 (Plan und Log: `/root/ralph/`), getestet in einer Sandbox-Kopie, mit Freigabe von Martin live übernommen.

### Fund (Code-Prüfung 29./30.09.)
`_emergency_close_all` (Drawdown ≥ 25 % vom ATH) setzte `portfolio.cash` auf den Rückfluss der geschlossenen Positionen
statt auf `cash + Rückfluss`. Damit wäre das gesamte freie Cash vernichtet worden (Sandbox mit Kopie der Live-DB:
7.863 € → 1.198 €, in der Folgenacht → 0 €). Zusätzlich löste die Notbremse in jeder Folgenacht erneut aus, solange der
Drawdown ≥ 25 % blieb (Alarm, `close_all`, Cooldown-Datum neu gesetzt). Live ist sie bisher nie ausgelöst worden
(0 Positionen mit `DRAWDOWN_EMERGENCY`, `drawdown_close_all_date` leer, Drawdown zuletzt ≈ −19 %); es ist daher keine
Datenreparatur nötig.

### Änderung (`scripts/signal_manager.py`)
- `_emergency_close_all`: Cash und `total_value` = Cash vorher + Rückfluss (nicht mehr = Rückfluss). Ohne offene
  Positionen kehrt die Funktion sofort zurück und ändert weder Cash noch Cooldown-Datum noch die Config.
- `open_new_positions`: bei `close_all` ohne offene Positionen kein Telegram-Alarm und kein erneutes `close_all`; es gibt
  keine neuen Entries, der Cooldown-Stand (`_is_drawdown_cooldown_active`) wird nur ins Log geschrieben. Mit offenen
  Positionen verhält sich die Notbremse wie bisher (Alarm, alle schließen).

### Verifikation
- Neu `tests/test_k1_notbremse.py` (4 Tests; vor dem Fix 3 rot): Cash wird addiert, zweiter Lauf ohne Positionen ändert
  nichts, kein Wiederholalarm, Notbremse feuert mit offenen Positionen weiterhin. Suite **138 passed** (vorher 134),
  auch nach der Übernahme in einer frischen Kopie des Live-Stands.

### Backups
`scripts/signal_manager.py.bak_ralph_K1_20260930_0817`, `tests/test_k1_notbremse.py.bak_ralph_K1_20260930_0817` (Datei neu, kein Vorgänger).

### Offen
- Nach einer Notbremse bleibt der Drawdown dauerhaft ≥ 25 % (ATH fest, nur Cash), der Agent würde nie wieder handeln.
  Wiedereinstieg nach dem Cooldown (neuer Referenzwert oder manuelle Freigabe) ist nicht definiert — Entscheidung Martin.

## 30.09.2026 (2) — Depotwert einheitlich als Cash + Marktwert (Befund N11)
<!-- n11-total-value-20260930 -->

Ralph-Loop N11 (Plan und Log: `/root/ralph/`), in der Sandbox getestet, mit Freigabe von Martin live übernommen.

### Fund (Code-Prüfung 29./30.09.)
`portfolio.total_value` hatte je nach letztem Schreiber eine andere Bedeutung: `check_drawdown()` schreibt Cash + Marktwert,
die Pfade YT-Fade-Exit, Time-Stop, regulärer Exit und Entry schrieben Cash + Σ `position_size` (Buchwert). Dashboard und
Entry-Sizing (`portfolio_value`) sahen dadurch abwechselnd zwei verschiedene Werte.

### Änderung (`scripts/signal_manager.py`)
- Neu `compute_total_value(con, cash)`: Cash + Mark-to-Market der offenen Positionen über
  `open_positions_market_value_eur` (fehlender Kurs → Einstand der Position).
- Die vier Buchwert-Schreiber rufen den Helper auf. `check_drawdown()` bleibt unverändert und rechnet gleich
  (per Test abgesichert). Der Teil-TP-Zweig schreibt weiterhin nur Cash (Thema K3).
- Kurse kommen aus dem 5-Minuten-Cache; in den Exit-Läufen ist er durch die Positionsprüfung warm, sonst gibt es einen
  Einzel-Download je Position.

### Verifikation
- Neu `tests/test_n11_total_value.py` (6 Tests; vor dem Fix rot): Long/Short-Marktwert, kein Buchwert, Fallback ohne Kurs,
  keine Positionen, gleiche Definition wie `check_drawdown`, kein Buchwert-Schreiber mehr im Quelltext.
  Suite **144 passed**, ebenso in einer frischen Kopie des Live-Stands.
- Snapshot: Depotwert 9.063,02 € → 9.048,86 € (Marktwert), Drawdown 19,14 % → 19,26 % (+0,12 Prozentpunkte).

### Backups
`scripts/signal_manager.py.bak_ralph_N11_20260930_0823`.

## 30.09.2026 (3) — Wiedereinstieg nach der Notbremse mit neuem Referenzwert (Befund K1b)
<!-- k1b-wiedereinstieg-20260930 -->

Ralph-Loop K1b, Entscheidung und Freigabe von Martin (30.09.). Baut auf K1 auf.

### Fund
Nach `close_all` besteht das Depot nur aus Cash. Das ATH (11.207,85 € vom 05.06.) bleibt fest, der Drawdown deshalb dauerhaft
≥ 25 %. Der Entry-Loop kehrt dann jede Nacht vor den Entries zurück, der Agent hätte nie wieder gehandelt; der Cooldown
(`drawdown_cooldown_days`, 7) hatte keine Wirkung.

### Änderung (`scripts/signal_manager.py`)
- Neu `_maybe_reset_drawdown_reference(con, cfg)`, aufgerufen im Entry-Loop bei `close_all` ohne offene Positionen:
  - kein Cooldown-Datum (Positionen wurden anders geschlossen): Cooldown startet jetzt;
  - Cooldown läuft: nichts, keine neuen Entries;
  - Cooldown abgelaufen: `portfolio.ath_value` und `total_value` werden auf den aktuellen Depotwert gesetzt, das alte ATH
    steht in `strategy_config.json` (`drawdown_ath_before_reset`, `drawdown_reference_reset_date`), das Cooldown-Datum wird
    gelöscht, Telegram-Meldung, der Entry-Loop läuft normal weiter (Drawdown-Matrix ab dem neuen Referenzwert).
- Nebenwirkung: Das Dashboard zeigt nach einem Reset das neue, niedrigere „Allzeithoch“.

### Verifikation
- Neu `tests/test_k1b_wiedereinstieg.py` (5 Tests; vor dem Fix 4 rot). `tests/test_k1_notbremse.py` fängt jetzt
  `save_config` ab (sonst hätte der Test die echte Config beschrieben). Suite **149 passed**, nach K3 **154 passed**.

### Backups
`scripts/signal_manager.py.bak_ralph_K1b_20260930_0838`, `tests/test_k1_notbremse.py.bak_ralph_K1b_20260930_0838`
(`tests/test_k1b_wiedereinstieg.py` neu).

## 30.09.2026 (4) — Teil-TP-Gewinne im Ledger (Befund K3)
<!-- k3-teil-tp-ledger-20260930 -->

Ralph-Loop K3, mit Freigabe von Martin live übernommen. Die Nachbuchung der Altfälle (K3b) folgt als eigener Abschnitt.

### Fund
Der Teil-TP (50 % bei `partial_atr`) buchte seinen Gewinn nur ins Cash (`cash_return`). Beim Rest-Exit stand nur der Gewinn
der restlichen Hälfte in `positions.pnl_eur`. Cash − Ledger = +380,55 € (21 Trades mit Teil-TP, 4 davon standen vermutlich zu
Unrecht als Verlust). Win-Rate (40 %) und Gesamt-P&L (−1.317,53 €) waren zu pessimistisch.

### Änderung (`scripts/signal_manager.py`)
- `init_db`: zwei neue Spalten `positions.partial_pnl_eur` und `positions.partial_size_eur` (additive Migration, DEFAULT 0;
  wird beim nächsten Lauf eines Signal-Manager-Modus angelegt).
- Teil-TP-Zweig merkt sich Gewinn und verkauften Anteil an der Position.
- Neu `_ledger_with_partial(...)`; Time-Stop und regulärer Exit buchen den Gesamt-P&L (Teil-TP + Rest) in `pnl_eur` und
  `pnl_pct` (Anteil an Gesamtgröße) und nutzen ihn für Gewinner-Zählung und Meldung. Das Cash wird unverändert nur mit dem
  Rest gebucht (der Teil-TP-Anteil kam schon zurück). Trades ohne Teil-TP: unverändert. YT-Fade kennt keinen Teil-TP.
- Nicht angefasst: Teil-TP läuft weiter ohne Slippage und Kommission (Thema N12).

### Verifikation
- Neu `tests/test_k3_teil_tp.py` (5 Tests; vor dem Fix 4 rot): Teil-TP wird gemerkt, Ledger = Teil-TP + Rest, Invariante
  Δcash = Ledger (auf 2 Cent), Gewinn-Zählung bei Teilgewinn > Restverlust (+20 € − 6,50 € = +13,50 € zählt als Gewinn),
  Time-Stop nach Teil-TP, Trade ohne Teil-TP unverändert. Suite **154 passed**, ebenso in frischer Kopie des Live-Stands.

### Backups
`scripts/signal_manager.py.bak_ralph_K3_20260930_0839` (`tests/test_k3_teil_tp.py` neu).

### Offen
- Altfälle: K3b (nächster Abschnitt). Bis dahin fehlen im Ledger 380,55 €.

## 30.09.2026 (5) — Teil-TP-Gewinne der Alt-Trades nachgebucht (Befund K3b, Datenkorrektur)
<!-- k3b-nachbuchung-20260930 -->

Einmalige Datenkorrektur zu K3, Variante B mit Freigabe von Martin. Skript `/root/ralph/checks/k3_backfill.py`
(Trockenlauf und `--apply`, Test `test_k3_backfill.py`, 7 Tests).

### Vorgehen
Der Ausführungskurs der 21 Alt-Teil-TPs ist nirgends gespeichert; bekannt ist nur die Summe: Cash − (Startkapital −
Σ offene Positionsgrößen + Σ `pnl_eur` geschlossen) = **380,55 €**. Diese Summe wurde im Verhältnis
`position_size × atr_at_entry / entry_price` auf die 21 geschlossenen Trades mit Teil-TP verteilt (Summe exakt auf den
Cent, **Einzelwerte sind Schätzungen**). Je Trade: `partial_pnl_eur` = Anteil, `partial_size_eur` = Positionsgröße
(Annahme 50/50), `pnl_eur` += Anteil, `pnl_pct` = neuer P&L / (2 × Größe).

### Ergebnis (live, 08:41)
- Cash − Ledger: +380,55 € → **0,00 €**. Gesamt-P&L: −1.317,53 € → **−936,98 €**.
- Gewinner: 39 → **40 von 98** geschlossenen Trades (Win-Rate 40,8 %). Nur VOD wechselt von Verlust auf Gewinn
  (nicht vier wie zuvor vermutet). FRA.DE, AAPL, CFR.SW bleiben Verluste (−2,89 / −1,37 / −2,15 €).
- Zählerstände `total_trades`/`winning_trades` in `strategy_config.json` sind inkrementell und wurden nicht angepasst
  (Reports lesen Win-Rate aus der DB).
- Auswertungen, die auf `pnl_eur` der Alt-Trades aufsetzen (Quellen-Lifecycle, Backtests), sehen jetzt die höheren Werte;
  die Aufteilung auf einzelne Trades bleibt eine Näherung.

### Backups und Nachweis
`/root/ralph/backups/trading.db.bak-20260930-084126-k3b` (komplette DB vor der Änderung),
`/root/ralph/backups/k3b_before_after-20260930-084126.csv` (alt/neu je Trade). `PRAGMA integrity_check`: ok.
Ein zweiter Lauf des Skripts schreibt nichts (Ziel 0 € liegt außerhalb der Plausibilitätsgrenze, keine Kandidaten).

## 30.09.2026 (6) — Entry-Kommission und Teil-TP-Kosten werden verbucht (Befund N12)
<!-- n12-kosten-20260930 -->

Ralph-Loop N12, mit Freigabe von Martin live übernommen (08:50). Gilt ab Deploy, geschlossene Trades werden nicht rückwirkend geändert.

### Fund (Code-Prüfung 29./30.09.)
- Die Entry-Kommission (1 €) senkte beim Kauf nur die Stückzahl (`position_size − COMMISSION_EUR`), wurde aber nirgends von
  Cash oder Ledger abgezogen: beim Exit kam `position_size` voll zurück, der P&L enthielt nur die Exit-Kommission.
- Der Teil-TP rechnete den Gewinn roh (`pnl_pct × Anteil`), ohne Exit-Slippage und ohne Kommission.
- Größenordnung: rund 1 € pro Trade beziehungsweise 1 € plus Slippage pro Teil-TP.

### Änderung (`scripts/signal_manager.py`)
- Beim Schließen wird die Entry-Kommission einmal vom Rest-P&L abgezogen (YT-Fade, Time-Stop, regulärer Exit); Cash und
  Ledger bleiben identisch (Invariante Δcash = Ledger). Notbremse: `−2 × COMMISSION_EUR` je Position (Exit + Entry).
- Teil-TP: `realized_pnl_from_effective_entry` auf den verkauften Anteil (Exit-Slippage + Kommission wie beim Voll-Exit).
  Ein Trade mit Teil-TP trägt damit drei Kommissionen (Entry, Teil-TP, Rest-Exit).
- Die drei offenen Positionen (QLYS, P, EXEL) bekommen den Abzug beim Schließen (ihre Stückzahl war schon reduziert).
- Nicht angefasst: `active_exit_check.py` (läuft nicht), Anzeige des laufenden unrealisierten P&L bei offenen Positionen.

### Verifikation
- Neu `tests/test_n12_kosten.py` (3 Tests, vor dem Fix rot): Voll-Exit ohne Teil-TP, Teil-TP mit Kosten, drei Kommissionen
  mit Teil-TP und Cash = Ledger. Angepasst: `tests/test_k1_notbremse.py`, `tests/test_k3_teil_tp.py` (erwartete Beträge).
  Suite **157 passed** in der Sandbox, **171 passed** (mit K2) im Live-Stand.

### Backups
`scripts/signal_manager.py.bak_ralph_N12_20260930_0850`, `tests/test_k1_notbremse.py.bak_ralph_N12_20260930_0850`,
`tests/test_k3_teil_tp.py.bak_ralph_N12_20260930_0850` (`tests/test_n12_kosten.py` neu).

## 30.09.2026 (7) — Dashboard: Anmeldung per Cookie statt Token in den Seiten, Whitelist, Eingabeprüfung (Befund K2, Code-Teil)
<!-- k2-dashboard-20260930 -->

Ralph-Loop K2, mit Freigabe von Martin live übernommen (08:50), Dienst `trading-dashboard` neu gestartet. Der Betriebsteil
(Token rotieren, Firewall oder Bindung an 127.0.0.1) liegt bei Martin und ist noch offen.

### Fund (Code-Prüfung 29./30.09.)
`dashboard.py` bindet auf `0.0.0.0:8081` (ohne Firewall) und bettete das `DASHBOARD_TOKEN` als verstecktes Feld in jedes
POST-Formular jeder GET-Seite ein (252 Felder), für jeden lesbar, der die Seite abruft. Die POST-Routen ändern
`config/sources.json` und über `/thematic/config/save` beliebige LLM-Modellnamen (`get_model()` speist Committee, Devil's
Advocate, Thesis-Monitor und Extraktor-Analyst, also ein Kostenpfad). Zusätzlich speicherte der Thematic-Speicherpfad
Schwellwerte unter falschem Schlüssel (`key[4:]` statt `key[7:]`, „esh_…“).

### Änderung (`scripts/dashboard.py`)
- Kein Token mehr in Seiten. Neu `GET /login` (Formular) und `POST /login`: bei richtigem Token setzt der Server ein
  Cookie `dash_auth` (HttpOnly, SameSite=Strict, 30 Tage) mit einem aus dem Token abgeleiteten HMAC-Wert (nicht das Token);
  falsches Token bremst 1 s. Ohne Anmeldung zeigt das Dashboard einen Hinweis-Balken mit Link.
- POSTs verlangen Cookie oder Header `X-Dashboard-Token` (für Skripte, konstante Vergleichszeit) und einen zum Host passenden
  Origin-Header (falls gesetzt). Das alte Formfeld `_token` wird nicht mehr akzeptiert.
- Eingaben: LLM-Modellnamen nur aus den in `thematic_config.json` bereits verwendeten Modellen plus optionaler Liste
  `allowed_llm_models`; unbekannte Rollen und Schwellwerte werden abgelehnt (HTTP 400). Quellen: nur http/https-URLs,
  Gewicht 0–5, Handle/Name/Kategorie/Sprache per Muster, Index numerisch.
- Fix: Schwellwerte werden unter dem echten Namen gespeichert (`key[7:]`).

### Verifikation
- Neu `tests/test_k2_dashboard.py` (14 Tests gegen einen lokal gestarteten Handler, alle Schreibzugriffe abgefangen; 12
  davon rot auf dem alten Code): Token nicht in den Seiten, POST ohne Auth 403, Header-Token, Login/Cookie, falscher
  Token, fremder Origin, Modell-Whitelist, Rollen, Schwellwerte, Quellen-Validierung. Suite **168 passed** (Sandbox).
- Live nach dem Neustart: `GET /` 200 ohne Token und ohne `_token`-Felder, `GET /login` 200, POST ohne Anmeldung und mit
  dem alten `_token`-Feld je 403.

### Zu wissen
- Änderungen im Dashboard (Quellen, Thematic-Config) erfordern jetzt einmal Anmeldung unter `/login` (Token aus
  `override.conf`). Das Token geht dabei weiter unverschlüsselt über HTTP (Firewall/Tunnel offen, siehe K2m).
- Neue LLM-Modelle: in `thematic/config/thematic_config.json` unter `allowed_llm_models` eintragen.

### Backups
`scripts/dashboard.py.bak_ralph_K2_20260930_0850` (`tests/test_k2_dashboard.py` neu).

## 30.09.2026 (8) — Social Scanner, Quellen-Gewichte und Extraktor repariert (Befunde K5, K6, M16, M9, M13, M14, N5, N6)
<!-- ss-welle2-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/SS`), mit Freigabe von Martin live übernommen (09:02). Suite 219 passed (vorher 171).

### Social Scanner (`scripts/social_scanner.py`)
- **K5:** `parse_tweet_date` liest `created_at` im twitterapi.io-Format (`Tue Dec 10 07:00:30 +0000 2024`) mit Jahr, in UTC,
  ohne Locale; unlesbares Datum → jetzt (nie 1900). Vorher hatten 4.748 von 4.751 Tweets `published_at` = 1900, das
  2-Tage-Fenster nahm keinen auf. Die Altzeilen wurden nicht angefasst.
- **K6:** `extract_companies` gibt immer ein Dict zurück (`[]`, Liste von Firmenobjekten und ```json-Umrandung werden
  verstanden); Fehler tragen `error=True`, der Artikel wird dann NICHT als erledigt gespeichert und im nächsten Lauf erneut
  versucht. Jeder Artikel/Tweet läuft in eigenem try (vorher beendete ein leeres Ergebnis den ganzen Feed).
- **M16:** RSS-Feeds kommen über `requests.get(timeout=20)`, feedparser parst nur den Inhalt (vorher ohne Timeout).

### Quellen-Gewichte (`scripts/watchlist_manager.py`, M9)
`get_channel_weights` und `get_channel_calibration` liefern Schlüssel in allen Schreibweisen (Original, lower, `rss:`+lower);
exakte Namen haben Vorrang. Mentions ohne Gewicht (14 Tage): 15,8 % → 2,9 % (Rest: `techaktien`, nicht in der Registry).
Dadurch wirken Probation (0,5), Lifecycle-Gewichte und Kalibrierung jetzt auch für RSS- und Mixed-Case-Quellen.

### Extraktor (`scripts/signal_extractor.py`)
- **M13:** `_try_parse` rettet bei abgeschnittenem JSON nur vollständige Firmenobjekte (nie ein Einzelobjekt als Ergebnis);
  `merge_scout_results` und `call_analyst` akzeptieren Listen-Antworten (vorher AttributeError → Video error → failed).
- **M14:** `_rolling_filter` vergleicht echte Daten (`YYYY-MM-DD` und `YYYYMMDD`) und normiert `source.date`. Echte
  `trading_signals.json`: 867 → 288 Einträge, kompakte Daten 579 → 0, Nennungen 8.222 → 1.630 (der erste Lauf danach
  verkleinert die Datei entsprechend; das Mention-Churn von ~3.700 Einträgen pro Nacht entfällt).
- **N5:** Ergebnis-JSON wird atomar (tmp + fsync + `os.replace`) und pro Video VOR dem Status `done` geschrieben; doppelte
  Einträge (Abbruch zwischen Write und Status) werden über die `video_id` bereinigt.
- **N6:** kein redundanter letzter Chunk mehr (15.500 Zeichen → 1 Chunk); `_scout_fallback` prüft das Sentiment. Die
  Prompt-Regel „Namen unter 4 Zeichen nicht aufnehmen“ bleibt unangetastet (würde AMD/SAP/BMW verwerfen).

### Verifikation
`tests/test_social_scanner.py` (14, alle vorher rot), `tests/test_m9_gewichte.py` (6), `tests/test_extractor_befunde.py`
(28, 21 vorher rot). feedparser 6.0.12 des Cron-Interpreters (`/usr/bin/python3`) parst Bytes; das Projekt-venv hat kein
feedparser, der Test stubbt es.

### Backups
`scripts/{social_scanner,watchlist_manager,signal_extractor}.py.bak_ralph_SS_20260930_0902`.

## 30.09.2026 (9) — Watchlist-Status, Dedup, Alias-Prüfung, PEAD und Alias-Bereinigung (Befunde K4, M11, M12, M10, M15)
<!-- w3-watchlist-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W3`), mit Freigabe von Martin live übernommen (09:17). Suite 247 passed (vorher 219).
N10 (Sektor-Sperrliste) bewusst zurückgestellt (siehe Offen).

### K4 — `bought` ist kein Endstatus mehr (`scripts/watchlist_manager.py`)
Vorher blieb ein Titel nach dem Kauf für immer `bought` (91 Titel ohne offene Position, 11 mit frischen Mentions, u. a.
AMD, MSFT, INGA.AS, LHA.DE). Neu `reactivate_closed_bought()`: `bought` → `watching`, wenn keine Position (Ticker oder Name)
mehr offen ist und der letzte Exit länger als 24 h her ist. Läuft in echten Läufen (nicht im Dry-Run) VOR Stale-Drop und
Mention-Update, damit die Conviction im selben Lauf neu berechnet wird. Snapshot: 91 von 94 werden reaktiviert; nur die 12
mit `last_seen` innerhalb 14 Tagen bleiben, der Rest fällt sofort wieder durch den Stale-Drop. Entscheidung Martin: Wiedereinstieg
erlaubt (Empfehlung übernommen).

### M11 — kompakte Datumswerte (`scripts/watchlist_manager.py`)
Neu `normalize_compact_dates()`: `YYYYMMDD` → `YYYY-MM-DD` in `first_seen`/`last_seen` (14 Zeilen, 12 davon `watching`, nie gedroppt, weil
der String-Vergleich `'20260621' < '2026-09-01'` falsch ausfällt). Der Fehler lag im Stale-Drop des `watchlist_manager`, nicht in `watchlist_dedup`.

### M12 — Dedup (`scripts/watchlist_dedup.py`)
`merge_group(..., preferred_ticker)`: der ermittelte Ticker mit der besten Börsen-Priorität gewinnt (vorher der erste der Liste).
Duplikate werden ZUERST gedroppt (die gedroppte Zeile gibt den Ziel-Ticker frei, Vermerk in `notes`), danach wird der kanonische
Eintrag aktualisiert. Das behebt die UNIQUE(ticker)-Verletzung (Abbrüche 12./13./14./17.08.). Gemischte Datumsformate werden beim
Zusammenführen normalisiert.

### M10 — Alias-Plausibilität (`scripts/company_validator.py`)
`_name_plausible()`: unter Ähnlichkeit 0,5 muss ein aussagekräftiges Namenswort gemeinsam sein (Präfix ab 4 Zeichen genügt,
Füllwörter wie `Ltd`/`Inc`/`Co` zählen nicht); ist der Name das Tickersymbol selbst, gilt er als plausibel. Die Grundschwellen
(0,6 / 0,4 / 0,25) bleiben. Nissan, Capcom, Champions Oncology werden abgelehnt.

### M15 — PEAD (`scripts/pead_signal.py`)
NaN/fehlende EPS-Werte sind kein MISS mehr (`_surprise_pct` und Schleife prüfen `isfinite`); Cache-Einträge mit NaN werden neu
berechnet. Vorher: 4 von 13 Boosts im Cache waren NaN-MISS mit Short-Boost +0,05 (u. a. MU am Meldetag).

### Datenschritt: Alt-Aliase bereinigt (09:18)
`/root/ralph/checks/alias_cleanup.py`: 26 falsche Aliase aus `company_aliases` gelöscht (ZIM 11, MU 5, CCL 3, GHXIU 2, BUR, TRIN,
QBTS, NXH, VRT je 1; z. B. Nissan/Capcom/Aeon → ZIM, Champions Oncology → QBTS). 3.181 → 3.155 Aliase. Von Hand als gültig
belassen: moodys, schlumberger, general electric, e.l.f., pg&e, citi, f5 networks, beidou (Schreibweisen derselben Firma).
Backup `/root/ralph/backups/trading.db.bak-20260930-091832-alias-cleanup`, Audit `/root/ralph/backups/alias_cleanup-20260930-091832.csv`.
`PRAGMA integrity_check`: ok. Mentions dieser Namen werden nicht mehr auf die falschen Ticker aggregiert.

### Verifikation
`tests/test_welle3.py` (28 Tests, 23 vorher rot): K4-Fälle (offene Position, Cooldown, danach, ohne Position, Name-Match,
Snapshot), M11 (Normalisierung + Stale-Abfrage), M12 (bester Ticker, Datum, bought-Vorrang), M10 (Negativ- und Positivfälle),
M15 (NaN, Beat/Miss, Cache). Live-Suite 247 passed.

### Backups
`scripts/{watchlist_manager,watchlist_dedup,company_validator,pead_signal}.py.bak_ralph_W3_20260930_0917`.

### Offen
- **N10:** Der Zustand der Sektor-Sperrliste liegt in `strategy_config.json` (Signal Manager), der `watchlist_manager` verschiebt
  ihn nachts in die Tabelle `sector_blacklist`. Sauber lösen heißt, den Signal Manager auf die DB umzustellen (eigene Entscheidung).

## 30.09.2026 (10) — Gates repariert: VIX-Halbierung, SHORT-Thesis, Overnight-Gap, Conviction beim Entry (Befunde M1, M3, M2, M4)
<!-- w4-gates-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W4`), mit Freigabe von Martin live übernommen (09:26). Alle Änderungen in `scripts/signal_manager.py`.
Suite 273 passed (vorher 247). Entscheidung Martin: Gap-Schwelle 0,8 ATR.

### M1 — VIX-Halbierung war nie aktiv
Die Abfrage nutzte `macro_data.indicator_id` (Spalte existiert nicht) und schluckte den Fehler. Neu `get_current_vix()` /
`vix_size_factor()`: VIX aus `regime_history` (täglich), sonst `macro_data.indicator='VIXCLS'` (FRED); Fehler werden geloggt.
Bei VIX > 30 (strikt) halbiert sich die Positionsgröße (Bremse „VIX“ in `combine_size_brakes`). Aktueller VIX 16,0, Faktor 1,0.

### M3 — SHORT-Thesis Kriterien 2 und 3
Kriterium 2 (Bewertung) nutzt die echten Spalten `pe_ttm`, `pe_sector_median`, `date` von `fundamentals_snapshot`; Snapshots älter als
30 Tage (`FUNDAMENTALS_MAX_AGE_DAYS`) setzen es sichtbar aus (Logzeile). Kriterium 3 (Analysten-Empfehlung) hat keine Datenquelle
(die Tabelle enthält nur `analyst_count`); es bleibt ausgesetzt, statt still per Exception auf 0 zu fallen. Schwelle „2 von 4“
unverändert. `fundamentals_snapshot` wird seit 13.07. nicht mehr befüllt (thematic läuft ohne Cron), beide Kriterien bleiben
daher praktisch aus, bis die Quelle wieder läuft.

### M2 — Overnight-Gap
Neu `get_overnight_gap_inputs()`: |Open der letzten Kerze − Close der Vorkerze| statt Close[-1] gegen Close[-2]. Schwelle
`GAP_ATR_THRESHOLD = 0,8` ATR (vorher 0,6). Messung an 20 Titeln / 9.441 Ticker-Tagen: alte Definition blockte 36,3 % der Tage,
neue Definition bei 0,6 ATR 15,5 %, bei 0,8 ATR 8,9 % (Ziel < 10 %), bei 1,0 ATR 5,2 %.

### M4 — Conviction beim Entry, Segment-Gate nur Hinweis
`entry_conviction_score` und `entry_conviction_tier` (HIGH ≥ 0,8, NORMAL ≥ 0,6, sonst LOW; `conviction_tier()` gemeinsam mit
`check_segment_performance`) werden im Positions-INSERT gespeichert; `segment_performance` (nightly_eval) füllt sich damit.
Das Segment-Gate blockt nur, wenn `cfg["segment_gate_enforce"]` ausdrücklich True ist (Voreinstellung: nur Hinweis), weil die
Conviction laut Probe vom 25.09. keine Vorhersagekraft hat.

### Verifikation
`tests/test_welle4.py` (26 Tests, 24 vorher rot): VIX-Faktor (35/16/30/Fallback/beides fehlt), Quelle ohne `WHERE indicator_id`,
Log bei Abfragefehler, SHORT-Thesis (frisch/stale/kein Aufschlag/Tabelle fehlt), Gap (Momentum-Tag nicht, echte Lücke ja,
Schwelle 0,8, keine Daten/NaN), Tier-Schwellen, Struktur des Positions-INSERT (Spalten = Platzhalter = Werte), Gate-Schalter.

### Backups
`scripts/signal_manager.py.bak_ralph_W4_20260930_0926` (`tests/test_welle4.py` neu).

## 30.09.2026 (11) — Auswertung und Kennzahlen: nightly_eval, Benchmark, Quellen-Lifecycle, Replay/Time-Stop-Schalter, adapt_strategy (Befunde M6, M7, M8, M5, N9, N4)
<!-- w5-auswertung-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W5`), mit Freigabe von Martin live übernommen (09:36). Suite 295 passed (vorher 273).

### M6 — `scripts/nightly_eval.py`
Neu `store_eval_metrics()`: `sortino_30d`, `calmar_30d`, `max_drawdown_30d`, `avg_r_multiple` und `exposure_long/short/net_pct` werden
mitgespeichert (vorher berechnet, aber nie im INSERT; das Dashboard zeigte Max-DD 0 %). Es sind 30-Tage-Werte aus den geschlossenen
Trades, nicht der Drawdown vom Allzeithoch. Das Top-Band (Top 3/5/10 nach Conviction) zählt jetzt `watching` UND `bought`; vorher fielen
gekaufte Titel per Konstruktion heraus (`gekauft` ~0).

### M7 — `scripts/fundamental_data.py`
`portfolio_start_date()` (frühester Positions-Entry, 25.04.): SPY und DAX starten am Depotstart statt am 1. Januar; der Alpha
vergleicht damit dasselbe Zeitfenster. Spalten `*_ytd` heißen unverändert, bedeuten aber „seit Depotstart“. Die drei Alt-Zeilen mit
`portfolio_value` 263,34 (Mai) bleiben unangetastet. Regime-Ausgabe: „Übergang Folgetag“ statt „Nächste Woche“ (N4).

### M8 — `scripts/source_lifecycle.py`
Neue Spalten `source_registry.trades_90d` und `avg_pnl_pct` (additive Migration). `suspend_avg_pnl` (−2,0) ist eine Prozent-Schwelle und wird
jetzt gegen `avg_pnl_pct` verglichen (vorher gegen den Euro-Durchschnitt). `win_rate_90d` zählt erst ab `min_trades_for_eval` (3) Trades im
90-Tage-Fenster, ein leeres Fenster bestraft oder entfernt keine Quelle mehr. Ausgabe der Top-Quellen mit €-Einheit. Snapshot: keine
Statusänderung; Gewichte 0,3 bleiben bei screener, tipp checker, beating beta, der aktionaer.

### Datenschritt: Gewichte zurückgesetzt (09:37)
`grey x capital` (1 Trade im Fenster, avg −0,8 %) und `ohne aktien wird schwer` (WR 37,5 %, avg −0,5 %) von 0,3 auf 1,0 zurückgesetzt, weil die
alte Penalisierung nach der korrigierten Regel nicht mehr zutrifft (Vermerk in `rejection_reason`). Backup
`/root/ralph/backups/trading.db.bak-20260930-093653-source-weights`, Integritätscheck ok.

### M5 und N9 — Schalter, Voreinstellung unverändert
- `exit_rules.py`: `LIVE_STOP_SLIPPAGE_ATR = 0.35` (gemessen an 64 SL-Trades), `stop_fill_price()`, `replay_exit_path(stop_slippage_atr=0.0,
  protect_time_stop=True)`; `crabel_shadow_eval.simulate_forward(stop_slippage_atr=0.0)`. Nichts davon ist aktiv, damit die Vorab-Kriterien der
  Shadow-Selection (seit 28.09.) nicht verschoben werden. Nicht umgesetzt: Donchian/5 Tage statt Chandelier/7 Tage in `simulate_forward`.
- `signal_manager.py` (Live-Time-Stop): `cfg["time_stop_protected_fill"]` (Voreinstellung True = Fill nicht schlechter als der Anfangs-Stop);
  False bucht zum tatsächlichen Kurs. In den 13 bisherigen Time-Stops nie relevant.

### N4 — `scripts/signal_manager.py` (`adapt_strategy`)
Die Meldung nennt die tatsächliche Richtung („TP erhöht/gesenkt auf … (Obergrenze 3.5)“, „SL enger/weiter …“) und schweigt bei unverändertem Wert.
Vorher hieß es „TP erhöht“, obwohl die Obergrenze 3.5 den Wert senkte.

### Verifikation
`tests/test_m6_eval.py` (3), `tests/test_m7_benchmark.py` (2), `tests/test_m8_lifecycle.py` (5), `tests/test_w5_exits.py` (12). Live-Suite 295 passed.

### Backups
`{scripts/nightly_eval,scripts/fundamental_data,scripts/source_lifecycle,scripts/crabel_shadow_eval,scripts/signal_manager}.py` und `exit_rules.py` je als
`.bak_ralph_W5_20260930_0936`.

## 30.09.2026 (12) — Externe Datenquellen: Tavily, Polymarket, thesis_monitor, factor_ranker (Befunde M17, M18, M19, M20)
<!-- w6-datenquellen-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W6`), mit Freigabe von Martin live übernommen (13:03). Suite 324 passed (vorher 295).
Entscheidungen Martin: `thesis_monitor` bleibt im Cron (15:30), Tavily-Fenster 7 Tage (Breaking News 3 Tage), Alarme beobachten.

### M17 — Tavily (`thematic/lib/tavily_client.py`, `scripts/breaking_news_monitor.py`)
`days` wirkt bei Tavily nur zusammen mit `topic: "news"`; ohne topic lieferte die Suche Kursseiten ohne Datum (Probe „Qualys QLYS news“).
Neu: `search_news` sendet `topic: "news"` und `days` (Standard `NEWS_DAYS` = 7, per `TAVILY_NEWS_DAYS` änderbar); `filter_relevant()` behält nur
Treffer, in deren Titel/Text ein Namenswort (≥ 5 Zeichen) oder das Tickersymbol (≥ 3 Zeichen, ganzes Wort) vorkommt.
`fetch_ticker_news(ticker, days=None, company_name=None)` sucht mit Firmenname und filtert. `breaking_news_monitor._fetch_news` nutzt
`topic: "news"`, `BREAKING_NEWS_DAYS = 3`, 8 Ergebnisse und denselben Filter. Beide `thesis_monitor` (scripts/ und thematic/) rufen mit
`company_name` auf. **Hinweis:** Der Breaking-News-Monitor zieht bei Score ≥ 0,65 den Stop auf 0,5 × ATR enger; mit echten, relevanten
Nachrichten kann das häufiger passieren als bisher (Schwelle unverändert, beobachten).

### M19 — `scripts/thesis_monitor.py`
Der Alert „SL wurde automatisch auf 0.5×ATR enger gezogen“ war falsch (`active_exit_check` läuft nicht) und lautet jetzt „kein automatischer
Eingriff“. Neu `thesis_coverage()`: der Lauf meldet „N Positionen, M mit These“ und warnt einmal, wenn keine offene Position eine These hat (aktuell 0 von 101).

### M18 — Polymarket (`thematic/lib/polymarket_client.py`, `thematic/prediction_market_scanner.py`)
- `fetch_trending_markets` liefert zusätzlich `token_id` (CLOB-YES-Token); `fetch_market_history` nimmt die Token-ID (mit der conditionId lieferte die
  History 0 Datenpunkte). `price_days_ago()` nimmt den Preis von vor 7/30 Tagen (vorher `history[-2]`, bei stündlichen Punkten der Preis von vor einer
  Stunde); zu kurze Historie ergibt None. `enrich_with_history()` setzt `price_7d_ago`, `price_30d_ago`, `delta_7d` (None statt 0 ohne Historie).
- Scanner-Fehler nebenbei behoben: `prediction_market_scanner` las Schlüssel, die `fetch_trending_markets` nicht liefert (`probability`/`price`, `volume`,
  `price_change_7d`); alle 812 gespeicherten Märkte standen auf Preis 0,5, Volumen 0, delta 0. Neu `_normalize_market()` mit `current_yes_price` und
  `total_volume_usd`. Der Scanner hat weiterhin keinen Cron (letzter Lauf 13.07.).
- Live-Probe gegen die öffentliche API (nur lesend): 6/6 Märkte mit Token-ID, History liefert 7d-/30d-Preise.

### M20 — `thematic/factor_ranker.py` (Cron 05:10)
`_compute_momentum_score` verwirft NaN-Kerzen und gibt bei nicht endlichen Werten None zurück (der Lauf vom 23.09. hatte Momentum 0,0 für alle 398
Ticker, das Schattenbuch h1 war am 24.09. leer); `_percentile` behandelt NaN wie fehlend. Ein Lauf mit weniger als 80 % gültigen Tickern
(`factor_min_valid_share`) oder ohne Momentum-Streuung wird verworfen und NICHT gespeichert (ohne DONE-Zeile, cron_health erkennt das). Quality und
Value werden nur berechnet, wenn ihr Gewicht > 0 ist (zwei von drei Finnhub-Calls je Ticker weniger).

### Verifikation
`tests/test_m17_m19.py` (11), `tests/test_m18_polymarket.py` (10), `tests/test_m20_factor.py` (8), alle Antworten synthetisch. Live-Suite 324 passed.

### Backups
Alle sieben Skripte als `.bak_ralph_W6_20260930_1303` neben der Datei.

## 30.09.2026 (13) — Hygiene: atomare Schreibzugriffe, technical_validator abschaltbar, Währungen, Rauchtest, Berichte (Befunde N3, N1, N2, N7, N8, N21)
<!-- w7-hygiene-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W7`), mit Freigabe von Martin live übernommen (13:11), Dashboard-Dienst neu gestartet
(`GET /` 200, `/login` 200, POST ohne Anmeldung 403). Suite 539 passed (vorher 324).

### N3 — atomare Schreibzugriffe (`utils.py` und zehn Schreibstellen)
Neu `utils.atomic_write_json(path, obj, **json_kwargs)`: temporäre Datei im selben Ordner, `fsync`, `os.replace`; Rechte einer bestehenden Datei bleiben
erhalten (die `strategy_config.json` behält ihre 666), neue Dateien bekommen 0644; bei jedem Fehler bleibt die alte Datei unverändert und die Temp-Datei
wird entfernt. Umgestellt: `signal_manager.save_config`, `dashboard.save_sources`, `dashboard_thematic.save_thematic_config`, Makro-Signal (zwei Stellen in
`fundamental_data`), `strategy_optimizer` (Config zweimal, Quellen), Sektor-Migration im `watchlist_manager`, Ausgabe des `technical_validator`,
`universe_manager`. Nicht Teil davon (Entscheidung Martin offen): ob der Optimizer `exit_profile`/Time-Stop weiter selbst in die Live-Config schreiben darf;
Dateirechte 666 der `strategy_config.json` manuell auf 644.

### N1 — technical_validator (`scripts/trading_pipeline.py`, `scripts/technical_validator.py`)
Der Schritt braucht ~8 Minuten pro Nacht, schreibt nur `trading_signals_validated.json` (kein Modul liest sie, nur der Pfad wird importiert) und keine DB.
Neu `technical_validator_enabled` in `strategy_config.json`, Voreinstellung AUS: die Pipeline überspringt den Schritt mit Logzeile. LLM-Validator und Reihenfolge
der übrigen Schritte unverändert. `_strength_val` versteht strong/moderate/weak (vorher -1 für alle, der „stärkste“ Eintrag war der erste).

### N2 — Währungszuordnung (`utils.ticker_to_currency`, `price_to_eur`)
Neu: `.OL` NOK, `.WA` PLN, `.NS`/`.BO` INR, `.SZ`/`.SS` CNY, `.SR` SAR, `.MC`/`.LS`/`.IR` EUR, `.TW` TWD, `.NZ` NZD, `.TA` „ILA“ (Agorot, ÷100 auf ILS).
Ein unbekannter Suffix loggt einmal eine Warnung und fällt weiter auf USD. Bestehende Zuordnungen unverändert.

### N7 — Rauchtest (`tests/test_n7_smoke.py`)
Alle 92 Projektdateien kompilieren; die 58 Module mit `__main__`-Guard und harmlosem Modul-Level werden importiert (Module mit Modul-Level-Aufrufen werden
nicht importiert, damit der Test nichts auslöst). `feedparser` darf im venv fehlen (Skip). 161 Tests in den drei neuen Dateien.

### N8 und N21 — Berichte (nur lesend, nichts installiert oder gelöscht)
- `/root/ralph/checks/drift.md`: Der Cron-Interpreter `/usr/bin/python3` hat alle Module; dem Projekt-`venv` fehlt nur `feedparser` (betrifft nur Tests).
- `/root/ralph/checks/unused_config.md`: ohne Fundstelle im Code: 24 Schlüssel in `thematic_config.json` (davon 13 Schwellen), 4 in `news_sources.json`
  (die Datei wird nirgends referenziert), 2 in `strategy_config.json` (`operating_mode`, `sector_reentry_threshold_pnl`). Entscheidung je Schlüssel offen.

### Verifikation
`tests/test_n3_atomic.py` (15, parallele Leser sehen nie eine halbe Datei), `tests/test_n1_n2.py` (39), `tests/test_n7_smoke.py` (161 inkl. Kompilier-Tests). Live-Suite 539 passed.

### Backups
Alle zehn Skripte als `.bak_ralph_W7_20260930_1311` neben der Datei.

## 30.09.2026 (14) — thematic und Randbereiche: setup_thematic.sh gesperrt, briefing, weekly_review, Theme-Merge, Lifecycle, Screener, Kleinkram (Befunde N13–N20)
<!-- w8-thematic-20260930 -->

Ralph-Loop (Sandbox `/root/ralph/sb/W8`), mit Freigabe von Martin live übernommen (13:20). Suite 563 passed (vorher 539). Die thematische Pipeline
läuft weiterhin ohne Cron; im Betrieb wirken nur die Änderungen in `watchlist_manager` (N15), `thematic/lib/finnhub_client` und `thematic/universe_manager`.

### N20 — `thematic/setup_thematic.sh`
Ohne `FORCE_THEMATIC_SETUP=1` bricht das Skript vor dem ersten Befehl mit Exit 1 ab. Grund: es schreibt die Crontab um (`grep -v "thematic/"` entfernt
auch die aktive `factor_ranker`- und `drawdown_monitor`-Zeile), plant Jobs für fehlende Dateien und eine zweite Pipeline um 03:00 und kopiert die WAL-DB per `cp`.
Crontab nach dem Deploy unverändert (40 Zeilen, `factor_ranker`/`drawdown_monitor` vorhanden).

### N13 — `thematic/briefing.py`
`TELEGRAM_HOME_CHANNEL` war nie definiert (NameError beim Senden) und ist jetzt an `TELEGRAM_CHAT_ID` gebunden; fehlendes Token wirft beim Import keinen KeyError mehr.
Die play_type-Schlüssel heißen `direct_plays`, `picks_and_shovels`, `second_derivatives`, `losers` (vorher drei falsche, drei von vier Kategorien fehlten);
Verlierer stehen als „Verlierer (nicht kaufen)“. Die Alarm-Zähler lesen die Anzahl aus der Überschrift (`RED ALERTS (3)` → 3, vorher höchstens 1).

### N14 — `thematic/weekly_review.py`
`sqlite3.Row.get` (Row wird in dict gewandelt), `check_date` wird mitselektiert; `run_exit_quality_review` überspringt fehlende Tabellen
(`exit_quality_log`, `exit_learnings`) mit Hinweis.

### N15 — `scripts/watchlist_manager.py`
`get_thesis_conviction_boost` schließt `play_type` `losers` aus (68 von 220 Beneficiaries bekamen sonst einen positiven Boost).

### N16 — `thematic/theme_merge_engine.py`
Ein dormantes Thema, das unter demselben Namen wieder auftaucht, wird reaktiviert (vorher IntegrityError wegen `UNIQUE(name)`). Neu `apply_merge_decisions()`:
Dashboard-Entscheidungen `merged` (→ `auto_merge_theme`) und `kept_separate` (→ neues Thema) werden je einmal ausgeführt (Spalte `applied`, additive Migration),
beim ersten Pipeline-Lauf auch ältere. Dasselbe Thema wird nur einmal als `pending` in die Queue gestellt. Nicht lesbare/abweichende Embeddings werden gezählt und gemeldet.

### N17 — Lifecycle
`beneficiary_mapper.main` führt `sync_beneficiary_status` auch an Tagen ohne neue Themen aus (lag hinter einem frühen Return). `fundamental_screener` und
`timing_validator` berücksichtigen den Status `active`.

### N18 — `thematic/fundamental_screener.py`, `thematic/lib/finnhub_client.py`
`_sector_median_pe` rechnet über die Peers des Sektors (Join `companies.sector`, mindestens 5 Peers, sonst Gesamtmedian); `_fcf_yield` trennt `freeCashFlowTTM`
(Mio USD) und `fcfPerShareTTM` (je Aktie, über Marktkapitalisierung/Aktienzahl); `get_short_interest` liefert `None` statt 0,0, wenn keine Daten vorliegen (301 von 301 Zeilen standen auf 0,0).

### N19 — Kleinkram
`timing_validator`: Überkauft-Warnung auch bei EMA50-Abstand > 30 % und RSI ≤ 75. `finnhub_client`: HTTP 403 (Endpunkt im Tarif nicht freigegeben) gibt sofort
auf statt ~9 s zu warten. `embedding_client.cosine_similarity`: abweichende Dimensionen sind ein ValueError mit Klartext. `universe_manager`: Backup
`universe.json.bak-…` vor dem Überschreiben. `llm_client`: leere Antwort ist ein Fehler, abgeschnittenes JSON (`finish_reason=length` mit `json_mode`) ebenfalls,
sonst Flag `truncated`. `prompts/thesis_check_v1.md`: Beispielmärkte stehen getrennt vor den echten Daten, „letzte Tage (bis zu 7)“ statt „24H“, `pm_signal_assessment`
mit den Config-Schlüsseln `supporting|mixed|contradicting|no_data`.

### Verifikation
`tests/test_w8_thematic.py` (24 Tests, alle Datenbanken im Speicher, keine Netzaufrufe). Live-Suite 563 passed.

### Backups
Alle Dateien als `.bak_ralph_W8_20260930_1320` neben dem Original.

### Offen
- N10 (Sektor-Sperrliste), Donchian/5 Tage in `crabel_shadow_eval.simulate_forward`, K2m (Token/Zugriffsweg), Optimizer-Config-Schreiben, chmod `strategy_config.json`,
  ungenutzte Config-Schlüssel (`/root/ralph/checks/unused_config.md`).

## 30.09.2026 (15) — Restpunkte: Sektor-Sperrliste in der DB (N10), Fill-Schalter an (M5/N9), Crabel-Shadow mit Live-Exit, Optimizer nur Vorschlag, Config-Aufräumen (N21)
<!-- w9-restpunkte-20260930 -->

Ralph-Loops (Sandbox `/root/ralph/sb/W9`), auf Anweisung von Martin live übernommen. Suite 592 passed (vorher 563, dazu `tests/test_w9.py` mit 29 Tests, alle vor der Änderung rot).

### N10 — Sektor-Sperrliste (`scripts/signal_manager.py`, `scripts/watchlist_manager.py`)
Vorher gab es zwei Speicherorte: der Signal Manager schrieb die Sperre in `strategy_config.json`, der Watchlist-Manager verschob sie nachts in die DB-Tabelle
`sector_blacklist` (und las dabei den falschen Schlüssel `blocked_at` statt `blocked_since`) und leerte das JSON. Folge: die Sperre verschwand jede Nacht, der
Cooldown startete bei jedem Lauf neu, und die DB hielt einen wirkungslosen Alt-Eintrag (Industrials seit 11.07., von Dashboard und Export als „Probation-Fenster offen“ gezeigt).
Jetzt ist die DB die einzige Quelle:
- `update_sector_blacklist` und `is_sector_allowed` lesen und schreiben `sector_blacklist` (additive Spalte `reason`, Tabelle wird bei Bedarf angelegt). Alt-Einträge aus dem JSON werden einmal übernommen, das JSON wird geleert.
- Regeln unverändert: ≥ 3 geschlossene Trades in 14 Tagen mit negativer Summe → 14 Tage Cooldown; danach ein Probation-Trade mit 50 % Größe.
- Probation-Trade wird mit `mark_probation_started` vermerkt (Status `active`, Positions-ID). Solange er offen ist, sind keine weiteren Entries im Sektor erlaubt (vorher galt ein noch offener Trade als „nicht bestanden“). Nach dem Schließen: Gewinn über `sector_reentry_threshold_pnl` (Config, bisher ohne Wirkung) → Sektor frei; sonst Status `failed` und neuer Cooldown.
- `watchlist_manager.migrate_sector_blacklist_json` liest `blocked_since` und `reason` (Migration nur noch für Altbestände).
- **Wirkung ab sofort:** Consumer Cyclical (3 Trades, −46 €) und Financial Services (3 Trades, −37 €) erfüllen die Regel und sind für neue Entries gesperrt; der Alt-Eintrag Industrials wird entfernt.

### M5 / N9 — Fill-Schalter aktiv (`exit_rules.py`, Config)
`replay_fill_settings(cfg)` liefert `stop_slippage_atr` und `time_stop_protected_fill` aus der Config. Alle Replays nutzen es: `strategy_optimizer`, `backtester`, `verify_exit_profile`, `shadow_selection` (Halten-Zweig), `crabel_shadow_eval`; der Live-Time-Stop in `signal_manager` und `active_exit_check` liest `time_stop_protected_fill`.
In `strategy_config.json` gesetzt: `stop_slippage_atr = 0.35`, `time_stop_protected_fill = false` (Stichtag 30.09.2026). Die Shadow-Selection hatte zu diesem Zeitpunkt noch keine Exit-Bewertung (`pnl_live_net` bei allen 573 Einträgen leer), die Vorab-Kriterien sind damit nicht verschoben: beide Arme und alle Zeilen werden unter denselben Fills bewertet.

### Crabel-Shadow mit Live-Exit (`scripts/crabel_shadow_eval.py`)
`simulate_forward_live` rechnet über `replay_exit_path`: Donchian-Trail (mit Vorlauf vor dem Entry), Time-Stop aus `time_stop_trading_days` (5 Tage), Teil-TP, Stop-Durchrutschen. Das Anfangsrisiko kommt aus dem gespeicherten `would_sl`. Neue Spalte `blocked_entries.sim_mode` (`live_replay` oder `chandelier7`); `crabel_shadow_live_exits=false` schaltet auf die alte Chandelier/7-Tage-Simulation zurück. Die 30 bisher ausgewerteten Zeilen bleiben unverändert (`sim_mode` leer = alte Simulation).

### Optimizer schreibt nur noch Vorschläge (`scripts/strategy_optimizer.py`)
`exit_profile` und `time_stop_trading_days` werden nur mit `optimizer_apply_live = true` in die Live-Config geschrieben (neuer Schalter, in der Config `false`). Das betrifft alle drei Schreibpfade (Eval-Metrics-Leiter, Walk-Forward, Grid Search). Ohne den Schalter steht der Kandidat als „Vorschlag (nicht angewendet)“ im Bericht (`optimization_report`: `proposal_only`) und im Telegram-Text. Grund: beide Werte sind die Messgrößen von Shadow-Selection und Live-Auswertung; ein wöchentlich wechselnder Wert unter laufender Messung verschiebt die Vergleichsbasis. Quellen-Gewichte werden weiter automatisch angepasst.

### N21 — Config-Aufräumen
`sector_reentry_threshold_pnl` ist jetzt verdrahtet (N10). `operating_mode` bleibt als reine Beschriftung. In `thematic/config/thematic_config.json` liegen 23 Schlüssel ohne Fundstelle im Code (Embedding-Fallbacks, Positionslimits, Trailing-Stops, Conviction-Gewichte, PM-Volumen) jetzt unter `_not_wired` mit Hinweis; die von Code gelesenen Werte (Drawdown-Schwellen, Merge-Ähnlichkeit, Faktor-Gewichte, Embedding-Modell) bleiben an ihrem Platz.

### Verifikation
`tests/test_w9.py` (29 Tests). Sandbox-Läufe gegen die DB-Kopie: Sektorsperre (Consumer Cyclical und Financial Services gesperrt, Industrials entfernt), Crabel-Shadow mit vier künstlich gealterten Zeilen (SL-Fill mit 0,35 ATR Durchrutschen, Time-Stop nach 5 Tagen), `check_only` und Optimizer `--dry-run` ohne Fehler. Live-Suite siehe Loop-Log.

### Backups
Alle Dateien als `.bak_ralph_W9_<Zeit>` neben dem Original, `strategy_config.json` und `thematic_config.json` ebenso.

## 30.09.2026 (16) — Nachprüfung: Positionslimits im Entry-Loop (P1), ein Regime für Größe und Stop (P2), Heimatbörse vor OTC-ADR im Dedup (P3)
<!-- p123-nachpruefung-20260930 -->

Befunde aus der Nachprüfung am Nachmittag des 30.09. (nach den 15 Deploys des Tages), auf Anweisung von Martin vor dem Nachtlauf umgesetzt. Ralph-Muster, Sandbox `/root/ralph/sb/P123`. Neue Tests in `tests/test_p123.py` (18 Tests, 12 davon vor der Änderung rot), Suite 610 passed (vorher 592). P4 (News-Stop des Breaking-News-Monitors) bleibt auf Entscheidung von Martin unverändert.

### P1 — Positionslimits gelten auch innerhalb eines Laufs (`scripts/signal_manager.py`, `open_new_positions`)
Vorher prüfte der Entry-Loop die Grenzen nur, bevor er die Kandidaten lud. In der Schleife galten `cfg["max_positions"]` (8) freie Plätze statt des Limits aus der Drawdown-Matrix (aktuell 6), und die Slots je Richtung (seitwärts 6 LONG / 3 SHORT, Bear 4 / 4, Bull Drawdown-Limit / 2) wurden nie mitgezählt. Bei 3 offenen Positionen hätte ein Lauf bis zu 5 weitere eröffnen können (Test: 8 statt 6 Positionen, 4 statt 3 SHORTs, 8 statt 6 LONGs). Bisher verhinderten das nur knappe Kandidatenlisten.
- `slots_available = min(max_positions, Drawdown-Limit) − offene Positionen`.
- Der Loop zählt LONG und SHORT nach jedem Entry hoch; ist eine Richtung voll, werden ihre restlichen Kandidaten übersprungen (Hinweis im Log, kein `blocked_entries`-Eintrag, wie früher beim Abbruch), die andere Richtung kommt weiter dran.
- YT-Fade bleibt wie gehabt: eigene Slots und eigenes Budget, zählt nicht gegen die Richtungs-Slots, verbraucht aber innerhalb eines Laufs weiter einen der freien Plätze.

### P2 — Größe, Anfangs-Stop, `would_sl` und Exit-Check rechnen mit demselben Regime
Seit 06.09. nutzen das Sizing und der Exit-Check (`check_open_positions`, `active_exit_check`: `pos_regime`) das Sektor-Regime der Position. Der Anfangs-Stop beim Entry (`compute_sl_tp`) und `blocked_entries.would_sl` rechneten aber weiter mit dem globalen Regime aus `regime_history`. Wo beide abwichen, lag das Ist-Risiko neben `risk_pct_per_trade`: SHORT in einem Bear-Sektor bei seitwärts laufendem Markt rund 20 % darunter (TECH: Größe für 2,88 ATR, Stop bei 2,3 ATR), LONG bei globalem Bear rund 25 % darüber (Größe für 2,3 ATR, Stop bei 2,88 ATR).
- Neue Funktion `entry_regime(sector_regime, global_regime)`: Sektor-Regime, sonst globales Regime (dieselbe Regel wie `pos_regime` im Exit-Check).
- Sizing und `compute_sl_tp` beim Entry nutzen sie gemeinsam; `log_blocked_entry` bekommt das Sektor-Regime übergeben, damit die Shadow-Auswertung denselben Stop simuliert wie live.
- Bei gleichem globalen und Sektor-Regime ändert sich nichts. Für LONGs sind Bull und Seitwärts in der Matrix identisch, der Unterschied betrifft LONGs nur bei globalem Bear.

### P3 — Dedup bevorzugt die Heimatbörse vor OTC-ADRs (`scripts/watchlist_dedup.py`, `_ticker_priority`)
Jedes Kürzel mit bis zu 5 Buchstaben galt als US-Primärlisting (Priorität 0). Die vorgesehene ADR-Stufe prüfte die Börsen-Endung `.Y` und griff nie. Seit M12 (heute Vormittag) wirkt die Priorität tatsächlich: im Sandbox-Nachtlauf wurde aus Lufthansa `LHA.DE` das OTC-ADR `DLAKY` (2,2 statt 25,5 Mio. € Tagesumsatz, USD, US-Handelszeiten).
- 5 Buchstaben mit Endung Y (ADR) oder F (Foreign Ordinary), z. B. DLAKY, BAYRY, NSRGF → Priorität 5, hinter jeder echten Börsennotiz (EU, London, Nebenbörsen, Asien); strukturierte Produkte → 6.
- Unverändert: US-Kürzel bis 4 Buchstaben und 5-Buchstaben-Kürzel ohne Y/F-Endung (GOOGL) bleiben 0; `ING` (NYSE-ADR) gewinnt weiter gegen `INGA.AS`.
- Sandbox-Nachtlauf mit Patch: `LHA.DE` bleibt, `DLAKY` wird gedroppt.

### Verifikation
`tests/test_p123.py`: drei Loop-Szenarien für P1 (Drawdown-Limit, SHORT-Slots, volle LONG-Seite blockiert die SHORTs nicht), Ist-Risiko = Zielrisiko und Stop-Abstand = Matrix-Zelle des Sektor-Regimes für P2 (je SHORT und LONG), `would_sl` in `blocked_entries`, Prioritäten und Dedup-Merge für P3. Sandbox-Lauf der Nachtkette (Watchlist-Manager, Dedup, Signal Manager `full` und `check_only`) gegen eine frische DB-Kopie ohne Fehler.

### Backups
`scripts/signal_manager.py` und `scripts/watchlist_dedup.py` als `.bak_ralph_P123_<Zeit>` neben dem Original.

## 30.09.2026 (17) — Nachprüfung: LLM-Validator wirksam (P5), Committee ohne Token-Abbrüche (P6), ehrliche Kennzahlen (P7), Sektor-Probation erreichbar (P8), Quellen-Bewertung im 90-Tage-Fenster (P9)
<!-- p59-nachpruefung-20260930 -->

Befunde P5–P9 aus der Nachprüfung vom 30.09. nachmittags, auf Anweisung von Martin umgesetzt. Ralph-Muster, Sandbox `/root/ralph/sb/P59`. Neue Tests in `tests/test_p5_p9.py` (17 Tests, 15 davon vor der Änderung rot; 2 Schutztests für bleibendes Verhalten), ein Welle-9-Test an P8 angepasst. Suite 627 passed (vorher 610).

### P5 — LLM-Validator bekommt etwas zu bewerten (`scripts/llm_validator.py`, neu gefasst)
In den ersten beiden Läufen (29./30.09.) kamen 19 von 19 Kandidaten als UNCERTAIN zurück, ohne Fehler. Ursache waren die Eingaben: 6 von 8 Kandidaten am 30.09. waren Monate alt (`last_seen` im Kompaktformat galt beim String-Vergleich als frisch) und hatten keine gespeicherten Begründungen mehr; der Validator suchte Begründungen nur unter dem exakten Watchlist-Namen, die Mentions stehen aber unter Varianten (`AMD`, `Deutsche Lufthansa`); die frischen Kandidaten hatten nur eine Screener-Zeile („Tech LONG conf=0.80 …“), also keine Meinung.
- Nur Kandidaten mit Mention in den letzten 14 Tagen (Datumsvergleich formatunabhängig).
- `collect_reasons`: Begründungen der letzten 30 Tage über Watchlist-Name, Tickersymbol, `company_aliases` und den Namens-Key aus `watchlist_dedup`.
- Kandidaten ohne Meinungs-Begründung (nur `screener`/`screener_nasdaq`) werden ohne LLM-Call übersprungen (`llm_verdict = 'SKIPPED (keine Meinungs-Begründung)'`, Conviction unverändert).
- Prompt mit Kanal je Aussage, Technik (Richtung, Score) und Entscheidungsregeln; UNCERTAIN nur bei ausgeglichenem Für und Wider oder unbekanntem Unternehmen, beiläufige Erwähnungen ohne Bewertung gelten als nicht gedeckt. Zählzeile am Ende.
- Probe mit dem echten Modell auf dem Kandidatenstand der kommenden Nacht: alter Code 10 × UNCERTAIN; neuer Code 2 CONFIRMED (Amazon, Alphabet), 1 CONTRADICTED (Intel, überwiegend beiläufige Erwähnungen), 4 UNCERTAIN mit Begründung, 3 übersprungen (nur Screener).
- Nebenwirkung: CONTRADICTED senkt die Conviction um 0,15; Intel fiel in der Probe auf 0,60 und damit unter `min_conviction` (0,65).

### P6 — Committee ohne Reasoning-Abbrüche (`thematic/lib/llm_client.py`, `roles/committee.py`)
8 von 26 Committee-Prüfungen endeten als ERROR_FAIL_OPEN. Die Bull-Rolle (`deepseek/deepseek-v4-pro`) lief mit Reasoning ins Limit (leere oder abgeschnittene Antwort bei genau 1.600 Output-Tokens, z. B. WU, MEDP), die Risk-Rolle lieferte bei EXEL nur 12 Zeichen.
- `llm_client.call_llm(..., reasoning=None)`: neuer optionaler Parameter, wird als `reasoning` an OpenRouter durchgereicht (Standard unverändert: nicht gesetzt).
- Committee-Rollen mit `reasoning={"enabled": false}`, Token-Limits Bull 2.500, Bear/Risk 1.600, ein Wiederholversuch je Rolle bei Fehler oder Parse-Fehler (Budget wird je Versuch gebucht).
- Probe mit echten Modellen (AMD, MEDP, WU, EXEL): 4 von 4 Prüfungen vollständig (2 APPROVE, 2 REDUCE), 500–630 Output-Tokens je Prüfung. Das Committee bleibt im Schattenmodus.

### P7 — Kennzahlen, die messen, was draufsteht (`scripts/nightly_eval.py`, `scripts/dashboard.py`, `scripts/signal_manager.py`)
- **R-Multiple:** war `pnl_eur / position_size`, also die Rendite je Position (bei 2,3 ATR Stop etwa ein Zehntel des R-Werts). Jetzt Ergebnis ÷ Anfangsrisiko in EUR, mit voller Positionsgröße inkl. Teil-TP. Dafür speichert der Signal Manager beim Entry `positions.initial_stop_loss` (neue Spalte, Migration in `init_db`; `stop_loss` wird später nachgezogen). Ältere Trades haben keinen Anfangs-Stop, bis zum ersten geschlossenen neuen Trade steht „–“.
- **Neu:** `avg_return_pct` (Ø Rendite je Trade in %, das bisher als R angezeigte Maß) und `dd_from_ath_pct` (Drawdown vom Allzeithoch aus `portfolio`, wie die Drawdown-Matrix), beide in `eval_metrics`.
- **Sortino:** je Trade, ohne √252 (das ist die Annualisierung für Tagesrenditen; die Werte waren etwa 16-fach überzeichnet).
- **Max DD 30d** heißt jetzt „realisiert“ (nur geschlossene Trades) und steht neben dem Drawdown vom ATH (Sandbox 30.09.: 2,3 % gegen 19,1 %).
- **Top-Band:** ohne geschlossenen Trade keine Win-Rate („–“ statt „0 %“), offene Positionen werden ausgewiesen.
- **Benchmark:** Beschriftung „seit Depotstart“ statt „YTD“ (Bericht, Telegram, Dashboard), passend zu M7.
- Fehlende Werte werden als „–“ angezeigt (vorher hätte ein fehlender R-Wert die Wochen-Telegram-Zeile mit einem Formatfehler abgebrochen).

### P8 — Sektor-Probation wird erreicht (`scripts/signal_manager.py`, `update_sector_blacklist`)
Nach dem Cooldown löschte `update_sector_blacklist` die Sperre, sobald das 14-Tage-Fenster keine 3 Verlusttrades mehr zeigte; im gesperrten Sektor entstehen keine neuen Trades, das Fenster war also fast immer leer. Folge: volle Freigabe statt des dokumentierten Probation-Trades mit 50 %. Jetzt bleibt die Zeile stehen, `is_sector_allowed` bietet nach dem Cooldown einen Probation-Trade an; erst ein Gewinn über `sector_reentry_threshold_pnl` gibt frei, ein Verlust startet den Cooldown neu. `tests/test_w9.py`: der Test „abgelaufener Sektor wird freigegeben“ beschreibt jetzt die Probation. Wirkung: die Alt-Zeile Industrials (seit 11.07.) bleibt und erlaubt den nächsten Industrials-Entry als Probation-Trade.

### P9 — Quellen-Bewertung in einem Zeitfenster, mit Weg zurück (`scripts/source_lifecycle.py`)
Die Win-Rate zählte 90 Tage, die Durchschnittsrendite und die Gewichtsanpassung alle Trades seit Start. Eine Quelle mit alten Verlusten blieb dauerhaft unter der Schwelle, und eine auf 0,3 gesetzte Quelle kam nur bei einem All-time-Schnitt ≥ +10 EUR wieder hoch.
- `avg_pnl_pct` und neue Spalte `avg_pnl_eur_90d` im 90-Tage-Fenster; Win-Rate- und Renditeregel erst ab `min_trades_for_eval` (3) Trades darin (`_demotion_reasons`), die Verlustserie (letzte 10 Trades) bleibt.
- `adjust_weights` nach `avg_pnl_eur_90d`; eine Quelle unter 1,0 steigt je Wochenlauf um ×1,25 (0,3 → 1,0 in etwa sechs Wochen), solange sie im Fenster keine Abstufungsregel verletzt; im selben Lauf abgestufte Quellen werden nicht angehoben; ohne Trades im Fenster bleibt das Gewicht.
- Messung Sonntagslauf auf der DB-Kopie (alt → neu): `grey x capital` 0,8 → 1,0 (alte Verluste zählen nicht mehr), `ohne aktien wird schwer` 1,0 → 0,8 (Ø der letzten 90 Tage unter −10 EUR je Trade); `screener`, `tipp checker`, `beating beta`, `der aktionaer` bleiben 0,3 (verletzen die Regeln auch im 90-Tage-Fenster).

### Verifikation
`tests/test_p5_p9.py` (17 Tests), Suite 627 passed. Sandbox-Nachtkette gegen eine frische DB-Kopie (Watchlist-Manager, Dedup, LLM-Validator mit echtem Modell, Signal Manager `full`, nightly_eval, Dashboard-Rendering) ohne Fehler; neue Positionen tragen `initial_stop_loss`. Committee-Probe mit echten Modellen siehe P6. Dashboard nach dem Deploy neu gestartet.

### Backups
Alle geänderten Dateien als `.bak_ralph_P59_20260930_1609` neben dem Original.

## 30.09.2026 (18) — Nachprüfung: Wechselkurse für SAR/TWD (P10), belastbares Dashboard (P11), Drawdown-Monitor mit echtem ATH und ohne Dauermeldung (P12), Kleinkram (P13)
<!-- p1013-nachpruefung-20260930 -->

Befunde P10–P13 aus der Nachprüfung vom 30.09. nachmittags, auf Anweisung von Martin umgesetzt. Ralph-Muster, Sandbox `/root/ralph/sb/P1013`. Neue Tests in `tests/test_p10_p13.py` (17 Tests, 16 davon vor der Änderung rot oder mangels neuer Funktion nicht lauffähig; 1 Schutztest), K1-Test an P13 angepasst. Suite 644 passed (vorher 627). Dashboard nach dem Deploy neu gestartet.

### P10 — Wechselkurse für Währungen ohne EZB-Kurs (`utils.py`)
Die EZB (Frankfurter-API) führt u. a. Saudi-Riyal und Taiwan-Dollar nicht; `get_fx_rate_to_eur` fiel dann auf 1,0 (Warnung im Log). Aramco (`2222.SR`, Watchlist) zu 25 SAR galt als 25 EUR statt rund 5,90 EUR; betroffen war vor allem der Liquiditätsfilter.
- An den USD gebundene Währungen (SAR 3,75, AED 3,6725, QAR 3,64) werden aus dem EUR/USD-Kurs abgeleitet.
- Alle anderen fehlenden Währungen kommen einmal pro Tag über yfinance (`EUR<XXX>=X`), tages-gecacht.
- Notfall-Näherungswerte in `_FX_FALLBACK` (TWD, SAR, AED), falls Frankfurter und yfinance ausfallen; 1,0 bleibt nur noch für völlig unbekannte Währungen (mit Warnung).
- Messung 30.09.: 1 EUR = 4,26 SAR (Bindung), 36,2 TWD (yfinance); 25 SAR = 5,87 EUR.

### P11 — Dashboard lässt sich nicht mehr von einem Client lahmlegen (`scripts/dashboard.py`)
Vorher lief das Dashboard in einem einzigen Thread; jeder POST-Body wurde vor der Anmeldeprüfung vollständig gelesen (ein anonymer Client mit großer `Content-Length` blockierte alles), ein Login-Fehlversuch schlief 1 s im einzigen Thread, und jeder Seitenaufruf baute die rund 1 MB große Seite neu (3–5 s).
- `make_server`: `ThreadingHTTPServer` mit Daemon-Threads; Socket-Timeout 15 s je Verbindung.
- POST: `Content-Length` wird geprüft, Anmeldung und Origin **vor** dem Lesen des Bodys; Limits 64 KB (Login 4 KB), sonst 413.
- Login-Sperre je IP: nach 5 Fehlversuchen in 15 Minuten 429; die 1-s-Bremse blockiert nur noch den eigenen Thread.
- Seiten-Cache 30 s (nach jeder Änderung per POST sofort verworfen); der Hinweis „Nicht angemeldet“ wird weiter je Anfrage eingefügt.
- Messung nach dem Neustart: erster Aufruf 5,7 s, danach 0,015 s; anonymer POST sofort 403.
- Offen bleibt der Netzzugang selbst (K2m, Entscheidung Martin): Das Dashboard lauscht weiter auf 0.0.0.0:8081 ohne Firewall, die Anmeldung läuft unverschlüsselt über HTTP.

### P12 — Drawdown-Monitor mit dem ATH der Drawdown-Matrix, Telegram nur bei Stufenwechsel (`thematic/drawdown_monitor.py`)
- ATH aus `portfolio.ath_value` (führt `signal_manager.check_drawdown`, inkl. Neusetzen nach der Notbremse, K1b), `MAX(drawdown_log)` nur noch als Fallback. Vorher ignorierte der Monitor den Reset und zählte die bis 28.09. doppelt gezählten Log-Werte mit.
- Telegram nur, wenn sich die Stufe gegenüber dem letzten Log-Eintrag ändert (auch Entwarnung unter −10 %); vorher kam jeden Werktag dieselbe „−15 %“-Meldung. Das Log schreibt weiter täglich.

### P13 — Kleinkram
- **Notbremse** (`_emergency_close_all`): bucht wie jeder andere Exit mit Exit-Slippage und Kommission, Entry-Kommission (N12) und Teil-TP-Gewinn im Ledger (K3); bei YT-Fade-Positionen gilt der Totalverlust-Deckel des 1x-Shorts (Fill höchstens doppelter Einstand). Vorher Rohrendite, Teil-TP fehlte im Ledger, ein Fade hätte über 100 % verlieren können (Test: −752 statt −503 EUR bei 500 EUR Einsatz). `tests/test_k1_notbremse.py` rechnet die erwartete Gutschrift jetzt mit Slippage.
- **Pre/After-Hours-Hinweis** (`breaking_news_monitor._premarket_alert`): Vorzeichen stimmt (vorher `abs()`, auch Kursverluste als „+5,0 %“).
- **Cooldown-Meldung** der Notbremse: „Tage (Kalendertage)“ statt „Handelstage“ (gezählt wurden immer Kalendertage).
- **Trade-Zähler** in `strategy_config.json`: `total_trades`/`winning_trades` werden am Ende von `check_open_positions` aus der DB übernommen (vorher 56/19 gegen 98/40, nur im SL/TP- und Fade-Pfad hochgezählt); `consecutive_*` bleiben unverändert.
- `thematic/timing_validator.py`: toter Zweig `if True:` entfernt (Verhalten unverändert).

### Verifikation
`tests/test_p10_p13.py` (17 Tests), Suite 644 passed. Sandbox mit echten Daten: FX-Kurse (s. P10), gepatchtes Dashboard auf Testport (3,0 s → 0,02 s, anonymer POST 403 in 0,0 s), Drawdown-Monitor (Stufe hard wie am Vortag, keine erneute Meldung), `check_only` (Zähler 98/40). Nach dem Deploy: Dashboard aktiv, Seite 200, anonymer POST 403. Die stündlichen Läufe seit dem P5–P9-Deploy (16:15–18:00) liefen fehlerfrei; `positions.initial_stop_loss` ist in der Live-DB angelegt.

### Backups
Alle geänderten Dateien als `.bak_ralph_P1013_20260930_1823` neben dem Original.

## 02.12.2026 — Watchlist-Status sofort nach Positions-Schluss zurücksetzen

- **Problem:** Positionen, die in signal_manager.py geschlossen werden (YT-Fade, TIME_STOP, SL/TP-Exit in check_open_positions, DRAWDOWN_EMERGENCY), setzten den Watchlist-Status nicht zurück. Der Titel blieb `bought`, bis der 03:30-Lauf bzw. der 24h-Cooldown in reactivate_closed_bought griff. Beispiel: KO (Exit 01.12. 16:00) stand am 02.12. noch auf `bought`.
- **Fix:** Helper `_sync_watchlist_after_close(con, pos)` in signal_manager.py, Logik identisch zu active_exit_check._close_position. Aufruf direkt nach jedem Close-UPDATE (4 Stellen). Titel mit anderer offener Position bleibt `bought`.
- **Test:** gegen DB-Kopie (scratch), nicht gegen Prod. KO nach Close → `watching`; LLY mit offener Position bleibt `bought`. AST-Check ok. Kein Pipeline-Lauf, Prod-DB unverändert.
- **Erwartung:** Ab dem nächsten Close entfällt die Stale-`bought`-Phase. Bestehende Fälle (KO) bleiben bis zum automatischen Reset am 03.12. 03:30 stehen, das ist bewusst so entschieden. Backup: scratch/signal_manager.py.bak-20261202.
