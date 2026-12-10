import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import catalog
import server
from test_media import fixture_image


def approve_sitter(uid):
    with server.db() as con:
        application=catalog.sitter_applications.state(con,uid)
        con.commit()
        catalog.sitter_applications.decide(con,uid,{**{k:application[k] for k in ('revision','profileHash')},'decision':'approve','reason':'TEST fixture profile reviewed'},'admin')


class CatalogTests(unittest.TestCase):
    def test_resubmitting_hidden_listing_keeps_administrator_restoration_required(self):
        self.save();self.review()
        revision=2
        for decision in ('reject','suspend'):
            for operation in ('save','edit','pause','archive','remove'):
                with self.subTest(decision=decision,operation=operation):
                    with server.db() as con:revision=catalog.revision(con,'abc')
                    self.review(revision,decision);revision+=1
                    changed=copy.deepcopy(self.listing)
                    if operation=='edit':changed['listings'][0]['price']+=100
                    if operation=='pause':changed['listings'][0]['active']=False
                    if operation=='remove':changed['listings']=[]
                    if operation=='archive':
                        with server.db() as con:catalog.archive(con,'abc','boarding',revision)
                    else:self.save(changed,revision)
                    revision+=1
                    submitted=self.save(revision=revision);revision+=1
                    self.assertEqual(submitted['moderation']['boarding']['status'],'pending')
                    with self.assertRaises(catalog.CatalogError) as caught:
                        with server.db() as con:
                            catalog.review(con,'abc','boarding',{'decision':'approve','reason':'TEST moderator retry',
                                'testOnly':True,'_revision':revision},'moderator','local','moderation')
                    self.assertEqual(caught.exception.status,403)
                    self.assertTrue(submitted['moderation']['boarding']['requiresAdminApproval'])
                    self.assertEqual(self.public(),[])
                    with server.db() as con:self.assertEqual(catalog.revision(con,'abc'),revision)
                    restored=self.review(revision);revision+=1
                    self.assertFalse(restored['moderation']['boarding']['requiresAdminApproval'])
                    self.assertEqual(len(self.public()),1)

    def test_restoration_history_is_service_scoped_and_admin_release_allows_normal_review(self):
        data=copy.deepcopy(self.listing)
        data['listings'].append({**data['listings'][0],'type':'personal','capacity':1})
        self.save(data);self.review(decision='reject')
        with server.db() as con:
            con.execute("INSERT INTO audit(actor,action,target,time) VALUES('TEST','listing-reject','legacy non-JSON',?)",(server.now(),))
        submitted=self.save(data,2)
        self.assertTrue(submitted['moderation']['boarding']['requiresAdminApproval'])
        self.assertFalse(submitted['moderation']['personal']['requiresAdminApproval'])
        with server.db() as con:
            catalog.review(con,'abc','personal',{'decision':'approve','reason':'TEST unrelated service',
                           'testOnly':True,'_revision':3},'moderator','local','moderation')
        self.review(4)
        data['listings'][0]['price']+=100
        changed=self.save(data,5)
        self.assertFalse(changed['moderation']['boarding']['requiresAdminApproval'])
        with server.db() as con:
            catalog.review(con,'abc','boarding',{'decision':'approve','reason':'TEST normal later review',
                           'testOnly':True,'_revision':6},'moderator','local','moderation')
        self.assertEqual(len(self.public()),2)

    def test_service_moderation_is_independent_and_pages_do_not_repeat_sibling_services(self):
        data=copy.deepcopy(self.listing)
        data['listings']=[{**data['listings'][0],'type':kind,'capacity':1 if kind=='personal' else 2} for kind in catalog.SERVICES]
        self.save(data)
        for kind in ('boarding','personal'):
            with server.db() as con:
                revision=catalog.document(con,'abc')['_revision'];con.commit()
                catalog.review(con,'abc',kind,{'decision':'approve','reason':'TEST per-service approval','testOnly':True,'_revision':revision},'admin','local')
        with server.db() as con:
            items=list(catalog.iter_profiles(con,'local'))
            self.assertEqual([item['id'] for item in items],['abc:boarding','abc:personal'])
            self.assertEqual([item['id'] for item in catalog.iter_profiles(con,'local',after='abc:boarding')],['abc:personal'])
            self.assertEqual(list(catalog.iter_profiles(con,'local',service='homeVisit')),[])
            self.assertIsNone(catalog.profile(con,'local','abc:homeVisit'))
            self.assertEqual(catalog.profile(con,'local','abc:personal')['capacity'],1)
            self.assertNotIn('PRIVATE STREET',json.dumps(items))

    def test_targeted_discovery_keeps_eligibility_and_ignores_unrelated_corrupt_profile(self):
        self.save();self.review()
        with server.db() as con:
            expected=catalog.profile(con,'local','abc:boarding')
            self.assertIsNotNone(expected)
            self.assertNotIn('PRIVATE STREET',json.dumps(expected))
            con.execute("INSERT INTO users VALUES('eee','998000009999','invalid legacy JSON',0,?)",(server.now(),))
            con.execute("INSERT INTO user_roles VALUES('eee','sitter')")
            con.execute("INSERT INTO wallet_accounts VALUES('eee',1500000)")
            con.execute("INSERT INTO listings VALUES('eee','invalid legacy JSON',?)",(server.now(),))
            self.assertTrue(catalog.contacts_exist(con,['abc:boarding','abc:boarding']))
            self.assertFalse(catalog.contacts_exist(con,['abc:boarding','missing:boarding']))
            self.assertFalse(catalog.contacts_exist(con,[{}]))
            self.assertEqual(catalog.profile(con,'local','abc:boarding'),expected)
            for identity in ('abc:other','missing:boarding',"abc' OR 1=1:boarding",None):self.assertIsNone(catalog.profile(con,'local',identity))
            self.assertIsNone(catalog.profile(con,'production','abc:boarding'))
            con.execute("UPDATE users SET blocked=1 WHERE id='abc'")
            self.assertIsNone(catalog.profile(con,'local','abc:boarding'))
            con.execute("UPDATE users SET blocked=0 WHERE id='abc'")
            con.execute("UPDATE wallet_accounts SET balance_minor=1499999 WHERE user_id='abc'")
            self.assertIsNone(catalog.profile(con,'local','abc:boarding'))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = patch.object(server, 'DATA', Path(self.temp.name))
        self.path.start(); self.addCleanup(self.path.stop)
        server.setup()
        self.account = server.default_account()
        self.account['profile'] = {'first':'Test','last':'Enaga','photo':fixture_image()}
        self.account['sitterProfile'] = {'years':1,'about':'TEST ONLY','homePhotos':[fixture_image()], 'housing':'house'}
        self.listing = {'housing':'house','listings':[{'type':'boarding','pets':['cat'],'price':500000,'capacity':2,'active':True,
                       'location':{'lat':41.31234,'lon':69.23456,'address':'PRIVATE STREET 123'}}]}
        with server.db() as con:
            con.execute('INSERT INTO users VALUES(?,?,?,0,?)',('abc','998900123456',json.dumps(self.account),server.now()))
            con.execute("INSERT INTO user_roles VALUES('abc','sitter')")
            con.execute("INSERT INTO wallet_accounts VALUES('abc',1500000)")

        approve_sitter('abc')

    def save(self, data=None, revision=0):
        with server.db() as con:
            return catalog.save(con,'abc',data or self.listing,revision)

    def review(self, revision=1, decision='approve', environment='local', test=True):
        with server.db() as con:
            return catalog.review(con,'abc','boarding',{'decision':decision,'reason':'TEST review','testOnly':test,'_revision':revision},'admin',environment)

    def public(self, environment='local'):
        with server.db() as con:
            con.execute('BEGIN')
            return catalog.profiles(con,environment)

    def test_incomplete_sitter_never_publishes_or_advances_review_revision(self):
        self.save()
        for section,key,value in [('profile','first',''),('profile','last',''),('profile','photo',None),
                                  ('profile','first',True),('profile','last','x'*101),
                                  ('sitterProfile','years',None),('sitterProfile','years',True),
                                  ('sitterProfile','years',-1),('sitterProfile','years',81),
                                  ('sitterProfile','about','  '),('sitterProfile','about',123),
                                  ('sitterProfile','about','x'*4001),('sitterProfile','homePhotos',[]),
                                  ('sitterProfile','homePhotos','not a list'),('sitterProfile','housing','other')]:
            account=copy.deepcopy(self.account);account[section][key]=value
            with server.db() as con:con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(account),))
            with self.subTest(key=key,value=value),self.assertRaises(catalog.CatalogError) as caught:self.review()
            self.assertEqual(caught.exception.status,409)
            self.assertEqual(self.public(),[])
            with server.db() as con:
                self.assertEqual(catalog.revision(con,'abc'),1)
                self.assertEqual(con.execute('SELECT COUNT(*) FROM notifications').fetchone()[0],0)
                self.assertEqual(con.execute("SELECT COUNT(*) FROM audit WHERE action='listing-approve'").fetchone()[0],0)
        with server.db() as con:con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(self.account),))
        self.review();self.assertEqual(len(self.public()),1)

    def test_legacy_home_visit_does_not_require_sitter_home_photos(self):
        account=copy.deepcopy(self.account);account['sitterProfile'].pop('homePhotos')
        self.listing['listings'][0]['type']='homeVisit';self.listing['listings'][0]['location']=None
        with server.db() as con:con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(account),))
        approve_sitter('abc')
        self.save()
        with server.db() as con:
            catalog.review(con,'abc','homeVisit',{'decision':'approve','reason':'TEST home visit','testOnly':True,'_revision':1},'admin','local')
        [entry]=self.public();self.assertEqual(entry['homePhotos'],[])
        self.assertFalse(entry['identityVerified']);self.assertEqual(self.public('production'),[])

    def test_review_required_and_public_address_is_approximate(self):
        self.save()
        self.assertEqual(self.public(),[])
        self.review()
        [entry]=self.public()
        self.assertEqual(entry['id'],'abc:boarding')
        self.assertEqual(entry['price'],500000)
        self.assertEqual(entry['priceUnit'],'animal_day')
        self.assertEqual(entry['location'],{'lat':41.31,'lon':69.23,'address':'Toshkent'})
        self.assertFalse(entry['identityVerified'])
        self.assertNotIn('PRIVATE',json.dumps(entry))
        self.assertEqual(self.public('production'),[])
        with server.db() as con:
            notice=con.execute("SELECT payload FROM notifications WHERE user_id='abc'").fetchone()
            self.assertEqual(json.loads(notice['payload'])['status'],'approved')

    def test_balance_threshold_and_blocking_reversible_without_reapproval(self):
        self.save();self.review()
        for amount,count in [(1499900,0),(1500000,1),(1500100,1)]:
            with server.db() as con: con.execute("UPDATE wallet_accounts SET balance_minor=? WHERE user_id='abc'",(amount,))
            self.assertEqual(len(self.public()),count)
        with server.db() as con: con.execute("UPDATE users SET blocked=1 WHERE id='abc'")
        self.assertEqual(self.public(),[])
        with server.db() as con:
            self.assertTrue(catalog.contacts_exist(con,['abc:boarding']))

    def test_rejected_application_removes_existing_listing_from_discovery(self):
        self.save(); self.review()
        self.assertEqual(len(self.public()), 1)
        with server.db() as con:
            application = catalog.sitter_applications.state(con, 'abc')
            con.commit()
            catalog.sitter_applications.decide(con, 'abc', {
                'revision': application['revision'], 'profileHash': application['profileHash'],
                'decision': 'reject', 'reason': 'TEST profile rejected'}, 'admin')
        self.assertEqual(self.public(), [])
        with self.assertRaises(catalog.CatalogError) as caught:
            self.save(revision=2)
        self.assertEqual(caught.exception.status, 403)

    def test_profile_housing_syncs_listing_capacity_and_requires_new_review(self):
        self.save(); self.review()
        changed = copy.deepcopy(self.account)
        changed['sitterProfile']['housing'] = 'apartment'
        with server.db() as con:
            catalog.invalidate_profile(con, 'abc', self.account, changed)
            con.execute('UPDATE users SET account=? WHERE id=?', (json.dumps(changed), 'abc'))
        with server.db() as con:
            saved = catalog.document(con, 'abc')
            self.assertEqual(saved['housing'], 'apartment')
            self.assertEqual(saved['listings'][0]['capacity'], 1)
            self.assertEqual(saved['listings'][0]['price'], 500000)
            self.assertEqual(saved['sitterApplication']['status'], 'pending')
            self.assertEqual(saved['moderation']['boarding']['status'], 'pending')
            self.assertEqual(saved['_revision'], 3)
        self.assertEqual(self.public(), [])
        approve_sitter('abc'); self.review(revision=3)
        self.assertEqual(self.public()[0]['capacity'], 1)

    def test_stale_housing_cannot_be_written_or_approved_and_profile_save_repairs_legacy(self):
        stale = copy.deepcopy(self.listing)
        stale['housing'] = 'apartment'; stale['listings'][0]['capacity'] = 1
        with self.assertRaises(catalog.CatalogError) as caught:
            self.save(stale)
        self.assertEqual(caught.exception.status, 409)
        self.save(); self.review()
        with server.db() as con:
            con.execute('UPDATE listings SET data=? WHERE user_id=?', (json.dumps(stale), 'abc'))
        self.assertEqual(self.public(), [])
        with self.assertRaises(catalog.CatalogError):
            self.review(revision=2)
        with server.db() as con:
            catalog.invalidate_profile(con, 'abc', self.account, self.account)
            self.assertEqual(catalog.document(con, 'abc')['housing'], 'house')
            self.assertEqual(catalog.document(con, 'abc')['_revision'], 3)

    def test_stale_save_or_admin_review_rolls_back(self):
        self.save()
        with self.assertRaises(catalog.CatalogError) as caught: self.save(revision=0)
        self.assertEqual(caught.exception.status,409)
        self.review()
        with self.assertRaises(catalog.CatalogError): self.review(revision=1,decision='reject')
        with server.db() as con:
            self.assertEqual(catalog.document(con,'abc')['_revision'],2)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM audit WHERE action='listing-reject'").fetchone()[0],0)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM notifications WHERE user_id='abc'").fetchone()[0],1)
        self.assertEqual(len(self.public()),1)

    def test_listing_receipts_keep_their_own_committed_revision(self):
        receipts = {}
        original_commit = server.ClosingConnection.commit
        def after_commit(connection):
            original_commit(connection)
            # Each following writer finishes before the previous call returns.
            if pending:
                name, write = pending.pop(0)
                receipts[name] = write()

        def archive():
            with server.db() as con:
                return catalog.archive(con, 'abc', 'boarding', 2)

        pending = [('review', self.review), ('archive', archive),
                   ('reopen', lambda: self.save(revision=3))]
        with patch.object(server.ClosingConnection, 'commit', after_commit):
            receipts['save'] = self.save()
        for revision, (name, status) in enumerate([
                ('save', 'pending'), ('review', 'approved'),
                ('archive', 'archived'), ('reopen', 'pending')], start=1):
            with self.subTest(name=name):
                self.assertEqual(receipts[name]['_revision'], revision)
                self.assertEqual(receipts[name]['moderation']['boarding']['status'], status)
                self.assertEqual(receipts[name]['listings'][0]['active'], name != 'archive')

    def test_edits_invalidate_approval_but_notifications_do_not(self):
        self.save();self.review()
        after=copy.deepcopy(self.account);after['notifications']={'push':False}
        with server.db() as con:
            catalog.invalidate_profile(con,'abc',self.account,after)
            con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(after),))
        self.assertEqual(len(self.public()),1)
        edited=copy.deepcopy(after);edited['profile']['first']='Changed'
        with server.db() as con:
            catalog.invalidate_profile(con,'abc',after,edited)
            con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(edited),))
        self.assertEqual(self.public(),[])
        with self.assertRaises(catalog.CatalogError): self.review(revision=2)
        approve_sitter('abc')
        self.review(revision=3)
        changed=copy.deepcopy(self.listing);changed['listings'][0]['price']=600000
        result=self.save(changed,revision=4)
        self.assertEqual(result['moderation']['boarding']['status'],'pending')
        self.assertEqual(self.public(),[])

    def test_owner_pause_can_resume_but_admin_suspension_cannot_be_bypassed(self):
        self.save();self.review()
        paused=copy.deepcopy(self.listing);paused['listings'][0]['active']=False
        self.save(paused,2)
        self.assertEqual(self.public(),[])
        self.save(revision=3)
        self.assertEqual(len(self.public()),1)
        self.review(4,'suspend')
        self.save(revision=5)
        self.assertEqual(self.public(),[])
        self.review(6)
        self.save({'housing':'house','listings':[]},7)
        self.assertEqual(self.public(),[])
        with server.db() as con:
            self.assertTrue(catalog.contacts_exist(con,['abc:boarding']))

    def test_no_implicit_identity_approval_or_incomplete_profile(self):
        self.save()
        for environment,test in [('production',True),('local',False)]:
            with self.assertRaises(catalog.CatalogError): self.review(environment=environment,test=test)
        incomplete=copy.deepcopy(self.account);incomplete['profile']['photo']=None
        with server.db() as con: con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(incomplete),))
        with self.assertRaisesRegex(catalog.CatalogError,'profil rasmi'):
            self.review()
        with server.db() as con:
            self.assertEqual(catalog.document(con,'abc')['_revision'],1)

    def test_profile_change_invalidates_pending_admin_form_revision(self):
        self.save()
        changed=copy.deepcopy(self.account);changed['sitterProfile']['about']='Changed terms'
        with server.db() as con:
            catalog.invalidate_profile(con,'abc',self.account,changed)
            con.execute("UPDATE users SET account=? WHERE id='abc'",(json.dumps(changed),))
        with self.assertRaises(catalog.CatalogError): self.review()

    def test_archive_keeps_editable_terms_and_restoration_requires_review(self):
        self.save();self.review()
        with server.db() as con:
            saved=catalog.archive(con,'abc','boarding',2)
        self.assertEqual(saved['moderation']['boarding']['status'],'archived')
        self.assertEqual(saved['listings'][0]['price'],500000)
        self.assertFalse(saved['listings'][0]['active'])
        self.assertEqual(self.public(),[])
        self.save(revision=3)
        self.assertEqual(self.public(),[])
        self.review(4)
        self.assertEqual(len(self.public()),1)
