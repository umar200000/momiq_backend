from contextlib import ExitStack
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

import deploy_smoke
import server


class DeploySmokeTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        tmp = self.stack.enter_context(tempfile.TemporaryDirectory())
        self.stack.enter_context(patch.object(server, 'DATA', Path(tmp)))
        self.stack.enter_context(patch.object(server, 'ENVIRONMENT', 'test'))
        self.stack.enter_context(patch.object(server, 'RELEASE_SHA', 'a' * 40))
        server.setup()
        self.responses = {}
        self.boundaries = {}
        self.requests = []
        owner = self

        class Handler(server.Handler):
            def log_message(self, *args): pass
            def log_request(self, *args): pass
            def handle_request(self):
                owner.requests.append((self.command, self.path))
                if self.path in owner.boundaries.get(self.server.server_port, set()):
                    self.send_response(404); self.end_headers(); return
                override = owner.responses.get(self.path)
                if override:
                    status, body, headers = override
                    self.send_response(status)
                    for key, value in headers.items(): self.send_header(key, value)
                    self.end_headers()
                    self.wfile.write(body)
                    return
                super().handle_request()

        self.http = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.url = 'http://127.0.0.1:' + str(self.http.server_port)

    def stop(self):
        self.http.shutdown(); self.http.server_close(); self.thread.join()

    def check(self, **kwargs):
        return deploy_smoke.check(self.url, self.url, 'a' * 40, 'test', **kwargs)

    def test_real_read_only_workload_ignores_proxy_and_preserves_every_table(self):
        with server.db() as con: before = '\n'.join(con.iterdump())
        with patch.dict('os.environ', {'HTTP_PROXY': 'http://127.0.0.1:1', 'http_proxy': 'http://127.0.0.1:1',
                                      'NO_PROXY': '', 'no_proxy': ''}):
            result = self.check(admin_dir=server.ADMIN)
        self.assertTrue(result['ok']); self.assertTrue(result['adminBytesVerified'])
        self.assertGreaterEqual(len(result['checks']), 27)
        self.assertEqual(len({c['check'] for c in result['checks']}),len(result['checks']))
        self.assertEqual(set(method for method, _ in self.requests), {'GET'})
        with server.db() as con: self.assertEqual('\n'.join(con.iterdump()), before)
        text = json.dumps(result)
        for secret in ('password', 'Bearer', 'momiq_admin=', str(server.DATA), self.url):
            self.assertNotIn(secret, text)

    def test_wrong_worker_or_environment_and_hosted_test_login_fail(self):
        with patch.object(server, 'RELEASE_SHA', 'b' * 40):
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'wrong release'):
                self.check()
        with self.assertRaises(deploy_smoke.SmokeFailure):
            deploy_smoke.check(self.url, self.url, 'a' * 40, 'production')
        with server.db() as con:
            con.execute("UPDATE runtime_metadata SET value='staging' WHERE key='environment'")
        with patch.object(server, 'ENVIRONMENT', 'staging'), patch.object(server, 'DEV_LOGIN', True):
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'test login'):
                deploy_smoke.check(self.url, self.url, 'a' * 40, 'staging')

    def test_page_dependency_missing_from_http_fails_even_without_local_assets(self):
        self.responses['/admin/']=(200,b'<script src="/admin/view_state.js" defer></script>',
            {'Content-Type':'text/html','X-Content-Type-Options':'nosniff',
             'Content-Security-Policy':"frame-ancestors 'none'"})
        self.responses['/admin/view_state.js']=(404,b'',{})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'admin-view_state.js'):
            self.check()

    def test_invalid_page_dependency_never_requests_an_external_origin(self):
        self.responses['/admin/']=(200,b'<script src="https://example.com/private.js"></script>',
            {'Content-Type':'text/html','X-Content-Type-Options':'nosniff',
             'Content-Security-Policy':"frame-ancestors 'none'"})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'page dependencies'):
            self.check()
        self.assertEqual(self.requests[-1],('GET','/admin/'))

    def test_extra_script_bytes_must_match_the_candidate_not_just_return_200(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            headers={'Content-Type':'text/javascript','X-Content-Type-Options':'nosniff',
                     'Content-Security-Policy':"frame-ancestors 'none'"}
            for name in (*deploy_smoke.ASSETS,'view_state.js'):
                raw=b'/* candidate */'
                if name=='index.html':raw=b'<script src="/admin/view_state.js"></script>'
                (root/name).write_bytes(raw)
                path='/admin/' if name=='index.html' else '/admin/'+name
                self.responses[path]=(200,raw,headers)
            self.assertTrue(self.check(admin_dir=root)['adminBytesVerified'])
            self.responses['/admin/view_state.js']=(200,b'/* old */',headers)
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'asset mismatch: view_state.js'):
                self.check(admin_dir=root)

    def test_release_smoke_refuses_old_schema_or_missing_mobile_features(self):
        headers={'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}
        identity={'ok':True,'mode':'test','releaseSha':'a'*40}
        self.responses['/api/ready']=(200,json.dumps({**identity,'schemaVersion':1}).encode(),headers)
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'schema version'):self.check()
        self.responses.clear()
        self.responses['/api/health']=(200,json.dumps({**identity,'mobileFeatures':[]}).encode(),headers)
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'capabilities'):self.check()
        self.responses.clear()
        with server.db() as con:con.execute("UPDATE runtime_metadata SET value='production' WHERE key='environment'")
        with patch.object(server,'ENVIRONMENT','production'),patch.object(server,'DEV_LOGIN',False):
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'mobile login'):
                deploy_smoke.check(self.url,self.url,'a'*40,'production',mobile_release=True)
            hosted={**identity,'mode':'production','mobileFeatures':list(deploy_smoke.MOBILE_FEATURES),
                    'testLogin':False,'sms':True,'clientLoginEnabled':False}
            self.responses['/api/health']=(200,json.dumps(hosted).encode(),headers)
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'mobile login'):
                deploy_smoke.check(self.url,self.url,'a'*40,'production',mobile_release=True)
            hosted.update(clientLoginEnabled=True)
            def release(pin):
                self.responses['/api/health']=(200,json.dumps(hosted).encode(),headers)
                return deploy_smoke.check(self.url,self.url,'a'*40,'production',mobile_release=True,area_sha256=pin)
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'service area'):release('c'*64)
            hosted['serviceAreaSha256']='c'*64
            for invalid in (None,'broken','d'*64):
                with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'service area'):release(invalid)
            self.assertTrue(release('c'*64)['mobileReleaseChecked'])

    def test_release_smoke_rejects_an_edge_that_drops_the_query_limit(self):
        path='/api/health?'+'&'.join(['q=1']*33)
        headers={'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}
        self.responses[path]=(200,b'{"ok":true}',headers)
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'excess-query-fields'):
            self.check()
        self.responses[path]=(400,b'{"unrelated":true}',headers)
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'query limit response'):
            self.check()

    def test_redirect_never_follows_and_protected_success_is_failure(self):
        self.responses['/api/health'] = (302, b'', {'Location': self.url + '/redirect-target'})
        with self.assertRaises(deploy_smoke.SmokeFailure): self.check()
        self.assertEqual(self.requests, [('GET', '/api/health')])
        self.responses.clear(); self.requests.clear()
        self.responses['/api/me'] = (200, b'{"private":"must not print"}', {})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'unexpected HTTP status 200'):
            self.check()

    def test_stale_admin_bytes_bad_json_and_cache_policy_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'index.html').write_text('old release', encoding='utf-8')
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'asset mismatch'):
                self.check(admin_dir=Path(tmp))
        headers = {'Content-Type': 'application/json', 'Cache-Control': 'no-store',
                   'X-Content-Type-Options': 'nosniff'}
        self.responses['/api/health'] = (200, b'invalid JSON', headers)
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'invalid JSON'): self.check()
        self.responses['/api/health'] = (200, b'{}', {**headers, 'Cache-Control': 'public'})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'cached'): self.check()
        self.responses['/api/health'] = (200, b'0123456789', headers)
        with patch.object(deploy_smoke, 'MAX_RESPONSE', 8):
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'limit exceeded'): self.check()

    def test_smoke_rejects_an_edge_that_accepts_an_oversized_target(self):
        self.responses['/api/health?q='+'x'*4096]=(200,b'{}',{})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'request-target-limit'):
            self.check()

    def test_smoke_rejects_an_edge_that_discards_origin_headers(self):
        original=server.Handler.handle_request
        def drop_origin(handler):
            if handler.headers.get('Origin') is not None:
                del handler.headers['Origin']
            return original(handler)
        with patch.object(server.Handler,'handle_request',drop_origin):
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'client-origin-foreign'):
                self.check()

    def test_unauthorized_status_cannot_mask_an_account_leak(self):
        self.responses['/api/me'] = (401,b'{"error":"Unauthorized","phone":"private-value"}',
            {'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
        with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'authentication error body') as caught:
            self.check()
        self.assertNotIn('private-value',str(caught.exception))

    def test_catalog_smoke_checks_filtered_rows_and_production_test_marker(self):
        path = '/api/sitters?service=boarding&pet=cat'
        headers = {'Content-Type':'application/json','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}
        item = {'service':0,'pets':['Mushuk'],'testOnly':True}
        def serve(row):
            self.responses[path] = (200,json.dumps({'sitters':[row],'asOf':server.now(),'nextCursor':None}).encode(),headers)
        serve(item)
        self.assertTrue(self.check()['ok'])
        for wrong in ({'pets':['It']},{'service':1},{'service':False}):
            serve({**item,**wrong})
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'Catalog filters'):
                self.check()
        with server.db() as con:
            con.execute("UPDATE runtime_metadata SET value='production' WHERE key='environment'")
        with patch.object(server,'ENVIRONMENT','production'),patch.object(server,'DEV_LOGIN',False):
            serve(item)
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure,'test listing'):
                deploy_smoke.check(self.url,self.url,'a'*40,'production')

    def test_invalid_urls_and_revision_never_send_a_request(self):
        for url in ('http://example.com', 'https://user:pass@example.com', 'https://example.com/path',
                    'https://example.com?token=secret', 'https://example.com/#fragment',
                    'file:///tmp/file', 'https://example.com:bad', 'https://exam ple.com'):
            with self.assertRaises(ValueError):
                deploy_smoke.check(url, self.url, 'a' * 40, 'test')
        with self.assertRaises(ValueError):
            deploy_smoke.check(self.url, self.url, 'main', 'test')
        self.assertEqual(self.requests, [])

    def test_separate_origins_enforce_both_proxy_boundaries(self):
        admin = ThreadingHTTPServer(('127.0.0.1', 0), self.http.RequestHandlerClass)
        thread = threading.Thread(target=admin.serve_forever, daemon=True); thread.start()
        try:
            self.boundaries[self.http.server_port] = {'/api/admin/users'}
            self.boundaries[admin.server_port] = {'/api/me'}
            admin_url = 'http://127.0.0.1:' + str(admin.server_port)
            result = deploy_smoke.check(self.url, admin_url, 'a' * 40, 'test', server.ADMIN)
            self.assertTrue({'public-admin-boundary','admin-client-boundary'}.issubset(
                {c['check'] for c in result['checks']}))
            self.boundaries[admin.server_port].clear()
            with self.assertRaisesRegex(deploy_smoke.SmokeFailure, 'admin-client-boundary'):
                deploy_smoke.check(self.url, admin_url, 'a' * 40, 'test')
        finally:
            admin.shutdown(); admin.server_close(); thread.join()
