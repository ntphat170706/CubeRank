"""Dữ liệu WCA độc lập với tài khoản thật và các lượt nhập thử."""

import csv
from itertools import groupby

from .db import ROOT, make_card, read_cards
from .scoring import EVENTS, FORMATS

ARCHIVE = ROOT / "data" / "vietnam_2025.csv"
LABELS = {"1": "Vòng 1", "2": "Vòng 2", "s": "Bán kết", "f": "Chung kết"}


def records():
    with ARCHIVE.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            times = [int(row[f"t{i}"]) for i in range(1, 6) if row[f"t{i}"]]
            yield row, times


def person(db, username, name):
    db.execute(
        "INSERT OR IGNORE INTO accounts(username,name,role) VALUES(?,?,'competitor')",
        (username, name),
    )
    return db.execute("SELECT id FROM accounts WHERE username=?", (username,)).fetchone()[0]


def make_round(db, event, name, state):
    return db.execute(
        "INSERT INTO rounds(event_id,name,state,visibility) VALUES(?,?,?,'public')",
        (event, name, state),
    ).lastrowid


def save_times(db, rnd, stream):
    # WCA chỉ công bố kết quả lượt, không công bố thời điểm nhập liệu.
    db.executemany(
        """INSERT INTO revisions(round_id,version,card_id,attempt_no,raw_cs)
        VALUES(?,?,?,?,?)""",
        [(rnd, v, *item) for v, item in enumerate(stream, 1)],
    )
    db.execute("UPDATE rounds SET version=? WHERE id=?", (len(stream), rnd))


def import_archive(db):
    cid = db.execute(
        "INSERT INTO competitions(name,source) VALUES('Vietnam Championship 2025','archive')"
    ).lastrowid
    for code, group in groupby(records(), lambda pair: pair[0]["event"]):
        event = db.execute(
            "INSERT INTO events(competition_id,code) VALUES(?,?)", (cid, code)
        ).lastrowid
        fmt = FORMATS[EVENTS[code][1]]
        for label, entries in groupby(group, lambda pair: pair[0]["round"]):
            rnd = make_round(db, event, LABELS[label], "final")
            stream, expected = [], {}
            for row, xs in entries:
                user = person(db, "@wca_" + row["person"], row["person"])
                card = make_card(db, event, rnd, user, len(xs) < fmt.size)
                # Với Best of 3, cột average phụ không dùng để xếp hạng.
                best = int(row["best_cs"])
                score = best if EVENTS[code][1] == "bo3" else int(row["average_cs"] or 0)
                expected[card] = (int(row["rank"]), best if best > 0 else None, score or None)
                stream.extend((card, i, t) for i, t in enumerate(xs, 1))
            save_times(db, rnd, stream)
            actual = fmt.rank(read_cards(db, rnd, len(stream)))
            if {r.card.id: (r.rank, r.best, r.score) for r in actual} != expected:
                raise ValueError(f"Sai dữ liệu đối chiếu {code}/{label}")


def create_demo(db):
    """Tạo bản sao mới. Dừng trước lượt cuối của K, không sửa vòng lưu trữ."""
    cid = db.execute(
        "INSERT INTO competitions(name,source) VALUES('CubeRank Open · Tranh hạng 2','demo')"
    ).lastrowid
    event = db.execute("INSERT INTO events(competition_id,code) VALUES(?,'333')", (cid,)).lastrowid
    rnd = make_round(db, event, "Chung kết", "live")
    cards = {}
    for row, times in records():
        if row["event"] == "333" and row["round"] == "f":
            alias = "DFKBMGACEHILNJOP"[int(row["rank"]) - 1]
            user = person(db, "@demo_" + alias, "Thí sinh " + alias)
            cards[alias] = (make_card(db, event, rnd, user), times)
    stream = [
        (cards[p][0], i + 1, cards[p][1][i])
        for group in ("ABCE", "GHJM", "FILN", "DOPK")
        for i in range(5)
        for p in group
    ]
    save_times(db, rnd, stream[:-1])
    return {"round_id": rnd, "card_id": cards["K"][0], "rival_id": cards["F"][0], "version": 79}
