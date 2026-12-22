"""Khởi tạo dữ liệu, kiểm tra tài khoản demo và ranh giới MVC."""

import ast
import json

from fastapi.testclient import TestClient

from app.db import ROOT
from app.main import create_app
from tools.tao_tai_khoan_mau import tao_tai_khoan_mau


def test_tai_khoan_mau(tmp_path):
    p = tmp_path / "demo.db"
    file = tao_tai_khoan_mau(p)
    raw = file.read_text("utf8")
    assert tao_tai_khoan_mau(p).read_text("utf8") == raw
    with TestClient(create_app(p)) as c:
        for f, role in [(file, "competitor"), (p.with_suffix(".admin.txt"), "organizer")]:
            user, pwd = f.read_text("utf8").splitlines()
            response = c.post("/api/auth/login", json={"username": user, "password": pwd})
            assert response.json()["role"] == role


def test_ranh_gioi_sql():
    for directory in ("controllers", "services", "models", "engine"):
        for file in (ROOT / "app" / directory).glob("*.py"):
            tree = ast.parse(file.read_text("utf8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    assert node.attr not in {"execute", "executemany", "executescript"}, file


def test_dac_ta_dong_bo():
    spec = json.loads((ROOT / "docs" / "openapi.json").read_text("utf8"))
    assert create_app().openapi() == spec
    assert sum(map(len, spec["paths"].values())) == 26
