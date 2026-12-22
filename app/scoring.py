"""Mô hình thuần Python. Tất cả thời gian đều là số nguyên 1/100 giây (cs)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from math import inf

DNF, DNS = -1, -2
# Chỉ nhận lượt mới dưới 10 phút. Kho lưu trữ có cả single dài hơn.
MAX_CS = 59999


@dataclass(frozen=True)
class Attempt:
    raw_cs: int
    penalty_cs: int = 0

    def __post_init__(self):
        if self.raw_cs <= 0 and self.raw_cs not in (DNF, DNS):
            raise ValueError("Thời gian không hợp lệ")
        if self.penalty_cs not in (0, 200) or (self.raw_cs < 0 and self.penalty_cs):
            raise ValueError("Không thể cộng phạt cho lượt DNF/DNS")

    @property
    def value(self) -> int:
        return self.raw_cs + self.penalty_cs


@dataclass(frozen=True)
class Card:
    id: int
    name: str
    attempts: tuple[Attempt, ...]
    # Vòng loại có thể dừng sớm theo kết quả gốc của WCA.
    cutoff: bool = False


@dataclass(frozen=True)
class Result:
    card: Card
    best: int | None
    score: int | None
    status: str
    rank: int | None = None


def average_three(times: list[int]) -> int:
    """Tổng 3 số nguyên chia 3 chỉ dư 0, 1 hoặc 2. Làm tròn gần nhất."""
    return (sum(times) + 1) // 3


class Format(ABC):
    size: int

    @abstractmethod
    def calculate(self, valid: list[int]) -> int:
        """Nhận các lượt hợp lệ đã sắp xếp của phiếu đủ lượt."""

    def evaluate(self, card: Card) -> Result:
        if len(card.attempts) > self.size:
            raise ValueError("Quá số lượt")
        valid = sorted(a.value for a in card.attempts if a.value > 0)
        best = valid[0] if valid else None
        if card.cutoff:
            return Result(card, best, None, "cutoff")
        if len(card.attempts) < self.size:
            return Result(card, best, None, "pending")
        if all(a.raw_cs == DNS for a in card.attempts):
            return Result(card, None, None, "absent")
        score = self.calculate(valid)
        return Result(card, best, score, "dnf" if score == DNF else "complete")

    def key(self, result: Result) -> tuple[float, float]:
        # DNF hoặc không qua cutoff đứng sau kết quả hợp lệ, xét tiếp best.
        return (result.score if result.status == "complete" else inf, result.best or inf)

    def rank(self, cards: list[Card]) -> list[Result]:
        rows = [self.evaluate(c) for c in cards]
        waiting = [r for r in rows if r.status in ("pending", "absent")]
        ranked = sorted((r for r in rows if r.status not in ("pending", "absent")), key=self.key)
        previous = None
        position = 0
        for i, r in enumerate(ranked, 1):
            if self.key(r) != previous:
                position = i
            ranked[i - 1] = replace(r, rank=position)
            previous = self.key(r)
        return ranked + waiting


class AverageOf5(Format):
    size = 5

    def calculate(self, valid):
        # Một DNF/DNS đã chiếm chỗ lượt tệ nhất.
        return average_three(valid[1:4]) if len(valid) >= 4 else DNF

    def chase(self, card: Card, rival: Result) -> dict:
        """Tìm lượt cuối chậm nhất vẫn vượt đối thủ, kể cả khi hoà Ao5."""
        if len(card.attempts) != 4 or card.cutoff or rival.status != "complete":
            raise ValueError("Cần 4/5 lượt và đối thủ có Ao5 hợp lệ")

        def finish(cs):
            return self.evaluate(replace(card, attempts=card.attempts + (Attempt(cs),)))

        # Điểm không thể tốt lên khi tăng thời gian lượt cuối.
        low, high, limit = 1, MAX_CS, None
        while low <= high:
            mid = (low + high) // 2
            if self.key(finish(mid)) < self.key(rival):
                limit = mid
                low = mid + 1
            else:
                high = mid - 1
        return {
            "limit_cs": limit,
            "best_possible_cs": finish(1).score,
            "worst_possible_cs": finish(DNF).score,
            "wins_even_dnf": self.key(finish(DNF)) < self.key(rival),
            "rival_score_cs": rival.score,
            "rival_best_cs": rival.best,
        }


class MeanOf3(Format):
    size = 3

    def calculate(self, valid):
        return average_three(valid) if len(valid) == 3 else DNF


class BestOf3(Format):
    size = 3

    def calculate(self, valid):
        return valid[0] if valid else DNF


FORMATS = {"ao5": AverageOf5(), "mo3": MeanOf3(), "bo3": BestOf3()}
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
