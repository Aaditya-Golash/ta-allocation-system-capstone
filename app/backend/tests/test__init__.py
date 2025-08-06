import pytest
from flask import url_for


def test_after_request_cache_headers_for_authenticated(client, login_helper, sample_users):
    # Login as student to trigger authenticated branch in after_request
    student = sample_users['student']
    login_helper(student.email, 'dummyhash1')

    # Call a protected endpoint to exercise after_request
    resp = client.get('/api/notifications/')
    assert resp.status_code == 200
    headers = resp.headers
    assert headers.get('Cache-Control') == 'no-cache, no-store, must-revalidate'
    assert headers.get('Pragma') == 'no-cache'
    assert headers.get('Expires') == '0'


def test_404_error_handler(app, client):
    # Request a nonexistent route to trigger the custom 404 handler
    resp = client.get('/this-route-does-not-exist')
    assert resp.status_code == 404
    # Response should be HTML
    assert 'text/html' in resp.content_type
