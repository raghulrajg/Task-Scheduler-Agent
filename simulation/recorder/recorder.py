"""
simulation/recorder/recorder.py
-------------------------------
The cell's flight recorder: every MQTT message of the fleet, as received,
into one SQLite file. A run can then be measured afterwards
(simulation/tools/report.py: job and step KPIs, the sim-vs-real gap), and a
failure explained from what was actually on the wire instead of from logs
spread over a dozen containers.

Read-only by construction: it never publishes and sets no last will, so it is
as safe next to the REAL fleet as next to the twin. It records the run mode's
namespace only ("sim/..." in TEST mode); in REAL mode, by default only the
project's own topic families (robots/, scheduler/, hmi/, autonomous/), not
whatever else shares the broker.

    messages(id, ts, topic, payload, qos, retain)
        ts     = receive time on THIS machine: one clock for every source, so step
                 durations need no clock sync between robot PCs and the scheduler
        topic  = relative to the mode's prefix ("sim/robots/..." -> "robots/..."),
                 so a sim recording and a real one are queried the same way
        retain = 1 for a retained message replayed on (re)subscribe: its content is
                 old and its ts is NOT the time of the event (report.py skips those)
    meta(key, value)
        heartbeat  = last time it was alive AND connected (health check: healthcheck.py sqlite)
        received, stored, downsampled, dropped, started_at, run_mode, topic_prefix, ...

Bounded: twin/state (5 Hz, ~2 kB) is kept at RECORDER_DOWNSAMPLE (default 1 Hz),
rows older than RECORDER_KEEP_DAYS go, and the oldest rows go when the data
passes RECORDER_MAX_MB (space is reused, the file is not shrunk). Writes are
batched in one writer thread, so a slow disk never stalls the MQTT loop; if
the queue still overflows, messages are dropped and counted, never blocked.

Keep the database on a Docker named volume (as docker-compose.yml does), not on
a bind mount from Windows: SQLite's WAL locking is unreliable on such mounts.

    RUN_MODE=test python3 -m simulation.recorder.recorder --db state/fleet.db
"""

import argparse
import logging
import os
import queue
import signal
import sqlite3
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence, Tuple

if __name__ == "__main__":      # --test / --real on the command line (must run before config import)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    import modes
    modes.apply_cli_mode()

import paho.mqtt.client as mqtt  # noqa: E402

import config  # noqa: E402
from mqtt_common import connected_ok, guarded, make_client, start, stop  # noqa: E402

logger = logging.getLogger("recorder")

