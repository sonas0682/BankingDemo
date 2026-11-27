import pytest
from fastapi.testclient import TestClient
from app.main import app
from scripts.init_db import seed, password

@pytest.fixture(scope='module',autouse=True)
def db(): seed()
@pytest.fixture()
def client():
    with TestClient(app) as c: yield c
def test_valid_login_and_dashboard(client):
    r=client.post('/api/login',json={'username':'user001','password':password(1)}); assert r.status_code==200
    assert client.get('/api/dashboard',headers={'X-Session-ID':r.json()['session_id']}).status_code==200
def test_expected_auth_outcomes(client):
    assert client.post('/api/login',json={'username':'nope','password':'x'}).status_code==401
    assert client.post('/api/login',json={'username':'user001','password':'bad'}).status_code==401
    assert client.post('/api/login',json={'username':'user111','password':password(111)}).status_code==423
    assert client.post('/api/login',json={'username':'user126','password':password(126)}).status_code==403
def test_invalid_session_and_database_error(client):
    assert client.get('/api/dashboard').status_code==401
    assert client.post('/api/login',json={'username':'user001','password':password(1),'inject_db_error':True}).status_code==503
def test_correlation_id_propagation(client):
    r=client.get('/health',headers={'X-Correlation-ID':'test-correlation'}); assert r.headers['X-Correlation-ID']=='test-correlation'
def test_risk_timeout_returns_controlled_503(client):
    """Regression: a downstream timeout is safely surfaced as service unavailable, never 500."""
    r=client.post('/api/login',json={'username':'user001','password':password(1),'incident_mode':True})
    assert r.status_code==503
    assert r.json()['detail']['error_code']=='RISK_SERVICE_UNAVAILABLE'
