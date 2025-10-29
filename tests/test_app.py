import sys
from pathlib import Path

# Ensure project root is importable when running pytest from workspace
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_returns_200():
    r = client.get('/')
    assert r.status_code == 200
    assert '<html' in r.text.lower()


def test_api_crud_sequence():
    # initial list
    r = client.get('/api/todos/')
    assert r.status_code == 200
    before = r.json()

    # create
    payload = {'title': 'pytest item', 'description': 'created by pytest'}
    r = client.post('/api/todos/', json=payload)
    assert r.status_code == 200
    created = r.json()
    assert created['title'] == payload['title']
    todo_id = created['id']

    # get
    r = client.get(f'/api/todos/{todo_id}')
    assert r.status_code == 200

    # update
    r = client.put(f'/api/todos/{todo_id}', json={'title': 'updated pytest', 'completed': True})
    assert r.status_code == 200
    updated = r.json()
    assert updated['title'] == 'updated pytest'
    assert updated['completed'] is True

    # delete
    r = client.delete(f'/api/todos/{todo_id}')
    assert r.status_code == 204

    # confirm deletion
    r = client.get(f'/api/todos/{todo_id}')
    assert r.status_code == 404
