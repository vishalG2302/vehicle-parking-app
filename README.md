# Vehicle Parking App

A comprehensive parking management system that allows users to easily book parking spots while providing administrators with powerful tools to manage parking lots, monitor real-time usage, and generate detailed reports.

## Running the Application

### Backend (Flask API)
Open your **first PowerShell terminal** and run:
```powershell
python -m flask run
```

### Frontend
Open your **second PowerShell terminal** and run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
npm install
npm run dev
```

### Celery Workers (Background Tasks)
For background task processing, you'll need to run Celery in WSL terminals:

#### First WSL Terminal - Celery Worker
```bash
celery -A app.celery worker --loglevel=info
```

#### Second WSL Terminal - Celery Beat (Scheduler)
```bash
celery -A app.celery beat --loglevel=info
```

## Verification

To verify your installation and get the project checksum:

```python
# Run checksum.py
python checksum.py
```
checksum.py
```python
import checksumdir
# Enter your root folder’s relative path correctly
print(checksumdir.dirhash('Vehicle-Parking-App-main'))
```

This will generate a checksum for the entire project directory to verify integrity.

## Video and report Links

#### Video link :- https://drive.google.com/file/d/1cmBr0FrgCJqvSnQI7jWWFYmDUW4DhW_h/view?usp=sharing

#### Report link :- https://drive.google.com/file/d/1ZjkP4qTz1dYDSSMjcFupKJHLLOC5ig77/view?usp=sharing





