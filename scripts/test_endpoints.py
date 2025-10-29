import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r_root = client.get('/')
print('ROOT status:', r_root.status_code)

r_api = client.get('/api/todos/')
print('API /api/todos/ status:', r_api.status_code)
try:
    print('API /api/todos/ body sample:', r_api.json())
except Exception as e:
    print('API body parse error:', e)
