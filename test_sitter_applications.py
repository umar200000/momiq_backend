import copy
import json
import secrets
import unittest

import operator_access
import server
import sitter_applications
import test_api
from test_media import fixture_image


class SitterApplicationTests(unittest.TestCase):
    req = test_api.ApiTests.req
    login = test_api.ApiTests.login
    setUp = test_api.ApiTests.setUp

    @classmethod
    def setUpClass(cls):
        test_api.ApiTests.setUpClass.__func__(cls)

    @classmethod
    def tearDownClass(cls):
        test_api.ApiTests.tearDownClass.__func__(cls)

    def applicant(self):
        session = self.login('99800' + str(secrets.randbelow(10**7)).zfill(7))
        account = session['account']
        account['profile'] = {'first': 'TEST', 'last': 'Applicant', 'photo': fixture_image()}
        account['sitterProfile'] = {'years': 3, 'about': 'TEST description', 'housing': 'house',
                                    'homePhotos': [fixture_image('cyan'), fixture_image(), fixture_image('red')]}
        saved = self.req('/api/me', 'PUT', account, token=session['token'])['account']
        return session, saved

    def review(self, session, account, decision='approve', expected=200):
        application = account['sitterApplication']
        return self.req('/api/admin/users/' + session['userId'] + '/sitter-review', 'POST',
                        {'decision': decision, 'reason': 'TEST full profile review',
                         'revision': application['revision'], 'profileHash': application['profileHash']},
                        admin=True, expected=expected)

    def listing(self, token, expected=200):
        current = self.req('/api/me/listings', token=token)
        return self.req('/api/me/listings', 'PUT', {'_revision': current['_revision'], 'housing': 'house',
            'listings': [{'type': 'homeVisit', 'pets': ['cat'], 'price': 50000, 'capacity': None,
                          'location': None, 'active': True}]}, token=token, expected=expected)

    def test_unreviewed_profile_cannot_create_even_inactive_listing_and_admin_sees_all_media(self):
        session, account = self.applicant()
        self.assertEqual(account['sitterApplication']['status'], 'pending')
        self.listing(session['token'], 403)
        self.req('/api/me/listings', 'PUT', {'_revision': 0, 'housing': 'house', 'listings': [
            {'type': 'personal', 'pets': ['dog'], 'price': 50000, 'capacity': 1, 'location': {'lat':41.31,'lon':69.28,'address':'TEST'}, 'active': False}]},
            token=session['token'], expected=403)
        admin = self.req('/api/admin/users/' + session['userId'], admin=True)['user']
        self.assertEqual(admin['account']['sitterProfile']['homePhotos'], account['sitterProfile']['homePhotos'])
        self.assertEqual(admin['account']['profile']['photo'], account['profile']['photo'])
        rows = self.req('/api/admin/users?role=sitter&status=pending&q=' + session['userId'], admin=True)['users']
        self.assertEqual(rows[0]['id'], session['userId'])
        approved = self.review(session, account)
        self.assertEqual(approved['status'], 'approved')
        self.assertFalse(approved['identityVerified'])
        saved = self.listing(session['token'])
        self.assertEqual(saved['moderation']['homeVisit']['status'], 'pending')
        self.review(session, account, expected=409)  # stale/double approval

    def test_rejection_reason_and_resubmit_never_grant_approval(self):
        session, account = self.applicant()
        rejected = self.review(session, account, 'reject')
        current = self.req('/api/me', token=session['token'])['account']
        self.assertEqual(current['sitterApplication'], rejected)
        self.assertEqual(rejected['reason'], 'TEST full profile review')
        self.listing(session['token'], 403)
        body = {key: rejected[key] for key in ('revision', 'profileHash')}
        pending = self.req('/api/me/sitter-application/resubmit', 'POST', body, token=session['token'])
        self.assertEqual(pending['status'], 'pending')
        self.req('/api/me/sitter-application/resubmit', 'POST', body, token=session['token'], expected=409)
        self.listing(session['token'], 403)
        self.review(session, self.req('/api/me', token=session['token'])['account'])
        self.listing(session['token'])

    def test_changed_photos_invalidate_approval_and_stale_admin_decision(self):
        session, account = self.applicant()
        changed = copy.deepcopy(account)
        changed['sitterProfile']['homePhotos'][0] = fixture_image('blue')
        changed = self.req('/api/me', 'PUT', changed, token=session['token'])['account']
        self.review(session, account, expected=409)
        self.review(session, changed)
        self.listing(session['token'])
        changed = self.req('/api/me', token=session['token'])['account']
        changed['sitterProfile']['about'] = 'TEST updated description'
        saved = self.req('/api/me', 'PUT', changed, token=session['token'])['account']
        self.assertEqual(saved['sitterApplication']['status'], 'pending')
        self.listing(session['token'], 403)

    def test_client_cannot_forge_approval_and_unrelated_preferences_preserve_it(self):
        session, account = self.applicant()
        account['sitterApplication']['status'] = 'approved'
        saved = self.req('/api/me', 'PUT', account, token=session['token'])['account']
        self.assertEqual(saved['sitterApplication']['status'], 'pending')
        self.review(session, saved)
        saved = self.req('/api/me', token=session['token'])['account']
        approved = saved['sitterApplication']
        saved['language'] = 'en'
        saved['sitterProfile']['closedDates'] = ['2027-01-01']
        saved = self.req('/api/me', 'PUT', saved, token=session['token'])['account']
        self.assertEqual(saved['sitterApplication'], approved)
        path = '/api/admin/users/' + session['userId'] + '/sitter-review'
        for role in ('support', 'finance', 'moderation'):
            self.assertFalse(operator_access.permits(role, 'POST', path))
        self.req(path, 'POST', {}, token=session['token'], expected=401)

    def test_incomplete_profile_and_empty_reason_cannot_be_approved(self):
        session, account = self.applicant()
        account['profile']['photo'] = None
        account = self.req('/api/me', 'PUT', account, token=session['token'])['account']
        self.review(session, account, expected=409)
        application = account['sitterApplication']
        self.req('/api/admin/users/' + session['userId'] + '/sitter-review', 'POST',
            {'decision': 'reject', 'reason': ' ', 'revision': application['revision'],
             'profileHash': application['profileHash']}, admin=True, expected=400)
        self.assertEqual(self.req('/api/me', token=session['token'])['account']['sitterApplication'], application)


if __name__ == '__main__':
    unittest.main()
