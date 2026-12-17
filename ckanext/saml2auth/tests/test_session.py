"""
Copyright (c) 2020 Keitaro AB

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as
published by the Free Software Foundation, either version 3 of the
License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""
from unittest import mock

import pytest
from flask import redirect

from ckan.lib import signals

from ckanext.saml2auth.tests.test_blueprint_get_request import _prepare_unsigned_response


BASE_URL = 'http://test.ckan.net'
IDP_LOGOUT_URL = 'https://idp.example.org/logout'


def _session_cookie(response):
    """ The (only) CKAN session cookie set by a response """
    cookies = [c for c in response.headers.getlist('Set-Cookie') if c.startswith('ckan=')]
    assert len(cookies) == 1
    return cookies[0]


def _cookie_value(cookie):
    return cookie.split(';')[0].split('=', 1)[1]


@pytest.mark.usefixtures('clean_db', 'with_plugins')
@pytest.mark.ckan_config('SESSION_TYPE', 'redis')
class TestSession:

    def _saml_login(self, app, cookie=None):
        """ Log in with a SAML response. Returns the value of the session cookie """
        headers = {'Cookie': f'ckan={cookie}'} if cookie else {}
        response = app.test_client(use_cookies=False).post(
            '/acs', base_url=BASE_URL, headers=headers, follow_redirects=False,
            data={'SAMLResponse': _prepare_unsigned_response()},
        )
        assert response.status_code == 302
        return _cookie_value(_session_cookie(response))

    def _get(self, app, url, cookie):
        return app.test_client(use_cookies=False).get(
            url, base_url=BASE_URL, headers={'Cookie': f'ckan={cookie}'}, follow_redirects=False,
        )

    def _is_logged_in(self, app, cookie):
        """ Only logged in users can see their dashboard """
        return self._get(app, '/dashboard/datasets', cookie).status_code == 200

    def test_login_changes_the_session_id(self, app):
        """ A session id known before the login is useless after it """
        old_cookie = self._saml_login(app)
        new_cookie = self._saml_login(app, cookie=old_cookie)

        assert new_cookie != old_cookie
        assert self._is_logged_in(app, new_cookie)
        assert not self._is_logged_in(app, old_cookie)

    def test_login_changes_the_csrf_token(self, app):
        with mock.patch('ckanext.saml2auth.views.saml2auth.rotate_token') as rotate_token:
            self._saml_login(app)
        rotate_token.assert_called_once_with()

    def test_logout_with_idp_redirect_ends_the_session(self, app):
        """ The session cookie does not work after a logout that continues in the IdP """
        cookie = self._saml_login(app)
        assert self._is_logged_in(app, cookie)

        with mock.patch('ckanext.saml2auth.plugin._perform_slo', return_value=redirect(IDP_LOGOUT_URL)):
            response = self._get(app, '/user/_logout', cookie)

        assert response.headers['Location'] == IDP_LOGOUT_URL
        assert 'Expires=Thu, 01 Jan 1970' in _session_cookie(response)
        assert not self._is_logged_in(app, cookie)

    def test_logout_without_idp_redirect_ends_the_session(self, app):
        cookie = self._saml_login(app)

        with mock.patch('ckanext.saml2auth.plugin._perform_slo', return_value=None):
            response = self._get(app, '/user/_logout', cookie)

        assert response.status_code == 302
        assert not self._is_logged_in(app, cookie)

    def test_logout_with_idp_redirect_sends_the_logout_signal(self, app):
        cookie = self._saml_login(app)
        users = []

        def receiver(sender, user, **kwargs):
            users.append(user.email)

        with signals.user_logged_out.connected_to(receiver):
            with mock.patch('ckanext.saml2auth.plugin._perform_slo', return_value=redirect(IDP_LOGOUT_URL)):
                self._get(app, '/user/_logout', cookie)

        assert users == ['test@example.com']
