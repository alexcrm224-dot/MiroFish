"""Single-origin production entry point with mandatory HTTP Basic authentication."""
import base64
import hmac
import os
from pathlib import Path
from flask import Flask, abort, send_from_directory
from werkzeug.wrappers import Response


class PasswordGate:
    def __init__(self, app, username, password):
        if not username or len(password) < 20:
            raise RuntimeError('Set MIROFISH_USERNAME and MIROFISH_PASSWORD (at least 20 characters)')
        self.app, self.username, self.password = app, username, password

    def __call__(self, environ, start_response):
        if environ.get('PATH_INFO') == '/health' and environ.get('REQUEST_METHOD') in ('GET', 'HEAD'):
            return self.app(environ, start_response)
        valid = False
        try:
            scheme, token = environ.get('HTTP_AUTHORIZATION', '').split(' ', 1)
            user, password = base64.b64decode(token, validate=True).decode().split(':', 1)
            valid = (scheme.lower() == 'basic' and
                     hmac.compare_digest(user.encode(), self.username.encode()) and
                     hmac.compare_digest(password.encode(), self.password.encode()))
        except (ValueError, UnicodeError):
            pass
        if not valid:
            return Response('Sign in to MiroFish', 401, headers={
                'WWW-Authenticate': 'Basic realm="MiroFish", charset="UTF-8"',
                'Cache-Control': 'no-store'})(environ, start_response)
        return self.app(environ, start_response)


def create_application():
    from app import create_app
    from app.config import Config
    errors = Config.validate()
    if errors:
        raise RuntimeError('; '.join(errors))
    app = create_app()
    dist = Path(__file__).resolve().parent.parent / 'frontend' / 'dist'

    @app.route('/')
    @app.route('/<path:filename>')
    def frontend(filename='index.html'):
        if filename == 'api' or filename.startswith('api/'):
            abort(404)
        candidate = (dist / filename).resolve()
        if not candidate.is_relative_to(dist):
            abort(404)
        if candidate.is_file():
            return send_from_directory(dist, filename)
        return send_from_directory(dist, 'index.html')

    app.wsgi_app = PasswordGate(app.wsgi_app, os.environ.get('MIROFISH_USERNAME', ''),
                                os.environ.get('MIROFISH_PASSWORD', ''))
    return app
