"""Mô hình thuần Python. Tất cả thời gian đều là số nguyên 1/100 giây (cs)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from math import inf

DNF, DNS = -1, -2
# Chỉ nhận lượt mới dưới 10 phút. Kho lưu trữ có cả single dài hơn.
MAX_CS = 59999


@dataclass(frozen=True)
class LuotThi:
    thoi_gian_goc: int
    muc_phat: int = 0

    def __post_init__(self):
        if self.thoi_gian_goc <= 0 and self.thoi_gian_goc not in (DNF, DNS):
            raise ValueError("Thời gian không hợp lệ")
        if self.muc_phat not in (0, 200) or (self.thoi_gian_goc < 0 and self.muc_phat):
            raise ValueError("Không thể cộng phạt cho lượt DNF/DNS")

    @property
    def thoi_gian_sau_phat(self) -> int:
        return self.thoi_gian_goc + self.muc_phat


@dataclass(frozen=True)
class PhieuThi:
    ma_phieu: int
    ten_thi_sinh: str
    cac_luot: tuple[LuotThi, ...]
    # Vòng loại có thể dừng sớm theo kết quả gốc của WCA.
    dung_som: bool = False


@dataclass(frozen=True)
class KetQua:
    phieu: PhieuThi
    nhanh_nhat: int | None
    thanh_tich: int | None
    trang_thai: str
    thu_hang: int | None = None


def trung_binh_ba_luot(thoi_gian: list[int]) -> int:
    """Tổng 3 số nguyên chia 3 chỉ dư 0, 1 hoặc 2. Làm tròn gần nhất."""
    return (sum(thoi_gian) + 1) // 3


class TheThuc(ABC):
    so_luot: int

    @abstractmethod
    def tinh_thanh_tich(self, hop_le: list[int]) -> int:
        """Nhận các lượt hợp lệ đã sắp xếp của phiếu đủ lượt."""

    def cham_phieu(self, phieu: PhieuThi) -> KetQua:
        if len(phieu.cac_luot) > self.so_luot:
            raise ValueError("Quá số lượt")
        hop_le = sorted(a.thoi_gian_sau_phat for a in phieu.cac_luot if a.thoi_gian_sau_phat > 0)
        nhanh_nhat = hop_le[0] if hop_le else None
        if phieu.dung_som:
            return KetQua(phieu, nhanh_nhat, None, "cutoff")
        if len(phieu.cac_luot) < self.so_luot:
            return KetQua(phieu, nhanh_nhat, None, "pending")
        if all(a.thoi_gian_goc == DNS for a in phieu.cac_luot):
            return KetQua(phieu, None, None, "absent")
        thanh_tich = self.tinh_thanh_tich(hop_le)
        return KetQua(phieu, nhanh_nhat, thanh_tich, "dnf" if thanh_tich == DNF else "complete")

    def khoa_xep_hang(self, ket_qua: KetQua) -> tuple[float, float]:
        # DNF hoặc không qua cutoff đứng sau kết quả hợp lệ, xét tiếp best.
        return (
            ket_qua.thanh_tich if ket_qua.trang_thai == "complete" else inf,
            ket_qua.nhanh_nhat or inf,
        )

    def xep_hang(self, ds_phieu: list[PhieuThi]) -> list[KetQua]:
        ket_qua = [self.cham_phieu(c) for c in ds_phieu]
        cho_xep_hang = [r for r in ket_qua if r.trang_thai in ("pending", "absent")]
        da_xep_hang = sorted(
            (r for r in ket_qua if r.trang_thai not in ("pending", "absent")),
            key=self.khoa_xep_hang,
        )
        khoa_truoc = None
        thu_hang = 0
        for i, r in enumerate(da_xep_hang, 1):
            if self.khoa_xep_hang(r) != khoa_truoc:
                thu_hang = i
            da_xep_hang[i - 1] = replace(r, thu_hang=thu_hang)
            khoa_truoc = self.khoa_xep_hang(r)
        return da_xep_hang + cho_xep_hang


class TrungBinhLoaiBien5(TheThuc):
    so_luot = 5

    def tinh_thanh_tich(self, hop_le):
        # Một DNF/DNS đã chiếm chỗ lượt tệ nhất.
        return trung_binh_ba_luot(hop_le[1:4]) if len(hop_le) >= 4 else DNF

    def tim_moc_vuot(self, phieu: PhieuThi, doi_thu: KetQua) -> dict:
        """Tìm lượt cuối chậm nhất vẫn vượt đối thủ, kể cả khi hoà Ao5."""
        if len(phieu.cac_luot) != 4 or phieu.dung_som or doi_thu.trang_thai != "complete":
            raise ValueError("Cần 4/5 lượt và đối thủ có Ao5 hợp lệ")

        def thu_luot_cuoi(cs):
            return self.cham_phieu(replace(phieu, cac_luot=phieu.cac_luot + (LuotThi(cs),)))

        # Điểm không thể tốt lên khi tăng thời gian lượt cuối.
        trai, phai, moc = 1, MAX_CS, None
        while trai <= phai:
            giua = (trai + phai) // 2
            if self.khoa_xep_hang(thu_luot_cuoi(giua)) < self.khoa_xep_hang(doi_thu):
                moc = giua
                trai = giua + 1
            else:
                phai = giua - 1
        return {
            "limit_cs": moc,
            "best_possible_cs": thu_luot_cuoi(1).thanh_tich,
            "worst_possible_cs": thu_luot_cuoi(DNF).thanh_tich,
            "wins_even_dnf": self.khoa_xep_hang(thu_luot_cuoi(DNF)) < self.khoa_xep_hang(doi_thu),
            "rival_score_cs": doi_thu.thanh_tich,
            "rival_best_cs": doi_thu.nhanh_nhat,
        }


class TrungBinh3(TheThuc):
    so_luot = 3

    def tinh_thanh_tich(self, hop_le):
        return trung_binh_ba_luot(hop_le) if len(hop_le) == 3 else DNF


class TotNhat3(TheThuc):
    so_luot = 3

    def tinh_thanh_tich(self, hop_le):
        return hop_le[0] if hop_le else DNF


FORMATS = {"ao5": TrungBinhLoaiBien5(), "mo3": TrungBinh3(), "bo3": TotNhat3()}
EVENTS = {
    "333": ("3×3", "ao5"),
    "222": ("2×2", "ao5"),
    "444": ("4×4", "ao5"),
    "555": ("5×5", "ao5"),
    "666": ("6×6", "mo3"),
    "777": ("7×7", "mo3"),
    "333bf": ("3×3 bịt mắt", "bo3"),
    "444bf": ("4×4 bịt mắt", "bo3"),
    "555bf": ("5×5 bịt mắt", "bo3"),
    "333oh": ("3×3 một tay", "ao5"),
    "minx": ("Megaminx", "ao5"),
    "pyram": ("Pyraminx", "ao5"),
    "skewb": ("Skewb", "ao5"),
    "clock": ("Clock", "ao5"),
    "sq1": ("Square-1", "ao5"),
}
