"""
Script 4: Signal Manager + Portfolio Manager
- Verwaltet offene Positionen (max 8)
- ATR-basierter SL/TP mit Slippage + Commission
- Position Sizing mit Cash-Reserve und Budget-Limit
- SHORT-Positionen (simuliert als Knockout-Zertifikat 1x Hebel)
- Partial Take-Profit bei +1.5x ATR
- Liquiditätsfilter
- Post-Trade-Analyse und Strategie-Anpassung
- Telegram-Benachrichtigungen
"""
import sqlite3
import json
import math
import os
import sys
sys.path.insert(0, "/root/.hermes/profiles/hermes_trading/skills/trading")
import env_loader  # noqa: F401  (side-effect: laedt .env)
import requests
import yfinance as yf
import pandas_ta as ta
from datetime import datetime, timedelta
from utils import passes_liquidity_filter, apply_slippage, COMMISSION_EUR, get_price_data_cached, prefetch_prices, realized_pnl_from_effective_entry, get_crabel_patterns, get_donchian_breakout, get_technical_score
from utils import get_logger, price_to_eur, position_size_in_shares, open_positions_market_value_eur, calc_pnl_with_costs
log = get_logger("signal_manager")
from config import DB_PATH, SIGNALS_VALIDATED_PATH, STRATEGY_CONFIG_PATH, MACRO_SIGNAL_PATH, db_connect, get_asset_type, get_exit_config, get_sector_regime, sector_regime_key, drawdown_params
from config import DETERMINISTIC_CHANNELS, MIN_MENTIONS_DETERMINISTIC
from exit_rules import initial_stop, peak_chandelier_stop, protected_time_stop_price, time_stop_due
from exit_rules import YT_FADE_MODE, fade_exit_decision, FADE_MAX_LOSS_MULT


def _sync_watchlist_after_close(con, pos):
    """Watchlist-Status nach Positions-Schluss sofort von 'bought' auf 'watching' setzen.

    Spiegel von active_exit_check._close_position. Ohne diesen Schritt bleibt der Titel bis zum
    naechsten 03:30-Lauf (reactivate_closed_bought, 24h-Cooldown) als 'bought' stehen.
    Titel mit anderer offener Position bleibt 'bought'. Nur UPDATE; der Aufrufer committet.
    """
    con.execute("""
        UPDATE watchlist SET status='watching'
        WHERE status='bought'
          AND (ticker=? OR name=?)
          AND NOT EXISTS (SELECT 1 FROM positions p WHERE p.status='open' AND p.id != ?
                          AND (p.ticker=watchlist.ticker OR p.name=watchlist.name))
    """, (pos["ticker"], pos["name"], pos["id"]))
CONFIG_PATH = STRATEGY_CONFIG_PATH


TELEGRAM_TOKEN        = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_HOME_CHANNEL = os.environ.get("TELEGRAM_HOME_CHANNEL") \
                        or os.environ.get("TELEGRAM_CHAT_ID")

DEFAULT_CONFIG = {
    "starting_capital":       10000.0,
    # ── Position Sizing (08.09.2026 neu gefasst) ──────────────────────────────
    # Die Groesse haengt NICHT mehr von der Conviction ab. Gegenrechnung auf den
    # 84 realen Trades (P&L = pnl_pct x Groesse, gleiche Trades, nur andere
    # Gewichtung):
    #     IST, conviction-skaliert        -1.196 EUR   (Median 997, Max 3.006)
    #     gleiche Groesse 875 EUR           -148 EUR
    #     gleiches Risiko, Cap 1.200 EUR     -86 EUR
    # Rund 1.050 der 1.196 EUR Verlust gingen also auf die Conviction-Skalierung
    # zurueck, nicht auf die Signalauswahl. Ursache: die Conviction ist am oberen
    # Ende gegenlaeufig (Band 1.00 = 29 Trades, WR 34%, -1.168 EUR), und das
    # Sizing setzte dort das meiste Geld ein.
    #
    # Conviction entscheidet weiterhin, OB ein Trade genommen wird und in welcher
    # Reihenfolge (priority_score) — nur nicht mehr, wie gross er wird.
    "max_position_pct":       0.125,   # 1/8 des 70%-Rahmens, als Sicherheitsdeckel
    # DEPRECATED: Conviction-Stufen im Sizing. Keys bleiben fuer alte
    # strategy_config.json stehen, werden aber nicht mehr gelesen.
    "max_position_pct_high":  0.20,
    "max_position_pct_low":   0.10,
    "max_positions":          8,
    "max_portfolio_allocation": 0.70,
    "min_cash_reserve":       1500.0,
    "max_long_allocation":    0.70,
    "max_short_allocation":   0.30,
    "conviction_high":        0.80,
    "conviction_low":         0.60,
    "atr_sl_multiplier":      1.5,
    "atr_tp_multiplier":      4.5,
    # DEPRECATED (08.09.2026) — wird vom Entry-Pfad NICHT gelesen.
    # Die wirksame Tech-Score-Schwelle liefert drawdown_params() (0.70/0.75),
    # damit sie an das Portfolio-Risiko gekoppelt ist. Der Key bleibt nur
    # aus Kompatibilitaetsgruenden stehen (alte strategy_config.json,
    # Dashboard-Historie); adapt_strategy und strategy_optimizer schreiben
    # ihn nicht mehr.
    "min_confidence":         0.60,
    # ACHTUNG: trotz des Namens eine CONVICTION-Schwelle (conviction_score_bear),
    # keine Tech-Confidence — so wird sie in der SHORT-Kandidatenabfrage benutzt.
    "min_confidence_short":   0.65,   # BUGFIX: war 0.5 im Query, Default jetzt konsistent
    "min_conviction":         0.60,
    "min_mentions":           2,
    "min_mentions_short":     2,
    "min_distinct_channels":  1,   # 1 = aus; 2 = unabhaengige Bestaetigung noetig
    "partial_tp_enabled":     True,
    "partial_tp_atr":         1.5,
    "partial_tp_pct":         0.50,
    "profit_lock_atr":        1.0,
    "time_stop_trading_days": 7,
    "trailing_step_atr":      0.75,
    "slippage_pct":           0.001,
    "commission_eur":         1.0,
    "min_liquidity_eur":      500000,
    "earnings_blackout_days": 5,
    "max_correlation":        0.70,
    # Risiko-Parity: Zielrisiko pro Trade als % des Portfolios.
    #
    # FIX 08.09.2026: 1.5% war unerreichbar und damit wirkungslos. 1.5% x 8
    # Positionen = 12% Portfoliorisiko, der Allokationsrahmen (70%, 8 Slots)
    # erlaubt aber nur ~875 EUR pro Position — bei typischer ATR-Distanz sind das
    # ~0.6% Risiko. Gemessen an den 84 Trades: Median-Ist-Risiko 71 EUR gegen
    # 150 EUR Ziel. `min(vol_size, pct x portfolio, ...)` waehlte deshalb fast
    # immer den pct-Deckel → die Risk-Parity war dekorativ und die
    # Conviction-Stufe bestimmte die Groesse allein.
    # 0.8% bindet innerhalb des Rahmens: der pct-Deckel wird zur Sicherheits-
    # grenze, das Risiko zum Steuerinstrument.
    "risk_pct_per_trade":     0.008,
    # Untergrenze der Bremskaskade (siehe SIZE_BRAKE_FLOOR).
    "size_brake_floor":       0.40,
    # Crabel Breakout-Bestätigung (EOD-Adaption des Opening Range Breakout):
    #   "contraction" (Default): Gate greift nur, wenn der letzte abgeschlossene
    #                 Bar ein Kontraktions-Pattern war (NR4/NR7/ID/2Bar-NR) –
    #                 verhindert Entries MITTEN in der Kompression, Entry erst
    #                 wenn der Breakout über Vortages-Extrem + Stretch bestätigt.
    #   "always":     Gate greift bei JEDEM Entry (restriktiv, senkt Frequenz)
    #   "off":        Gate deaktiviert
    "crabel_gate_mode":       "contraction",
    "crabel_stretch_len":     10,     # Lookback für Stretch-Berechnung (Tage)
    # ── Donchian-Trailing-Exit (Turtle-Stil) ───────────────────────────────
    #   Trailing-Stop folgt dem N-Tage-Gegen-Extrem statt (bzw. zusätzlich zum)
    #   ATR-Chandelier. Idee: Trends Raum geben statt eng nachzuziehen – die
    #   Turtle-Asymmetrie (wenige große Gewinner) lebt davon, Winner laufen zu
    #   lassen. Monoton: ein bereits gesetzter Stop wird NIE gelockert, damit
    #   das Ist-Risiko und der Drawdown-Circuit-Breaker konsistent bleiben.
    #   "off":     deaktiviert, reiner ATR-Chandelier (Default, Verhalten unverändert)
    #   "ratchet": Donchian-Tief/-Hoch als ZUSÄTZLICHER Verengungs-Floor über dem
    #              Chandelier (konservativ; bindet selten, aber nie riskanter)
    #   "primary": Donchian-Extrem ERSETZT den Chandelier als Trail (echter
    #              Turtle-Exit, gibt Trends Raum) – Initial-SL bleibt harter Floor
    "donchian_exit_enabled":  True,
    "donchian_exit_mode":     "primary",
    "donchian_exit_period":   10,     # Turtle S1-Exit: 10-Tage-Gegen-Extrem
    # ── Investment Committee (Rollen-Sprint R1) ────────────────────────────
    #   Pre-Entry-Gate mit drei LLM-Rollen (Bull → Bear → Risk).
    #   "shadow" (Default): loggt nur, was es entschieden HÄTTE – blockt NICHTS.
    #   "active":           VETO blockt den Entry, REDUCE verkleinert die Position.
    #   Aktivierung erst nach Auswertung der Shadow-Daten (Sprint R4).
    "committee_enabled":            True,
    "committee_mode":               "shadow",
    "committee_max_checks_per_run": 6,
    # Drawdown-Cooldown: N Handelstage nach close_all blockiert
    "drawdown_cooldown_days": 7,
    "drawdown_close_all_date": None,  # ISO-Datum letzter close_all
    # Performance-Tracking
    "consecutive_wins":       0,
    "consecutive_losses":     0,
    "total_trades":           0,
    "winning_trades":         0,
}

def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
        for k, v in DEFAULT_CONFIG.items():
            if k not in cfg:
                cfg[k] = v
        return cfg
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    from utils import atomic_write_json  # N3: atomar schreiben (Config wird vom Optimizer/Dashboard parallel gelesen)
    atomic_write_json(CONFIG_PATH, cfg, indent=2)

