"""REST API cho điểm số, giải trình và thông báo SSE sau commit."""

import asyncio
import time

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from . import schemas as s
from . import service
from .access import DB, Admin, User, Viewer
from .db import database

router = APIRouter(prefix="/api", tags=["Kết quả"])


def privileged(viewer):
    return viewer is not None and viewer["role"] == "organizer"


@router.get("/rounds/{rid}/rankings", summary="Xem bảng xếp hạng theo phiên bản")
def rankings(rid: int, db: DB, user: Viewer, version: int | None = None):
    """Bảng hạng hiện tại hoặc sau N lần nhập, sửa điểm. Đơn vị 1/100 giây."""
    return service.board(db, rid, version, privileged(user))


@router.get("/rounds/{rid}/my-card", summary="Xem phiếu thi cá nhân")
def my_card(rid: int, db: DB, user: User):
    """Xem phiếu của chính mình để tra soát, kể cả khi bảng hạng chưa công bố."""
    return service.phieu_ca_nhan(db, rid, user["id"])


@router.get("/rounds/{rid}/chase", summary="Tính mốc vượt đối thủ ở lượt cuối")
def chase(rid: int, card_id: int, rival_id: int, db: DB, user: Viewer, version: int | None = None):
    """Mốc vượt một đối thủ đã hoàn thành Ao5, giữ nguyên các kết quả khác."""
    return service.chase(db, rid, card_id, rival_id, version, privileged(user))


@router.get("/rounds/{rid}/compare", summary="So sánh hai phiên bản")
def compare(rid: int, before: int, after: int, db: DB, user: Viewer):
    admin = privileged(user)
    a = service.board(db, rid, before, admin)
    b = service.board(db, rid, after, admin)
    old = {r["id"]: r for r in a["rows"]}
    return [{"before": old[r["id"]], "after": r} for r in b["rows"] if old[r["id"]] != r]


@router.get("/rounds/{rid}/history", summary="Xem lịch sử nhập và sửa điểm")
def history(rid: int, db: DB, admin: Admin):
    service.get_round(db, rid)
    return [
        dict(r)
        for r in db.execute(
            "SELECT * FROM revisions WHERE round_id=? ORDER BY version DESC", (rid,)
        )
    ]


@router.post("/rounds/{rid}/cards/{cid}/attempts", status_code=201, summary="Ghi lượt thi")
def submit(rid: int, cid: int, body: s.GhiLuotThi, db: DB, admin: Admin):
    return service.record(db, rid, cid, body, admin["id"])


@router.put("/rounds/{rid}/cards/{cid}/attempts/{number}", summary="Sửa lượt thi kèm lý do")
def correct(rid: int, cid: int, number: int, body: s.SuaLuotThi, db: DB, admin: Admin):
    return service.record(db, rid, cid, body, admin["id"], number)


@router.post("/rounds/{rid}/finalize", summary="Chốt vòng thi")
def finish(rid: int, body: s.PhienBan, db: DB, admin: Admin):
    return service.finalize(db, rid, body.version)


@router.post("/cards/{cid}/appeals", status_code=201, summary="Gửi yêu cầu kiểm tra điểm")
def appeal(cid: int, body: s.NoiDungTraSoat, db: DB, user: User):
    item = db.execute(
        """SELECT c.round_id FROM cards c JOIN registrations g ON c.registration_id=g.id
        WHERE c.id=? AND g.user_id=?""",
        (cid, user["id"]),
    ).fetchone()
    if not item:
        raise HTTPException(403, "Chỉ được yêu cầu kiểm tra phiếu của mình")
    rnd = service.get_round(db, item[0])
    if rnd["state"] != "live":
        raise HTTPException(409, "Vòng chưa mở hoặc đã khóa")
    return {
        "id": db.execute(
            "INSERT INTO appeals(card_id,message) VALUES(?,?)", (cid, body.message)
        ).lastrowid
    }


@router.get("/appeals", summary="Xem yêu cầu kiểm tra theo quyền")
def appeals(db: DB, user: User):
    return [
        dict(r)
        for r in db.execute(
            """SELECT p.*, c.round_id FROM appeals p
        JOIN cards c ON c.id=p.card_id JOIN registrations g ON c.registration_id=g.id
        WHERE ? OR g.user_id=? ORDER BY p.id DESC""",
            (privileged(user), user["id"]),
        )
    ]


@router.put("/appeals/{aid}", summary="Phản hồi yêu cầu kiểm tra")
def resolve(aid: int, body: s.NoiDungTraSoat, db: DB, admin: Admin):
    count = db.execute(
        "UPDATE appeals SET reviewer=?,response=? WHERE id=? AND response IS NULL",
        (admin["id"], body.message, aid),
    ).rowcount
    if count != 1:
        raise HTTPException(409, "Yêu cầu không còn mở")
    return {"id": aid, "response": body.message}


def public_state(path, rid):
    # Đọc qua kết nối khác, chỉ thấy thay đổi đã commit. Không giữ DB khi chờ.
    with database(path) as db:
        rnd = service.get_round(db, rid)
        service.check_view(rnd, False)
        return rnd["version"], rnd["state"]


@router.get(
    "/rounds/{rid}/stream", response_class=StreamingResponse, summary="Theo dõi cập nhật trực tiếp"
)
def stream(rid: int, request: Request):
    """Kênh công khai chỉ báo số phiên bản. Client lấy lại snapshot qua GET."""
    path = request.app.state.path
    public_state(path, rid)

    async def events():
        sent = None
        last = time.monotonic()
        while not await request.is_disconnected():
            pair = await asyncio.to_thread(public_state, path, rid)
            if pair != sent:
                version, state = pair
                yield f"id: {version}\ndata: {version},{state}\n\n"
                sent = pair
                last = time.monotonic()
                if state == "final":
                    return
            elif time.monotonic() - last > 12:
                yield ": keepalive\n\n"
                last = time.monotonic()
            await asyncio.sleep(0.6)

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
