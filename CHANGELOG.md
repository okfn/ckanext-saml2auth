# 1.3.10 2026-12-17

 - [#20](https://github.com/okfn/ckanext-saml2auth/pull/20) End the CKAN session on logout when the logout continues in the IdP. The old session cookie
   kept working until it expired. Based on the fix in
   [keitaroinc#110](https://github.com/keitaroinc/ckanext-saml2auth/pull/110).
 - [#20](https://github.com/okfn/ckanext-saml2auth/pull/20) Use a new session id and a new CSRF token on login, as CKAN core does (avoid session fixation).
   Based on the fix in [salsadigitalauorg#10](https://github.com/salsadigitalauorg/ckanext-saml2auth/pull/10).
   Both fixes need server-side sessions to be complete (e.g. `SESSION_TYPE = redis`). With the CKAN
   default (`cookie`) the session lives in the cookie, and the server can not invalidate a copy of it.
 - [#20](https://github.com/okfn/ckanext-saml2auth/pull/20) Requires CKAN 2.11.6 or later
 - [#20](https://github.com/okfn/ckanext-saml2auth/pull/20) Tests: move the common settings to `test.ini`
 - [#20](https://github.com/okfn/ckanext-saml2auth/pull/20) CI: test CKAN 2.11 with Python 3.11 and CKAN 2.12 with Python 3.14 (CKAN 2.11.8 dropped Python 3.10)
 - [#21](https://github.com/okfn/ckanext-saml2auth/pull/21) Install `pysaml2>=7.5.5` from PyPI instead of the `peppelinux/pysaml2` fork. 7.5.5 includes
   the fix we needed from [IdentityPython/pysaml2#1021](https://github.com/IdentityPython/pysaml2/pull/1021).

# 1.3.9 2026-09-15

 - [#18](https://github.com/okfn/ckanext-saml2auth/pull/18) Upgade to CKAN 2.12 (drop 2.10 compatibility)

# 1.3.8 2026-06-24

 - [#15](https://github.com/okfn/ckanext-saml2auth/pull/15) Temp fix for dependencies
