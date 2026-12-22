"""Controller cho tài khoản, giải, nội dung và vòng đời đăng ký."""

import secrets
import time

from fastapi import APIRouter, HTTPException

from . import schemas as s
from .access import DB, Admin, User
from .db import ROUND_SELECT, password_hash, token_hash, verify
from .scoring import EVENTS
from .seed import create_demo

router = APIRouter(prefix="/api")


@router.post(
    "/auth/register", status_code=201, tags=["Tài khoản"], summary="Đăng ký tài khoản thí sinh"
)
def register(body: s.DangKyTaiKhoan, db: DB):
    uid = db.execute(
        """INSERT INTO accounts(username,name,password_hash,role)
        VALUES(?,?,?,'competitor')""",
        (body.username, body.name, password_hash(body.password)),
    ).lastrowid
    return {"id": uid, "name": body.name, "role": "competitor"}


@router.post("/auth/login", tags=["Tài khoản"], summary="Đăng nhập")
def login(body: s.DangNhap, db: DB):
    user = db.execute("SELECT * FROM accounts WHERE username=?", (body.username,)).fetchone()
    if not user or not verify(body.password, user["password_hash"]):
        raise HTTPException(401, "Thông tin đăng nhập không đúng")
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db.execute("DELETE FROM sessions WHERE expires<=?", (now,))
    db.execute("INSERT INTO sessions VALUES(?,?,?)", (token_hash(token), user["id"], now + 28800))
    return {
        "access_token": token,
        "token_type": "bearer",
        "name": user["name"],
        "role": user["role"],
        "id": user["id"],
    }


@router.post("/auth/logout", tags=["Tài khoản"], summary="Đăng xuất")
def logout(db: DB, user: User):
    db.execute("DELETE FROM sessions WHERE digest=?", (user["digest"],))
    return {"ok": True}


@router.post(
    "/demo", tags=["Giải đấu"], status_code=201, summary="Tạo bản sao chung kết để thực hành"
)
def copy_final(db: DB, admin: Admin):
    """Tạo bản sao chung kết 3×3 lúc đã nhập 79/80 lượt."""
    return create_demo(db)


@router.get("/catalog", tags=["Giải đấu"], summary="Xem danh mục giải và vòng thi")
def catalog(db: DB):
    return {
        "formats": EVENTS,
        "competitions": [
            dict(r) for r in db.execute("SELECT * FROM competitions ORDER BY id DESC")
        ],
        "events": [dict(r) for r in db.execute("SELECT * FROM events")],
        "rounds": [dict(r) for r in db.execute(ROUND_SELECT + " ORDER BY c.id DESC,r.id")],
    }


@router.post("/competitions", tags=["Giải đấu"], status_code=201, summary="Tạo giải đấu")
def new_competition(body: s.TaoGiaiDau, db: DB, admin: Admin):
    return {
        "id": db.execute(
            "INSERT INTO competitions(name,source) VALUES(?,'local')", (body.name,)
        ).lastrowid
    }


@router.post(
    "/competitions/{competition_id}/events",
    tags=["Giải đấu"],
    status_code=201,
    summary="Thêm nội dung thi",
)
def add_event(competition_id: int, body: s.ThemNoiDungThi, db: DB, admin: Admin):
    if body.code not in EVENTS:
        raise HTTPException(422, "Chọn mã nội dung trong /api/catalog")
    if not db.execute(
        "SELECT 1 FROM competitions WHERE id=? AND source='local'", (competition_id,)
    ).fetchone():
        raise HTTPException(404, "Chỉ thêm nội dung vào giải nội bộ")
    return {
        "id": db.execute(
            "INSERT INTO events(competition_id,code) VALUES(?,?)", (competition_id, body.code)
        ).lastrowid
    }


def local_event(db, event_id):
    if not db.execute(
        """SELECT 1 FROM events e JOIN competitions c ON c.id=e.competition_id
                        WHERE e.id=? AND c.source='local'""",
        (event_id,),
    ).fetchone():
        raise HTTPException(404, "Không tìm thấy nội dung của giải nội bộ")


