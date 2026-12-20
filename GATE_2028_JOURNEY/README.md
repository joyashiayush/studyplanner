# GATE 2028 – My Journey

A beginner-friendly Flask + SQLite study tracker starter project.

## Run on Windows (VS Code terminal)

```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py app.py
```

Open http://127.0.0.1:5000

## Included
- Dashboard with study hours, streak, PYQ totals and accuracy
- Daily update form saved to SQLite
- Subject-wise study-hours chart
- Recent updates and full update history
- Delete an update
- Daily motivational message and strict-mentor reminder

## Notes
- Your data is stored locally in `database/journey.db`.
- The chart library and Google font are loaded from CDNs, so those need internet access.
- Push notifications and live AI mentor responses are not connected yet; they are planned for the next development stage.
- Before deploying publicly, change `app.secret_key`, add authentication, and use a production server.
