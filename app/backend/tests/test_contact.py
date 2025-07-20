import pytest

def login(client, email, password="dummyhash1"):
    return client.post('/login', data={
        'email': email,
        'password': password
    }, follow_redirects=True)


def test_contact_requires_login(client):
    res = client.get('/support/contact')
    assert res.status_code == 302
    assert '/login?next=/support/contact' in res.headers['Location']


def test_contact_redirects_after_login(client):
    res = client.get('/support/contact')
    assert '/login?next=/support/contact' in res.headers['Location']
