# DevTrack
Minimal Django engineering issue tracker using Python OOP and JSON persistence.

## Run on Windows (Python 3.10+)
```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py runserver
```
Base URL: http://127.0.0.1:8000. No database migrations are needed.

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | /api/reporters/ | Create reporter |
| GET | /api/reporters/ | List reporters |
| GET | /api/reporters/?id=1 | Find reporter |
| POST | /api/issues/ | Create issue |
| GET | /api/issues/ | List issues |
| GET | /api/issues/?id=1 | Find issue |
| GET | /api/issues/?status=open | Filter issues |

## Postman
Import DevTrack.postman_collection.json and run requests in order on a fresh copy. Expected statuses: 201 created, 200 successful GET, 400 validation failure, 404 missing record. IDs must be unique. Capture real screenshots of the successful issue POST and invalid-title POST, save them in screenshots/ and embed them in this README before submission. Live testing and screenshots are pending.

## Design decision
BaseEntity shares to_dict and requires validate. CriticalIssue and LowPriorityIssue override describe, allowing polymorphic behavior. Each issue stores reporter_id to represent the one-to-many relationship. Duplicate IDs and nonexistent reporters are rejected. JSON writes use a process-local lock and atomic replacement. This is a local learning project, not a production API; CSRF is exempted for Postman and there is no authentication.
