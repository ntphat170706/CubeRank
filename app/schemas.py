from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Input):
    username: str = Field(pattern="^[A-Za-z0-9_.-]{3,40}$")
    password: str = Field(min_length=8, max_length=128)


class Registration(Login):
    name: Name


class Competition(Input):
    name: Name


class Event(Input):
    code: str = Field(min_length=2, max_length=12, examples=["333"])


class RoundSetup(Input):
    name: Name
    visibility: Literal["public", "after"] = "public"


class Approval(Input):
    approved: bool


class Lineup(Input):
    registration_ids: list[int] = Field(min_length=1, max_length=500)


class Version(Input):
    version: int = Field(ge=0, strict=True)


class Solve(Version):
    status: Literal["OK", "DNF", "DNS"] = "OK"
    raw_cs: int | None = Field(None, gt=0, lt=60000, strict=True)
    penalty_cs: Literal[0, 200] = 0

    @model_validator(mode="after")
    def validate_attempt(self):
        if self.status == "OK":
            if self.raw_cs is None or self.raw_cs + self.penalty_cs >= 60000:
                raise ValueError("Lượt OK cần thời gian sau phạt dưới 10 phút")
        elif self.raw_cs is not None or self.penalty_cs:
            raise ValueError("DNF/DNS không nhập thời gian hoặc phạt")
        return self


class Correction(Solve):
    reason: Note


class Message(Input):
    message: Note
