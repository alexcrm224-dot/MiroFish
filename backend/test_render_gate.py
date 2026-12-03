import base64
import unittest
from flask import Flask
from render_server import PasswordGate

class GateTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.add_url_rule('/health', endpoint='health', view_func=lambda: 'ok')
        app.add_url_rule('/api/private', endpoint='private', view_func=lambda: 'private', methods=['GET', 'POST'])
        app.wsgi_app = PasswordGate(app.wsgi_app, 'owner', 'a-long-test-password-12345')
        self.client = app.test_client()

    def test_authentication(self):
        for header in ('', 'Basic !!!', 'Basic /w==', 'Bearer abc', 'Basic dXNlcjpwYXNz'):
            for path in ('/', '/api/private', '/assets/app.js'):
                self.assertEqual(self.client.get(path, headers={'Authorization': header}).status_code, 401)
        token = base64.b64encode(b'owner:a-long-test-password-12345').decode()
        self.assertEqual(self.client.post('/api/private', headers={'Authorization': 'Basic '+token}).status_code, 200)

    def test_health_and_fail_closed(self):
        self.assertEqual(self.client.get('/health').status_code, 200)
        self.assertEqual(self.client.post('/health').status_code, 401)
        with self.assertRaises(RuntimeError):
            PasswordGate(lambda: None, 'owner', '')

if __name__ == '__main__':
    unittest.main()
