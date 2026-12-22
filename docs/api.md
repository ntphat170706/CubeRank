# Danh sách API

| Phương thức | URL | Hàm xử lý |
|---|---|---|
| POST | `/api/auth/register` | `register` |
| POST | `/api/auth/login` | `login` |
| POST | `/api/auth/logout` | `logout` |
| POST | `/api/demo` | `copy_final` |
| GET | `/api/catalog` | `catalog` |
| POST | `/api/competitions` | `new_competition` |
| POST | `/api/competitions/{competition_id}/events` | `add_event` |
| POST | `/api/events/{event_id}/rounds` | `new_round` |
| POST | `/api/events/{event_id}/registrations` | `sign_up` |
| GET | `/api/registrations` | `registrations` |
| PUT | `/api/registrations/{rid}` | `approve` |
| DELETE | `/api/registrations/{rid}` | `withdraw` |
| POST | `/api/rounds/{rid}/start` | `start` |
| GET | `/api/rounds/{rid}/rankings` | `rankings` |
| GET | `/api/rounds/{rid}/chase` | `chase` |
| GET | `/api/rounds/{rid}/compare` | `compare` |
| GET | `/api/rounds/{rid}/history` | `history` |
| POST | `/api/rounds/{rid}/cards/{cid}/attempts` | `submit` |
| PUT | `/api/rounds/{rid}/cards/{cid}/attempts/{number}` | `correct` |
| POST | `/api/rounds/{rid}/finalize` | `finish` |
| POST | `/api/cards/{cid}/appeals` | `appeal` |
| GET | `/api/appeals` | `appeals` |
| PUT | `/api/appeals/{aid}` | `resolve` |
| GET | `/api/rounds/{rid}/stream` | `stream` |