def init_db(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS positions (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker       TEXT,
            name         TEXT,
            direction    TEXT,
            entry_price  REAL,
            entry_date   TEXT,
            stop_loss    REAL,
            take_profit  REAL,
            trailing_sl  REAL,
            breakeven_set INTEGER DEFAULT 0,
            position_size REAL,
            shares       REAL,
            status       TEXT DEFAULT 'open',
            exit_price   REAL,
            exit_date    TEXT,
            exit_reason  TEXT,
            pnl_eur      REAL,
            pnl_pct      REAL,
            atr_at_entry REAL,
            confidence   REAL,
            source_channel TEXT,
            reason       TEXT,
            highest_price REAL DEFAULT 0,
            lowest_price  REAL DEFAULT 0,
            partial_exit_done INTEGER DEFAULT 0
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id           INTEGER PRIMARY KEY,
            cash         REAL,
            total_value  REAL,
            ath_value    REAL,
            updated_at   TEXT
        )
    """)
    existing = con.execute("SELECT id FROM portfolio WHERE id=1").fetchone()
    if not existing:
        cfg = load_config()
        con.execute("""
            INSERT INTO portfolio (id, cash, total_value, ath_value, updated_at)
            VALUES (1, ?, ?, ?, ?)
        """, (cfg["starting_capital"], cfg["starting_capital"],
              cfg["starting_capital"], datetime.now().isoformat()))
    else:
        # Migration: ath_value für bestehende DBs
        port_cols = [row[1] for row in con.execute("PRAGMA table_info(portfolio)")]
        if "ath_value" not in port_cols:
            con.execute("ALTER TABLE portfolio ADD COLUMN ath_value REAL")
            con.execute(
                "UPDATE portfolio SET ath_value = total_value WHERE id=1 AND ath_value IS NULL"
            )
            print("  📝 portfolio: Spalte ath_value hinzugefügt", flush=True)

    # Migration: neue Spalten hinzufügen wenn nicht vorhanden
    cols = [row[1] for row in con.execute("PRAGMA table_info(positions)")]
    if "highest_price" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN highest_price REAL DEFAULT 0")
    if "lowest_price" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN lowest_price REAL DEFAULT 0")
    if "partial_exit_done" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN partial_exit_done INTEGER DEFAULT 0")
    # K3 (30.09.2026): realisierter Teil-TP-Gewinn und verkaufter Anteil, damit der Rest-Exit
    # den Gesamt-P&L der Position ins Ledger (pnl_eur) schreiben kann.
    if "partial_pnl_eur" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN partial_pnl_eur REAL DEFAULT 0")
    if "partial_size_eur" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN partial_size_eur REAL DEFAULT 0")
    # P7 (30.09.2026): Stop beim Entry, Basis fuer das R-Multiple (stop_loss wird spaeter nachgezogen)
    if "initial_stop_loss" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN initial_stop_loss REAL")
    if "thesis_current_status" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN thesis_current_status TEXT DEFAULT 'no_thesis'")
    if "thesis_theme_id" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN thesis_theme_id INTEGER")
    if "asset_type" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN asset_type TEXT DEFAULT 'STANDARD'")
        print("  📝 positions: asset_type-Spalte hinzugefügt", flush=True)
        for p in con.execute("SELECT id, name FROM positions WHERE asset_type='STANDARD'"):
            sr = con.execute("SELECT sector FROM companies WHERE name=?", (p["name"],)).fetchone()
            if sr and sr["sector"]:
                from config import get_asset_type as _gat
                con.execute("UPDATE positions SET asset_type=? WHERE id=?", (_gat(sr["sector"]), p["id"]))
    # Crabel-Instrumentierung: Pattern-State beim Entry (Kohorten-Split).
    # Redundant zu migrate_add_crabel_tracking.py – bewusst: ohne die Spalte
    # crasht der positions-INSERT, das darf nicht von einem manuellen
    # Migrationslauf abhängen.
    if "crabel_at_entry" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN crabel_at_entry TEXT")
        print("  📝 positions: crabel_at_entry-Spalte hinzugefügt", flush=True)
    # 28.09.2026: positionsspezifische Exit-Regel (NULL = Standard-Exit-Matrix)
    if "exit_mode" not in cols:
        con.execute("ALTER TABLE positions ADD COLUMN exit_mode TEXT")
        print("  📝 positions: exit_mode-Spalte hinzugefügt", flush=True)

    # Shadow-Log geblockter Entries (Counterfactual für die Gate-Bewertung)
    con.executescript("""
        CREATE TABLE IF NOT EXISTS blocked_entries (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker          TEXT NOT NULL,
            name            TEXT,
            direction       TEXT NOT NULL,
            gate            TEXT NOT NULL,
            blocked_at      TEXT,
            block_date      TEXT NOT NULL,
            price_at_block  REAL,
            would_entry     REAL,
            would_sl        REAL,
            would_tp        REAL,
            atr_at_block    REAL,
            asset_type      TEXT,
            conviction      REAL,
            tech_score      REAL,
            crabel_state    TEXT,
            breakout_level  REAL,
            eval_status     TEXT DEFAULT 'pending',
            eval_date       TEXT,
            outcome         TEXT,
            days_to_outcome INTEGER,
            exit_price_sim  REAL,
            pnl_pct_sim     REAL,
            later_entered     INTEGER DEFAULT 0,
            later_entry_days  INTEGER,
            later_entry_price REAL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_blocked_entries_dedup
            ON blocked_entries(ticker, direction, block_date, gate);
        CREATE INDEX IF NOT EXISTS idx_blocked_entries_status
            ON blocked_entries(eval_status, block_date);
    """)

    # Migration: watchlist – conviction_score_raw (Audit-Trail vor LLM-Validierung)
    wl_cols = [row[1] for row in con.execute("PRAGMA table_info(watchlist)")]
    if "conviction_score_raw" not in wl_cols:
        con.execute(
            "ALTER TABLE watchlist ADD COLUMN conviction_score_raw REAL"
        )
        con.execute(
            "UPDATE watchlist SET conviction_score_raw = conviction_score "
            "WHERE conviction_score_raw IS NULL"
        )
        print("  📝 watchlist: Spalte conviction_score_raw hinzugefügt", flush=True)
    if "llm_verdict" not in wl_cols:
        con.execute("ALTER TABLE watchlist ADD COLUMN llm_verdict TEXT")
        print("  📝 watchlist: Spalte llm_verdict hinzugefügt", flush=True)
    if "llm_verdict_at" not in wl_cols:
        con.execute("ALTER TABLE watchlist ADD COLUMN llm_verdict_at TEXT")
        print("  📝 watchlist: Spalte llm_verdict_at hinzugefügt", flush=True)

    # Migration: canonical_tickers Tabelle (Duplikat-Merge + Fehlklassifikation)
    con.execute("""
        CREATE TABLE IF NOT EXISTS canonical_tickers (
            source_ticker TEXT PRIMARY KEY,
            target_ticker TEXT NOT NULL,
            reason TEXT
        )
    """)
    # Seed: bekannte Mappings (nur bei leerer Tabelle)
    existing_ct = con.execute("SELECT COUNT(*) FROM canonical_tickers").fetchone()[0]
    if existing_ct == 0:
        ct_seed = [
            ("YDX.MU", "NBIS", "Nebius Group: Frankfurter Mirror → NASDAQ"),
            ("639.F",  "SPOT", "Spotify: Frankfurter Mirror → NYSE"),
            ("6MK.F",  "MRK",  "Merck & Co: Frankfurter Mirror → NYSE"),
            ("ARMK",   "ARM",  "ARM Holdings: yfinance löst ARM fälschlich auf ARMK auf"),
            ("ULVR.L", "UL",   "Unilever: London Listing → NYSE ADR"),
            ("LLYCL.SN", "LLY", "Eli Lilly: Stockholm Listing → NYSE"),
            # 10.09.2026 — DE-Nebenboersen-Mirror (STU/MUN/FRA) + ISIN-Symbole →
            # Primärlisting. Ursache: technical_validator.resolve_ticker bevorzugte
            # DE-Börsen → NetApp kam als NTA.SG rein (kein yfinance-Sektor, kein
            # tech_score → zählte als Pseudo-Sentiment-Short).
            ("NTA.SG",  "NTAP", "NetApp: Stuttgarter Mirror → NASDAQ"),
            ("CHV.SG",  "CVX",  "Chevron: Stuttgarter Mirror → NYSE"),
            ("UHRN.SG", "UHRN.SW", "Swatch Group: Stuttgarter Mirror → SIX"),
            ("8XPA.SG", "XPEV", "XPeng ADR: Stuttgarter Mirror → NYSE"),
            ("IE00BKVD2N49.SG", "STX", "Seagate: ISIN/SG-Mirror → NASDAQ"),
            ("US8334451098.SG", "SNOW", "Snowflake: ISIN/SG-Mirror → NYSE"),
            ("MIGA.MU", "MSTR", "Strategy(MicroStrategy): Münchner Mirror → NASDAQ"),
            ("QGJ.MU",  "EVR",  "Evercore: Münchner Mirror → NYSE"),
            ("IE00BKVD2N49", "STX", "Seagate: ISIN ohne Suffix → NASDAQ"),
            ("US8334451098", "SNOW", "Snowflake: ISIN ohne Suffix → NYSE"),
            ("US4330001060.SG", "HIMS", "Hims & Hers: ISIN/SG-Mirror → NYSE"),
            ("US4330001060", "HIMS", "Hims & Hers: ISIN ohne Suffix → NYSE"),
            ("US78446M1099.SG", "SMASM", "SMA Solar ADR"),
            ("US87155N1090.SG", "SY1.DE", "Symrise: ISIN/SG-Mirror → XETRA"),
            ("US7865841024.SG", "SAF.PA", "Safran: ISIN/SG-Mirror → Euronext"),
            ("US7865841024", "SAF.PA", "Safran: ISIN ohne Suffix → Euronext"),
        ]
        con.executemany(
            "INSERT INTO canonical_tickers (source_ticker, target_ticker, reason) VALUES (?, ?, ?)",
            ct_seed
        )
        print(f"  📝 canonical_tickers: {len(ct_seed)} Mappings angelegt", flush=True)

    # Rollen-Layer (R1): llm_budget_log + committee_log – idempotent.
    # Fail-Open: ein Schema-Fehler hier darf den Trading-Lauf nicht stoppen.
    try:
        from roles import ensure_roles_schema
        ensure_roles_schema(con)
    except Exception as e:
        log.warning("roles-Schema konnte nicht angelegt werden: %s", e)

    con.commit()

def get_current_price_and_atr(ticker):
    """Wrapper → delegiert an zentralen Cache in utils.py (TTL 5 min)."""
    close, atr_val, _ = get_price_data_cached(ticker)
    return close, atr_val


def get_prev_close_ratio(ticker):
    """Liefert (current, prev_close) oder (None, None) falls nicht verfügbar.

    Für den Overnight-Gap-Filter (FIX b 09.08.): current = letzter Close,
    prev_close = Close des vorigen abgeschlossenen Tages. Nutzt den gecachten df,
    kein Extra-API-Call.
    """
    try:
        close, _atr, df = get_price_data_cached(ticker)
        if df is None or len(df) < 2 or close is None:
            return None, None
        close_s = df["Close"].iloc[:, 0] if df["Close"].ndim > 1 else df["Close"]
        prev_close = float(close_s.iloc[-2])
        return float(close), prev_close
    except Exception:
        return None, None


def get_overnight_gap_inputs(ticker):
    """(Open der letzten Kerze, Close der Vorkerze) oder (None, None).

    M2 (30.09.2026): Der Gap-Filter verglich Close[-1] mit Close[-2] und blockte damit jeden großen
    Tagesschritt (35 % aller Handelstage, v. a. Momentum-Tage). Ein Overnight-Gap ist die Lücke zwischen
    Vortagesschluss und Eröffnung: |Open[-1] - Close[-2]|."""
    try:
        _close, _atr, df = get_price_data_cached(ticker)
        if df is None or len(df) < 2:
            return None, None
        close_s = df["Close"].iloc[:, 0] if df["Close"].ndim > 1 else df["Close"]
        open_s = df["Open"].iloc[:, 0] if df["Open"].ndim > 1 else df["Open"]
        last_open, prev_close = float(open_s.iloc[-1]), float(close_s.iloc[-2])
        if last_open != last_open or prev_close != prev_close:      # NaN
            return None, None
        return last_open, prev_close
    except Exception:
        return None, None


def send_telegram(message):
    if not TELEGRAM_TOKEN or not TELEGRAM_HOME_CHANNEL:
        print(f"\n{message}")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        resp = requests.post(
            url,
            json={"chat_id": TELEGRAM_HOME_CHANNEL, "text": message, "parse_mode": "HTML"},
            timeout=10
        )
        # #19: Firmennamen mit < oder & brechen parse_mode=HTML → Telegram
        # antwortet 400 und die Nachricht ginge still verloren. Fallback: erneut
        # ohne parse_mode senden (Tags erscheinen dann als Text, aber zugestellt).
        if resp.status_code == 400:
            requests.post(
                url,
                json={"chat_id": TELEGRAM_HOME_CHANNEL, "text": message},
                timeout=10
            )
    except Exception as e:
        print(f"  ⚠ Telegram Fehler: {e}")

VIX_HALVING_THRESHOLD = 30.0


def get_current_vix(con):
    """Aktueller VIX (M1, 30.09.2026): regime_history (täglich), sonst macro_data 'VIXCLS' (FRED).

    Die alte Abfrage nutzte macro_data.indicator_id (Spalte existiert nicht) und schluckte den Fehler:
    die VIX-Halbierung der Positionsgröße war nie aktiv. None, wenn kein Wert ermittelbar ist."""
    queries = (
        "SELECT vix AS v FROM regime_history WHERE vix IS NOT NULL AND vix > 0 ORDER BY date DESC LIMIT 1",
        "SELECT value AS v FROM macro_data WHERE indicator='VIXCLS' AND value IS NOT NULL ORDER BY date DESC LIMIT 1",
    )
    for sql in queries:
        try:
            row = con.execute(sql).fetchone()
        except Exception as e:
            log.warning("VIX-Abfrage fehlgeschlagen (%s): %s", sql[:40], e)
            continue
        if row and row["v"]:
            return float(row["v"])
    return None


def vix_size_factor(con, threshold=VIX_HALVING_THRESHOLD):
    """(Faktor, VIX): 0.5 bei VIX > threshold, sonst 1.0."""
    vix = get_current_vix(con)
    if vix is not None and vix > threshold:
        return 0.5, vix
    return 1.0, vix


def get_current_regime(con):
    """Liest das aktuelle Marktregime aus regime_history."""
    try:
        row = con.execute(
            "SELECT regime, vix FROM regime_history ORDER BY date DESC LIMIT 1"
        ).fetchone()
        if row:
            return row["regime"], row["vix"] or 0
        return "unknown", 0
    except Exception:
        return "unknown", 0


def adapt_strategy(cfg, con):
    """Passt Strategie nach Marktregime + Trade-Performance an.

    === REGIME-BASIS (15.07.2026) ===
    Die Parameter werden zuerst auf das aktuelle Marktregime kalibriert,
    DANN kommen die Trade-basierten Anpassungen (consecutive wins/losses).
    SL/TP kommen aus der Exit-Matrix (config.get_exit_config).

    === DEPRECATION min_confidence (08.09.2026) ===
    Alle min_confidence-Anpassungen wurden hier entfernt. Der Key wird vom
    Entry-Pfad NICHT gelesen: die wirksame Tech-Score-Schwelle liefert
    check_drawdown()/drawdown_params() und ist bewusst risikogekoppelt.
    adapt_strategy hat den Wert trotzdem laufend verstellt und dafuer
    Telegram-Meldungen wie "Min. Konfidenz erhoeht auf 80%" verschickt, die
    eine Wirkung suggerierten, die es nicht gab. Eine zweite, konkurrierende
    Quelle fuer dieselbe Schwelle scharf zu schalten waere genau das Muster,
    das die Exit-Matrix am 09.08. beseitigt hat.
    """
    closed_total = con.execute(
        "SELECT COUNT(*) FROM positions WHERE status='closed'"
    ).fetchone()[0]
    if closed_total < 3:
        return cfg

    regime, vix = get_current_regime(con)
    # Win-Rate aus der DB, nicht aus den cfg-Zaehlern: die werden nur im
    # SL/TP-Pfad hochgezaehlt und sind gegenueber positions gedriftet.
    wins_total = con.execute(
        "SELECT COUNT(*) FROM positions WHERE status='closed' AND pnl_eur > 0"
    ).fetchone()[0]
    win_rate = wins_total / closed_total if closed_total else 0
    changes = []

    # ── Regime-Basis setzen ──
    # Überschreibt die Default-Werte aus strategy_config.json mit
    # regime-spezifischen Werten. Trade-basierte Anpassungen kommen danach.
    # FIX 09.08. (glm-5.2-Review): SL/TP/Confidence-Basis kommt aus der
    # Exit-Matrix (config.get_exit_config) — einzige Quelle, kein eigenes Dict
    # mehr. profit_lock_atr wird hier NICHT mehr getrimmt (der manuelle Wert
    # aus strategy_config.json = 1.0 bleibt konstant; der Regime-Override hatte
    # ihn vorher auf 1.5–2.5 hochgezogen und damit den 0.5/1.0-Fix wirkungslos
    # gemacht).
    ec = get_exit_config(regime=regime)
    if ec:
        old_sl = cfg["atr_sl_multiplier"]
        old_tp = cfg["atr_tp_multiplier"]

        if old_sl != ec["sl"]:
            cfg["atr_sl_multiplier"] = ec["sl"]
            changes.append(f"Regime {regime}: SL {old_sl}→{ec['sl']}x ATR")
        # TP nur anpassen wenn Regime wechselt (nicht durch Trade-Ergebnisse überschreiben)
        if old_tp != ec["tp"]:
            cfg["atr_tp_multiplier"] = ec["tp"]
            changes.append(f"Regime {regime}: TP {old_tp}→{ec['tp']}x ATR")

    if cfg["consecutive_wins"] >= 3:
        # Im Sideways bleibt der TP bewusst unverändert (weitere Ziele sind dort
        # unerreichbar). Vorher wurde stattdessen min_confidence angehoben — ein
        # Parameter ohne Wirkung, siehe Deprecation-Hinweis im Docstring.
        if regime != "sideways":
            _old_tp = cfg["atr_tp_multiplier"]
            cfg["atr_tp_multiplier"] = min(3.5, _old_tp + 0.25)
            # N4 (30.09.2026): die Meldung sagte immer "erhöht", auch wenn die Obergrenze 3.5 den Wert SENKTE
            _dir = ("erhöht" if cfg["atr_tp_multiplier"] > _old_tp
                    else "gesenkt" if cfg["atr_tp_multiplier"] < _old_tp else "unverändert")
            if _dir != "unverändert":
                changes.append(f"TP {_dir} auf {cfg['atr_tp_multiplier']}x ATR (Obergrenze 3.5)")
        cfg["consecutive_wins"] = 0

    if cfg["consecutive_losses"] >= 3:
        # Im Sideways den SL NICHT enger ziehen (tödlich!) — dort passiert also
        # bewusst nichts. Die Risikoreduktion nach Verlustserien läuft im
        # Sideways ohnehin über die Drawdown-Matrix (Size + Positionslimit).
        if regime != "sideways":
            _old_sl = cfg["atr_sl_multiplier"]
            cfg["atr_sl_multiplier"] = max(1.2, _old_sl - 0.25)
            _dir = ("enger" if cfg["atr_sl_multiplier"] < _old_sl
                    else "weiter" if cfg["atr_sl_multiplier"] > _old_sl else "unverändert")
            if _dir != "unverändert":
                changes.append(f"SL {_dir} auf {cfg['atr_sl_multiplier']}x ATR (Untergrenze 1.2)")
        cfg["consecutive_losses"] = 0

    if changes:
        msg = "🔧 <b>Strategie angepasst:</b>\n" + "\n".join(f"• {c}" for c in changes)
        msg += f"\n\nRegime: {regime} | VIX: {vix:.1f} | Win Rate: {win_rate:.0%} | Trades: {cfg['total_trades']}"
        send_telegram(msg)

    save_config(cfg)
    return cfg


def conviction_tier(score):
    """HIGH >= 0.8, NORMAL >= 0.6, sonst LOW (identisch zu nightly_eval.update_segment_performance)."""
    s = score or 0
    return "HIGH" if s >= 0.8 else "NORMAL" if s >= 0.6 else "LOW"


def check_segment_performance(con, ticker, direction, conviction_score):
    """
    Loop 3: Pre-Entry Validation Gate
    Prüft ob der Setup-Typ (sector + conviction_tier + direction) historisch akzeptabel performt.
    Gibt (ok, reason) zurück.
    """
    try:
        sector_row = con.execute(
            "SELECT sector FROM companies WHERE ticker=?", (ticker,)
        ).fetchone()
        sector = (sector_row["sector"] if sector_row else "Other") or "Other"

        tier = conviction_tier(conviction_score)

        row = con.execute("""
            SELECT trades_total, win_rate, avg_pnl_pct
            FROM segment_performance
            WHERE sector = ? AND conviction_tier = ? AND tech_direction = ?
            ORDER BY updated_at DESC
            LIMIT 1
        """, (sector, tier, direction)).fetchone()

        if not row or row["trades_total"] < 3:
            return True, None  # Zu wenig Daten → durchlassen

        win_rate = row["win_rate"]
        avg_pnl = row["avg_pnl_pct"]

        if win_rate < 0.30 and row["trades_total"] >= 5:
            return False, f"Segment (Sektor={sector}, {tier}, {direction}) WR {win_rate:.0%} bei {row['trades_total']} Trades – unter 30%-Schwelle"
        if win_rate < 0.35 and avg_pnl < -3.0 and row["trades_total"] >= 5:
            return False, f"Segment (Sektor={sector}, {tier}, {direction}) WR {win_rate:.0%} + Ø {avg_pnl:+.1f}% – negativ"

        return True, None
    except Exception:
        return True, None  # Bei Fehler durchlassen (fail open)


def _ensure_sector_table(con):
    """N10 (30.09.2026): Die Sektor-Sperrliste liegt in der DB (Tabelle sector_blacklist), nicht mehr in strategy_config.json.

    Vorher schrieb der Signal Manager sie ins JSON, der Watchlist-Manager verschob sie nachts in die DB (und las dabei den
    falschen Schluessel blocked_at statt blocked_since) und leerte das JSON. Ergebnis: Sperre weg, Cooldown bei jedem
    Lauf neu, DB-Zeile ohne Wirkung, waehrend Dashboard und Export den Alt-Eintrag zeigten. Jetzt gibt es eine Quelle."""
    con.execute("""
        CREATE TABLE IF NOT EXISTS sector_blacklist (
            sector TEXT PRIMARY KEY,
            blocked_at DATE NOT NULL,
            cooldown_days INTEGER DEFAULT 14,
            probation_entry_id INTEGER,
            probation_entry_ticker TEXT,
            probation_opened_at DATE,
            probation_status TEXT DEFAULT NULL,
            probation_pnl REAL,
            re_entry_threshold_pnl REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT
        )
    """)
    if "reason" not in {r[1] for r in con.execute("PRAGMA table_info(sector_blacklist)")}:
        con.execute("ALTER TABLE sector_blacklist ADD COLUMN reason TEXT")


def _sector_date(value):
    return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()


def _import_json_sector_blacklist(con, cfg):
    """Alt-Eintraege aus cfg["sector_blacklist"] einmalig in die DB uebernehmen und das JSON leeren."""
    old = cfg.get("sector_blacklist") or {}
    if not old:
        return cfg
    today = datetime.now().strftime("%Y-%m-%d")
    for sector, entry in old.items():
        since = str((entry or {}).get("blocked_since") or (entry or {}).get("blocked_at") or today)[:10]
        con.execute("""
            INSERT OR IGNORE INTO sector_blacklist (sector, blocked_at, cooldown_days, reason)
            VALUES (?, ?, ?, ?)
        """, (sector, since, cfg.get("sector_cooldown_days", 14), (entry or {}).get("reason")))
    con.commit()
    cfg["sector_blacklist"] = {}
    save_config(cfg)
    return cfg


def update_sector_blacklist(con, cfg):
    """Aktualisiert die Sektor-Sperrliste (DB) anhand des 14d-P&L.

    Ein Sektor wird gesperrt, wenn er in 14 Tagen mindestens 3 geschlossene Trades und eine negative P&L-Summe hat.
    Nach cooldown_days ist ein Probation-Trade mit 50 % Size erlaubt; erst ein Gewinn ueber
    sector_reentry_threshold_pnl gibt den Sektor frei, ein Verlust startet den Cooldown neu (is_sector_allowed).

    P8 (30.09.2026): Vorher loeschte diese Funktion die Sperre nach dem Cooldown, sobald das 14-Tage-Fenster keine
    3 Verlusttrades mehr zeigte. Weil im gesperrten Sektor keine neuen Trades entstehen, war das nach 14 Tagen fast
    immer so: volle Freigabe statt Probation, der Probation-Pfad lief praktisch nie.
    """
    _ensure_sector_table(con)
    cfg = _import_json_sector_blacklist(con, cfg)
    sector_pnl = {}
    for row in con.execute("""
        SELECT c.sector, COUNT(*) as trades, ROUND(SUM(p.pnl_eur), 2) as total_pnl,
               ROUND(AVG(p.pnl_pct), 2) as avg_pnl_pct
        FROM positions p
        JOIN companies c ON c.ticker = p.ticker
        WHERE p.exit_date >= date('now', '-14 days')
          AND p.status = 'closed'
        GROUP BY c.sector
    """).fetchall():
        sector = row["sector"] or "Other"
        if row["trades"] >= 3 and (row["total_pnl"] or 0) < 0:
            sector_pnl[sector] = {
                "trades": row["trades"],
                "total_pnl": row["total_pnl"],
                "avg_pnl_pct": row["avg_pnl_pct"]
            }

    cooldown = cfg.get("sector_cooldown_days", 14)
    today = datetime.now().date()
    listed = {r["sector"]: r for r in con.execute("SELECT * FROM sector_blacklist").fetchall()}

    for sector, data in sector_pnl.items():
        if sector not in listed:
            reason = f"14d: {data['trades']} Trades, {data['total_pnl']:.0f}€ Ø {data['avg_pnl_pct']:+.1f}%"
            con.execute("""
                INSERT INTO sector_blacklist (sector, blocked_at, cooldown_days, reason, re_entry_threshold_pnl, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (sector, today.strftime("%Y-%m-%d"), cooldown, reason,
                  cfg.get("sector_reentry_threshold_pnl", 0), datetime.now().isoformat()))
            print(f"  🚫 Sektor '{sector}' auf Blacklist: {reason}", flush=True)

    # P8: keine automatische Freigabe nach dem Cooldown. Danach entscheidet ein Probation-Trade (is_sector_allowed).
    for sector, r in listed.items():
        days_blocked = (today - _sector_date(r["blocked_at"])).days
        if (days_blocked == int(r["cooldown_days"] or cooldown)
                and r["probation_status"] not in ("active",)):
            print(f"  🧪 Sektor '{sector}': Cooldown abgelaufen, naechster Entry als Probation-Trade (50 %)", flush=True)
    con.commit()
    return cfg


def _derive_signal_source(channels):
    """Leite die Signalkomponente aus den Kanal-Namen ab (für Winrate-pro-Komponente).

    Kanal-Präfixe aus der Pipeline:
      - "rss:..."  → RSS-Feed (faz, bloomberg, seeking alpha ...)
      - "twitter:" / "x_search" → X/Twitter (Grok x_search, twitterapi.io)
      - "screener_nasdaq" → Nasdaq-/US-Growth-Screener
      - "screener" / "screener:" → bestehender Screener
      - ohne Präfix → YouTube-Kanal (Transkript-Extraktion)
    Gewichtet: präferiert die "stärkste" Komponente, wenn mehrere Kanäle.
    """
    if not channels:
        return "unknown"
    srcs = set()
    for ch in channels:
        cl = str(ch).lower()
        if cl.startswith("rss:") or "rss" in cl[:min(8, len(cl))]:
            srcs.add("rss")
        elif "twitter" in cl or "x_search" in cl or cl.startswith("x:"):
            srcs.add("x_social")
        elif "screener_nasdaq" in cl:
            srcs.add("screener_nasdaq")
        elif "screener" in cl:
            srcs.add("screener")
        elif "youtube" in cl or "/@" in cl or "@" in cl:
            srcs.add("youtube")
        else:
            srcs.add("youtube")  # ohne Präfix = YouTube-Kanal
    # Präferenz: screener > x_social > rss > youtube (häufigste nennbare Quelle)
    for pref in ("screener_nasdaq", "screener", "x_social", "rss", "youtube"):
        if pref in srcs:
            return pref
    return "youtube"


def mark_probation_started(con, sector, ticker, position_id):
    """Vermerkt den Probation-Trade in der DB (Status 'active'); is_sector_allowed wertet ihn nach dem Schliessen aus."""
    _ensure_sector_table(con)
    con.execute("""
        UPDATE sector_blacklist SET probation_status='active', probation_entry_id=?, probation_entry_ticker=?,
               probation_opened_at=?, updated_at=? WHERE sector=?
    """, (position_id, ticker, datetime.now().strftime("%Y-%m-%d"), datetime.now().isoformat(), sector))
    con.commit()


def is_sector_allowed(sector, con, cfg):
    """Prueft ob ein Sektor fuer neue Entries freigegeben ist (Quelle: DB sector_blacklist).

    Returns: (ok: bool, is_probation: bool, reason: str)
    """
    _ensure_sector_table(con)
    row = con.execute("SELECT * FROM sector_blacklist WHERE sector=?", (sector,)).fetchone()
    if row is None:
        return True, False, ""

    today = datetime.now().date()
    days_blocked = (today - _sector_date(row["blocked_at"])).days
    cooldown = int(row["cooldown_days"] or cfg.get("sector_cooldown_days", 14))

    if row["probation_status"] == "active":
        pos = (con.execute("SELECT status, pnl_eur FROM positions WHERE id=?", (row["probation_entry_id"],)).fetchone()
               if row["probation_entry_id"] else None)
        if pos is not None and pos["status"] != "closed":
            return False, False, f"Sektor '{sector}': Probation-Trade laeuft ({row['probation_entry_ticker']})"
        pnl = (pos["pnl_eur"] or 0.0) if pos is not None else 0.0
        threshold = float(cfg.get("sector_reentry_threshold_pnl", row["re_entry_threshold_pnl"] or 0) or 0)
        if pos is not None and pnl > threshold:
            con.execute("DELETE FROM sector_blacklist WHERE sector=?", (sector,))
            con.commit()
            return True, False, f"Sektor '{sector}' freigegeben (Probation bestanden)"
        con.execute("""
            UPDATE sector_blacklist SET probation_status='failed', probation_pnl=?, blocked_at=?, updated_at=?
            WHERE sector=?
        """, (pnl, today.strftime("%Y-%m-%d"), datetime.now().isoformat(), sector))
        con.commit()
        return False, False, f"Sektor '{sector}' in erneutem Cooldown (Probation fehlgeschlagen)"

    if days_blocked < cooldown:
        return False, False, f"Sektor '{sector}' gesperrt ({days_blocked}/{cooldown}d): {row['reason'] or ''}"

    # Cooldown abgelaufen (auch nach fehlgeschlagener Probation): ein Probation-Trade
    return True, True, f"Sektor '{sector}' in Probation (50% Size)"


def has_upcoming_earnings(ticker, days_ahead=5):
    """Prüft ob Earnings innerhalb der nächsten N Tage anstehen.
    BUGFIX: yfinance gibt date-Objekte zurück, kein datetime – Subtraktion mit
    datetime.now() würde TypeError werfen. Beide auf date normalisieren.
    """
    try:
        from datetime import date as _date
        t = yf.Ticker(ticker)
        cal = t.calendar
        if cal is None:
            return False
        earnings_date = cal.get("Earnings Date")
        if not earnings_date:
            return False
        if isinstance(earnings_date, (list, tuple)):
            earnings_date = earnings_date[0]
        # Normalisierung auf date-Objekt (robust gegen date und datetime)
        if hasattr(earnings_date, "date"):
            earnings_date = earnings_date.date()
        today = _date.today()
        days_until = (earnings_date - today).days
        return 0 <= days_until <= days_ahead
    except Exception:
        return False  # Bei Fehler kein Blackout (fail open)

# ── Makro-Event-Filter (FIX b, 09.08.2026, glm-Review) ─────────────────────
# Der 05.06.2026 (4 gleichzeitige Tag-0-Stopps) war ein US-Arbeitsmarkt-Tag
# (erster Freitag = NFP). Einzel-Company-Earnings fängt has_upcoming_earnings()
# ab, aber der systemweite NFP-Release nicht. Nur der erste Freitag ist als
# Tageregel zuverlässig — FOMC/CPI-Termine variieren zu stark und erzeugten
# falsch-positive Blöcke (im Test blockte "10-13" den 10. eines Monats). Echte
# Overnight-Earnings-/News-Gaps fängt zusätzlich der Gap-Filter (has_overnight_gap).
# 2026-08-09: bewusst nur NFP hart blockt — konservative, echte Makro-Blockade.
def _first_friday_of_month(d: "date") -> bool:
    """Erster Freitag des Monats = US Non-Farm-Payrolls / Arbeitsmarkt (zuverlässig)."""
    return d.weekday() == 4 and d.day <= 7


def is_macro_event_day(d=None):
    """Blockt Entry an US-Makro-Event-Tagen.

    Nur der erste Freitag (NFP/US-Arbeitsmarkt) wird hart geblockt — er ist der
    einzige wiederkehrende Termin, der als reine Tageregel zuverlässig bestimmt
    werden kann. FOMC und CPI werden bewusst NICHT über Tageregeln geblockt
    (variieren zu stark → falsch-positive Blöcke); deren Overnight-Impact fängt
    der Gap-Filter ab.
    """
    from datetime import date as _date
    d = d or _date.today()
    return _first_friday_of_month(d)


GAP_ATR_THRESHOLD = 0.8


def has_overnight_gap(current_price, atr, prev_close=None):
    """Gap-Filter: blockt Entry wenn der Open weit vom Vortages-Schluss entfernt ist
    (typisch nach Overnight-Earnings oder Makro-News). Verhindert Kauf nach 1.5x ATR Gap."""
    if not atr or atr <= 0 or not current_price:
        return False
    if prev_close is None:
        return False  # ohne Referenz nicht beurteilbar → durchlassen (fail-open)
    gap_pct = abs(current_price - prev_close) / current_price
    # M2 (30.09.2026, Entscheidung Martin): Schwelle 0,6 -> 0,8 ATR. Gemessen an 20 Titeln / 9.441 Ticker-Tagen
    # blockte die Eröffnungslücke bei 0,6 ATR 15,5 % der Tage, bei 0,8 ATR 8,9 % (Ziel < 10 %).
    return gap_pct > GAP_ATR_THRESHOLD * (atr / current_price)


def _ledger_with_partial(con, pos_id, rest_pnl_eur, rest_pnl_pct, rest_size):
    """Gesamt-P&L einer Position inkl. bereits gebuchtem Teil-TP (K3, 30.09.2026).

    Der Teil-TP hat seinen Gewinn schon ins Cash gebucht. Ohne diese Summe stand im Ledger
    (positions.pnl_eur) nur der Rest-Exit, Win-Rate und Gesamt-P&L waren zu pessimistisch.
    Ohne Teil-TP bleibt alles wie bisher. Rückgabe: (pnl_eur, pnl_pct als Anteil)."""
    row = con.execute(
        "SELECT partial_pnl_eur, partial_size_eur FROM positions WHERE id=?", (pos_id,)
    ).fetchone()
    p_pnl = float(row["partial_pnl_eur"] or 0.0) if row else 0.0
    p_size = float(row["partial_size_eur"] or 0.0) if row else 0.0
    if not p_size:
        return rest_pnl_eur, rest_pnl_pct
    total_pnl = rest_pnl_eur + p_pnl
    return total_pnl, total_pnl / (rest_size + p_size)


def check_open_positions(con, cfg):
    """Prüft offene Positionen auf SL/TP, Trailing Stop und Partial TP."""
    # Regime einmal laden — für Exit-Matrix (get_exit_config) in allen Positionen
    _regime, _vix = get_current_regime(con)
    # Batch-Preisabfrage vorab (befüllt Cache für alle open positions)
    positions = con.execute(
        "SELECT * FROM positions WHERE status='open'"
    ).fetchall()

    # Batch-Download aller Position-Kurse in einem Aufruf (TTL-Cache)
    if positions:
        prefetch_prices([p["ticker"] for p in positions if p["ticker"]])

    portfolio = con.execute("SELECT * FROM portfolio WHERE id=1").fetchone()
    cash = portfolio["cash"]

    for pos in positions:
        ticker = pos["ticker"]
        current_price, atr = get_current_price_and_atr(ticker)
        if not current_price:
            continue

        if math.isnan(current_price):
            continue

        entry     = pos["entry_price"]
        sl        = pos["stop_loss"]
        tp        = pos["take_profit"]
        shares    = pos["shares"]
        direction = pos["direction"]
        # Snapshot der originalen Positionsgröße BEVOR Partial-TP sie verändern kann.
        # Verhindert Doppelbuchung wenn Partial-TP und SL/TP im selben Tick zünden.
        original_position_size = pos["position_size"]

        if direction == "LONG":
            pnl_pct = (current_price - entry) / entry
            hit_sl  = current_price <= sl
            reached_target = max(pos["highest_price"] or entry, current_price) >= tp
            hit_tp  = False  # Ergebnisziel/Backup; Gewinn-Exit läuft über Trail
        else:  # SHORT
            pnl_pct = (entry - current_price) / entry
            hit_sl  = current_price >= sl
            reached_target = min(pos["lowest_price"] or entry, current_price) <= tp
            hit_tp  = False  # Ergebnisziel/Backup; Gewinn-Exit läuft über Trail

        pnl_eur = pnl_pct * original_position_size - COMMISSION_EUR

        # --- MFE/MAE-Instrumentierung (18.09.2026) ---------------------------
        # BEIDE Extremwerte bei JEDEM Check fortschreiben, unabhaengig von
        # Richtung und davon, ob der Trail schon scharf ist. Vorher wurden sie
        # nur im Trailing-Zweig geschrieben (also erst ab +1 ATR) und nur das
        # jeweils guenstige Extrem — die maximale GEGENbewegung (MAE) war damit
        # fuer keinen einzigen der 88 geschlossenen Trades rekonstruierbar.
        # Ohne MAE ist der Stop-Abstand nicht kalibrierbar.
        _hi = max(pos["highest_price"] or entry, current_price)
        _lo = min(pos["lowest_price"] or entry, current_price)
        con.execute(
            "UPDATE positions SET pnl_eur=?, pnl_pct=?, highest_price=?, lowest_price=? "
            "WHERE id=?",
            (round(pnl_eur, 2), round(pnl_pct * 100, 2),
             round(_hi, 4), round(_lo, 4), pos["id"])
        )
        con.commit()

        # --- YT-Fade (28.09.2026): nur Notfallstop oder Haltedauer ---------
        # Kein Time-Stop 5d, kein Partial, kein Trail — siehe exit_rules.
        if (pos["exit_mode"] if "exit_mode" in pos.keys() else None) == YT_FADE_MODE:
            fade_reason, fade_px = fade_exit_decision(
                pos, current_price, cfg.get("yt_fade_hold_days", 40))
            if fade_reason:
                pnl_eur, pnl_pct = realized_pnl_from_effective_entry(
                    entry, fade_px, original_position_size, direction)
                pnl_eur -= COMMISSION_EUR   # N12: Entry-Kommission
                cash += original_position_size + pnl_eur
                con.execute("""
                    UPDATE positions SET status='closed', exit_price=?, exit_date=?,
                        exit_reason=?, pnl_eur=?, pnl_pct=? WHERE id=?
                """, (fade_px, datetime.now().isoformat(), fade_reason,
                      round(pnl_eur, 2), round(pnl_pct * 100, 2), pos["id"]))
                _sync_watchlist_after_close(con, pos)
                con.execute(
                    "UPDATE portfolio SET cash=?, total_value=?, updated_at=? WHERE id=1",
                    (round(cash, 2), compute_total_value(con, cash), datetime.now().isoformat())
                )
                con.commit()
                won = pnl_eur > 0
                cfg["total_trades"] += 1
                if won:
                    cfg["winning_trades"] += 1
                    cfg["consecutive_wins"] += 1
                    cfg["consecutive_losses"] = 0
                else:
                    cfg["consecutive_losses"] += 1
                    cfg["consecutive_wins"] = 0
                save_config(cfg)
                msg = (
                    f"{'✅' if won else '❌'} <b>YT-Fade geschlossen: {pos['name']}</b>\n"
                    f"Ticker: {ticker} | SHORT\n"
                    f"Grund: {fade_reason}\n"
                    f"Entry: {entry:.2f} → Exit: {fade_px:.2f}\n"
                    f"P&L: {pnl_eur:+.2f}€ ({pnl_pct*100:+.1f}%)\n"
                    f"💰 Cash: {cash:.2f}€"
                )
                print(f"\n{msg}")
                send_telegram(msg)
            continue

        # --- Partial Take-Profit ---
        # asset_type- + regime-spezifische Multiplikatoren für Exit-Regeln
        # FIX 16.08.: Exit-Matrix (get_exit_config) als EINZIGE Quelle
        # (Legacy get_asset_multipliers hatte trailing_step=0.5 für STANDARD).
        pos_asset_type = pos["asset_type"] if "asset_type" in pos.keys() else "STANDARD"
        # SEKTOR-REGIME (06.09.2026): Exit-Matrix nutzt Sektor-Regime der Position,
        # konsistent zu active_exit_check + Entry-Filter. Fallback: globales _regime.
        pos_regime = _regime
        try:
            _ps = con.execute("SELECT sector, industry FROM companies WHERE ticker=?", (ticker,)).fetchone()
            if _ps and _ps["sector"]:
                _prk = sector_regime_key(_ps["sector"], _ps["industry"])
                _psreg = get_sector_regime(_prk, con)
                if _psreg in ("bull", "sideways", "bear"):
                    pos_regime = _psreg
        except Exception:
            pass
        pos_mult = get_exit_config(asset_type=pos_asset_type, regime=pos_regime)

        if time_stop_due(pos["entry_date"], cfg.get("time_stop_trading_days", 7)) \
                and not reached_target:
            initial_sl = initial_stop(entry, pos["atr_at_entry"] or atr,
                                      direction, pos_mult["sl"])
            # N9 (30.09.2026): protected_time_stop_price deckelt den Fuellpreis am Anfangs-Stop. Liegt der Kurs
            # am Time-Stop-Tag schon jenseits des Stops, wird dadurch zu gut gebucht (in den 13 bisherigen
            # Time-Stops nie eingetreten). cfg["time_stop_protected_fill"]=False bucht zum tatsaechlichen Kurs;
            # Voreinstellung True = bisheriges Verhalten (Replay und Shadow-Buecher rechnen gleich).
            exit_price = (protected_time_stop_price(current_price, initial_sl, direction)
                          if cfg.get("time_stop_protected_fill", True) else current_price)
            rest_pnl_eur, rest_pnl_pct = realized_pnl_from_effective_entry(
                entry, exit_price, original_position_size, direction
            )
            rest_pnl_eur -= COMMISSION_EUR   # N12: Entry-Kommission
            cash += original_position_size + rest_pnl_eur
            pnl_eur, pnl_pct = _ledger_with_partial(
                con, pos["id"], rest_pnl_eur, rest_pnl_pct, original_position_size)
            con.execute("""
                UPDATE positions SET status='closed', exit_price=?, exit_date=?,
                    exit_reason='TIME_STOP', pnl_eur=?, pnl_pct=? WHERE id=?
            """, (exit_price, datetime.now().isoformat(), round(pnl_eur, 2),
                  round(pnl_pct * 100, 2), pos["id"]))
            _sync_watchlist_after_close(con, pos)
            con.execute(
                "UPDATE portfolio SET cash=?, total_value=?, updated_at=? WHERE id=1",
                (round(cash, 2), compute_total_value(con, cash), datetime.now().isoformat())
            )
            con.commit()
            continue

        # #5: Gap-Schutz. Wenn der Kurs im selben Tick schon SL oder TP erreicht,
        # NICHT zusätzlich den Partial-TP buchen – sonst würden Partial (50%+PnL)
        # und der anschließende Full-Close (100%+PnL) zusammen ~150% als Cash
        # zurückbuchen (Doppelbuchung bei Overnight-Gap über den TP).
        if (cfg.get("partial_tp_enabled") and not pos["partial_exit_done"]
                and atr and not hit_sl and not hit_tp):
            pnl_atr = (current_price - entry) / atr if direction == "LONG" \
                      else (entry - current_price) / atr
            if pnl_atr >= pos_mult["partial_atr"]:
                partial_pct = cfg.get("partial_tp_pct", 0.50)
                # N12 (30.09.2026): wie beim Voll-Exit mit Exit-Slippage und Kommission
                partial_pnl, _partial_ratio = realized_pnl_from_effective_entry(
                    entry, current_price, pos["position_size"] * partial_pct, direction)

                # 50% der Position schließen
                remaining_shares = shares * (1 - partial_pct)
                remaining_size   = pos["position_size"] * (1 - partial_pct)

                # FIX (a) 09.08. (glm-Review): Im Donchian-Primary-Modus den SL NICHT
                # auf Breakeven ziehen — sonst würgt das den Turtle-Winner ab (Rest
                # stirbt am BE statt bis zum TP/Trendende zu laufen). Der Donchian-Trail
                # übernimmt das Stopp-Handling ab profit_lock. Im Chandelier-Modus
                # bleibt altes Verhalten (BE + enges Trailing).
                _dk_enabled = bool(cfg.get("donchian_exit_enabled"))
                _dk_mode = cfg.get("donchian_exit_mode", "off") if _dk_enabled else "off"
                _dk_primary_now = _dk_mode == "primary"
                new_sl_after_partial = entry if not _dk_primary_now else pos["stop_loss"]

                con.execute("""
                    UPDATE positions SET
                        shares = ?,
                        position_size = ?,
                        partial_exit_done = 1,
                        stop_loss = ?,
                        trailing_sl = ?,
                        partial_pnl_eur = COALESCE(partial_pnl_eur, 0) + ?,
                        partial_size_eur = COALESCE(partial_size_eur, 0) + ?
                    WHERE id = ?
                """, (round(remaining_shares, 4), round(remaining_size, 2),
                      round(new_sl_after_partial, 2),
                      round(new_sl_after_partial, 2),
                      round(partial_pnl, 2),
                      round(pos["position_size"] * partial_pct, 2), pos["id"]))

                # Cash zurückbuchen (verkaufter Anteil + Gewinn)
                cash_return = pos["position_size"] * partial_pct + partial_pnl
                cash += cash_return

                con.execute("""
                    UPDATE portfolio SET cash=?, updated_at=? WHERE id=1
                """, (round(cash, 2), datetime.now().isoformat()))
                con.commit()

                be_note = "" if _dk_primary_now else f"\nSL → Breakeven ({entry:.2f})"
                dk_note = "\n🐢 Donchian übernimmt Trailing" if _dk_primary_now else ""
                send_telegram(
                    f"✂️ <b>Partial TP: {pos['name']}</b>\n"
                    f"Ticker: {ticker} | {direction}\n"
                    f"{partial_pct:.0%} geschlossen bei {current_price:.2f}\n"
                    f"P&L: {partial_pnl:+.2f}€{be_note}{dk_note}"
                )
                print(f"  ✂ Partial TP {pos['name']}: {partial_pct:.0%} geschlossen"
                      f"{' (Donchian uebernimmt Trail)' if _dk_primary_now else ''}", flush=True)

        # Donchian-Exit-Modus für diese Position bestimmen (steuert, ob der
        # ATR-Chandelier unten läuft oder vom Donchian-Trail ersetzt wird).
        _donchian_enabled = bool(cfg.get("donchian_exit_enabled"))
        _donchian_mode    = cfg.get("donchian_exit_mode", "off") if _donchian_enabled else "off"
        _donchian_primary = _donchian_mode == "primary"

        # --- Trailing Stop (ATR-Chandelier) ---
        # Im primary-Modus übernimmt der Donchian-Trail (unten) das Nachziehen –
        # sonst würde der engere Chandelier den weiteren Turtle-Stop dominieren.
        # FIX 09.08.: profit_lock-Gate eingebaut — Trailing erst ab +profit_lock_atr
        # ATR im Plus (konsistent mit active_exit_check.py). Vorher zog der
        # stündliche Check den SL bei jedem minimalen Hoch nach → 82% SL_HIT.
        # FIX 2 09.08. (glm-Review): profit_lock aus pos_mult (asset-type-spezifisch,
        # aus der Exit-Matrix), nicht aus globaler cfg — eine Quelle für den Lock.
        pnl_atr = (current_price - entry) / atr if direction == "LONG" \
                  else (entry - current_price) / atr
        profit_lock_threshold = pos_mult["profit_lock_atr"]
        if atr and not _donchian_primary and pnl_atr >= profit_lock_threshold:
            if direction == "LONG":
                new_trailing_sl, new_high, _armed = peak_chandelier_stop(
                    sl, current_price, pos["highest_price"], entry, atr, direction,
                    profit_lock_threshold, pos_mult["chandelier_mult"]
                )

                if new_trailing_sl > sl:
                    was_breakeven = not pos["breakeven_set"] and new_trailing_sl >= entry
                    con.execute(
                        "UPDATE positions SET stop_loss=?, trailing_sl=?, "
                        "highest_price=?, breakeven_set=? WHERE id=?",
                        (round(new_trailing_sl, 2), round(new_trailing_sl, 2),
                         round(new_high, 2),
                         1 if new_trailing_sl >= entry else pos["breakeven_set"],
                         pos["id"])
                    )
                    con.commit()
                    sl = new_trailing_sl
                    print(f"  📈 {pos['name']}: Trailing SL → {new_trailing_sl:.2f} "
                          f"(Hoch: {new_high:.2f})", flush=True)
                    if was_breakeven:
                        send_telegram(
                            "🔒 <b>Breakeven erreicht!</b>\n"
                            f"{pos['name']} ({ticker})\n"
                            f"Trailing SL: {new_trailing_sl:.2f}"
                        )
                elif new_high > (pos["highest_price"] or entry):
                    con.execute(
                        "UPDATE positions SET highest_price=? WHERE id=?",
                        (round(new_high, 2), pos["id"])
                    )
                    con.commit()

            elif direction == "SHORT":
                new_trailing_sl, new_low, _armed = peak_chandelier_stop(
                    sl, current_price, pos["lowest_price"], entry, atr, direction,
                    profit_lock_threshold, pos_mult["chandelier_mult"]
                )

                if new_trailing_sl < sl:
                    con.execute(
                        "UPDATE positions SET stop_loss=?, trailing_sl=?, "
                        "lowest_price=?, breakeven_set=? WHERE id=?",
                        (round(new_trailing_sl, 2), round(new_trailing_sl, 2),
                         round(new_low, 2),
                         1 if new_trailing_sl <= entry else pos["breakeven_set"],
                         pos["id"])
                    )
                    con.commit()
                    sl = new_trailing_sl
                    print(f"  📉 {pos['name']}: Trailing SL → {new_trailing_sl:.2f} "
                          f"(Tief: {new_low:.2f})", flush=True)
                elif new_low < (pos["lowest_price"] or entry):
                    con.execute(
                        "UPDATE positions SET lowest_price=? WHERE id=?",
                        (round(new_low, 2), pos["id"])
                    )
                    con.commit()

        # --- Donchian-Trailing (Turtle-Exit) ---
        # Zieht den Stop hinter dem N-Tage-Gegen-Extrem nach. Monoton: hebt den
        # Stop für LONG nur an bzw. senkt ihn für SHORT nur ab – lockert nie.
        #   ratchet: läuft ZUSÄTZLICH zum Chandelier (nur wenn Donchian enger ist)
        #   primary: Chandelier ist oben deaktiviert, Donchian ist der Trail
        # Auch Donchian-Primary darf erst ab +1R ratcheten; damit gilt der
        # profit_lock konsistent in jedem Trail-Pfad.
        if (_donchian_enabled and _donchian_mode != "off"
                and pnl_atr >= profit_lock_threshold):
            donch = get_donchian_breakout(
                ticker, exit_period=cfg.get("donchian_exit_period", 10)
            )
            if donch:
                if direction == "LONG":
                    cand_sl = donch["exit_low"]
                    if cand_sl > sl:
                        was_breakeven = not pos["breakeven_set"] and cand_sl >= entry
                        con.execute(
                            "UPDATE positions SET stop_loss=?, trailing_sl=?, "
                            "highest_price=?, breakeven_set=? WHERE id=?",
                            (round(cand_sl, 2), round(cand_sl, 2),
                             round(max(pos["highest_price"] or entry, current_price), 2),
                             1 if cand_sl >= entry else pos["breakeven_set"],
                             pos["id"])
                        )
                        con.commit()
                        sl = cand_sl
                        print(f"  🐢 {pos['name']}: Donchian-Trail SL → {cand_sl:.2f} "
                              f"({donch['exit_period']}-Tage-Tief, {_donchian_mode})", flush=True)
                        if was_breakeven:
                            send_telegram(
                                "🔒 <b>Breakeven (Donchian-Trail)</b>\n"
                                f"{pos['name']} ({ticker})\n"
                                f"Trailing SL: {cand_sl:.2f}"
                            )
                elif direction == "SHORT":
                    cand_sl = donch["exit_high"]
                    if cand_sl < sl:
                        con.execute(
                            "UPDATE positions SET stop_loss=?, trailing_sl=?, "
                            "lowest_price=?, breakeven_set=? WHERE id=?",
                            (round(cand_sl, 2), round(cand_sl, 2),
                             round(min(pos["lowest_price"] or entry, current_price), 2),
                             1 if cand_sl <= entry else pos["breakeven_set"],
                             pos["id"])
                        )
                        con.commit()
                        sl = cand_sl
                        print(f"  🐢 {pos['name']}: Donchian-Trail SL → {cand_sl:.2f} "
                              f"({donch['exit_period']}-Tage-Hoch, {_donchian_mode})", flush=True)

        # --- Position schließen ---
        exit_reason = None
        if hit_sl:
            exit_reason = "SL_HIT"
        elif hit_tp:
            exit_reason = "TARGET_HIT"

        if exit_reason:
            # #11: PnL einheitlich mit Exit-Slippage + Commission (entry_price ist
            # bereits effektiv). Ersetzt die slippage-freie Rohberechnung.
            rest_pnl_eur, rest_pnl_pct = realized_pnl_from_effective_entry(
                entry, current_price, original_position_size, direction
            )
            # N12 (30.09.2026): Die Entry-Kommission wurde nie verbucht (sie senkt beim Kauf nur die
            # Stückzahl, der Rückfluss kam aber mit vollem position_size zurück). Abzug beim Schluss.
            rest_pnl_eur -= COMMISSION_EUR
            # Cash-Rückbuchung mit original_position_size (vor Partial-TP-Reduktion)
            cash += original_position_size + rest_pnl_eur
            # K3: Ledger und Statistik bekommen den Gesamt-P&L inkl. Teil-TP
            pnl_eur, pnl_pct = _ledger_with_partial(
                con, pos["id"], rest_pnl_eur, rest_pnl_pct, original_position_size)
            con.execute("""
                UPDATE positions SET
                    status='closed', exit_price=?, exit_date=?,
                    exit_reason=?, pnl_eur=?, pnl_pct=?
                WHERE id=?
            """, (current_price, datetime.now().isoformat(),
                  exit_reason, round(pnl_eur, 2),
                  round(pnl_pct * 100, 2), pos["id"]))
            _sync_watchlist_after_close(con, pos)

            # Portfolio-Value live aktualisieren
            new_total = compute_total_value(con, cash)
            con.execute("""
                UPDATE portfolio SET cash=?, total_value=?, updated_at=?
                WHERE id=1
            """, (round(cash, 2), round(new_total, 2), datetime.now().isoformat()))
            con.commit()

            # Strategie-Config updaten
            won = pnl_eur > 0
            cfg["total_trades"] += 1
            if won:
                cfg["winning_trades"] += 1
                cfg["consecutive_wins"] += 1
                cfg["consecutive_losses"] = 0
            else:
                cfg["consecutive_losses"] += 1
                cfg["consecutive_wins"] = 0
            save_config(cfg)

            emoji = "✅" if won else "❌"
            msg = (
                f"{emoji} <b>Position geschlossen: {pos['name']}</b>\n"
                f"Ticker: {ticker} | {direction}\n"
                f"Grund: {exit_reason}\n"
                f"Entry: {entry:.2f} → Exit: {current_price:.2f}\n"
                f"P&L: {pnl_eur:+.2f}€ ({pnl_pct*100:+.1f}%)\n"
                f"💰 Cash: {cash:.2f}€"
            )
            print(f"\n{msg}")
            send_telegram(msg)

            cfg = adapt_strategy(cfg, con)

    cfg = _sync_trade_totals(con, cfg)   # P13
    return cfg


def _sync_trade_totals(con, cfg):
    """P13 (30.09.2026): total_trades/winning_trades in strategy_config.json aus der DB. Vorher nur im SL/TP- und
    Fade-Pfad hochgezaehlt (56/19 gegen 98/40 in positions). consecutive_* bleiben unveraendert (adapt_strategy)."""
    row = con.execute(
        "SELECT COUNT(*) AS n, SUM(CASE WHEN pnl_eur > 0 THEN 1 ELSE 0 END) AS w FROM positions WHERE status='closed'"
    ).fetchone()
    n, w = int(row["n"] or 0), int(row["w"] or 0)
    if cfg.get("total_trades") != n or cfg.get("winning_trades") != w:
        cfg["total_trades"], cfg["winning_trades"] = n, w
        save_config(cfg)
    return cfg

def get_macro_signal():
    """Liest aktuelles Makro-Signal + Regime."""
    import json as _json
    macro_file = MACRO_SIGNAL_PATH
    try:
        with open(macro_file) as f:
            data = _json.load(f)
        return data.get("signal", "neutral"), data.get("regime", "sideways")
    except Exception:
        return "neutral", "sideways"

def apply_regime_filter(conviction, direction, regime):
    """Passt Conviction Score basierend auf Markt-Regime an."""
    if regime == "bull":
        if direction == "LONG":
            return min(1.0, conviction * 1.10)
        else:
            return conviction * 0.90
    elif regime == "bear":
        if direction == "LONG":
            return conviction * 0.80
        else:
            return min(1.0, conviction * 1.20)
    return conviction



def compute_total_value(con, cash):
    """Depotwert = Cash + Mark-to-Market aller offenen Positionen (N11, 30.09.2026).

    Früher schrieben Exit- und Entry-Pfade cash + Σ position_size (Buchwert), während
    check_drawdown() den Marktwert schrieb. portfolio.total_value hing dadurch vom
    letzten Schreiber ab. Jetzt rechnen alle Schreiber gleich. Fehlt ein Kurs, zählt
    der Einstand der Position (wie in open_positions_market_value_eur)."""
    open_positions = con.execute(
        "SELECT ticker, direction, entry_price, position_size FROM positions WHERE status='open'"
    ).fetchall()
    market_val = open_positions_market_value_eur(open_positions) if open_positions else 0.0
    return round(cash + market_val, 2)


def check_drawdown(con):
    """
    Prüft Portfolio-Drawdown gegen ATH – auf Basis von Mark-to-Market (#3).
    Früher wurde portfolio.total_value gelesen, das ist aber nur Buchwert
    (cash + Σ position_size = Einstandskosten). Unrealisierte Verluste offener
    Positionen waren damit unsichtbar → die -15%/-25%-Bremse feuerte erst
    NACH den Einzel-SL-Hits. Jetzt: Live-Wert aus aktuellen Kursen.

    Gibt (drawdown_pct, action, params) zurück:
      action = 'ok'       → normal (mit ggf. reduzierten Parametern)
      action = 'close_all' → ≥25%: alle Positionen schließen
      params: dict mit size_factor, min_confidence, max_positions
    """
    def _result(dd):
        """Matrix-Lookup → (drawdown, action, params) im bisherigen Rückgabeformat."""
        p = dict(drawdown_params(dd))
        return dd, p.pop("action"), p

    portfolio = con.execute("SELECT cash, total_value, ath_value FROM portfolio WHERE id=1").fetchone()
    if not portfolio:
        return _result(0.0)

    cash = portfolio["cash"] or 0
    open_positions = con.execute(
        "SELECT ticker, direction, entry_price, position_size FROM positions WHERE status='open'"
    ).fetchall()
    if open_positions:
        prefetch_prices([p["ticker"] for p in open_positions if p["ticker"]])
        market_val = open_positions_market_value_eur(open_positions)
    else:
        market_val = 0.0

    total = cash + market_val
    ath   = portfolio["ath_value"] or total

    # Buchwert + Live-MtM in DB fortschreiben (damit Dashboard/andere Checks konsistent sind)
    con.execute("UPDATE portfolio SET total_value=? WHERE id=1", (round(total, 2),))

    # ATH aktualisieren wenn neues Hoch
    if total > ath:
        con.execute("UPDATE portfolio SET ath_value=? WHERE id=1", (round(total, 2),))
        ath = total
    con.commit()

    if ath == 0:
        return _result(0.0)

    # Graduierte Reduzierung statt Binary-Stopp – Matrix in drawdown_params()
    return _result((ath - total) / ath)


def _is_drawdown_cooldown_active(cfg) -> bool:
    """Prüft ob nach einem close_all-Event noch Cooldown-Sperre aktiv ist."""
    close_all_date_str = cfg.get("drawdown_close_all_date")
    if not close_all_date_str:
        return False
    try:
        from datetime import date as _date
        close_all_date = datetime.fromisoformat(close_all_date_str).date()
        days_elapsed = (_date.today() - close_all_date).days
        cooldown = cfg.get("drawdown_cooldown_days", 7)
        if days_elapsed < cooldown:
            print(f"  🕐 Drawdown-Cooldown aktiv: noch {cooldown - days_elapsed} Tage gesperrt (Kalendertage)",
                  flush=True)
            return True
    except Exception:
        pass
    return False


def _maybe_reset_drawdown_reference(con, cfg) -> bool:
    """Wiedereinstieg nach der Notbremse mit neuem Referenzwert (K1b, 30.09.2026).

    Nach close_all besteht das Depot nur aus Cash, der Drawdown vom alten ATH bleibt dauerhaft
    >= 25 % und der Agent würde nie wieder handeln. Ablauf:
      - Ohne Cooldown-Datum (Positionen wurden anders geschlossen): Cooldown startet jetzt.
      - Cooldown läuft noch: nichts tun.
      - Cooldown vorbei: ath_value = aktueller Depotwert, altes ATH in der Config vermerkt,
        Cooldown-Datum gelöscht. Gibt True zurück, damit der Entry-Loop normal weiterläuft.
    """
    if not cfg.get("drawdown_close_all_date"):
        cfg["drawdown_close_all_date"] = datetime.now().isoformat()
        save_config(cfg)
        print("  🕐 Notbremse ohne offene Positionen: Cooldown startet jetzt.", flush=True)
        _is_drawdown_cooldown_active(cfg)
        return False
    if _is_drawdown_cooldown_active(cfg):
        return False

    row = con.execute("SELECT cash, ath_value FROM portfolio WHERE id=1").fetchone()
    cash = float(row["cash"] or 0.0) if row else 0.0
    old_ath = float(row["ath_value"] or 0.0) if row else 0.0
    total = compute_total_value(con, cash)
    con.execute(
        "UPDATE portfolio SET ath_value=?, total_value=?, updated_at=? WHERE id=1",
        (total, total, datetime.now().isoformat())
    )
    con.commit()
    cfg["drawdown_ath_before_reset"] = round(old_ath, 2)
    cfg["drawdown_reference_reset_date"] = datetime.now().isoformat()
    cfg["drawdown_close_all_date"] = None
    save_config(cfg)
    msg = (f"✅ Notbremse-Cooldown abgelaufen\nReferenzwert neu: {total:.2f}€ (altes ATH {old_ath:.2f}€)\n"
           f"Neue Entries sind wieder möglich.")
    print("  " + msg.replace("\n", " | "), flush=True)
    send_telegram(msg)
    return True


def _emergency_close_all(con, cfg):
    """Schließt alle offenen Positionen (Drawdown-Notbremse) und bucht Cash zurück."""
    positions = con.execute(
        "SELECT * FROM positions WHERE status='open'"
    ).fetchall()
    if not positions:
        # K1 (30.09.2026): ohne offene Positionen gibt es nichts zu schliessen. Weder Cash
        # noch Cooldown-Datum anfassen (sonst wuerde jede Nacht der Cooldown neu gestartet).
        print("  🛑 Notbremse: keine offenen Positionen, nichts zu schließen.", flush=True)
        return
    total_recovered = 0.0
    for pos in positions:
        ticker    = pos["ticker"]
        direction = pos["direction"]
        entry     = pos["entry_price"]
        current_price, _ = get_current_price_and_atr(ticker)
        if not current_price:
            current_price = entry  # Fallback: keine Bewegung angenommen

        # P13 (30.09.2026): wie jeder andere Exit mit Exit-Slippage und Kommission, Entry-Kommission (N12), Teil-TP-
        # Gewinn im Ledger (K3) und fuer YT-Fade der Totalverlust-Deckel des 1x-Shorts (wie fade_exit_decision).
        # Vorher Rohrendite ohne Slippage, Teil-TP fehlte im Ledger, ein Fade konnte mehr als 100 % verlieren.
        fill = current_price
        if (pos["exit_mode"] if "exit_mode" in pos.keys() else None) == YT_FADE_MODE:
            fill = min(current_price, entry * FADE_MAX_LOSS_MULT)
        rest_pnl_eur, rest_pnl_pct = realized_pnl_from_effective_entry(entry, fill, pos["position_size"], direction)
        rest_pnl_eur -= COMMISSION_EUR   # Entry-Kommission (N12)
        total_recovered += pos["position_size"] + rest_pnl_eur
        pnl_eur, pnl_pct = _ledger_with_partial(con, pos["id"], rest_pnl_eur, rest_pnl_pct, pos["position_size"])
        current_price = fill

        con.execute("""
            UPDATE positions SET
                status='closed', exit_price=?, exit_date=?,
                exit_reason='DRAWDOWN_EMERGENCY', pnl_eur=?, pnl_pct=?
            WHERE id=?
        """, (round(current_price, 2), datetime.now().isoformat(),
              round(pnl_eur, 2), round(pnl_pct * 100, 2), pos["id"]))
        _sync_watchlist_after_close(con, pos)

    # K1 (30.09.2026): Rückfluss zum vorhandenen Cash ADDIEREN. Früher stand hier
    # cash = total_recovered, das vernichtete das gesamte freie Cash.
    row = con.execute("SELECT cash FROM portfolio WHERE id=1").fetchone()
    cash_before = float(row["cash"]) if row and row["cash"] is not None else 0.0
    cash_after = cash_before + total_recovered
    con.execute(
        "UPDATE portfolio SET cash=?, total_value=?, updated_at=? WHERE id=1",
        (round(cash_after, 2), round(cash_after, 2), datetime.now().isoformat())
    )
    con.commit()
    # Cooldown-Datum setzen
    cfg["drawdown_close_all_date"] = datetime.now().isoformat()
    save_config(cfg)
    print(f"  🚨 {len(positions)} Positionen geschlossen. Rückfluss: {total_recovered:.2f}€, "
          f"Cash jetzt: {cash_after:.2f}€", flush=True)



FUNDAMENTALS_MAX_AGE_DAYS = 30


def check_short_thesis(con, ticker: str, conviction_bear: float, cfg: dict) -> tuple:
    """
    Short-Thesis Score – SHORT nur wenn mindestens 2 von 4 Kriterien erfüllt:

      1. Neg. Sentiment:  conviction_score_bear >= min_confidence_short
      2. Hohe Bewertung:  P/E > Sektor-Median (aus fundamentals_snapshot)
      3. Neg. Revisionen: Analyst-Konsens negativ (aus fundamentals_snapshot)
      4. Tech. Schwäche:  tech_direction = 'SHORT'

    Returns (score: int, reasons: list)
    """
    score = 0
    reasons = []

    # #7: Kriterien 1 und 4 waren de-facto immer erfüllt (die Kandidaten-Query im
    # signal_manager filtert bereits auf conviction_bear>=Schwelle UND
    # tech_direction='SHORT'), d.h. jeder Kandidat startete mit 2/4 → Gate war
    # wirkungslos. Diese beiden Kriterien liefern deshalb nur noch je 1 Punkt,
    # wenn sie DEUTLICH über der Mindestschwelle liegen bzw. der Tech-Score
    # zusätzlich stark bearish ist. Damit müssen für 2/4 echte unabhängige
    # Belege (Bewertung/Analyst) dazukommen.

    # Kriterium 1: Bearish Sentiment DEUTLICH über Schwelle (nicht nur knapp)
    min_short = cfg.get("min_confidence_short", 0.65)
    if conviction_bear >= min_short + 0.10:
        score += 1
        reasons.append(f"Bearish conviction stark {conviction_bear:.0%}")

    # Kriterium 2: Bewertung (P/E > Sektor-Median).
    # M3 (30.09.2026): Die Abfrage nutzte Spalten, die es nicht gibt (pe_ratio, updated_at) und schluckte den
    # Fehler; das Kriterium punktete nie. Jetzt echte Spalten (pe_ttm, pe_sector_median, date); Snapshots älter
    # als FUNDAMENTALS_MAX_AGE_DAYS setzen das Kriterium sichtbar aus statt mit alten Daten zu entscheiden.
    try:
        snap = con.execute("""
            SELECT pe_ttm, pe_sector_median, date FROM fundamentals_snapshot
            WHERE ticker = ? ORDER BY date DESC LIMIT 1
        """, (ticker,)).fetchone()
        if snap and snap["pe_ttm"] and snap["pe_sector_median"]:
            age = (datetime.now().date() - datetime.strptime(str(snap["date"])[:10], "%Y-%m-%d").date()).days
            if age > FUNDAMENTALS_MAX_AGE_DAYS:
                log.info("SHORT-Thesis Kriterium 2 ausgesetzt (%s): Snapshot %d Tage alt", ticker, age)
            elif snap["pe_ttm"] > snap["pe_sector_median"] * 1.2:  # 20% über Median
                score += 1
                reasons.append(f"P/E {snap['pe_ttm']:.0f} > Sektor-Median {snap['pe_sector_median']:.0f}")
    except Exception as e:
        log.warning("SHORT-Thesis Kriterium 2 (%s): %s", ticker, e)

    # Kriterium 3: Negative Earnings-Revisionen: keine Datenquelle. fundamentals_snapshot enthält nur
    # analyst_count, keine Empfehlung (die frühere Abfrage auf analyst_recommendation/updated_at schlug
    # still fehl). Das Kriterium bleibt ausgesetzt, bis eine Quelle für Analysten-Empfehlungen angebunden ist.

    # Kriterium 4: Technische Schwäche – #7: nicht nur tech_direction='SHORT'
    # (das ist per Kandidaten-Query ohnehin gesetzt), sondern zusätzlich ein
    # deutlich bearisher tech_score (< 0.40 Confidence).
    try:
        wl = con.execute(
            "SELECT tech_direction, tech_score FROM watchlist WHERE ticker=? AND status='watching'",
            (ticker,)
        ).fetchone()
        if wl and wl["tech_direction"] == "SHORT" and (wl["tech_score"] or 1.0) < 0.40:
            score += 1
            reasons.append(f"Tech stark bearish ({(wl['tech_score'] or 0):.2f})")
    except Exception:
        pass

    return score, reasons


# ── Correlation Cache ─────────────────────────────────────────────────────
_CORR_CACHE: dict = {}  # frozenset(t1,t2) → correlation
_CORR_TTL = 1800        # 30 Minuten

def compute_sl_tp(effective_entry: float, atr: float, asset_type: str, direction: str, regime="sideways"):
    """
    Zentrale SL/TP-Berechnung (asset_type-abhängig, Heimwährung des Tickers).

    FIX 16.08.: nutzt die Exit-Matrix (config.get_exit_config) als EINZIGE
    Quelle statt get_asset_multipliers (Legacy). Entry-SL/TP werden damit
    regime-abhängig (z.B. STANDARD bull tp=3.5× vs sideways 2.5×) — konsistent
    zum Exit-Check (active_exit_check) und zur adapt_strategy-Integration.

    Bewusst DRY: wird sowohl beim echten Entry als auch beim Loggen eines
    geblockten Entries (blocked_entries.would_sl/would_tp) benutzt. Läge die
    Formel doppelt vor, würden Live- und Shadow-Pfad auseinanderdriften und die
    Kohorten-Auswertung wäre still falsch.
    """
    ec = get_exit_config(asset_type=asset_type, regime=regime)
    if ec["tp"] / ec["sl"] < 3.0:
        raise ValueError(f"Exit-Konfiguration {asset_type}/{regime} hat Payoff < 3:1")
    if direction == "LONG":
        sl = effective_entry - (ec["sl"] * atr)
        tp = effective_entry + (ec["tp"] * atr)
        sl = min(sl, effective_entry * 0.995)   # SL darf nicht über Entry liegen
    else:  # SHORT
        sl = effective_entry + (ec["sl"] * atr)
        tp = effective_entry - (ec["tp"] * atr)
        sl = max(sl, effective_entry * 1.005)   # SL darf nicht unter Entry liegen
    return sl, tp


def entry_regime(sector_regime, global_regime):
    """Regime fuer Positionsgroesse und Anfangs-Stop eines Entries (P2, 30.09.2026).

    Das Sektor-Regime der Position, Fallback das globale Regime aus regime_history: dieselbe Regel wie der Exit-Check
    (check_open_positions und active_exit_check, pos_regime seit 06.09.2026). Vorher rechnete das Sizing mit dem
    Sektor-Regime, compute_sl_tp beim Entry aber mit dem globalen: bei Abweichung (SHORT im Bear-Sektor bei
    seitwaerts laufendem Markt, LONG bei globalem Bear) lag das Ist-Risiko 20-25 % neben risk_pct_per_trade."""
    return sector_regime if sector_regime in ("bull", "sideways", "bear") else global_regime


def log_blocked_entry(con, c, ticker, direction, gate, current_price=None, atr=None,
                      ticker_sector=None, conviction=None, crabel=None,
                      breakout_level=None, sector_regime=None):
    """
    Shadow-Log: schreibt einen vom Gate verhinderten Entry mit allen Levels,
    die gegolten hätten. `crabel_shadow_eval.py` bepreist die Einträge später
    vorwärts → Counterfactual-Datensatz für die Frage "hilft das Gate?".

    Reines Logging, trifft KEINE Entscheidung. Fehler hier dürfen den Entry-Loop
    niemals stoppen (deshalb breites except).

    Dedup über UNIQUE(ticker, direction, block_date, gate) + INSERT OR IGNORE:
    mehrfache signal_manager-Läufe am selben Tag erzeugen nur einen Eintrag.
    """
    try:
        asset_type = get_asset_type(ticker_sector)
        # FIX 08.09.2026: Gates, die VOR der Preisabfrage greifen (Krypto-Ticker,
        # 24h-Sperre, Makro-Filter), haben weder Kurs noch ATR. Statt sie gar nicht
        # zu protokollieren, wird die Zeile mit NULL-Levels geschrieben — der
        # Counterfactual ist dann nicht simulierbar, die HAeUFIGKEIT des Gates aber
        # messbar. crabel_shadow_eval ueberspringt Zeilen ohne would_entry.
        has_levels = bool(current_price) and bool(atr)
        effective_entry = would_sl = would_tp = None
        if has_levels:
            effective_entry = apply_slippage(current_price, direction, is_entry=True)
            _regime, _vix   = get_current_regime(con)
            # P2: would_sl wie der Live-Stop (Sektor-Regime, Fallback global)
            would_sl, would_tp = compute_sl_tp(effective_entry, atr, asset_type,
                                               direction, regime=entry_regime(sector_regime, _regime))
        now = datetime.now()
        con.execute("""
            INSERT OR IGNORE INTO blocked_entries
            (ticker, name, direction, gate, blocked_at, block_date,
             price_at_block, would_entry, would_sl, would_tp, atr_at_block,
             asset_type, conviction, tech_score, crabel_state, breakout_level)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            ticker, c["name"], direction, gate,
            now.strftime("%Y-%m-%d %H:%M"), now.strftime("%Y-%m-%d"),
            round(current_price, 4) if current_price else None,
            round(effective_entry, 4) if effective_entry else None,
            round(would_sl, 4) if would_sl else None,
            round(would_tp, 4) if would_tp else None,
            round(atr, 4) if atr else None,
            asset_type, conviction,
            (c["tech_score"] if "tech_score" in c.keys() else None),
            json.dumps(crabel) if crabel else None,
            round(breakout_level, 4) if breakout_level else None,
        ))
        con.commit()
    except Exception as e:
        log.warning("blocked_entries Logging fehlgeschlagen (%s): %s", ticker, e)


def get_correlation(t1: str, t2: str) -> float | None:
    """Pearson-Korrelation der Tagesrenditen (letzte 60 Tage). Gecached 30min."""
    key = frozenset([t1, t2])
    now = datetime.now().timestamp()
    if key in _CORR_CACHE:
        ts, val = _CORR_CACHE[key]
        if now - ts < _CORR_TTL:
            return val
    try:
        import pandas as pd
        import numpy as np
        import yfinance as yf
        df = yf.download([t1, t2], period="60d", interval="1d",
                         progress=False, auto_adjust=True)
        if df is None or df.empty or len(df) < 20:
            return None

        # yfinance MultiIndex: columns = (Price, Ticker) — Close ist level 0
        if isinstance(df.columns, pd.MultiIndex):
            close = df["Close"]
        else:
            close = df[["Close"]] if "Close" in df else df
        if close.shape[1] < 2:
            return None

        r1 = close.iloc[:, 0].pct_change().dropna()
        r2 = close.iloc[:, 1].pct_change().dropna()
        if len(r1) < 15 or len(r2) < 15:
            return None
        corr = float(r1.corr(r2))
        _CORR_CACHE[key] = (now, corr)
        return corr
    except Exception as e:
        log.debug(f"Correlation failed {t1}/{t2}: {e}")
        return None


def check_correlation_with_open(con, ticker: str, direction: str, cfg: dict) -> tuple[bool, str]:
    """Prüft ob der neue Ticker zu stark mit offenen Positionen korreliert.
    Returns (ok: bool, reason: str)."""
    max_corr = cfg.get("max_correlation", 0.70)
    open_positions = con.execute(
        "SELECT ticker, name, direction FROM positions WHERE status='open'"
    ).fetchall()
    if not open_positions:
        return True, ""

    # Nur gleichgerichtete Positionen prüfen (LONG korreliert mit LONG, SHORT mit SHORT)
    relevant = [p for p in open_positions if p["direction"] == direction]
    if not relevant:
        return True, ""

    correlated_with = []
    for pos in relevant:
        corr = get_correlation(ticker, pos["ticker"])
        if corr is not None and abs(corr) > max_corr:
            correlated_with.append((pos["name"], pos["ticker"], corr))

    if correlated_with:
        names = ", ".join(f"{n} ({t}: {c:.2f})" for n, t, c in correlated_with)
        return False, f"Korrelation > {max_corr} mit: {names}"
    return True, ""


# ── Canonical Ticker Lookup ────────────────────────────────────────────
def get_canonical_ticker(con, ticker: str) -> str:
    """Prüft ob ein Ticker ein kanonisches Mapping hat (Duplikat/Fork).
    Z.B. YDX.MU → NBIS, ARMK → ARM. Gibt target_ticker zurück oder
    den Original-Ticker wenn kein Mapping existiert."""
    row = con.execute(
        "SELECT target_ticker FROM canonical_tickers WHERE source_ticker=?",
        (ticker,)
    ).fetchone()
    if row:
        return row["target_ticker"]
    return ticker


EXOTIC_ENTRY_SUFFIXES = (".F", ".MU", ".SG")


def entry_gate_reason(candidate, direction, ticker, technical,
                      liquidity_passed, canonical_ticker):
    """Return the deterministic hard-gate reason, or ``None`` when tradable.

    Momentum is the entry gate. Sentiment/conviction is deliberately absent:
    it ranks candidates only after their direction is price-confirmed.
    """
    if (not technical or not liquidity_passed or
            (ticker.endswith(EXOTIC_ENTRY_SUFFIXES) and canonical_ticker == ticker)):
        return "liquidity-gate"

    weekly_trend = technical.get("weekly_trend", "neutral")
    tech_direction = technical.get("direction", "NEUTRAL")
    if direction == "LONG" and not (
            weekly_trend == "bullish" and tech_direction == "LONG"):
        return "momentum-gate"
    if direction == "SHORT" and not (
            weekly_trend == "bearish" and tech_direction == "SHORT"):
        return "momentum-gate"
    return None


# Quellenabhaengige Mindest-Mentions (08.09.2026).
#
# `min_mentions >= 2` war das bindende Entry-Kriterium: von 23 Kandidaten mit
# Conviction >= 0.65 passierten nur 2, am Ende blieb 0 — die Pipeline meldete
# taeglich "Keine Watchlist-Kandidaten" bei 79% Cash. Ursache ist nicht die
# Schwelle an sich, sondern dass sie auf ALLE Quellen gleich angewandt wurde:
# der Screener schreibt genau eine Zeile pro Ticker und Tag und konnte sie
# strukturell nie erreichen.
#
# Die Bedingung ist bewusst NICHT "min_mentions global auf 1": das liesse
# genau das Verlustband wieder herein (Einzel-Mentions von Meinungsquellen,
# 29 Trades / -1.168 EUR). Gemessen an der Live-DB: 0 -> 6 Kandidaten mit der
# Quellenregel, 0 -> 13 bei pauschalem min_mentions=1.
_DET_PLACEHOLDERS = ",".join("?" * len(DETERMINISTIC_CHANNELS))
# 19.09.2026 — zweite Bedingung ergaenzt: mindestens N VERSCHIEDENE Kanaele.
#
# Befund: mention_count zaehlt ERWAEHNUNGEN, nicht QUELLEN. Zwei Beitraege
# desselben Kanals an zwei Tagen erfuellen `mention_count >= 2` — das ist keine
# unabhaengige Bestaetigung, sondern derselbe Sprecher zweimal. In der aktuellen
# Watchlist passieren 32 von 76 Eintraegen das Gate mit EINEM einzigen Kanal.
# Die 18 realisierten Einzelquellen-Trades brachten meanR -0.288 (WR 22%) gegen
# +0.024 (WR 43%) bei Mehrfachbestaetigung; p=0.12, also richtungsweisend und
# nicht bewiesen — deshalb steht der Schalter per Default AUS (Wert 1).
#
# Die deterministische Ausnahme bleibt bestehen: ein Screener ist keine Meinung,
# die man bestaetigen muesste, sondern eine Regel.
MENTIONS_CLAUSE = f"""
            AND (w.mention_count >= ?
                 OR (w.mention_count >= ?
                     AND EXISTS (SELECT 1 FROM json_each(w.channels)
                                 WHERE json_each.value IN ({_DET_PLACEHOLDERS}))))
            AND ((SELECT COUNT(DISTINCT json_each.value)
                  FROM json_each(w.channels)) >= ?
                 OR EXISTS (SELECT 1 FROM json_each(w.channels)
                            WHERE json_each.value IN ({_DET_PLACEHOLDERS})))
"""


def _mentions_params(min_mentions, min_distinct=None):
    """Parameter zu MENTIONS_CLAUSE, in der Reihenfolge der Platzhalter.

    ``min_distinct`` = geforderte Zahl VERSCHIEDENER Kanaele (Default 1 = aus).
    """
    cfg_val = min_distinct if min_distinct is not None else 1
    return [min_mentions, MIN_MENTIONS_DETERMINISTIC, *DETERMINISTIC_CHANNELS,
            cfg_val, *DETERMINISTIC_CHANNELS]


# Untergrenze fuer die kombinierte Groessen-Bremse.
#
# Vorher wirkten Drawdown, Sektor-Regime, VIX und Probation MULTIPLIKATIV:
# 0.65 x 0.5 x 0.5 = 0.16 — ein valider Kandidat schrumpfte auf 16% der
# Basisgroesse und fiel dann unter die 200-EUR-Mindestgroesse, wo er stumm
# verworfen wurde (das neue Gate `size-below-minimum` macht genau das sichtbar).
# Jetzt werden die Reduktionen ADDIERT und am Floor abgeschnitten: mehrere
# Bremsen verstaerken sich, koennen den Trade aber nicht rechnerisch ausloeschen.
# Wer bei -18% Drawdown im Sideways-Sektor nicht handeln will, soll das ueber
# ein Gate entscheiden, nicht ueber eine Multiplikation gegen null.
SIZE_BRAKE_FLOOR = 0.40


def combine_size_brakes(factors, floor=SIZE_BRAKE_FLOOR):
    """Kombiniert Groessen-Bremsen additiv statt multiplikativ.

    factors: Iterable von (label, faktor) mit faktor in (0, 1].
    Rueckgabe: (kombinierter_faktor, [labels der wirksamen Bremsen])
    """
    reduction = 0.0
    labels = []
    for label, f in factors:
        if f is not None and f < 1.0:
            reduction += (1.0 - f)
            labels.append(f"{label} ({f:.0%})")
    if not labels:
        return 1.0, []
    return max(floor, 1.0 - reduction), labels


def open_new_positions(con, cfg):
    """Öffnet neue Positionen aus der Watchlist (LONG + SHORT)."""
    # ── Drawdown-Notbremse + Graduierte Reduzierung ─────────────────
    drawdown_pct, dd_action, dd_params = check_drawdown(con)
    if dd_action == "close_all":
        n_open = con.execute("SELECT COUNT(*) FROM positions WHERE status='open'").fetchone()[0]
        if n_open == 0:
            # K1: Notbremse bleibt aktiv (keine neuen Entries), aber kein wiederholter Alarm
            # und kein erneutes close_all. K1b: nach Ablauf des Cooldowns wird der
            # Referenzwert (ATH) auf den aktuellen Depotwert gesetzt, dann geht es normal weiter.
            if _maybe_reset_drawdown_reference(con, cfg):
                drawdown_pct, dd_action, dd_params = check_drawdown(con)
            else:
                print(f"  🛑 Drawdown -{drawdown_pct:.1%} vom ATH: Notbremse aktiv, keine offenen "
                      f"Positionen, keine neuen Entries.", flush=True)
                return
    if dd_action == "close_all":
        print(f"  🚨 DRAWDOWN NOTBREMSE: -{drawdown_pct:.1%} vom ATH → ALLE Positionen schließen!", flush=True)
        send_telegram(f"🚨 DRAWDOWN NOTBREMSE\n-{drawdown_pct:.1%} vom ATH\nAlle Positionen werden geschlossen!")
        _emergency_close_all(con, cfg)
        return

    # Graduierte Drawdown-Reduzierung (ersetzt alten no_entry-Stopp)
    dd_size_factor = dd_params["size_factor"]
    dd_min_confidence = dd_params["min_confidence"]
    dd_max_positions = dd_params["max_positions"]

    if dd_size_factor < 1.0:
        print(f"  📉 Drawdown -{drawdown_pct:.1%} vom ATH → Size {dd_size_factor:.0%}, "
              f"Confidence ≥{dd_min_confidence:.0%}, Max {dd_max_positions} Positionen",
              flush=True)
    elif drawdown_pct > 0.05:
        print(f"  📉 Drawdown: -{drawdown_pct:.1%} vom ATH (noch OK)", flush=True)

    macro, regime = get_macro_signal()
    print(f"  🌍 Makro: {macro.upper()} | Regime: {regime.upper()}", flush=True)

    # Makro-Filter: Bei Bearish+Bear keine neuen LONGs
    allow_long = not (macro == "bearish" and regime == "bear")
    # SHORT erlaubt bei Bear oder neutral
    allow_short = regime in ("bear", "sideways") or macro in ("bearish", "neutral")

    if macro == "bearish":
        print("  ⚠️  Makro BEARISH – fahre mit reduzierter Conviction fort", flush=True)

    # Phase 5.3: Dynamische Max-Positionen basierend auf Regime + Drawdown
    base_max = dd_max_positions  # Vom Drawdown bestimmt (12%-Stufen)
    if regime == "bear":
        effective_max_long  = min(base_max, 4)   # Max 4 LONG im Bear-Markt
        effective_max_short = 4                   # SHORT-Slots erhöhen
    elif regime == "bull":
        effective_max_long  = base_max            # Volle Slots im Bull-Markt
        effective_max_short = 2                   # Wenig SHORT nötig
    else:  # sideways
        effective_max_long  = 6
        effective_max_short = 3

    # Tatsächlich offene Long/Short Counts
    open_long_count = con.execute(
        "SELECT COUNT(*) FROM positions WHERE status='open' AND direction='LONG'"
    ).fetchone()[0]
    # 28.09.2026: YT-Fade-Positionen haben eigene Slots/Budget (s. unten) und
    # duerfen die regulaeren SHORT-Slots nicht belegen.
    open_short_count = con.execute(
        "SELECT COUNT(*) FROM positions WHERE status='open' AND direction='SHORT' "
        "AND exit_mode IS NULL"
    ).fetchone()[0]
    open_count = open_long_count + open_short_count

    if open_count >= base_max:
        print(f"  📊 Max. Positionen ({base_max}) erreicht")
        return

    print(f"  📐 Regime {regime.upper()}: Max LONG={effective_max_long}, MAX SHORT={effective_max_short} "
          f"| Offen: {open_long_count}L / {open_short_count}S", flush=True)

    # Portfolio-Value LIVE aus DB lesen
    portfolio_row = con.execute("SELECT cash, total_value FROM portfolio WHERE id=1").fetchone()
    cash = portfolio_row["cash"]
    portfolio_value = portfolio_row["total_value"] or cfg["starting_capital"]

    # Cash-Reserve prüfen
    min_cash = max(cfg.get("min_cash_reserve", 1500), portfolio_value * 0.15)
    if cash <= min_cash:
        print(f"  💰 Cash-Reserve geschützt: {cash:.0f}€ ≤ {min_cash:.0f}€ Minimum")
        return

    # Budget-Limit: Max 70% des Portfolios investieren
    max_total_invested = portfolio_value * cfg.get("max_portfolio_allocation", 0.70)
    currently_invested = sum(
        r["position_size"] for r in con.execute(
            "SELECT position_size FROM positions WHERE status='open'"
        ).fetchall()
    )
    remaining_budget = max(0, max_total_invested - currently_invested)

    if remaining_budget <= 0:
        print(f"  💰 Budget-Limit erreicht: {currently_invested:.0f}€/{max_total_invested:.0f}€ investiert")
        return

    # Bereits offene Ticker
    open_tickers = {r["ticker"] for r in con.execute(
        "SELECT ticker FROM positions WHERE status='open'"
    ).fetchall()}

    # Sektor-Exposure für offene Positionen (JOIN auf companies)
    sector_exposure = {}
    for r in con.execute("""
        SELECT COALESCE(c.sector, 'Other') as sector, SUM(p.position_size) as exposure
        FROM positions p
        LEFT JOIN companies c ON c.ticker = p.ticker
        WHERE p.status='open'
        GROUP BY sector
    """).fetchall():
        sector_exposure[r["sector"]] = r["exposure"] or 0

    # ── Committee-Kontext: offene Positionen als kompakter Text ────────────
    # Bewusst EINE Query VOR dem Loop (nicht pro Kandidat) – der Entry-Loop
    # läuft unter der äußeren Connection, zusätzliche Queries im Loop sind
    # eine bekannte Lock-Quelle in diesem Projekt.
    committee_positions_text = "  - keine"
    try:
        _pos_rows = con.execute("""
            SELECT ticker, name, direction, position_size, entry_price, entry_date
            FROM positions WHERE status='open' ORDER BY position_size DESC
        """).fetchall()
        if _pos_rows:
            committee_positions_text = "\n".join(
                f"  - {r['name']} ({r['ticker']}) {r['direction']}: "
                f"{(r['position_size'] or 0):.0f} EUR, Entry {(r['entry_date'] or '')[:10]} "
                f"@ {(r['entry_price'] or 0):.2f}"
                for r in _pos_rows
            )
    except Exception as e:
        log.warning("Committee-Positionskontext konnte nicht geladen werden: %s", e)

    committee_checks_done = 0

    # Heute bereits gehandelte Ticker (24h-Sperre korrekt per datetime)
    cutoff_24h = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M")
    recent_tickers = {r["ticker"] for r in con.execute(
        "SELECT ticker FROM positions WHERE entry_date >= ?", (cutoff_24h,)
    ).fetchall()}

    # Aktuell investierte Anteile nach Richtung
    long_invested = sum(
        r["position_size"] for r in con.execute(
            "SELECT position_size FROM positions WHERE status='open' AND direction='LONG'"
        ).fetchall()
    )
    short_invested = sum(
        r["position_size"] for r in con.execute(
            "SELECT position_size FROM positions WHERE status='open' AND direction='SHORT' "
            "AND exit_mode IS NULL"
        ).fetchall()
    )

    max_long = portfolio_value * cfg.get("max_long_allocation", 0.70)
    max_short = portfolio_value * cfg.get("max_short_allocation", 0.30)

    # YT-Fade (28.09.2026): LONG-Kandidaten, deren Quelle rein YouTube ist,
    # durchlaufen ALLE LONG-Gates unveraendert (= genau die Menge, die die
    # Probe untersucht hat) und werden erst vor dem Eroeffnen zum SHORT.
    fade_on = bool(cfg.get("yt_fade_enabled"))
    _fade_rows = con.execute(
        "SELECT position_size FROM positions WHERE status='open' AND exit_mode=?",
        (YT_FADE_MODE,)
    ).fetchall()
    fade_open = len(_fade_rows)
    fade_invested = sum(r["position_size"] for r in _fade_rows)
    max_fade = portfolio_value * cfg.get("yt_fade_max_allocation", 0.50)

    # Kandidaten laden (LONG + SHORT)
    candidates_long = []
    candidates_short = []

    if allow_long and open_long_count < effective_max_long:
        candidates_long = con.execute(f"""
            SELECT w.*,
                   json_array_length(channels) as channel_count
            FROM watchlist w
            WHERE w.status = 'watching'
            AND w.conviction_score >= ?
            {MENTIONS_CLAUSE}
            AND w.tech_score >= ?
            AND w.tech_direction = 'LONG'
            AND w.ticker IS NOT NULL
        """, (
            cfg.get("min_conviction", 0.60),
            *_mentions_params(cfg.get("min_mentions", 2),
                              cfg.get("min_distinct_channels", 1)),
            dd_min_confidence,  # Drawdown-abhängig: 0.70/0.75/0.80
        )).fetchall()

    if allow_short and open_short_count < effective_max_short:
        candidates_short = con.execute(f"""
            SELECT w.*,
                   json_array_length(channels) as channel_count
            FROM watchlist w
            WHERE w.status = 'watching'
            AND w.conviction_score_bear >= ?
            {MENTIONS_CLAUSE}
            AND w.tech_score IS NOT NULL
            AND w.tech_direction = 'SHORT'
            AND w.ticker IS NOT NULL
        """, (
            cfg.get("min_confidence_short", 0.65),   # BUGFIX: war 0.5, jetzt konsistent
            *_mentions_params(cfg.get("min_mentions_short", 2),
                              cfg.get("min_distinct_channels", 1)),
        )).fetchall()

    all_candidates = []
    for c in candidates_long:
        all_candidates.append((c, "LONG"))
    for c in candidates_short:
        all_candidates.append((c, "SHORT"))

    if not all_candidates:
        print("  ℹ Keine Watchlist-Kandidaten die alle Kriterien erfüllen.")
        return

    # Sektor-Blacklist aktualisieren (14d P&L Auswertung)
    cfg = update_sector_blacklist(con, cfg)

    # #6: Richtungsabhängige Conviction. LONG nutzt conviction_score (bullish),
    # SHORT nutzt conviction_score_bear (bearish). Vorher wurde durchgängig die
    # bullishe Conviction für Ranking, Sizing und den X-Sentiment-Gate genommen.
    def _dir_conviction(c, direction):
        if direction == "SHORT":
            v = c["conviction_score_bear"] if "conviction_score_bear" in c.keys() else None
        else:
            v = c["conviction_score"] if "conviction_score" in c.keys() else None
        return v or 0

    # Priority Score berechnen
    def priority_score(item):
        c, direction = item
        channels = json.loads(c["channels"] or "[]")
        unique_channels = len(set(channels))
        channel_diversity = min(unique_channels / 3, 1.0)

        try:
            last_seen = datetime.strptime(c["last_seen"], "%Y-%m-%d")
            days_ago  = (datetime.now() - last_seen).days
            recency   = max(0, 1 - days_ago / 30)
        except Exception:
            recency = 0

        conv = _dir_conviction(c, direction)
        tech = c["tech_score"] or 0
        # #6: Für SHORT ist ein NIEDRIGER tech_score (bearishe Technik) das stärkere
        # Signal → invertieren, damit das Ranking die besten Shorts oben hat.
        tech_component = (1.0 - tech) if direction == "SHORT" else tech

        score = (
            conv            * 0.40 +
            tech_component  * 0.40 +
            channel_diversity * 0.20
        )
        tiebreaker = (
            recency                      * 0.001 +
            tech_component               * 0.0001 +
            min(c["mention_count"], 10)  * 0.00001
        )
        return score + tiebreaker

    all_candidates.sort(key=priority_score, reverse=True)

    # P1 (30.09.2026): Vorher galt hier cfg["max_positions"] (8) statt des Drawdown-Limits (base_max), und die
    # Grenzen je Richtung (effective_max_long/short) wurden nur VOR dem Laden der Kandidaten geprueft. In einem Lauf
    # konnten dadurch bis zu 8 Positionen und mehr LONG/SHORT entstehen, als Drawdown-Matrix und Regime erlauben.
    # Jetzt zaehlt der Loop je Richtung mit (YT-Fade hat eigene Slots/Budget, s. Allokations-Limit).
    slots_available = min(cfg["max_positions"], base_max) - open_count
    _direction_full_noted = set()
    opened = 0

    for c, direction in all_candidates:
        if opened >= slots_available:
            break

        ticker = c["ticker"]
        cand_conviction = _dir_conviction(c, direction)   # #6: LONG=bullish, SHORT=bearish

        # Pro-Iteration-Defaults, damit _skip() auch VOR der Preisabfrage
        # aufgerufen werden kann (siehe unten).
        current_price = atr = None
        ticker_sector = "Other"
        crabel = None
        sector_regime = None       # P2: fuer would_sl in blocked_entries (vor der Sektor-Abfrage: global)

        def _skip(gate, level=None):
            """Kandidat verwerfen UND den Grund in blocked_entries protokollieren.

            FIX 08.09.2026: Vorher protokollierten nur drei der ~20 `continue`-Pfade
            (crabel, sector-regime-bear, momentum/liquidity). In der Live-DB stand
            deshalb ausschliesslich `gate='crabel'` — die Counterfactual-Auswertung,
            die die Gates rechtfertigen soll, hatte fuer alle anderen keine
            Datenbasis, und es war nicht feststellbar, WO der Kandidatenstrom
            versiegt. Jetzt bekommt jeder Abbruch eine Zeile; das UNIQUE
            (ticker, direction, block_date, gate) haelt Mehrfachlaeufe pro Tag
            zusammen. Reines Logging, trifft keine Entscheidung.
            """
            log_blocked_entry(con, c, ticker, direction, gate,
                              current_price, atr, ticker_sector,
                              cand_conviction, crabel, level, sector_regime=sector_regime)

        # wie "OpenAI"/"Anthropic" als CRYPTOCURRENCY-Ticker getradet werden.
        # yfinance liefert fuer XYZ-USD echte Preise/Volumen – Liquiditaetsfilter
        # blockt das nicht zuverlaessig.
        if ticker and (ticker.endswith(('-USD', '-EUR', '-USDT', '-BTC')) or '/' in ticker):
            print(f"  🚫 {c['name']}: Krypto-Ticker {ticker} – uebersprungen")
            _skip("crypto-ticker")
            continue

        channels = json.loads(c["channels"] or "[]")
        unique_channels = len(set(channels))
        is_fade = (fade_on and direction == "LONG"
                   and _derive_signal_source(channels) == "youtube")

        # P1: Grenzen je Richtung auch innerhalb des Laufs. Kein blocked_entries-Eintrag (wie der fruehere break).
        if not is_fade:
            _cap = effective_max_long if direction == "LONG" else effective_max_short
            _now = open_long_count if direction == "LONG" else open_short_count
            if _now >= _cap:
                if direction not in _direction_full_noted:
                    _direction_full_noted.add(direction)
                    print(f"  📐 Max. {direction}-Positionen ({_cap}) in diesem Lauf erreicht", flush=True)
                continue

        # Filter
        if ticker in open_tickers:
            # Position laeuft bereits – kein geblockter Entry, sondern ein Duplikat.
            # Bewusst NICHT geloggt, sonst floodet es blocked_entries taeglich.
            continue
        if ticker in recent_tickers:
            _skip("cooldown-24h")
            continue

        # Makro-Filter für SHORT
        if direction == "SHORT" and macro == "bullish" and regime == "bull":
            print(f"  ⛔ {c['name']}: SHORT nicht erlaubt bei BULLISH + BULL-Regime")
            _skip("macro-short")
            continue

        # Preis/ATR und Sektor werden vor den harten Entry-Gates benoetigt, damit
        # auch geblockte Kandidaten vollstaendig in blocked_entries landen.
        current_price, atr = get_current_price_and_atr(ticker)
        if not current_price or not atr or math.isnan(current_price) or math.isnan(atr):
            current_price = atr = None      # _skip schreibt dann NULL-Levels
            _skip("no-price-data")
            continue

        ticker_sector = "Other"
        ticker_industry = None
        sector_row = con.execute(
            "SELECT sector, industry FROM companies WHERE ticker=?", (ticker,)
        ).fetchone()
        if sector_row and sector_row["sector"]:
            ticker_sector = sector_row["sector"]
            ticker_industry = sector_row["industry"]

        # ── SEKTOR-REGIME-FILTER (06.09.2026): Hybrid pro Kandidat-Sektor ──
        # Statt globalem SPY-Regime nutzt jeder Kandidat das Regime SEINES Sektors.
        # Edelmetall-Minen (Gold/Silber) → GDX-Regime; sonst Sektor-ETF-Regime.
        regime_key = sector_regime_key(ticker_sector, ticker_industry)
        sector_regime = get_sector_regime(regime_key, con)  # aus config
        sector_size_factor = 1.0
        if direction == "LONG":
            if sector_regime == "bear":
                print(f"  ⛔ {c['name']}: Sektor {regime_key} = {sector_regime.upper()} "
                      f"→ kein LONG (Sektor-Regime)", flush=True)
                _skip("sector-regime-bear")
                continue
            elif sector_regime == "sideways":
                sector_size_factor = 0.5
                print(f"  📐 {c['name']}: Sektor {regime_key} = {sector_regime.upper()} "
                      f"→ Size 50%", flush=True)
        elif direction == "SHORT":
            if sector_regime == "bull":
                print(f"  ⛔ {c['name']}: Sektor {regime_key} = {sector_regime.upper()} "
                      f"→ kein SHORT (Sektor-Regime)", flush=True)
                _skip("sector-regime-bull")
                continue
            elif sector_regime == "sideways":
                sector_size_factor = 0.5
                print(f"  📐 {c['name']}: Sektor {regime_key} = {sector_regime.upper()} "
                      f"→ Size 50%", flush=True)

        canonical_ticker = get_canonical_ticker(con, ticker)
        technical = get_technical_score(canonical_ticker)
        liquidity_passed = passes_liquidity_filter(
            canonical_ticker, cfg.get("min_liquidity_eur", 500000)
        )
        gate_reason = entry_gate_reason(
            c, direction, ticker, technical, liquidity_passed, canonical_ticker
        )
        if gate_reason:
            print(f"  {'📈' if gate_reason == 'momentum-gate' else '💧'} "
                  f"{c['name']}: {gate_reason} → Entry geblockt", flush=True)
            _skip(gate_reason)
            continue

        # Short-Thesis Score: min. 2 von 4 Kriterien nötig
        if direction == "SHORT":
            short_score, short_reasons = check_short_thesis(
                con, ticker, c["conviction_score_bear"] or 0, cfg
            )
            if short_score < 2:
                print(f"  📊 {c['name']}: SHORT-Thesis Score {short_score}/4 "
                      f"(mind. 2 nötig) → übersprungen")
                _skip("short-thesis")
                continue
            print(f"  ✅ SHORT-Thesis {short_score}/4: {', '.join(short_reasons)}", flush=True)


        # Allokations-Limit pro Richtung
        if is_fade:
            if (fade_open >= cfg.get("yt_fade_max_open", 6)
                    or fade_invested >= max_fade):
                print(f"  💰 YT-Fade-Budget voll ({fade_open} offen, "
                      f"{fade_invested:.0f}€/{max_fade:.0f}€)")
                _skip("allocation-yt-fade")
                continue
        elif direction == "LONG" and long_invested >= max_long:
            print(f"  💰 LONG-Allokation voll ({long_invested:.0f}€/{max_long:.0f}€)")
            _skip("allocation-long")
            continue
        if direction == "SHORT" and short_invested >= max_short:
            print(f"  💰 SHORT-Allokation voll ({short_invested:.0f}€/{max_short:.0f}€)")
            _skip("allocation-short")
            continue

        # Sektor-Check: Blacklist + Probation

        sector_ok, is_probation, sector_reason = is_sector_allowed(ticker_sector, con, cfg)
        if not sector_ok:
            print(f"  🚫 {c['name']}: {sector_reason}")
            _skip("sector-blacklist")
            continue
        if is_probation:
            probation_factor = cfg.get("sector_probation_size_pct", 0.5)
            print(f"  🧪 {c['name']}: {sector_reason} (Faktor: {probation_factor:.0%})")
        
        # Correlation Filter: Kein Einstieg wenn zu stark korreliert mit offenen Positionen
        corr_ok, corr_reason = check_correlation_with_open(con, ticker, direction, cfg)
        if not corr_ok:
            print(f"  🔗 {c['name']}: {corr_reason}")
            _skip("correlation")
            continue


        # Earnings-Blackout
        if has_upcoming_earnings(ticker, cfg.get("earnings_blackout_days", 5)):
            print(f"  📅 {c['name']}: Earnings in <{cfg.get('earnings_blackout_days', 5)} Tagen – überspringe")
            _skip("earnings-blackout")
            continue

        # Makro-Event-Blackout (FIX b 09.08., glm-Review): systemweite US-Events
        # (NFP/FOMC/CPI) verursachen Tag-0-Gaps — blocke den Entry am Event-Tag.
        if is_macro_event_day():
            print(f"  🌎 {c['name']}: US-Makro-Event heute (NFP/FOMC/CPI) – überspringe Entry")
            _skip("macro-event-day")
            continue

        # Loop 3: Pre-Entry Validation Gate – Segment-Historie prüfen
        seg_ok, seg_reason = check_segment_performance(con, ticker, direction, cand_conviction)
        if not seg_ok:
            # M4 (30.09.2026): entry_conviction_score wird jetzt gespeichert, segment_performance füllt sich
            # damit. Die Conviction hat laut Probe vom 25.09. keine Vorhersagekraft; das Gate bleibt deshalb
            # ein Hinweis, solange cfg["segment_gate_enforce"] nicht ausdrücklich True ist.
            if cfg.get("segment_gate_enforce", False):
                print(f"  🚫 {c['name']}: {seg_reason}")
                _skip("segment-history")
                continue
            print(f"  ℹ️ {c['name']}: {seg_reason} (nur Hinweis, Gate nicht scharf)")

        # X Breaking-News-Check: Negative Breaking News → kein Entry (via twitterapi.io)
        # Nur für HIGH-Conviction (spart X-API-Calls für schwächere Kandidaten)
        if cand_conviction >= cfg.get("conviction_high", 0.80):
            try:
                from xsearch_helper import breaking_news_check
                has_breaking, summary = breaking_news_check(ticker, c["name"])
                if has_breaking:
                    print(f"  🐦 {c['name']}: X meldet negative Breaking News → Entry abgebrochen")
                    print(f"     {summary}", flush=True)
                    _skip("breaking-news")
                    continue
            except Exception:
                pass  # X-Fehler stoppen den Entry nicht

        # Last30days Gate: Shadow Validator — prüft News-Sentiment
        if cand_conviction >= cfg.get("conviction_high", 0.80):
            try:
                import subprocess
                script = os.path.join(os.path.dirname(__file__), "last30days_gate.py")
                if os.path.exists(script):
                    r = subprocess.run(
                        ["python3", script, ticker, "--name", c["name"]],
                        capture_output=True, text=True, timeout=15
                    )
                    if r.returncode == 2:
                        print(f"  📰 {c['name']}: Last30days-Gate BLOCK (" 
                              f"stark negative News) → Entry abgebrochen", flush=True)
                        _skip("last30days")
                        continue
                    elif r.returncode == 1:
                        print(f"  📰 {c['name']}: Last30days-Gate WARNING "
                              f"(negative News-Stimmung im Markt)", flush=True)
                    # returncode 0 = OK, kein Eingriff
            except Exception:
                pass  # Gate-Fehler stoppen den Entry nicht


        # Overnight-Gap-Filter (FIX b 09.08., glm-Review): blockt Entry wenn der
        # letzte Close weit vom Vortagesschluss entfernt ist (Earnings-/News-Gap).
        # Verhindert "Kauf nach Gap" — klarer Tag-0-Verlierer-Verursacher.
        try:
            _cur, _prev = get_overnight_gap_inputs(ticker)
            if has_overnight_gap(_cur, atr, _prev):
                print(f"  ↔️ {c['name']}: Overnight-Gap (Open {_cur:.2f} vs Vortagsschluss {_prev:.2f}) – überspringe Entry")
                _skip("overnight-gap")
                continue
        except Exception:
            pass  # Gap-Check-Fehler stoppen den Entry nicht (fail-open)

        # Crabel Breakout-Bestätigung (EOD-Adaption des Opening Range Breakout)
        # Kein Entry mitten in der Kompression: Nach einem Kontraktions-Tag
        # (NR4/NR7/ID) muss der Kurs das Vortages-Extrem + Stretch durchbrochen
        # haben, sonst warten wir auf die Bestätigung (Kandidat bleibt auf der
        # Watchlist und wird beim nächsten Lauf erneut geprüft).
        # Alle Level in Heimwährung des Tickers – konsistent zu current_price.
        #
        # crabel wird IMMER geholt (auch bei gate_mode='off'): der State wandert
        # als crabel_at_entry in positions und ist die Basis der späteren
        # Kohorten-Auswertung. Kostet nichts – get_crabel_patterns() liest aus
        # dem Preis-Cache, der durch get_current_price_and_atr() eben gefüllt wurde.
        gate_mode = cfg.get("crabel_gate_mode", "contraction")
        crabel = get_crabel_patterns(
            ticker, stretch_len=int(cfg.get("crabel_stretch_len", 10))
        )
        if crabel and gate_mode in ("contraction", "always"):
            if gate_mode == "always" or crabel["contraction"]:
                pat = "+".join(crabel["patterns"]) or "kein Pattern"
                blocked, level = False, None
                if direction == "LONG" and current_price < crabel["breakout_long_level"]:
                    blocked, level = True, crabel["breakout_long_level"]
                    print(f"  📏 {c['name']}: Crabel-Gate LONG [{pat}] – "
                          f"Kurs {current_price:.2f} < Breakout-Level "
                          f"{level:.2f} (Vortages-High {crabel['ref_high']:.2f} "
                          f"+ Stretch {crabel['stretch']:.2f}) → warte auf Bestätigung",
                          flush=True)
                elif direction == "SHORT" and current_price > crabel["breakout_short_level"]:
                    blocked, level = True, crabel["breakout_short_level"]
                    print(f"  📏 {c['name']}: Crabel-Gate SHORT [{pat}] – "
                          f"Kurs {current_price:.2f} > Breakout-Level "
                          f"{level:.2f} (Vortages-Low {crabel['ref_low']:.2f} "
                          f"− Stretch {crabel['stretch']:.2f}) → warte auf Bestätigung",
                          flush=True)
                if blocked:
                    _skip("crabel", level)
                    continue
                if crabel["contraction"]:
                    print(f"  📏 {c['name']}: Crabel-Breakout bestätigt "
                          f"nach [{pat}] ✓", flush=True)

        # ── Investment Committee (Rollen-Sprint R1) ─────────────────────────
        # Position im Loop bewusst hier: NACH allen billigen deterministischen
        # Gates (Weekly Trend, Allokation, Sektor, Korrelation, Liquidität,
        # Earnings, Segment, Breaking News, Crabel) und VOR dem Sizing. So
        # zahlen wir LLM-Kosten nur für Kandidaten, die sonst tatsächlich
        # gekauft würden.
        #
        # Fail-Open ist Pflicht: jeder Fehler-, Timeout- oder Budget-Pfad
        # führt zum heutigen Verhalten (Entry findet statt).
        committee_size_factor = 1.0
        committee_log_id = None
        if cfg.get("committee_enabled", True):
            if committee_checks_done >= cfg.get("committee_max_checks_per_run", 6):
                print(f"  🏛 {c['name']}: Committee-Limit "
                      f"({cfg.get('committee_max_checks_per_run', 6)}/Lauf) erreicht "
                      f"→ ohne Committee (Fail-Open)", flush=True)
            else:
                try:
                    from roles import budget as _role_budget
                    from roles import committee as _committee
                    _today_iso = datetime.now().strftime("%Y-%m-%d")
                    if _role_budget.check_and_reserve(con, "committee", _today_iso):
                        _ctx = {
                            "mode": cfg.get("committee_mode", "shadow"),
                            "regime": regime,
                            "macro": macro,
                            "sector_exposure": sector_exposure,
                            "open_positions_text": committee_positions_text,
                            "current_price": current_price,
                            "atr": atr,
                            "crabel": crabel,
                            "ticker_sector": ticker_sector,
                            "portfolio_value": portfolio_value,
                            "drawdown_pct": drawdown_pct,
                        }
                        cres = _committee.run_committee(con, c, direction, _ctx)
                        committee_checks_done += 1
                        committee_log_id = cres.get("log_id")
                        verdict = cres.get("final_verdict")

                        if verdict == "VETO":
                            if cfg.get("committee_mode") == "active":
                                print(f"  🏛 {c['name']}: Committee-VETO → Entry geblockt",
                                      flush=True)
                                _skip("committee")
                                send_telegram(
                                    f"🏛 <b>COMMITTEE-VETO: {c['name']} ({ticker})</b>\n"
                                    f"Richtung: {direction}\n"
                                    f"Risk: {(cres.get('risk') or {}).get('rationale', '–')}\n"
                                    f"Bear: {(cres.get('bear') or {}).get('dealbreaker_reason', '–')}"
                                )
                                # committee_log.entry_happened bleibt 0
                                continue
                            else:
                                print(f"  🏛 {c['name']}: Committee-VETO "
                                      f"(SHADOW – Entry läuft weiter)", flush=True)
                        elif verdict == "REDUCE":
                            if cfg.get("committee_mode") == "active":
                                committee_size_factor = cres.get("size_factor", 1.0)
                                print(f"  🏛 {c['name']}: Committee-REDUCE → Size "
                                      f"×{committee_size_factor:.2f}", flush=True)
                            else:
                                print(f"  🏛 {c['name']}: Committee-REDUCE "
                                      f"×{cres.get('size_factor', 1.0):.2f} "
                                      f"(SHADOW – ohne Wirkung)", flush=True)
                        elif verdict == "APPROVE":
                            print(f"  🏛 {c['name']}: Committee-APPROVE", flush=True)
                        else:
                            print(f"  🏛 {c['name']}: Committee ERROR → Fail-Open",
                                  flush=True)
                except Exception as e:
                    # Darf NIE den Entry-Loop stoppen.
                    log.warning("Committee fehlgeschlagen (%s): %s", ticker, e)
                    print(f"  🏛 {c['name']}: Committee-Fehler ({e}) → Fail-Open",
                          flush=True)

        # VIX-Halving: Bei VIX > 30 Positionsgröße halbieren
        vix_factor, _vix_now = vix_size_factor(con)
        if vix_factor < 1.0:
            print(f"  ⚠️  VIX={_vix_now:.0f} > {VIX_HALVING_THRESHOLD:.0f} → Positionsgröße halbiert",
                  flush=True)

        # ── Position Sizing (08.09.2026 neu gefasst) ────────────────────────
        # Die Basisgroesse ist fuer alle Kandidaten gleich. Die Conviction wird
        # weiterhin berechnet und fliesst in priority_score (Reihenfolge) und in
        # die Entry-Gates ein — aber NICHT mehr in die Groesse. Begruendung und
        # Gegenrechnung stehen bei DEFAULT_CONFIG["max_position_pct"].
        conviction = _dir_conviction(c, direction)   # #6: LONG=bullish, SHORT=bearish
        conviction = apply_regime_filter(conviction, direction, regime)

        pct = cfg.get("max_position_pct", 0.125)
        sizing_label = "BASIS"

        # Bremsen additiv kombinieren, am Floor abgeschnitten.
        brake, brake_labels = combine_size_brakes(
            [
                ("VIX",           vix_factor),
                ("Probation",     probation_factor if is_probation else 1.0),
                ("Drawdown",      dd_size_factor),
                ("Sektor-Regime", sector_size_factor),
                ("Committee",     committee_size_factor),
            ],
            floor=cfg.get("size_brake_floor", SIZE_BRAKE_FLOOR),
        )
        if brake_labels:
            pct = pct * brake
            sizing_label += (f" | Bremse {brake:.0%} [" + ", ".join(brake_labels) + "]")

        # Volatilitätsbereinigtes Positionsgrößensystem (Risk-Parity)
        # Risiko pro Trade capped auf risk_pct_per_trade % des Gesamtportfolios
        risk_pct       = cfg.get("risk_pct_per_trade", 0.015)
        risk_amount    = portfolio_value * risk_pct
        # #9: Der reale SL kommt aus der Exit-Matrix (get_exit_config),
        # nicht aus cfg["atr_sl_multiplier"]. Sizing muss denselben
        # Multiplikator verwenden wie compute_sl_tp, sonst weicht das Ist-Risiko
        # pro Trade um bis zu ±33% vom Zielrisiko ab. FIX 16.08.: Matrix statt
        # Legacy get_asset_multipliers.
        _asset_type_for_sizing = get_asset_type(ticker_sector)
        # 06.09.2026: Sizing nutzt das SEKTOR-Regime (sector_regime aus dem Entry-Filter)
        # statt des globalen, damit SL-Abstand zum Sektor-Trend passt.
        # P2 (30.09.2026): Anfangs-Stop (compute_sl_tp unten) und Exit-Check nutzen jetzt dasselbe Regime.
        _regime, _vix = get_current_regime(con)
        _sl_regime = entry_regime(sector_regime, _regime)
        sl_multiplier  = get_exit_config(asset_type=_asset_type_for_sizing, regime=_sl_regime)["sl"]
        # ATR in EUR umrechnen (FX-aware) für korrektes Sizing
        atr_eur        = price_to_eur(atr, ticker)
        sl_distance_eur = sl_multiplier * atr_eur

        if sl_distance_eur > 0:
            vol_position_size = (risk_amount / sl_distance_eur) * price_to_eur(current_price, ticker)
            position_size = min(vol_position_size, pct * portfolio_value, cash, remaining_budget)
            sizing_label += f" | Vol-Adj (Risk: {risk_pct:.1%})"
        else:
            position_size = min(pct * portfolio_value, cash, remaining_budget)

        # Cash-Reserve intra-loop sichern (recheck nach vorangegangenen Eröffnungen)
        if cash - position_size < min_cash:
            position_size = max(0, cash - min_cash)

        print(f"  💰 Position Sizing: {sizing_label} = {position_size:.0f}€", flush=True)
        if position_size < 200:
            # Wichtig fuer die Diagnose: die multiplikative Bremskaskade (Drawdown x
            # Sektor-Regime x VIX x Probation) kann einen validen Kandidaten unter
            # die Mindestgroesse druecken. Das sah im Log bisher wie "kein Kandidat" aus.
            print(f"  🪙 {c['name']}: Positionsgröße {position_size:.0f}€ < 200€ "
                  f"(Bremskaskade) → übersprungen", flush=True)
            _skip("size-below-minimum")
            continue

        # Sektor-Exposure-Cap: max X% des Portfolios pro Sektor
        max_sector_exposure = cfg.get("max_sector_exposure_pct", 0.70)
        current_exposure = sector_exposure.get(ticker_sector, 0)
        new_exposure_pct = (current_exposure + position_size) / portfolio_value
        if new_exposure_pct > max_sector_exposure:
            print(f"  🏭 {c['name']}: Sektor '{ticker_sector}' Exposure-Limit erreicht "
                  f"({new_exposure_pct:.1%} > {max_sector_exposure:.0%}) "
                  f"[aktuell {current_exposure:.0f}€ + {position_size:.0f}€]")
            _skip("sector-exposure")
            continue

        # Slippage auf Entry anwenden
        # YT-Fade: ab hier ist der Kandidat ein SHORT (Gates liefen als LONG).
        trade_direction = "SHORT" if is_fade else direction
        effective_entry = apply_slippage(current_price, trade_direction, is_entry=True)

        # Commission abziehen und Stückzahl FX-korrekt berechnen
        position_size_after_commission = position_size - COMMISSION_EUR
        shares = position_size_in_shares(position_size_after_commission, effective_entry, ticker)

        # Asset-Typ bestimmen (für dynamische Exit-Regeln)
        asset_type = get_asset_type(ticker_sector)

        # SL/TP berechnen (asset_type- + regime-abhängig) – zentraler Helper,
        # damit blocked_entries.would_sl/would_tp und die Shadow-Simulation
        # garantiert dieselbe Formel benutzen. FIX 16.08.: get_exit_config
        # (Exit-Matrix) statt get_asset_multipliers (Legacy) — konsistent zu
        # active_exit_check. Regime aus DB (get_current_regime), Entry- und
        # Exit-Pfad teilen dieselbe Regimequelle.
        # P2 (30.09.2026): Sektor-Regime wie Sizing und Exit-Check (vorher globales Regime aus regime_history)
        sl, tp = compute_sl_tp(effective_entry, atr, asset_type, direction, regime=_sl_regime)
        if is_fade:
            # Weiter Notfallstop statt ATR-Stop (siehe exit_rules);
            # TP nur Anzeige — der Exit laeuft ueber die Haltedauer.
            sl = effective_entry * (1 + cfg.get("yt_fade_stop_pct", 0.40))
            tp = effective_entry * 0.5

        sl_pct = abs(effective_entry - sl) / effective_entry * 100
        tp_pct = abs(tp - effective_entry) / effective_entry * 100

        # Position eintragen
        # FIX 09.08. (glm-Review): signal_source jetzt aus Channels abgeleitet —
        # ermöglicht die Winrate-pro-Signalkomponente in nightly_eval. Vorher blieb
        # die Spalte leer (alle 77 Trades), sodass keine Trennung tech/social/llm
        # messbar war.
        _pos_cur = con.execute("""
            INSERT INTO positions
            (ticker, name, direction, entry_price, entry_date,
             stop_loss, take_profit, trailing_sl, position_size, shares,
             atr_at_entry, confidence, source_channel, reason,
             highest_price, lowest_price, asset_type, crabel_at_entry, signal_source,
             exit_mode, entry_conviction_score, entry_conviction_tier, initial_stop_loss)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            ticker, c["name"], trade_direction,
            round(effective_entry, 2),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            round(sl, 2), round(tp, 2), round(sl, 2),
            round(position_size, 2), round(shares, 4),
            round(atr, 4), cand_conviction,
            ", ".join(set(channels[:3])),
            c["notes"] or "",
            # 18.09.2026: BEIDE Extremwerte ab Entry fuehren, unabhaengig von
            # der Richtung. Vorher stand das Gegen-Extrem auf 0 — dadurch war
            # die MAE (maximale Gegenbewegung) fuer LONGs und die MFE fuer
            # SHORTs nie messbar, und 0 ist als Sentinel zusaetzlich gefaehrlich
            # (ein echter Kurs von 0 ist ununterscheidbar). Ohne MAE laesst sich
            # der Stop-Abstand nicht kalibrieren: man sieht nie, wie knapp ein
            # Gewinner am Stop vorbeigeschrammt ist.
            effective_entry,   # highest_price
            effective_entry,   # lowest_price
            asset_type,
            # Instrumentierung: Pattern-State beim Entry → Kohorten-Split später
            json.dumps(crabel) if crabel else None,
            _derive_signal_source(channels) or None,
            YT_FADE_MODE if is_fade else None,
            round(cand_conviction, 4) if cand_conviction is not None else None,
            conviction_tier(cand_conviction) if cand_conviction is not None else None,
            round(sl, 2),      # P7: initial_stop_loss
        ))

        # Committee-Audit: Entry hat stattgefunden → Join-Basis für nightly_eval
        if committee_log_id:
            try:
                from roles import committee as _committee
                _committee.mark_entry_happened(con, committee_log_id)
            except Exception as e:
                log.warning("committee_log entry_happened fehlgeschlagen: %s", e)

        # Watchlist Status updaten
        con.execute(
            "UPDATE watchlist SET status='bought' WHERE name=?",
            (c["name"],)
        )
        # Sektor-Exposure für nächste Iteration aktualisieren
        sector_exposure[ticker_sector] = sector_exposure.get(ticker_sector, 0) + position_size

        # Cash reduzieren
        cash -= position_size
        remaining_budget -= position_size
        if is_fade:
            fade_open += 1
            fade_invested += position_size
        elif direction == "LONG":
            long_invested += position_size
            open_long_count += 1      # P1
        else:
            short_invested += position_size
            open_short_count += 1     # P1

        # Portfolio-Value aktualisieren
        new_total = compute_total_value(con, cash)
        con.execute(
            "UPDATE portfolio SET cash=?, total_value=?, updated_at=? WHERE id=1",
            (round(cash, 2), round(new_total, 2), datetime.now().isoformat())
        )
        con.commit()

        open_tickers.add(ticker)
        opened += 1

        # #12: Wenn dies ein Probation-Trade war (Sektor gerade aus dem Cooldown),
        # probation_done=True setzen. Vorher wurde das Flag nie gesetzt → beliebig
        # viele 50%-Probation-Trades, und der Auswertungs-/Removal-Pfad war toter Code.
        if is_probation:
            mark_probation_started(con, ticker_sector, ticker, _pos_cur.lastrowid)
            print(f"  🧪 Probation-Trade eröffnet für '{ticker_sector}' "
                  f"→ Status active (Auswertung beim nächsten Lauf)", flush=True)

        msg = (
            f"📈 <b>NEUES SIGNAL: {c['name']}</b>\n"
            f"Ticker: {ticker} | {trade_direction}\n"
            + (f"🔄 <b>YT-Fade</b>: YouTube-LONG-Signal wird geshortet — kein ATR-Stop, "
               f"Notfallstop {sl:.2f} (+{cfg.get('yt_fade_stop_pct', 0.40):.0%}), "
               f"Exit nach {cfg.get('yt_fade_hold_days', 40)} Handelstagen\n"
               if is_fade else "") +
            f"Entry: {effective_entry:.2f} (Slippage inkl.)\n"
            f"Stop-Loss: {sl:.2f} (-{sl_pct:.1f}%)\n"
            f"Take-Profit: {tp:.2f} (+{tp_pct:.1f}%)\n"
            f"Investiert: {position_size:.0f}€ ({shares:.2f} Anteile)\n\n"
            "📊 <b>Watchlist-Analyse:</b>\n"
            f"• Mentions: {c['mention_count']}x in 30 Tagen\n"
            f"• Kanäle: {', '.join(set(channels[:3]))} ({unique_channels} verschiedene)\n"
            f"• Conviction: {cand_conviction:.0%} {'bullish' if direction == 'LONG' else 'bearish'}\n"
            f"• Tech Score: {c['tech_score']:.2f}\n\n"
            f"💰 Cash verbleibend: {cash:.2f}€"
        )
        send_telegram(msg)

    if opened == 0:
        print("  ℹ Keine Watchlist-Kandidaten die alle Filter passieren.")


def print_portfolio_summary(con, cfg):
    """Gibt Portfolio-Übersicht aus."""
    portfolio = con.execute("SELECT * FROM portfolio WHERE id=1").fetchone()
    positions = con.execute("SELECT * FROM positions WHERE status='open'").fetchall()
    closed = con.execute("SELECT * FROM positions WHERE status='closed'").fetchall()

    # FIX 08.09.2026: Trade-Anzahl und Win-Rate aus der DB statt aus cfg.
    # cfg["total_trades"]/["winning_trades"] werden NUR im SL/TP-Pfad von
    # check_open_positions() hochgezaehlt – nicht bei TECH_BROKEN, TIME_STOP,
    # DRAWDOWN_EMERGENCY oder Exits aus active_exit_check.py. Die Zaehler waren
    # dadurch monatelang gedriftet (54 statt 84 Trades, 35% statt 39% WR).
    # Die cfg-Zaehler bleiben bestehen (adapt_strategy nutzt consecutive_losses),
    # sind aber nicht mehr die Report-Wahrheit.
    total_pnl     = sum(p["pnl_eur"] or 0 for p in closed)
    closed_count  = len(closed)
    winning_count = sum(1 for p in closed if (p["pnl_eur"] or 0) > 0)
    win_rate = (winning_count / closed_count * 100) if closed_count > 0 else 0

    print(f"\n{'='*50}")
    print("PORTFOLIO ÜBERSICHT")
    print(f"{'='*50}")
    print(f"Cash:           {portfolio['cash']:.2f}€")
    print(f"Offene Pos.:    {len(positions)}/{cfg['max_positions']}")
    print(f"Abgeschlossen:  {closed_count} Trades ({winning_count} Gewinner)")
    print(f"Win Rate:       {win_rate:.0f}%")
    print(f"Gesamt P&L:     {total_pnl:+.2f}€")
    print(f"SL Multiplikator: {cfg['atr_sl_multiplier']}x ATR")
    print(f"TP Multiplikator: {cfg['atr_tp_multiplier']}x ATR")
    # FIX 08.09.2026: die WIRKSAME Tech-Score-Schwelle kommt aus der Drawdown-Matrix
    # (drawdown-gekoppelt), nicht aus cfg["min_confidence"] – letzteres wurde vom
    # Entry-Pfad nie gelesen (siehe Deprecation-Hinweis in DEFAULT_CONFIG).
    # Bewusst OHNE check_drawdown(): das schreibt total_value/ath_value in die DB,
    # ein Report darf keine Seiteneffekte haben. total_value ist zu diesem Zeitpunkt
    # bereits von check_drawdown() im selben Lauf auf Mark-to-Market gesetzt.
    _ath = portfolio["ath_value"] or portfolio["total_value"] or 0
    _dd  = ((_ath - (portfolio["total_value"] or 0)) / _ath) if _ath else 0.0
    print(f"Min. Tech-Score:  {drawdown_params(_dd)['min_confidence']:.0%} "
          f"(Drawdown -{_dd:.1%})")

    if positions:
        print("\nOFFENE POSITIONEN:")
        for p in positions:
            entry = p["entry_price"]
            if not entry:
                print(f"  {p['name']:25} {p['ticker']:10} kein Preis verfügbar")
                continue
            price, _ = get_current_price_and_atr(p["ticker"])
            if not price:
                print(f"  {p['name']:25} {p['ticker']:10} aktueller Preis nicht abrufbar")
                continue
            pnl = (price - entry) / entry * 100
            if p["direction"] == "SHORT":
                pnl = -pnl
            print(f"  {p['name']:25} {p['ticker']:10} "
                  f"{p['direction']:5} Entry:{entry:.2f} "
                  f"Now:{price:.2f} P&L:{pnl:+.1f}%")


def main(mode="full"):
    # Lockfile: verhindert parallelen full-Lauf während check_only läuft (und umgekehrt)
    import fcntl, tempfile
    # #14: Gemeinsames Lock-File mit active_exit_check/drawdown_monitor
    # (utils.portfolio_lock nutzt denselben Pfad). Dadurch schließen sich ALLE
    # portfolio-schreibenden Skripte gegenseitig aus, nicht nur signal_manager
    # gegen sich selbst.
    lock_path = os.path.join(os.path.dirname(DB_PATH), "portfolio.lock")
    lock_file = open(lock_path, "w")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"⚠ Portfolio gerade gesperrt (anderer Writer aktiv, Lock: {lock_path}) – Abbruch.", flush=True)
        lock_file.close()
        sys.exit(0)  # kein Fehler-Exit, Pipeline soll weiterlaufen

    try:
        con = db_connect()
        init_db(con)

        cfg = load_config()
        print(f"📊 Signal Manager gestartet (Modus: {mode})", flush=True)

        # Telegram-Konfiguration prüfen (einmalig beim Start)
        if TELEGRAM_TOKEN and TELEGRAM_HOME_CHANNEL:
            try:
                resp = requests.get(
                    f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getMe",
                    timeout=5
                )
                if not resp.json().get("ok"):
                    log.warning("⚠ Telegram-Token ungültig (getMe fehlgeschlagen) – "
                                "Benachrichtigungen werden nicht zugestellt!")
            except Exception as tg_exc:
                log.warning("⚠ Telegram nicht erreichbar: %s", tg_exc)
        elif not TELEGRAM_TOKEN:
            log.warning("⚠ TELEGRAM_BOT_TOKEN nicht gesetzt – keine Benachrichtigungen")

        # Immer: Offene Positionen prüfen (SL/TP/Trailing)
        print("\n1. Prüfe offene Positionen...", flush=True)
        cfg = check_open_positions(con, cfg)

        # Nur im Full-Modus: Neue Positionen öffnen
        if mode == "full":
            print("\n2. Prüfe neue Signale...", flush=True)
            open_new_positions(con, cfg)

        # Übersicht ausgeben
        print_portfolio_summary(con, cfg)

        con.close()
    finally:
        fcntl.flock(lock_file, fcntl.LOCK_UN)
        lock_file.close()


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    main(mode)
