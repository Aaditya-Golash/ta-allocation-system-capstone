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


def test_contact_form_success(client, sample_users):
    login(client, email=sample_users['student'].email)

    res = client.post('/support/contact', data={
        'name': 'Alice',
        'email': 'alice@example.com',
        'subject': 'Test Submission',
        'recipient': 'admin',
        'message': 'This is a test message.'
    }, follow_redirects=True)

    assert b'Contact Us' in res.data
    assert res.status_code == 200


def test_contact_form_missing_fields(client, sample_users):
    login(client, email=sample_users['student'].email)

    res = client.post('/support/contact', data={
        'name': 'Alice',
        'email': '',
        'subject': '',
        'recipient': 'admin',
        'message': ''
    }, follow_redirects=True)

    assert res.status_code == 200
    assert b'Failed to send message' in res.data or b'required' in res.data
