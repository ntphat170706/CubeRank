"""Nghiệp vụ phiếu điểm. Controller mở một giao dịch cho toàn bộ thao tác."""

from fastapi import HTTPException

from .db import ROUND_SELECT, read_cards
from .scoring import DNF, DNS, EVENTS, FORMATS, TrungBinhLoaiBien5


def get_round(db, rid):
    row = db.execute(ROUND_SELECT + " WHERE r.id=?", (rid,)).fetchone()
    if not row:
        raise HTTPException(404, "Không tìm thấy vòng thi")
    return dict(row)


def check_view(rnd, admin):
    if not admin and (
        rnd["state"] == "draft" or (rnd["visibility"] == "after" and rnd["state"] != "final")
    ):
        raise HTTPException(403, "Vòng này chưa công bố")


def check_write(rnd, version):
    if rnd["state"] != "live" or rnd["source"] == "archive":
        raise HTTPException(409, "Chỉ có thể ghi khi vòng đang diễn ra")
    if rnd["version"] != version:
        raise HTTPException(409, "Dữ liệu đã thay đổi. Tải lại bảng trước khi ghi")


def board(db, rid, version, admin):
    rnd = get_round(db, rid)
    check_view(rnd, admin)
    current = rnd["version"]
    version = current if version is None else version
    if not 0 <= version <= current:
        raise HTTPException(404, "Không có phiên bản này")
    title, code = EVENTS[rnd["code"]]
    fmt = FORMATS[code]
    cards = read_cards(db, rid, version)
    rows = []
    for result in fmt.xep_hang(cards):
        card = result.phieu
        rows.append(
            {
                "id": card.ma_phieu,
                "name": card.ten_thi_sinh,
                "rank": result.thu_hang,
                "status": result.trang_thai,
                "best_cs": result.nhanh_nhat,
                "score_cs": result.thanh_tich,
                "times": [a.thoi_gian_sau_phat for a in card.cac_luot],
                "penalties": [a.muc_phat for a in card.cac_luot],
            }
        )
    return {
        "round": rnd,
        "title": title,
        "format": code,
        "size": fmt.so_luot,
        "version": version,
        "current": version == current,
        "rows": rows,
    }


def phieu_ca_nhan(db, rid, user_id):
    """Xác định chủ phiếu bằng phiên đăng nhập. Không trả thứ hạng hay phiếu của người khác."""
    rnd = get_round(db, rid)
    row = db.execute(
        """SELECT c.id FROM cards c JOIN registrations g ON g.id=c.registration_id
           WHERE c.round_id=? AND g.user_id=?""",
        (rid, user_id),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Bạn chưa có phiếu trong vòng này")
    phieu = next(p for p in read_cards(db, rid, rnd["version"]) if p.ma_phieu == row["id"])
    return {
        "id": phieu.ma_phieu,
        "name": phieu.ten_thi_sinh,
        "times": [luot.thoi_gian_sau_phat for luot in phieu.cac_luot],
        "penalties": [luot.muc_phat for luot in phieu.cac_luot],
    }


def chase(db, rid, card_id, rival_id, version, admin):
    rnd = get_round(db, rid)
    check_view(rnd, admin)
    if version is None:
        version = rnd["version"]
    if not 0 <= version <= rnd["version"]:
        raise HTTPException(404, "Không có phiên bản này")
    fmt = FORMATS[EVENTS[rnd["code"]][1]]
    if not isinstance(fmt, TrungBinhLoaiBien5):
        raise HTTPException(422, "Chỉ phân tích lượt cuối cho Ao5")
    cards = {c.ma_phieu: c for c in read_cards(db, rid, version)}
    if card_id not in cards or rival_id not in cards:
        raise HTTPException(404, "Phiếu không thuộc vòng này")
    try:
        return dict(
            version=version, **fmt.tim_moc_vuot(cards[card_id], fmt.cham_phieu(cards[rival_id]))
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


def record(db, rid, cid, body, actor, number=None):
    rnd = get_round(db, rid)
    check_write(rnd, body.version)
    card = next((c for c in read_cards(db, rid, rnd["version"]) if c.ma_phieu == cid), None)
    if card is None:
        raise HTTPException(404, "Không tìm thấy phiếu trong vòng thi")
    size = FORMATS[EVENTS[rnd["code"]][1]].so_luot
    count = len(card.cac_luot)
    if number is None:
        if count >= size:
            raise HTTPException(409, "Đã nhập đủ lượt")
        number = count + 1
        reason = ""
    else:
        if not 1 <= number <= count:
            raise HTTPException(404, "Lượt cần sửa chưa tồn tại")
        reason = body.reason
    raw = {"DNF": DNF, "DNS": DNS, "OK": body.raw_cs}[body.status]
    version = body.version + 1
    db.execute(
        """INSERT INTO revisions(round_id,version,card_id,attempt_no,raw_cs,penalty_cs,actor,reason)
        VALUES(?,?,?,?,?,?,?,?)""",
        (rid, version, cid, number, raw, body.penalty_cs, actor, reason),
    )
    db.execute("UPDATE rounds SET version=? WHERE id=?", (version, rid))
    return {"version": version, "card_id": cid, "attempt_no": number}


def finalize(db, rid, version):
    rnd = get_round(db, rid)
    check_write(rnd, version)
    fmt = FORMATS[EVENTS[rnd["code"]][1]]
    cards = read_cards(db, rid, version)
    if not cards or any(len(c.cac_luot) != fmt.so_luot for c in cards):
        raise HTTPException(409, "Phải ghi nhận đủ lượt, kể cả DNF/DNS")
    if db.execute(
        """SELECT 1 FROM appeals a JOIN cards c ON a.card_id=c.id
            WHERE c.round_id=? AND a.response IS NULL""",
        (rid,),
    ).fetchone():
        raise HTTPException(409, "Còn yêu cầu chưa xử lý")
    db.execute("UPDATE rounds SET state='final' WHERE id=?", (rid,))
    return {"state": "final", "version": version}