SCHEMA_VERSION = 1
SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id      INTEGER PRIMARY KEY,
    ts      REAL    NOT NULL,
    topic   TEXT    NOT NULL,
    payload TEXT,
    qos     INTEGER,
    retain  INTEGER
);
CREATE INDEX IF NOT EXISTS messages_ts ON messages (ts);
CREATE INDEX IF NOT EXISTS messages_topic_ts ON messages (topic, ts);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
"""
REAL_MODE_TOPICS = "robots/#,scheduler/#,hmi/#,autonomous/#"
Row = Tuple[float, str, str, int, int]


def parse_rates(spec: str) -> Dict[str, float]:
    """'twin/state=1,robots/+/+/state=0.2' -> {filter: min interval s}. Rate 0 = drop the topic."""
    out = {}
    for item in filter(None, (s.strip() for s in (spec or "").split(","))):
        flt, _, hz = item.partition("=")
        hz = float(hz)
        if hz < 0:
            raise ValueError(f"negative rate in {item!r}")
        out[flt.strip()] = float("inf") if hz == 0 else 1.0 / hz
    return out


class Downsampler:
    """Keeps at most one message per `interval` for each topic matching a filter."""

    def __init__(self, rates: Dict[str, float]):
        self.rates = rates
        self._last: Dict[str, float] = {}

    def keep(self, topic: str, ts: float) -> bool:
        for flt, interval in self.rates.items():
            if mqtt.topic_matches_sub(flt, topic):
                last = self._last.get(topic)
                if interval == float("inf") or (last is not None and ts - last < interval):
                    return False
                self._last[topic] = ts
                return True
        return True


class Store:
    """The SQLite side. Used from ONE thread (the writer)."""

    def __init__(self, path: str, keep_days: float = 7.0, max_mb: float = 500.0):
        folder = os.path.dirname(os.path.abspath(path))
        os.makedirs(folder, exist_ok=True)
        self.path = path
        self.keep_days = keep_days
        self.max_mb = max_mb
        self.con = sqlite3.connect(path, timeout=10.0)
        self.con.execute("PRAGMA journal_mode=WAL")
        self.con.execute("PRAGMA synchronous=NORMAL")      # WAL + NORMAL: a power cut loses the last commits, never corrupts
        self.con.executescript(SCHEMA)
        self.set_meta(schema_version=SCHEMA_VERSION)
        self.con.commit()

    def add(self, rows: Sequence[Row]):
        self.con.executemany("INSERT INTO messages (ts, topic, payload, qos, retain) VALUES (?, ?, ?, ?, ?)", rows)
        self.con.commit()

    def set_meta(self, **kv):
        self.con.executemany("INSERT INTO meta (key, value) VALUES (?, ?) "
                             "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                             [(k, str(v)) for k, v in kv.items()])
        self.con.commit()

    def used_mb(self) -> float:
        page = self.con.execute("PRAGMA page_size").fetchone()[0]
        pages = self.con.execute("PRAGMA page_count").fetchone()[0]
        free = self.con.execute("PRAGMA freelist_count").fetchone()[0]
        return (pages - free) * page / 1e6

    def retention(self, now: float) -> int:
        deleted = 0
        if self.keep_days > 0:
            deleted += self.con.execute("DELETE FROM messages WHERE ts < ?", (now - self.keep_days * 86400,)).rowcount
            self.con.commit()
        for _ in range(20):
            if self.max_mb <= 0 or self.used_mb() <= self.max_mb:
                break
            n = self.con.execute("SELECT count(*) FROM messages").fetchone()[0]
            if n == 0:
                break
            cut = self.con.execute("SELECT id FROM messages ORDER BY id LIMIT 1 OFFSET ?", (max(1, n // 10) - 1,)).fetchone()[0]
            deleted += self.con.execute("DELETE FROM messages WHERE id <= ?", (cut,)).rowcount
            self.con.commit()
        return deleted

    def close(self):
        try:
            self.con.commit()
            self.con.execute("PRAGMA wal_checkpoint(TRUNCATE)")      # leave one self-contained file
        finally:
            self.con.close()


class Recorder:
    def __init__(self, db_path: str, topics: List[str], downsample: Dict[str, float], keep_days: float,
                 max_mb: float, batch_s: float = 1.0, heartbeat_s: float = 5.0, retention_s: float = 600.0,
                 queue_max: int = 100000):
        self.db_path = db_path
        self.topics = topics
        self.down = Downsampler(downsample)
        self.keep_days, self.max_mb = keep_days, max_mb
        self.batch_s, self.heartbeat_s, self.retention_s = batch_s, heartbeat_s, retention_s
        self.q: "queue.Queue[Row]" = queue.Queue(maxsize=queue_max)
        self.counts = {"received": 0, "stored": 0, "downsampled": 0, "dropped": 0}
        self.connected = threading.Event()
        self.stopping = threading.Event()
        self.ready = threading.Event()
        self.error: Optional[BaseException] = None
        self.client = None
        self._writer = threading.Thread(target=self._write_loop, name="recorder-writer", daemon=True)

    # ---- MQTT side (paho's thread: never touches SQLite) ----------------------------------------
    def _on_connect(self, c, u, flags, rc, props):
        if connected_ok(rc):
            for t in self.topics:
                c.subscribe(config.topic(t), qos=1)
            self.connected.set()
            logger.info("recording %s", ", ".join(config.topic(t) for t in self.topics))
        else:
            logger.warning("broker refused the connection: %s", rc)

    def _on_disconnect(self, c, u, flags, rc, props):
        self.connected.clear()
        if not self.stopping.is_set():
            logger.warning("broker connection lost (%s): not recording until it is back", rc)

    def on_message(self, topic: str, payload: bytes, qos: int, retain: bool, ts: Optional[float] = None):
        ts = time.time() if ts is None else ts
        self.counts["received"] += 1
        rel = topic[len(config.TOPIC_PREFIX):] if config.TOPIC_PREFIX and topic.startswith(config.TOPIC_PREFIX) else topic
        if not retain and not self.down.keep(rel, ts):     # replays are rare and say what the state WAS: keep them
            self.counts["downsampled"] += 1
            return
        try:
            self.q.put_nowait((ts, rel, payload.decode("utf-8", errors="replace"), int(qos), int(bool(retain))))
        except queue.Full:
            self.counts["dropped"] += 1

    def _on_message(self, c, u, msg):
        self.on_message(msg.topic, msg.payload, msg.qos, msg.retain)

    # ---- writer thread (owns the database) -------------------------------------------------------
    def _write_loop(self):
        try:
            store = Store(self.db_path, self.keep_days, self.max_mb)
        except Exception as e:          # e.g. unwritable volume: fail the process, loudly
            self.error = e
            self.ready.set()
            return
        store.set_meta(started_at=time.time(), run_mode=config.RUN_MODE, topic_prefix=config.TOPIC_PREFIX,
                       topics=",".join(self.topics))
        self.ready.set()
        next_beat = next_ret = 0.0
        try:
            while True:
                rows: List[Row] = []
                deadline = time.monotonic() + self.batch_s
                while len(rows) < 1000:
                    try:
                        rows.append(self.q.get(timeout=max(0.0, deadline - time.monotonic())))
                    except queue.Empty:
                        break
                if rows:
                    store.add(rows)
                    self.counts["stored"] += len(rows)
                now = time.time()
                if now >= next_ret:
                    next_ret = now + self.retention_s
                    n = store.retention(now)
                    if n:
                        logger.info("retention: %d old rows removed (%.0f MB in use)", n, store.used_mb())
                if now >= next_beat or (self.stopping.is_set() and self.q.empty()):
                    next_beat = now + self.heartbeat_s
                    beat = {"heartbeat": now} if self.connected.is_set() else {}
                    store.set_meta(**beat, **self.counts, connected=int(self.connected.is_set()))
                if self.stopping.is_set() and self.q.empty():
                    break
        except Exception as e:
            self.error = e
            logger.exception("recorder database failed")
        finally:
            store.close()

    # ---- lifecycle ------------------------------------------------------------------------------
    def start(self, host: Optional[str] = None, port: Optional[int] = None):
        self._writer.start()
        self.ready.wait(30)
        if self.error:
            raise SystemExit(f"cannot open {self.db_path}: {self.error}")
        self.client = make_client("recorder", clean_session=True)
        self.client.on_connect = guarded(self._on_connect)
        self.client.on_disconnect = guarded(self._on_disconnect)
        self.client.on_message = guarded(self._on_message)
        start(self.client, host, port)

    def close(self):
        self.stopping.set()
        if self.client is not None:
            stop(self.client)          # nothing new arrives; the writer drains what did
        self._writer.join(60)
        logger.info("recorder stopped: %s", self.counts)

    def run_forever(self):
        stop_ev = threading.Event()
        signal.signal(signal.SIGTERM, lambda *_: stop_ev.set())
        try:
            while not stop_ev.wait(1.0):
                if self.error:
                    raise SystemExit(f"recorder database failed: {self.error}")
                if not self._writer.is_alive():
                    raise SystemExit("recorder writer stopped")
        except KeyboardInterrupt:
            pass
        finally:
            self.close()


def main(argv=None):
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--db", default=os.environ.get("RECORDER_DB", "state/fleet.db"))
    p.add_argument("--topics", default=os.environ.get("RECORDER_TOPICS") or ("#" if config.TOPIC_PREFIX else REAL_MODE_TOPICS),
                   help="comma-separated filters, relative to the mode's prefix")
    p.add_argument("--downsample", default=os.environ.get("RECORDER_DOWNSAMPLE", "twin/state=1"),
                   help="filter=Hz,...: keep at most Hz messages per topic (0 = drop)")
    p.add_argument("--keep-days", type=float, default=float(os.environ.get("RECORDER_KEEP_DAYS", "7")), help="0 = forever")
    p.add_argument("--max-mb", type=float, default=float(os.environ.get("RECORDER_MAX_MB", "500")), help="0 = no limit")
    args = p.parse_args(argv)
    logger.info(config.describe_mode())
    rec = Recorder(args.db, [t.strip() for t in args.topics.split(",") if t.strip()], parse_rates(args.downsample),
                   args.keep_days, args.max_mb)
    rec.start()
    rec.run_forever()


if __name__ == "__main__":
    main()