@router.post(
    "/events/{event_id}/rounds", status_code=201, tags=["Giải đấu"], summary="Tạo vòng thi"
)
def new_round(event_id: int, body: s.TaoVongThi, db: DB, admin: Admin):
    local_event(db, event_id)
    return {
        "id": db.execute(
            """INSERT INTO rounds(event_id,name,state,visibility)
       VALUES(?,?,'draft',?)""",
            (event_id, body.name, body.visibility),
        ).lastrowid
    }


@router.post(
    "/events/{event_id}/registrations",
    status_code=201,
    tags=["Đăng ký thi"],
    summary="Đăng ký dự thi",
)
def sign_up(event_id: int, db: DB, user: User):
    local_event(db, event_id)
    if user["role"] != "competitor":
        raise HTTPException(403, "Cần tài khoản thí sinh")
    if db.execute(
        "SELECT 1 FROM rounds WHERE event_id=? AND state!='draft'", (event_id,)
    ).fetchone():
        raise HTTPException(409, "Đăng ký đã đóng")
    return {
        "id": db.execute(
            "INSERT INTO registrations(event_id,user_id) VALUES(?,?)", (event_id, user["id"])
        ).lastrowid
    }


@router.get("/registrations", tags=["Đăng ký thi"], summary="Xem danh sách đăng ký theo quyền")
def registrations(db: DB, user: User, event_id: int | None = None):
    return [
        dict(r)
        for r in db.execute(
            """SELECT g.*,a.name FROM registrations g
        JOIN accounts a ON a.id=g.user_id JOIN events e ON g.event_id=e.id
        JOIN competitions c ON e.competition_id=c.id
        WHERE c.source='local' AND (? OR g.user_id=?) AND (? IS NULL OR e.id=?)""",
            (user["role"] == "organizer", user["id"], event_id, event_id),
        )
    ]


def editable_registration(db, rid):
    item = db.execute("SELECT * FROM registrations WHERE id=?", (rid,)).fetchone()
    if not item:
        raise HTTPException(404, "Không tìm thấy đăng ký")
    if db.execute(
        "SELECT 1 FROM rounds WHERE event_id=? AND state!='draft'", (item["event_id"],)
    ).fetchone():
        raise HTTPException(409, "Danh sách đã chốt")
    return item


@router.put("/registrations/{rid}", tags=["Đăng ký thi"], summary="Duyệt hoặc hủy duyệt đăng ký")
def approve(rid: int, body: s.DuyetDangKy, db: DB, admin: Admin):
    editable_registration(db, rid)
    db.execute("UPDATE registrations SET approved=? WHERE id=?", (body.approved, rid))
    return {"id": rid, "approved": body.approved}


@router.delete("/registrations/{rid}", tags=["Đăng ký thi"], summary="Rút đơn đăng ký dự thi")
def withdraw(rid: int, db: DB, user: User):
    if editable_registration(db, rid)["user_id"] != user["id"]:
        raise HTTPException(403, "Chỉ được hủy đăng ký của mình")
    db.execute("DELETE FROM registrations WHERE id=?", (rid,))
    return {"withdrawn": rid}


@router.post("/rounds/{rid}/start", tags=["Giải đấu"], summary="Mở vòng thi")
def start(rid: int, body: s.DanhSachDuThi, db: DB, admin: Admin):
    rnd = db.execute("SELECT * FROM rounds WHERE id=? AND state='draft'", (rid,)).fetchone()
    if not rnd:
        raise HTTPException(409, "Cần một vòng đang chuẩn bị")
    ids = body.registration_ids
    eligible = {
        r[0]
        for r in db.execute(
            "SELECT id FROM registrations WHERE event_id=? AND approved=1", (rnd["event_id"],)
        )
    }
    if len(ids) != len(set(ids)) or not set(ids) <= eligible:
        raise HTTPException(409, "Danh sách trùng, chưa được duyệt hoặc sai nội dung")
    db.executemany(
        "INSERT INTO cards(registration_id,round_id,event_id) VALUES(?,?,?)",
        [(i, rid, rnd["event_id"]) for i in ids],
    )
    db.execute("UPDATE rounds SET state='live' WHERE id=?", (rid,))
    return {"round_id": rid, "state": "live", "count": len(ids)}
