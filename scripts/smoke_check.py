from fastapi.testclient import TestClient
from app.main import app
c=TestClient(app)
assert c.get('/health').status_code==200
r=c.post('/api/auth/login',json={'email':'admin@libratest.local','password':'Admin@123'}); assert r.status_code==200,r.text
h={'Authorization':'Bearer '+r.json()['access_token']}
assert c.get('/api/books',headers=h).status_code==200
print('LibraTest smoke checks passed')
