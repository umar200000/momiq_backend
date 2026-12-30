import base64
import http.cookiejar
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import server

def home_photos(count=3):
    from io import BytesIO
    from PIL import Image
    result=[]
    for shade in range(count):
        buffer=BytesIO(); Image.new('RGB',(2,2),(shade,0,0)).save(buffer,format='PNG')
        result.append(base64.b64encode(buffer.getvalue()).decode())
    return result

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        server.DATA = Path(cls.temp.name)
        os.environ['MOMIQ_ADMIN_PASSWORD'] = 'test-admin-password'
        server.setup()
        with server.db() as con:
            con.execute("INSERT INTO sitters(id,profile) VALUES(?,?)", ("hoji", json.dumps({"name":"Test sitter"})))
        cls.http = ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        cls.base = 'http://127.0.0.1:'+str(cls.http.server_port)
        cls.thread = threading.Thread(target=cls.http.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()
        cls.temp.cleanup()
    def setUp(self):
        with server.db() as con: con.execute('DELETE FROM attempts')
        self.client = build_opener()
        self.admin = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.req('/api/admin/login','POST',{'username':'admin','password':'test-admin-password'},admin=True)
    def req(self,path,method='GET',data=None,token=None,admin=False,expected=200,origin=None):
        headers={}
        if data is not None: headers['Content-Type']='application/json'
        if token: headers['Authorization']='Bearer '+token
        if origin: headers['Origin']=origin
        request=Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers=headers,method=method)
        try: response=(self.admin if admin else self.client).open(request)
        except HTTPError as e: response=e
        self.assertEqual(response.status,expected)
        return json.loads(response.read())
    def login(self,phone='998901111111'):
        return self.req('/api/auth/login','POST',{'phone':phone,'code':'111111'})
    def test_native_access_and_parser_logs_omit_request_data(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from socket import create_connection
        output = StringIO()
        with redirect_stdout(output):
            with create_connection(self.http.server_address, timeout=5) as client:
                client.sendall(b'GET /api/health?address=private-marker HTTP/1.0\r\nAuthorization: Bearer private-marker\r\n\r\n')
                while client.recv(4096):
                    pass
            with create_connection(self.http.server_address, timeout=5) as client:
                client.sendall(b'private-marker malformed request line\r\n\r\n')
                while client.recv(4096):
                    pass
        lines = output.getvalue().splitlines()
        self.assertEqual(lines.count('http diagnostic'),1)
        records = [json.loads(line) for line in lines if line!='http diagnostic']
        self.assertEqual([(r['status'],r['outcome']) for r in records if r['group']=='health'],[(200,'ok')])
        self.assertEqual([r['status'] for r in records if r['group']=='other'],[400])
        self.assertNotIn('private-marker',output.getvalue())
    def test_roles_and_server_listings(self):
        login = self.req('/api/auth/login','POST',{'phone':'998909991122','code':'111111','role':'sitter'})
        token, uid = login['token'],login['userId']
        users = self.req('/api/admin/users',admin=True)['users']
        self.assertEqual(next(u for u in users if u['id']==uid)['roles'],['sitter'])
        payload = {'housing':'house','listings':[{'type':'boarding','pets':['cat'],'price':100000,'capacity':2,'location':{'lat':41.3,'lon':69.2,'address':'Test address'},'active':True}]}
        self.req('/api/me/listings','PUT',payload,token=token,expected=403)
        account=login['account'];account['profile'].update(first='Sitter',last='Test')
        account['sitterProfile']={'years':1,'about':'','homePhotos':home_photos(),'housing':'house'}
        self.req('/api/me','PUT',account,token=token)
        self.req('/api/me/listings','PUT',payload,token=token)
        self.assertEqual(self.req('/api/me/listings',token=token),payload)
        other=self.login('998909991133')
        self.assertEqual(self.req('/api/me/listings',token=other['token'])['listings'],[])
        self.req('/api/admin/listings',token=token,expected=401)
        ads=self.req('/api/admin/listings',admin=True)['listings']
        self.assertEqual(next(a for a in ads if a['userId']==uid)['price'],100000)
        bad=json.loads(json.dumps(payload));bad['housing']='apartment'
        self.req('/api/me/listings','PUT',bad,token=token,expected=400)
        bad=json.loads(json.dumps(payload));bad['listings'][0]['price']=True
        self.req('/api/me/listings','PUT',bad,token=token,expected=400)
        bad=json.loads(json.dumps(payload));bad['listings'].append(dict(bad['listings'][0],type='personal',capacity=None))
        self.req('/api/me/listings','PUT',bad,token=token,expected=400)
        self.assertEqual(self.req('/api/me/listings',token=token),payload)
        self.req('/api/auth/logout','POST',{},token=token)
        again=self.req('/api/auth/login','POST',{'phone':'998909991122','code':'111111','role':'customer'})
        self.assertEqual(self.req('/api/me/listings',token=again['token']),payload)
        users=self.req('/api/admin/users',admin=True)['users']
        self.assertEqual(next(u for u in users if u['id']==uid)['roles'],['customer','sitter'])
        server.setup()
        with server.db() as con:
            self.assertEqual(server.roles_for(con,uid),['customer','sitter'])

    def test_catalog_contains_only_database_records(self):
        # Other tests publish real listings; operator contacts have no owner account.
        def contacts(items): return [s for s in items if 'sitterId' not in s]
        def contact_names(names): return {k:v for k,v in names.items() if '.' not in k}
        self.assertEqual(contacts(self.req('/api/sitters')['sitters']), [{'id':'hoji','name':'Test sitter'}])
        with server.db() as con:
            con.execute("UPDATE sitters SET active=0 WHERE id='hoji'")
        try:
            self.assertEqual(contacts(self.req('/api/sitters')['sitters']), [])
            self.assertEqual(contact_names(self.req('/api/admin/users',admin=True)['sitters']), {})
        finally:
            with server.db() as con:
                con.execute("UPDATE sitters SET active=1 WHERE id='hoji'")

    def test_registered_profile_survives_logout_and_new_login(self):
        first = self.login('998908888888')
        self.assertEqual(first['account']['profile']['first'], '')
        account = first['account']
        account['profile'].update(first='Actual', last='Person')
        account['sitterProfile'] = {'years':2,'about':'Pet care','homePhotos':home_photos(),'housing':'house'}
        self.req('/api/me','PUT',account,token=first['token'])
        self.req('/api/auth/logout','POST',{},token=first['token'])
        self.req('/api/me',token=first['token'],expected=401)
        second = self.login('998908888888')
        self.assertEqual(first['userId'],second['userId'])
        self.assertEqual(second['account']['profile']['first'],'Actual')
        self.assertEqual(second['account']['sitterProfile']['years'],2)

    def test_auth_and_account_isolation(self):
        a=self.login();b=self.login('998902222222')
        self.req('/api/me',expected=401)
        self.req('/api/admin/users',token=a['token'],expected=401)
        account=a['account'];account['profile'].update(first='Umar',last='Test')
        self.req('/api/me','PUT',account,token=a['token'])
        self.assertEqual(self.req('/api/me',token=a['token'])['account']['profile']['first'],'Umar')
        self.assertEqual(self.req('/api/me',token=b['token'])['account']['profile']['first'],'')
    def test_chat_reply_isolation_and_idempotency(self):
        a=self.login('998903333333');b=self.login('998904444444')
        message={'sitter':'hoji','text':'Salom','requestId':'once'}
        self.req('/api/messages','POST',message,token=a['token'])
        self.req('/api/messages','POST',message,token=a['token'])
        self.assertEqual(len(self.req('/api/messages',token=a['token'])['messages']),1)
        self.assertEqual(self.req('/api/messages',token=b['token'])['messages'],[])
        data=self.req('/api/admin/users/'+a['userId']+'/messages','POST',{'sitter':'hoji','text':'Salom, javob','requestId':'reply'},admin=True)
        self.assertFalse(data['messages'][-1]['mine'])
        self.req('/api/admin/messages/'+data['messages'][-1]['id'],'DELETE',admin=True)
        self.assertEqual(self.req('/api/messages',token=a['token'])['messages'][-1]['text'],'Xabar o‘chirildi')
    def test_admin_block_and_unblock(self):
        a=self.login('998905555555')
        self.req('/api/admin/users/'+a['userId'],'PUT',{'blocked':True},admin=True)
        self.req('/api/me',token=a['token'],expected=403)
        self.req('/api/auth/login','POST',{'phone':'998905555555','code':'111111'},expected=403)
        self.req('/api/admin/users/'+a['userId'],'PUT',{'blocked':False},admin=True)
        self.req('/api/me',token=a['token'])
    def test_parallel_chat_retries_and_conflicting_text(self):
        from concurrent.futures import ThreadPoolExecutor
        a=self.login('998900010151')
        message={'sitter':'hoji','text':'Original','requestId':'test-concurrent'}
        with ThreadPoolExecutor(4) as pool:
            results=list(pool.map(lambda _:self.req('/api/messages','POST',message,token=a['token']),range(4)))
        self.assertTrue(all(len(r['messages'])==1 for r in results))
        self.assertEqual(len({r['messages'][0]['id'] for r in results}),1)
        self.req('/api/messages','POST',{**message,'text':'Different'},token=a['token'],expected=409)
        self.assertEqual(self.req('/api/messages',token=a['token'])['messages'][0]['text'],'Original')

    def test_revoked_sender_and_newly_blocked_recipient_cannot_commit_message(self):
        from unittest.mock import patch
        a=self.login('998900010152')
        message={'sitter':'hoji','text':'Test','requestId':'test-revoked'}
        def revoke(_):
            with server.db() as other: other.execute('DELETE FROM sessions WHERE user_id=?',(a['userId'],))
        def block(_):
            with server.db() as other: other.execute('UPDATE users SET blocked=1 WHERE id=?',(a['userId'],))
        with patch.object(server,'photo',revoke):
            self.req('/api/messages','POST',message,token=a['token'],expected=401)
        with patch.object(server,'photo',block):
            self.req('/api/admin/users/'+a['userId']+'/messages','POST',message,admin=True,expected=409)
        with server.db() as con:
            self.assertEqual(con.execute('SELECT COUNT(*) FROM messages WHERE user_id=?',(a['userId'],)).fetchone()[0],0)
            self.assertFalse(con.execute("SELECT 1 FROM audit WHERE action='reply' AND target=?",(a['userId'],)).fetchone())
    def test_validation_origin_and_revocation(self):
        a=self.login('998906666666')
        self.req('/api/messages','POST',{'sitter':'unknown','text':'x'},token=a['token'],expected=400)
        self.req('/api/messages','POST',{'sitter':'hoji','text':''},token=a['token'],expected=400)
        self.req('/api/me','PUT',a['account'],token=a['token'],expected=400)
        self.req('/api/admin/users',admin=True,origin='https://evil.example',expected=403)
        self.req('/api/auth/logout','POST',{},token=a['token'])
        self.req('/api/me',token=a['token'],expected=401)

    def test_profile_export_uses_session_owner_and_excludes_media_and_internal_fields(self):
        path='/api/me/profile-export'
        owner=self.login('998900010811')
        other=self.login('998900010812')
        data=owner['account']
        data.update(profile={'first':'Exported','last':'TEST','photo':'PRIVATE photo'},
                    addresses=[{'id':'test','address':'TEST outside fixture','apartment':'Gate 1','unknown':'PRIVATE'}],
                    pets=[{'id':'pet','name':'Cat','photo':'PRIVATE image','notes':{'file':'PRIVATE'}}],
                    sitterProfile={'housing':'house','years':3,'about':'Owner','homePhotos':['PRIVATE']},
                    support=[{'text':'PRIVATE message'}],session='PRIVATE token')
        with server.db() as con:
            con.execute('UPDATE users SET account=? WHERE id=?',(json.dumps(data),owner['userId']))
        self.req(path,expected=401)
        self.req(path,admin=True,expected=401)
        self.req(path+'?owner='+owner['userId'],token=other['token'],expected=400)
        self.req(path,'POST',{},token=owner['token'],expected=405)
        output=self.req(path,token=owner['token'])
        self.assertEqual((output['format'],output['ownerId'],output['profile']['phone']),
                         ('momiq-profile-v1',owner['userId'],'998900010811'))
        self.assertEqual(output['addresses'][0]['apartment'],'Gate 1')
        self.assertEqual(output['pets'],[{'id':'pet','name':'Cat'}])
        self.assertNotIn('PRIVATE',json.dumps(output))
        self.assertNotIn('Exported',json.dumps(self.req(path,token=other['token'])))
        with server.db() as con:
            con.execute('UPDATE users SET blocked=1 WHERE id=?',(owner['userId'],))
        self.req(path,token=owner['token'],expected=403)

    def test_export_services_include_only_owner_rates_and_supported_pet_types(self):
        owner=self.login('998900222831')
        other=self.login('998900222832')
        def clear_drafts():
            with server.db() as con:
                con.execute('DELETE FROM listings WHERE user_id IN (?,?)',(owner['userId'],other['userId']))
        self.addCleanup(clear_drafts)
        service={'type':'boarding','price':500000,'capacity':2,'pets':['cat'],'active':False}
        with server.db() as con:
            for user,price in [(owner,500000),(other,700000)]:
                account={**user['account'],'sitterProfile':{'housing':'house','homePhotos':['PRIVATE']}}
                con.execute('UPDATE users SET account=? WHERE id=?',(json.dumps(account),user['userId']))
                listing={**service,'price':price,'pets':['cat',{'PRIVATE':'photo'}],'location':{'address':'PRIVATE'},
                         'moderation':{'reason':'PRIVATE'},'homePhotos':['PRIVATE']}
                doc={'listings':[listing,{'type':'PRIVATE'},None]}
                con.execute('INSERT INTO listings(user_id,data,updated) VALUES(?,?,?)',(user['userId'],json.dumps(doc),server.now()))
        path='/api/me/profile-export'
        for user,price in [(owner,500000),(other,700000)]:
            payload=self.req(path,token=user['token'])
            self.assertEqual(payload['sitterProfile']['services'],[{**service,'price':price}])
            self.assertNotIn('PRIVATE',json.dumps(payload))
        with server.db() as con:
            con.execute('UPDATE listings SET data=? WHERE user_id=?',('broken old draft',owner['userId']))
        self.assertEqual(self.req(path,token=owner['token'])['sitterProfile'],{'housing':'house'})

    def test_approved_city_and_province_addresses_and_sitter_listing(self):
        from unittest.mock import patch
        import service_area
        conf=service_area.configuration({'MOMIQ_ENV':'production'})
        owner=self.login('998900010291')
        other=self.login('998900010292')
        profile=owner['account']
        profile['profile'].update(first='TEST',last='address')
        profile['sitterProfile']={'housing':'house','homePhotos':home_photos()}
        with patch.object(server,'AREA',service_area.load(conf)):
            for lon,lat in [(69.2797,41.3112),(69.5822,41.4689),(70.1436,41.0167),(69.269,40.217)]:
                address={'id':'one','label':'TEST','address':'private road','apartment':'Gate 7','lat':lat,'lon':lon}
                profile['addresses']=[address]
                saved=self.req('/api/me','PUT',profile,token=owner['token'])
                self.assertEqual(saved['account']['addresses'],[address])
            outside={**address,'lon':66.9749,'lat':39.6542}
            rejected={**profile,'addresses':[outside]}
            self.req('/api/me','PUT',rejected,token=owner['token'],expected=400)
            self.req('/api/admin/users/'+owner['userId'],'PUT',{'account':rejected},admin=True,expected=400)
            self.assertEqual(self.req('/api/me',token=owner['token'])['account']['addresses'],[address])
            self.assertEqual(self.req('/api/me',token=other['token'])['account']['addresses'],[])
            listing={'type':'personal','pets':['cat'],'price':50000,'active':True,'location':outside}
            self.req('/api/me/listings','PUT',{'housing':'house','listings':[listing]},token=owner['token'],expected=400)
            listing['location']=address
            self.req('/api/me/listings','PUT',{'housing':'house','listings':[listing]},token=owner['token'])
            profile['addresses']=[]
            self.assertEqual(self.req('/api/me','PUT',profile,token=owner['token'])['account']['addresses'],[])

    def test_revocation_during_profile_validation_prevents_write(self):
        from unittest.mock import patch
        a=self.login('998900011041')
        changed={**a['account'],'profile':{'first':'Attempt','last':'TEST'}}
        validate=server.validate_account
        def revoke(data):
            result=validate(data)
            with server.db() as writer:
                writer.execute('DELETE FROM sessions WHERE user_id=?',(a['userId'],))
            return result
        with patch.object(server,'validate_account',revoke):
            self.req('/api/me','PUT',changed,token=a['token'],expected=401)
        with server.db() as con:
            saved=json.loads(con.execute('SELECT account FROM users WHERE id=?',(a['userId'],)).fetchone()[0])
            self.assertEqual(saved,a['account'])

    def test_removed_sitter_profile_cannot_publish_after_validation(self):
        from unittest.mock import patch
        a=self.login('998900011042')
        profile={**a['account'],'profile':{'first':'Sitter','last':'TEST'},'sitterProfile':{'housing':'house','homePhotos':home_photos()}}
        self.req('/api/me','PUT',profile,token=a['token'])
        validate=server.validate_listings
        def remove_profile(data):
            result=validate(data)
            with server.db() as writer:
                writer.execute("UPDATE users SET account=json_set(account,'$.sitterProfile',NULL) WHERE id=?",(a['userId'],))
            return result
        with patch.object(server,'validate_listings',remove_profile):
            self.req('/api/me/listings','PUT',{'housing':'house','listings':[]},token=a['token'],expected=403)
        with server.db() as con:
            self.assertFalse(con.execute('SELECT 1 FROM listings WHERE user_id=?',(a['userId'],)).fetchone())

    def test_operator_edits_only_changed_profile_fields_and_rejects_stale_values(self):
        a = self.login('998900011056')
        uid = a['userId']
        path = '/api/admin/users/'+uid+'/profile'
        saved = {**a['account'], 'language':'en', 'profile':{'first':'Alice','last':'New','photo':None}}
        with server.db() as con:
            con.execute('UPDATE users SET account=?,blocked=1 WHERE id=?',(json.dumps(saved),uid))
        edit = {'before':{'first':'Alice'},'after':{'first':'Anna'}}
        self.req(path,'PUT',edit,admin=True)
        self.req(path,'PUT',edit,admin=True)
        self.req(path,'PUT',{'before':{'first':'Alice'},'after':{'first':'Other'}},admin=True,expected=409)
        self.req(path,'PUT',{**edit,'blocked':False},admin=True,expected=400)
        self.req(path,'PUT',{'before':{'last':'New'},'after':{'last':''}},admin=True,expected=400)
        self.req(path,'PUT',{'before':{'blocked':True},'after':{'blocked':False}},admin=True,expected=400)
        self.req(path,'PUT',edit,token=a['token'],expected=401)
        with server.db() as con:
            account,blocked = con.execute('SELECT account,blocked FROM users WHERE id=?',(uid,)).fetchone()
            saved['profile']['first'] = 'Anna'
            self.assertEqual((json.loads(account),blocked),(saved,1))
            self.assertEqual(con.execute("SELECT count(*) FROM audit WHERE action='update-user' AND target=?",(uid,)).fetchone()[0],1)

    def test_admin_profile_only_edit_keeps_blocked_account_blocked(self):
        a=self.login('998900011043')
        path='/api/admin/users/'+a['userId']
        self.req(path,'PUT',{'blocked':True},admin=True)
        profile={**a['account'],'profile':{'first':'Edited','last':'TEST'}}
        self.req(path,'PUT',{'account':profile,'blocked':False},admin=True,expected=409)
        self.req(path,'PUT',{'role':'admin','blocked':False},admin=True,expected=400)
        self.req(path,'PUT',{},admin=True,expected=400)
        self.req(path,'PUT',{'account':profile},admin=True)
        self.req('/api/me',token=a['token'],expected=403)

    def test_calendar_survives_older_client_and_admin_writes_but_can_be_cleared(self):
        owner=self.login('998900010315')
        path='/api/admin/users/'+owner['userId']
        account=owner['account']
        account['profile'].update(first='TEST',last='Calendar')
        schedule={'start':540,'end':1080,'days':[True]*5+[False]*2}
        dates=['2026-12-10']
        account['sitterProfile']={'schedule':schedule,'closedDates':dates,'homePhotos':home_photos()}
        def save(data,status=200):
            return self.req('/api/me','PUT',data,token=owner['token'],expected=status)
        save(account)
        expected={**schedule,'timezone':'Asia/Tashkent'}
        for invalid in ({'schedule':{**schedule,'start':1080}}, {'closedDates':dates*2}):
            save({**account,'sitterProfile':invalid},400)
        legacy={**account,'sitterProfile':{'about':'TEST text'}}
        self.assertEqual(save(legacy)['account']['sitterProfile']['schedule'],expected)
        self.req(path,'PUT',{'account':legacy},admin=True)
        stored=self.req('/api/me',token=owner['token'])['account']['sitterProfile']
        self.assertEqual((stored['schedule'],stored['closedDates']),(expected,dates))
        exported=self.req('/api/me/profile-export',token=owner['token'])['sitterProfile']
        self.assertEqual((exported['schedule'],exported['closedDates']),(expected,dates))
        cleared=save({**account,'sitterProfile':{'schedule':None,'closedDates':[]}})['account']['sitterProfile']
        self.assertIsNone(cleared.get('schedule'))
        self.assertEqual(cleared['closedDates'],[])
        with server.db() as con:
            con.execute("UPDATE users SET account=json_set(account,'$.sitterProfile.closedDates',NULL) WHERE id=?",
                        (owner['userId'],))
        self.assertNotIn('closedDates',save(legacy)['account']['sitterProfile'])

    def test_new_sitter_profile_requires_three_home_photos_but_legacy_gallery_stays_editable(self):
        owner=self.login('998900010377')
        account=owner['account']
        account['profile'].update(first='TEST',last='Gallery')
        def save(photos,status=200,**extra):
            sitter={'housing':'house',**extra}
            if photos is not None: sitter['homePhotos']=photos
            return self.req('/api/me','PUT',{**account,'sitterProfile':sitter},token=owner['token'],expected=status)
        photos=home_photos(4)
        for missing in ([],photos[:2],None):
            self.assertEqual(save(missing,400)['error'],'Kamida 3 ta uy rasmini yuklang')
        self.assertIsNone(self.req('/api/me',token=owner['token'])['account']['sitterProfile'])
        self.assertEqual(save(photos[:3])['account']['sitterProfile']['homePhotos'],photos[:3])
        save(photos[:2],400)
        kept=save(None,about='TEST edit')['account']['sitterProfile']
        self.assertEqual((kept['about'],kept['homePhotos']),('TEST edit',photos[:3]))
        with server.db() as con:
            con.execute("UPDATE users SET account=json_set(account,'$.sitterProfile.homePhotos',json_array(?)) WHERE id=?",
                        (photos[0],owner['userId']))
        legacy=save(photos[:1],years=5)['account']['sitterProfile']
        self.assertEqual((legacy['years'],legacy['homePhotos']),(5,photos[:1]))
        save([],400)
        self.assertEqual(len(save(photos)['account']['sitterProfile']['homePhotos']),4)

    def marketplace_pair(self,suffix,listings=None):
        """A sitter with a published listing and a customer with one cat."""
        sitter=self.req('/api/auth/login','POST',{'phone':'99890003'+suffix+'01','code':'111111','role':'sitter'})
        account=sitter['account'];account['profile'].update(first='Sitter',last='Real')
        account['sitterProfile']={'years':3,'about':'TEST care','housing':'house','homePhotos':home_photos(4)}
        self.req('/api/me','PUT',account,token=sitter['token'])
        place={'lat':41.3112,'lon':69.2797,'address':'TEST street'}
        self.req('/api/me/listings','PUT',{'housing':'house','listings':listings or [
            {'type':'boarding','pets':['cat'],'price':90000,'capacity':2,'location':place,'active':True}]},token=sitter['token'])
        customer=self.login('99890003'+suffix+'02')
        profile=customer['account'];profile['profile'].update(first='Client',last='Real')
        profile['pets']=[{'id':'p1','name':'Momi','type':'Mushuk','photo':home_photos(1)[0]},
                         {'id':'p2','name':'Rex','type':'It','photo':home_photos(1)[0]},
                         {'id':'p3','name':'Luna','type':'Mushuk','photo':home_photos(1)[0]}]
        self.req('/api/me','PUT',profile,token=customer['token'])
        return sitter,customer

    def test_published_listing_appears_in_catalog_with_gallery_only_in_detail(self):
        sitter,customer=self.marketplace_pair('01')
        listing=sitter['userId']+'.boarding'
        entry=next(s for s in self.req('/api/sitters')['sitters'] if s['id']==listing)
        self.assertEqual((entry['name'],entry['service'],entry['price'],entry['pets'],entry['capacity']),
                         ('Sitter Real',0,90000,['Mushuk'],2))
        self.assertEqual((len(entry['homePhotos']),entry['homePhotoCount'],entry['rating'],entry['reviews']),(1,4,None,0))
        self.assertNotIn('phone',json.dumps(entry))
        detail=self.req('/api/sitters/'+listing)['sitter']
        self.assertEqual((len(detail['homePhotos']),detail['reviewList']),(4,[]))
        self.req('/api/sitters/'+sitter['userId']+'.personal',expected=404)
        self.req('/api/sitters/nobody',expected=404)
        profile=self.req('/api/me',token=customer['token'])['account']
        self.req('/api/me','PUT',{**profile,'favorites':[listing]},token=customer['token'])
        self.req('/api/me','PUT',{**profile,'favorites':[listing,'missing.boarding']},token=customer['token'],expected=400)
        # Pausing or blocking hides the listing, but the saved sitter does not break profile edits.
        paused={'housing':'house','listings':[{'type':'boarding','pets':['cat'],'price':90000,'capacity':2,
                'location':{'lat':41.3112,'lon':69.2797,'address':'TEST street'},'active':False}]}
        self.req('/api/me/listings','PUT',paused,token=sitter['token'])
        self.assertNotIn(listing,[s['id'] for s in self.req('/api/sitters')['sitters']])
        self.req('/api/me','PUT',{**profile,'favorites':[listing],'language':'ru'},token=customer['token'])
        self.req('/api/me/listings','PUT',{'housing':'house','listings':[]},token=sitter['token'])
        self.req('/api/me','PUT',{**profile,'favorites':[listing],'language':'en'},token=customer['token'])

    def test_booking_lifecycle_capacity_roles_and_review(self):
        from datetime import timedelta
        import marketplace
        sitter,customer=self.marketplace_pair('02')
        listing=sitter['userId']+'.boarding'
        day=marketplace.today()
        def order(pets,start=1,end=2,status=200,request='r1',token=None,**extra):
            body={'sitter':listing,'petIds':pets,'from':(day+timedelta(days=start)).isoformat(),
                  'to':(day+timedelta(days=end)).isoformat(),'requestId':request,**extra}
            return self.req('/api/bookings','POST',body,token=token or customer['token'],expected=status)
        self.req('/api/bookings',expected=401)
        self.req('/api/sync',expected=401)
        quiet=self.req('/api/sync',token=sitter['token'])
        self.assertEqual(quiet,{'orders':'0:0','chat':'0:0:0','sitterOrders':'0:0','sitterChat':'0:0:0'})
        self.assertEqual(self.req('/api/bookings',token=customer['token'])['bookings'],[])
        order(['p2'],status=400)                      # the listing accepts cats only
        order(['p1'],start=-1,status=400)             # past date
        order(['p1'],start=3,end=2,status=400)
        order(['missing'],status=400)
        order(['p1'],status=400,token=sitter['token'])   # own listing, and no such pet
        created=order(['p1'])
        booking=created['id']
        # Each side's fingerprint moves with its own list, and only then.
        after=self.req('/api/sync',token=sitter['token'])
        self.assertEqual((after['sitterOrders'][:2],after['orders'],after['sitterChat']),('1:',quiet['orders'],quiet['sitterChat']))
        self.assertEqual(self.req('/api/sync',token=customer['token'])['orders'][:2],'1:')
        self.assertEqual(self.req('/api/sync',token=sitter['token']),after)
        self.assertEqual(order(['p1'])['id'],booking)    # a retry returns the same order
        mine=created['bookings'][0]
        self.assertEqual((mine['status'],mine['price'],mine['service'],mine['pet']['name'],mine['address']['address']),
                         ('pending',90000,0,'Momi','TEST street'))
        self.assertNotIn('customer',mine)
        order(['p3'],request='r2')
        order(['p1'],start=3,end=4,request='r4')
        # Requests still waiting for an answer hold no place.
        self.assertEqual(self.req('/api/sitters/'+listing)['sitter']['busy'],[])
        other=self.login('998900030999')
        path='/api/bookings/'+booking
        self.req(path+'/cancel','POST',{'reason':'TEST'},token=other['token'],expected=404)
        self.req('/api/sitter/bookings/'+booking+'/accept','POST',{},token=other['token'],expected=404)
        self.req('/api/sitter/bookings/'+booking+'/accept','POST',{},token=customer['token'],expected=404)
        self.req(path+'/accept','POST',{},token=customer['token'],expected=404)
        self.req(path+'/review','POST',{'stars':5},token=customer['token'],expected=409)
        incoming=self.req('/api/sitter/bookings',token=sitter['token'])['bookings']
        self.assertEqual(len(incoming),3)
        seen=next(b for b in incoming if b['id']==booking)
        # Before the sitter accepts, neither side has the other's number.
        self.assertEqual((seen['customer']['first'],'phone' in seen['customer'],seen['customerId']),
                         ('Client',False,customer['userId']))
        self.assertNotIn('sitterPhone',self.req('/api/bookings',token=customer['token'])['bookings'][-1])
        self.assertEqual(self.req('/api/sitter/bookings',token=customer['token'])['bookings'],[])
        before=self.req('/api/sync',token=customer['token'])['orders']
        accepted=self.req('/api/sitter/bookings/'+booking+'/accept','POST',{},token=sitter['token'])['bookings']
        self.assertNotEqual(self.req('/api/sync',token=customer['token'])['orders'],before)
        self.assertEqual(next(b for b in accepted if b['id']==booking)['status'],'accepted')
        # Accepted: the numbers are exchanged, in the lists and in the single order.
        mine=lambda: next(b for b in self.req('/api/bookings',token=customer['token'])['bookings'] if b['id']==booking)
        theirs=lambda: next(b for b in self.req('/api/sitter/bookings',token=sitter['token'])['bookings'] if b['id']==booking)
        self.assertEqual((mine()['sitterPhone'],theirs()['customer']['phone']),('998900030201','998900030202'))
        self.assertEqual(self.req('/api/bookings/'+booking,token=customer['token'])['booking']['sitterPhone'],'998900030201')
        self.assertNotIn('customer',mine())
        step='/api/sitter/bookings/'+booking
        shots=home_photos(2)
        self.req(step+'/accept','POST',{},token=sitter['token'],expected=409)
        self.req(step+'/complete','POST',{},token=sitter['token'],expected=409)   # an earlier app build
        self.req(step+'/handover','POST',{'photos':shots},token=sitter['token'],expected=409)   # the pet is not taken yet
        self.req(step+'/receive','POST',{'photos':shots},token=sitter['token'],expected=409)    # starts tomorrow
        with server.db() as con:
            con.execute('UPDATE bookings SET start=? WHERE id=?',(day.isoformat(),booking))
        # Taking the pet needs one to five real photos and is the sitter's step alone.
        for bad in ({},{'photos':[]},{'photos':home_photos(6)},{'photos':['not a photo']},{'photos':[None]}):
            self.req(step+'/receive','POST',bad,token=sitter['token'],expected=400)
        self.req('/api/bookings/'+booking+'/receive','POST',{'photos':shots},token=customer['token'],expected=404)
        self.req(step+'/receive','POST',{'photos':shots},token=customer['token'],expected=404)
        taken=next(b for b in self.req(step+'/receive','POST',{'photos':shots},token=sitter['token'])['bookings'] if b['id']==booking)
        self.assertEqual((taken['status'],taken['received']['count'],'photos' in taken['received']),('active',2,False))
        self.assertTrue(taken['accepted'] <= taken['received']['time'])
        self.req(step+'/receive','POST',{'photos':shots},token=sitter['token'],expected=409)
        self.req(path+'/cancel','POST',{'reason':'TEST'},token=customer['token'],expected=409)   # the sitter has the pet
        # Not before the last day: ending early goes through support.
        self.assertIn('Topshirish kuni hali kelmadi',self.req(step+'/handover','POST',{'photos':shots[:1]},token=sitter['token'],expected=409)['error'])
        with server.db() as con:
            con.execute('UPDATE bookings SET finish=? WHERE id=?',(day.isoformat(),booking))
        self.req(step+'/handover','POST',{'photos':[]},token=sitter['token'],expected=400)
        done=next(b for b in self.req(step+'/handover','POST',{'photos':shots[:1]},token=sitter['token'])['bookings'] if b['id']==booking)
        self.assertEqual((done['status'],done['returned']['count']),('completed',1))
        # The photos come with the single order, to its two parties only.
        for url,token in ((path,customer['token']),(step,sitter['token'])):
            whole=self.req(url,token=token)['booking']
            self.assertEqual((whole['received']['photos'],whole['returned']['photos']),(shots,shots[:1]))
        self.req(path,token=sitter['token'],expected=404)
        self.req(step,token=customer['token'],expected=404)
        self.req(path+'/cancel','POST',{'reason':'TEST'},token=customer['token'],expected=409)
        self.req(path+'/review','POST',{'stars':6},token=customer['token'],expected=400)
        reviewed=self.req(path+'/review','POST',{'stars':4,'text':'TEST review'},token=customer['token'])['bookings']
        self.assertEqual(next(b for b in reviewed if b['id']==booking)['review']['stars'],4)
        # The order is over: the numbers are withdrawn from both sides.
        self.assertNotIn('sitterPhone',mine())
        self.assertNotIn('phone',theirs()['customer'])
        self.assertEqual(theirs()['customer']['first'],'Client')
        # The review is given once: a retry of the same send passes, a different one does not.
        self.req(path+'/review','POST',{'stars':4,'text':'TEST review'},token=customer['token'])
        self.assertIn('o‘zgartirib bo‘lmaydi',self.req(path+'/review','POST',{'stars':1,'text':'TEST changed'},token=customer['token'],expected=409)['error'])
        kept=next(b for b in self.req('/api/bookings',token=customer['token'])['bookings'] if b['id']==booking)['review']
        self.assertEqual((kept['stars'],kept['text']),(4,'TEST review'))
        self.req('/api/admin/bookings',expected=401)
        self.req('/api/admin/bookings',token=customer['token'],expected=401)
        seen=next(b for b in self.req('/api/admin/bookings',admin=True)['bookings'] if b['id']==booking)
        self.assertEqual((seen['status'],seen['service'],seen['price'],seen['pets'],seen['address'],seen['review']['stars']),
                         ('completed','boarding',90000,[{'name':'Momi','type':'Mushuk'}],'TEST street',4))
        self.assertEqual((seen['customer']['phone'],seen['sitterName'],seen['sitterPhone'],seen['sitterId']),
                         ('998900030202','Sitter Real','998900030201',sitter['userId']))
        self.assertNotIn('photo',json.dumps(seen))
        self.assertTrue(seen['accepted'] <= seen['received'] <= seen['returned'])
        self.req('/api/admin/bookings/'+booking,token=customer['token'],expected=401)
        whole=self.req('/api/admin/bookings/'+booking,admin=True)['booking']
        self.assertEqual((whole['received']['photos'],whole['returned']['photos'],whole['customer']['phone'],whole['sitterPhone'],whole['messages']),
                         (shots,shots[:1],'998900030202','998900030201',[]))
        self.assertTrue(whole['pets'][0]['photo'])
        self.req('/api/admin/bookings/B000000000000',admin=True,expected=404)
        detail=self.req('/api/sitters/'+listing)['sitter']
        self.assertEqual((detail['rating'],detail['reviews'],detail['reviewList'][0]['text'],detail['reviewList'][0]['author']),
                         (4.0,1,'TEST review','Client'))
        self.assertEqual(self.req('/api/sitter/reviews',token=sitter['token'])['reviews'][0]['stars'],4)
        second=next(b['id'] for b in reviewed if b['id']!=booking and b['status']=='pending')
        self.req('/api/bookings/'+second+'/cancel','POST',{'reason':''},token=customer['token'],expected=400)
        # An accepted order can still be cancelled until the sitter takes the pet.
        self.req('/api/sitter/bookings/'+second+'/accept','POST',{},token=sitter['token'])
        cancelled=self.req('/api/bookings/'+second+'/cancel','POST',{'reason':'TEST plans'},token=customer['token'])['bookings']
        self.assertEqual(next(b for b in cancelled if b['id']==second)['cancelReason'],'TEST plans')
        third=next(b['id'] for b in cancelled if b['status']=='pending')
        self.req('/api/sitter/bookings/'+third+'/reject','POST',{},token=sitter['token'],expected=400)   # a reason is required
        self.req('/api/sitter/bookings/'+third+'/reject','POST',{'reason':'  '},token=sitter['token'],expected=400)
        rejected=self.req('/api/sitter/bookings/'+third+'/reject','POST',{'reason':'TEST busy'},token=sitter['token'])['bookings']
        self.assertEqual([(b['cancelledBy'],b['cancelReason']) for b in rejected if b['id']==third],[('sitter','TEST busy')])
        # The sitter may also cancel an order already accepted, until the pet is taken.
        fourth=order(['p1'],start=20,end=21,request='r20')['id']
        self.req('/api/sitter/bookings/'+fourth+'/accept','POST',{},token=sitter['token'])
        self.req('/api/sitter/bookings/'+fourth+'/cancel','POST',{},token=sitter['token'],expected=400)
        self.req('/api/sitter/bookings/'+fourth+'/cancel','POST',{'reason':'TEST x'},token=customer['token'],expected=404)
        gone=self.req('/api/sitter/bookings/'+fourth+'/cancel','POST',{'reason':'TEST ill'},token=sitter['token'])['bookings']
        self.assertEqual([(b['status'],b['cancelledBy'],b['cancelReason']) for b in gone if b['id']==fourth],[('cancelled','sitter','TEST ill')])
        self.req('/api/sitter/bookings/'+fourth+'/cancel','POST',{'reason':'TEST again'},token=sitter['token'],expected=409)
        # A blocked sitter leaves the catalog and cannot receive new orders.
        self.req('/api/admin/users/'+sitter['userId'],'PUT',{'blocked':True},admin=True)
        try:
            order(['p1'],start=10,end=11,request='r9',status=409)
        finally:
            self.req('/api/admin/users/'+sitter['userId'],'PUT',{'blocked':False},admin=True)

    def test_home_visit_needs_an_address_and_serves_one_client_at_a_time(self):
        from datetime import timedelta
        import marketplace
        base={'lat':41.3112,'lon':69.2797,'address':'TEST base'}
        visit={'type':'homeVisit','pets':['cat'],'price':50000,'active':True,'location':base}
        sitter,customer=self.marketplace_pair('03',[visit])
        # Every service is published with the sitter's own place.
        self.req('/api/me/listings','PUT',{'housing':'house','listings':[{k:v for k,v in visit.items() if k!='location'}]},
                 token=sitter['token'],expected=400)
        listing=sitter['userId']+'.homeVisit'
        entry=self.req('/api/sitters/'+listing)['sitter']
        # The visiting sitter's address is not published, only how far they are.
        self.assertEqual((entry['pets'],entry['capacity'],entry['location']),(['Mushuk','Boshqa'],3,None))
        self.assertEqual(entry['near'],{'lat':41.31,'lon':69.28})
        self.assertNotIn('TEST base',json.dumps(entry))
        day=marketplace.today()
        body={'sitter':listing,'petIds':['p1','p2'],'from':day.isoformat(),'to':(day+timedelta(days=1)).isoformat(),'requestId':'v1'}
        self.req('/api/bookings','POST',body,token=customer['token'],expected=400)
        address={'address':'TEST home','latitude':41.31,'longitude':69.28}
        made=self.req('/api/bookings','POST',{**body,'address':address},token=customer['token'])['bookings'][0]
        self.assertEqual((made['address'],made['place']),({'address':'TEST home','lat':41.31,'lon':69.28},'customer'))
        # Before accepting, the sitter sees how far the client's home is from their own.
        asked=self.req('/api/sitter/bookings',token=sitter['token'])['bookings'][0]
        self.assertEqual((asked['place'],asked['distance']),('customer',0.1))
        self.assertEqual(self.req('/api/sitter/bookings/'+made['id'],token=sitter['token'])['booking']['distance'],0.1)
        # Once the visit is agreed, the sitter takes no other client for those days.
        self.req('/api/sitter/bookings/'+made['id']+'/accept','POST',{},token=sitter['token'])
        self.req('/api/bookings','POST',{**body,'address':address,'petIds':['p3'],'requestId':'v2'},token=customer['token'],expected=409)
        # A personal sitter cares where the client chooses: at the client's home, which
        # needs its address, or at the sitter's own.
        self.req('/api/me/listings','PUT',{'housing':'house','listings':[{**visit,'active':False},
            {'type':'personal','pets':['cat'],'price':70000,'active':True,'location':base}]},token=sitter['token'])
        own={**body,'sitter':sitter['userId']+'.personal','petIds':['p1'],'from':(day+timedelta(days=20)).isoformat(),
             'to':(day+timedelta(days=20)).isoformat()}
        self.req('/api/bookings','POST',{**own,'place':'moon','requestId':'v3'},token=customer['token'],expected=400)
        self.req('/api/bookings','POST',{**own,'place':'customer','requestId':'v4'},token=customer['token'],expected=400)
        there=self.req('/api/bookings','POST',{**own,'place':'customer','address':address,'requestId':'v5'},token=customer['token'])['bookings'][0]
        self.assertEqual((there['place'],there['address']['address']),('customer','TEST home'))
        self.req('/api/bookings/'+there['id']+'/cancel','POST',{'reason':'TEST plan'},token=customer['token'])
        here=self.req('/api/bookings','POST',{**own,'place':'sitter','requestId':'v6'},token=customer['token'])['bookings'][0]
        self.assertEqual((here['place'],here['address']),('sitter',base))
        self.assertNotIn('distance',next(b for b in self.req('/api/sitter/bookings',token=sitter['token'])['bookings'] if b['id']==here['id']))

    def test_photos_travel_by_reference_for_a_client_that_asks(self):
        def call(path,method='GET',data=None,token=None,expected=200):
            headers={'X-Momiq-Photos':'refs'}
            if data is not None: headers['Content-Type']='application/json'
            if token: headers['Authorization']='Bearer '+token
            request=Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers=headers,method=method)
            try: response=self.client.open(request)
            except HTTPError as e: response=e
            self.assertEqual(response.status,expected)
            return json.loads(response.read())
        from io import BytesIO
        from PIL import Image
        import re
        shots=[]
        for shade in range(3):      # real photos are far longer than the test's 2x2 ones
            buffer=BytesIO(); Image.frombytes('RGB',(24,24),bytes((i*i*(shade+3)+i//7)%251 for i in range(24*24*3))).save(buffer,format='PNG')
            shots.append(base64.b64encode(buffer.getvalue()).decode())
        self.assertGreater(min(map(len,shots)),256)
        user=self.login('998900050101')
        account={**user['account'],'profile':{'first':'Ref','last':'TEST','photo':shots[0]},
                 'sitterProfile':{'years':1,'about':'','housing':'house','homePhotos':shots}}
        # Sent inline, answered by reference.
        saved=call('/api/me','PUT',account,user['token'])['account']
        refs=saved['sitterProfile']['homePhotos']
        self.assertTrue(all(re.fullmatch('photo:[0-9a-f]{64}',r) for r in refs+[saved['profile']['photo']]))
        self.assertEqual(saved['profile']['photo'],refs[0])        # the same picture, the same reference
        self.assertEqual(len(set(refs)),3)
        # A client that does not ask keeps getting the photos themselves.
        self.assertEqual(self.req('/api/me',token=user['token'])['account']['sitterProfile']['homePhotos'],shots)
        again=call('/api/auth/login','POST',{'phone':'998900050101','code':'111111','role':'sitter'})
        self.assertEqual(again['account']['sitterProfile']['homePhotos'],refs)
        self.assertLess(len(json.dumps(again)),4000)
        # Each reference opens the picture, to anyone holding it.
        with self.client.open(Request(self.base+'/api/photos/'+refs[1][6:])) as picture:
            self.assertEqual((picture.status,picture.headers['Content-Type']),(200,'image/png'))
            self.assertIn('immutable',picture.headers['Cache-Control'])
            self.assertEqual(picture.read(),base64.b64decode(shots[1]))
        self.req('/api/photos/'+'0'*64,expected=404)
        self.req('/api/photos/..%2fmomiq.sqlite3',expected=404)
        # References sent back are the photos again: reordering the gallery changes nothing else.
        saved['sitterProfile']['homePhotos']=refs[::-1]
        call('/api/me','PUT',saved,user['token'])
        stored=self.req('/api/me',token=user['token'])['account']
        self.assertEqual((stored['sitterProfile']['homePhotos'],stored['profile']['photo']),(shots[::-1],shots[0]))
        # An unknown reference is refused rather than stored as text.
        saved['profile']['photo']='photo:'+'a'*64
        self.assertEqual(call('/api/me','PUT',saved,user['token'],expected=400)['error'],'Rasm topilmadi. Uni qayta yuklang.')
        self.assertEqual(self.req('/api/me',token=user['token'])['account']['profile']['photo'],shots[0])
        # Errors and short text pass untouched.
        self.assertEqual(call('/api/me',expected=401),self.req('/api/me',expected=401))

    def test_only_agreed_orders_hold_a_place_and_stale_requests_expire(self):
        import marketplace
        from datetime import timedelta
        sitter,customer=self.marketplace_pair('09')    # two places
        listing=sitter['userId']+'.boarding'
        day=marketplace.today()
        iso=lambda n:(day+timedelta(days=n)).isoformat()
        def book(key,start=0,end=2,pet='p1',expected=200):
            return self.req('/api/bookings','POST',{'sitter':listing,'petIds':[pet],'from':iso(start),'to':iso(end),'requestId':key},
                            token=customer['token'],expected=expected)
        def accept(booking,expected=200):
            return self.req('/api/sitter/bookings/'+booking+'/accept','POST',{},token=sitter['token'],expected=expected)
        busy=lambda:sorted((b['from'],b['to'],b['pets']) for b in self.req('/api/sitters/'+listing)['sitter']['busy'])
        a,b,c=(book(k,pet=p)['id'] for k,p in (('h1','p1'),('h2','p3'),('h3','p1')))
        self.assertEqual(busy(),[])                         # three requests, nothing agreed
        accept(a);accept(b)
        self.assertEqual(busy(),[(iso(0),iso(2),1)]*2)
        # Both places are agreed: the third request is declined at once, so its
        # customer does not wait, and no new one can be made for those days.
        gone=next(x for x in self.req('/api/bookings',token=customer['token'])['bookings'] if x['id']==c)
        self.assertEqual((gone['status'],gone['cancelledBy'],gone['cancelReason']),('cancelled','full','Enaga bu sanalarda band bo‘ldi'))
        accept(c,409)
        self.assertEqual(book('h4',expected=409)['error'],'Bu sanalarda enaga band. Boshqa sanani tanlang.')
        # An order agreed for later days holds its place from now on, so the catalog shows it.
        later=book('h5',start=5,end=6)['id']
        accept(later)
        self.assertEqual(busy(),[(iso(0),iso(2),1)]*2+[(iso(5),iso(6),1)])
        # A pet not handed back on its last day still takes its place today.
        self.req('/api/sitter/bookings/'+a+'/receive','POST',{'photos':home_photos(1)},token=sitter['token'])
        with server.db() as con:
            con.execute('UPDATE bookings SET start=?,finish=? WHERE id=?',(iso(-3),iso(-1),a))
            con.execute('UPDATE bookings SET start=?,finish=? WHERE id=?',(iso(-3),iso(-1),b))   # agreed, never taken
        self.assertEqual(busy(),[(iso(-3),iso(0),1),(iso(5),iso(6),1)])

        # A request is cancelled the day after its first day passes unanswered.
        fresh=book('h6',start=0,end=1)['id']
        c=book('h7',start=0,end=1,pet='p3')['id']
        self.assertEqual(next(x for x in self.req('/api/bookings',token=customer['token'])['bookings'] if x['id']==c)['status'],'pending')
        before=self.req('/api/sync',token=sitter['token'])['sitterOrders']
        with server.db() as con:
            con.execute('UPDATE bookings SET start=?,finish=? WHERE id=?',(iso(-1),iso(1),c))
        mine={x['id']:x for x in self.req('/api/bookings',token=customer['token'])['bookings']}
        self.assertEqual((mine[c]['status'],mine[c]['cancelledBy'],mine[c]['cancelReason']),
                         ('cancelled','expired','Enaga so‘rovga o‘z vaqtida javob bermadi'))
        self.assertEqual((mine[fresh]['status'],mine[later]['status']),('pending','accepted'))
        self.assertNotEqual(self.req('/api/sync',token=sitter['token'])['sitterOrders'],before)
        self.assertEqual(next(x for x in self.req('/api/sitter/bookings',token=sitter['token'])['bookings'] if x['id']==c)['cancelledBy'],'expired')
        self.assertEqual(next(x for x in self.req('/api/admin/bookings',admin=True)['bookings'] if x['id']==c)['cancelledBy'],'expired')
        accept(c,409)

    def test_one_place_goes_to_one_of_the_requests_that_overlap(self):
        import marketplace
        from datetime import timedelta
        place={'lat':41.3112,'lon':69.2797,'address':'TEST street'}
        sitter,customer=self.marketplace_pair('11',[{'type':'boarding','pets':['cat'],'price':90000,'capacity':1,'location':place,'active':True}])
        listing=sitter['userId']+'.boarding'
        day=marketplace.today()
        iso=lambda n:(day+timedelta(days=n)).isoformat()
        def book(key,start,end,pet='p1',expected=200):
            return self.req('/api/bookings','POST',{'sitter':listing,'petIds':[pet],'from':iso(start),'to':iso(end),'requestId':key},
                            token=customer['token'],expected=expected)
        accept=lambda b,expected=200:self.req('/api/sitter/bookings/'+b+'/accept','POST',{},token=sitter['token'],expected=expected)
        asked=lambda:{b['id']:b for b in self.req('/api/sitter/bookings',token=sitter['token'])['bookings']}
        state=lambda b:next((x['status'],x.get('cancelledBy')) for x in self.req('/api/bookings',token=customer['token'])['bookings'] if x['id']==b)
        # One place; days 1-3 and 2-4 overlap, days 6-10 are apart from both.
        one,two,three=book('o1',1,3)['id'],book('o2',2,4,'p3')['id'],book('o3',6,10)['id']
        seen=asked()
        self.assertEqual([(seen[b]['fits'],seen[b]['rivals']) for b in (one,two,three)],[(True,1),(True,1),(True,0)])
        self.assertEqual(self.req('/api/sitter/bookings/'+one,token=sitter['token'])['booking']['rivals'],1)
        accept(one)
        # The overlapping request is declined with the reason; the separate one stays and is accepted.
        self.assertEqual((state(two),state(three)),(('cancelled','full'),('pending',None)))
        accept(two,409)
        accept(three)
        # The last day is still taken: a stay may begin only the day after it.
        book('o4',3,5,expected=409)
        book('o5',10,12,expected=409)
        after=book('o6',4,5)['id']
        self.assertEqual((asked()[after]['fits'],asked()[after]['rivals']),(True,0))
        accept(after)
        # Orders are taken for the coming month only.
        self.assertEqual(book('o7',29,31,expected=400)['error'],'Buyurtmani 30 kun ichidagi sanalarga berish mumkin')
        last=book('o8',29,30)['id']

        # Days off: none on a day with an agreed order; a request running into one is declined.
        off=lambda days,expected=200:self.req('/api/sitter/days-off','PUT',{'days':days},token=sitter['token'],expected=expected)
        self.assertEqual(self.req('/api/sitter/days-off',token=sitter['token'])['days'],[])
        self.assertIn('buyurtmangiz bor',off([iso(2)],409)['error'])
        self.assertEqual(off([iso(30),iso(20),iso(20),iso(-4)])['days'],[iso(20),iso(30)])
        self.assertEqual(state(last),('cancelled','full'))
        self.assertEqual(self.req('/api/sitters/'+listing)['sitter']['closed'],[iso(20),iso(30)])
        book('o9',19,21,expected=409)
        book('o10',21,22)
        self.req('/api/sitter/days-off','PUT',{'days':[iso(1)]},token=customer['token'],expected=200)   # their own, as a sitter
        self.req('/api/sitter/days-off','PUT',{'days':'x'},token=sitter['token'],expected=400)
        self.assertEqual(off([])['days'],[])
        book('o11',19,20)

    def test_each_order_has_its_own_chat_from_acceptance_to_handover(self):
        sitter,customer=self.marketplace_pair('04')
        listing=sitter['userId']+'.boarding'
        stranger=self.login('998900030998')
        reply={'customer':customer['userId'],'sitter':listing,'text':'TEST reply','requestId':'a1'}
        self.assertEqual(self.req('/api/sitter/messages',token=sitter['token']),{'customers':{},'messages':[]})
        import marketplace
        hello={'sitter':listing,'text':'TEST hello','requestId':'a1'}
        closed='Chat enaga buyurtmani qabul qilgach ochiladi'
        # No order yet, then an order the sitter has not accepted: the chat stays closed for both.
        self.assertEqual(self.req('/api/messages','POST',hello,token=customer['token'],expected=403)['error'],closed)
        day=marketplace.today().isoformat()
        booking=self.req('/api/bookings','POST',{'sitter':listing,'petIds':['p1'],'from':day,'to':day,'requestId':'c1'},token=customer['token'])['id']
        self.req('/api/messages','POST',hello,token=customer['token'],expected=403)
        self.assertEqual(self.req('/api/sitter/messages','POST',reply,token=sitter['token'],expected=403)['error'],closed)
        self.req('/api/sitter/bookings/'+booking+'/accept','POST',{},token=sitter['token'])
        self.req('/api/messages','POST',{'sitter':listing,'text':'TEST self'},token=sitter['token'],expected=400)
        self.req('/api/messages','POST',{'sitter':sitter['userId']+'.personal','text':'TEST other'},token=customer['token'],expected=400)
        self.req('/api/messages','POST',hello,token=customer['token'])
        self.assertEqual((self.req('/api/sync',token=sitter['token'])['sitterChat'][:2],self.req('/api/sync',token=customer['token'])['chat'][:2]),('1:','1:'))
        inbox=self.req('/api/sitter/messages',token=sitter['token'])
        self.assertEqual(inbox['customers'][customer['userId']]['name'],'Client Real')
        self.assertEqual([(m['text'],m['mine'],m['customer']) for m in inbox['messages']],
                         [('TEST hello',False,customer['userId'])])
        self.req('/api/sitter/messages','POST',reply,token=stranger['token'],expected=400)    # not the listing owner
        sent=self.req('/api/sitter/messages','POST',reply,token=sitter['token'])
        self.assertEqual(len(self.req('/api/sitter/messages','POST',reply,token=sitter['token'])['messages']),2)
        self.assertEqual([m['mine'] for m in sent['messages']],[False,True])
        thread=self.req('/api/messages',token=customer['token'])['messages']
        self.assertEqual([(m['text'],m['mine'],m['sitter'],m['booking']) for m in thread],
                         [('TEST hello',True,listing,booking),('TEST reply',False,listing,booking)])
        self.assertEqual(self.req('/api/sitter/messages',token=stranger['token'])['messages'],[])
        self.req('/api/admin/users/'+customer['userId']+'/messages','POST',{'sitter':listing,'text':'TEST operator'},admin=True,expected=403)
        # Apps name the order. It stays open while the sitter has the pet.
        shots=home_photos(1)
        self.req('/api/sitter/bookings/'+booking+'/receive','POST',{'photos':shots},token=sitter['token'])
        self.req('/api/messages','POST',{'booking':booking,'text':'TEST care','requestId':'a2'},token=customer['token'])
        self.req('/api/sitter/messages','POST',{'booking':booking,'text':'TEST fine','requestId':'a2'},token=sitter['token'])
        self.req('/api/messages','POST',{'booking':booking,'text':'TEST x'},token=stranger['token'],expected=404)
        self.req('/api/sitter/messages','POST',{'booking':booking,'text':'TEST x'},token=stranger['token'],expected=404)
        self.req('/api/sitter/messages','POST',{'booking':booking,'text':'TEST x'},token=customer['token'],expected=404)
        # The handover ends the chat for both; what was written stays readable.
        with server.db() as con:
            con.execute('UPDATE bookings SET finish=start WHERE id=?',(booking,))
        self.req('/api/sitter/bookings/'+booking+'/handover','POST',{'photos':shots},token=sitter['token'])
        ended='Buyurtma tugagan, bu chatga yozib bo‘lmaydi'
        self.assertEqual(self.req('/api/messages','POST',{'booking':booking,'text':'TEST late','requestId':'a3'},token=customer['token'],expected=403)['error'],ended)
        self.assertEqual(self.req('/api/sitter/messages','POST',{'booking':booking,'text':'TEST late','requestId':'a3'},token=sitter['token'],expected=403)['error'],ended)
        self.req('/api/messages','POST',{'sitter':listing,'text':'TEST late','requestId':'a4'},token=customer['token'],expected=403)
        self.assertEqual([m['text'] for m in self.req('/api/messages',token=customer['token'])['messages']],
                         ['TEST hello','TEST reply','TEST care','TEST fine'])
        seen=self.req('/api/admin/bookings/'+booking,admin=True)['booking']['messages']
        self.assertEqual([(m['text'],m['fromCustomer']) for m in seen],
                         [('TEST hello',True),('TEST reply',False),('TEST care',True),('TEST fine',False)])
        # The same pair books again: a new, empty chat once the sitter accepts.
        again=self.req('/api/bookings','POST',{'sitter':listing,'petIds':['p1'],'from':day,'to':day,'requestId':'c2'},token=customer['token'])['id']
        self.assertEqual(self.req('/api/messages','POST',{'booking':again,'text':'TEST early'},token=customer['token'],expected=403)['error'],closed)
        self.req('/api/sitter/bookings/'+again+'/accept','POST',{},token=sitter['token'])
        self.req('/api/messages','POST',{'booking':again,'text':'TEST again','requestId':'b1'},token=customer['token'])
        self.assertEqual([m['booking'] for m in self.req('/api/sitter/messages',token=sitter['token'])['messages']],[booking]*4+[again])
        self.assertEqual(len(self.req('/api/admin/bookings/'+again,admin=True)['booking']['messages']),1)
        # A cancelled order closes its chat too.
        self.req('/api/bookings/'+again+'/cancel','POST',{'reason':'TEST'},token=customer['token'])
        self.req('/api/sitter/messages','POST',{'booking':again,'text':'TEST late'},token=sitter['token'],expected=403)

    def test_signing_in_again_finds_the_registered_account_in_either_role(self):
        sitter,customer=self.marketplace_pair('08')
        phone=self.req('/api/me',token=sitter['token'])['phone']
        before=self.req('/api/me',token=sitter['token'])['account']
        self.assertEqual(len(before['sitterProfile']['homePhotos']),4)
        self.req('/api/auth/logout','POST',{},token=sitter['token'])
        self.req('/api/me',token=sitter['token'],expected=401)
        for role in ('sitter','customer','sitter'):
            again=self.req('/api/auth/login','POST',{'phone':'+'+phone,'code':'111111','role':role})
            self.assertEqual(again['userId'],sitter['userId'])
            self.assertEqual(again['account'],before)
        # Saving from the customer side without the sitter profile keeps it.
        for lost in ({},{'sitterProfile':None}):
            edited={k:v for k,v in before.items() if k!='sitterProfile'}|lost|{'language':'ru'}
            saved=self.req('/api/me','PUT',edited,token=again['token'])['account']
            self.assertEqual(saved['sitterProfile'],before['sitterProfile'])
            self.assertEqual(saved['language'],'ru')
        self.assertTrue(any(s.get('sitterId')==sitter['userId'] for s in self.req('/api/sitters')['sitters']))

    def test_operator_ends_an_order_with_a_note_and_sets_the_support_contact(self):
        sitter,customer=self.marketplace_pair('07')
        listing=sitter['userId']+'.boarding'
        import marketplace
        day=marketplace.today().isoformat()
        def book(key):
            return self.req('/api/bookings','POST',{'sitter':listing,'petIds':['p1'],'from':day,'to':day,'requestId':key},token=customer['token'])['id']
        care=book('k1')
        self.req('/api/sitter/bookings/'+care+'/accept','POST',{},token=sitter['token'])
        self.req('/api/sitter/bookings/'+care+'/receive','POST',{'photos':home_photos(1)},token=sitter['token'])
        # With the pet in care neither party can cancel; the answer points to support.
        for url,token in (('/api/bookings/',customer['token']),('/api/sitter/bookings/',sitter['token'])):
            self.assertIn('support',self.req(url+care+'/cancel','POST',{'reason':'TEST early'},token=token,expected=409)['error'])
        close='/api/admin/bookings/'+care+'/close'
        self.req(close,'POST',{'note':'TEST'},expected=401)
        self.req(close,'POST',{'note':'TEST'},token=customer['token'],expected=401)
        for bad in ({},{'note':''},{'note':'   '},{'note':5},{'note':'x'*1001}):
            self.req(close,'POST',bad,admin=True,expected=400)
        self.req('/api/admin/bookings/B000000000000/close','POST',{'note':'TEST'},admin=True,expected=404)
        closed=self.req(close,'POST',{'note':'TEST owner came back early'},admin=True)['booking']
        self.assertEqual((closed['status'],closed['adminClosed']['note'],closed['adminClosed']['from']),
                         ('completed','TEST owner came back early','active'))
        self.req(close,'POST',{'note':'TEST twice'},admin=True,expected=409)
        # Both parties see the note; the chat is over and the customer can still rate the care.
        mine=self.req('/api/bookings',token=customer['token'])['bookings'][0]
        theirs=self.req('/api/sitter/bookings',token=sitter['token'])['bookings'][0]
        self.assertEqual((mine['status'],mine['adminClosed']['note'],theirs['adminClosed']['note']),
                         ('completed','TEST owner came back early','TEST owner came back early'))
        self.req('/api/messages','POST',{'booking':care,'text':'TEST late'},token=customer['token'],expected=403)
        self.req('/api/bookings/'+care+'/review','POST',{'stars':4},token=customer['token'])
        seen=next(b for b in self.req('/api/admin/bookings',admin=True)['bookings'] if b['id']==care)
        self.assertEqual(seen['adminClosed']['note'],'TEST owner came back early')
        # An order not yet in care is cancelled by the operator instead.
        early=book('k2')
        gone=self.req('/api/admin/bookings/'+early+'/close','POST',{'note':'TEST duplicate'},admin=True)['booking']
        self.assertEqual((gone['status'],gone['cancelledBy'],gone['cancelReason']),('cancelled','admin','TEST duplicate'))

        # The support contact is public to the apps and set by the operator alone.
        self.assertEqual(self.req('/api/support'),{'telegram':'Rakhmdjonov'})
        self.assertEqual(self.req('/api/admin/support',admin=True),{'telegram':'Rakhmdjonov'})
        self.req('/api/admin/support','PUT',{'telegram':'momiq_help'},expected=401)
        self.req('/api/admin/support','PUT',{'telegram':'momiq_help'},token=customer['token'],expected=401)
        try:
            for bad in ('ab','1abcd','has space','bad-dash','x'*33,5,None):
                self.req('/api/admin/support','PUT',{'telegram':bad},admin=True,expected=400)
            for given in ('@momiq_help','https://t.me/momiq_help',' momiq_help '):
                self.assertEqual(self.req('/api/admin/support','PUT',{'telegram':given},admin=True),{'telegram':'momiq_help'})
            self.assertEqual(self.req('/api/support'),{'telegram':'momiq_help'})
            self.assertEqual(self.req('/api/admin/support','PUT',{'telegram':''},admin=True),{'telegram':''})
            self.assertEqual(self.req('/api/support'),{'telegram':''})
        finally:
            with server.db() as con: con.execute('DELETE FROM settings')

    def test_earlier_data_moves_to_the_new_stages_and_order_chats(self):
        sitter,customer=self.marketplace_pair('06')
        listing=sitter['userId']+'.boarding'
        import marketplace
        day=marketplace.today().isoformat()
        booking=self.req('/api/bookings','POST',{'sitter':listing,'petIds':['p1'],'from':day,'to':day},token=customer['token'])['id']
        with server.db() as con:
            # As an earlier release left it: "active" meant accepted, and the chat had no order.
            con.execute("UPDATE bookings SET status='active' WHERE id=?",(booking,))
            con.execute("INSERT INTO messages(id,user_id,sitter,mine,text,time) VALUES('m1',?,?,1,'TEST old','2026-01-01')",(customer['userId'],listing))
        server.setup()
        server.setup()
        mine=self.req('/api/bookings',token=customer['token'])['bookings'][0]
        self.assertEqual(mine['status'],'accepted')
        self.assertEqual([(m['text'],m['booking']) for m in self.req('/api/messages',token=customer['token'])['messages']],[('TEST old',booking)])
        self.req('/api/sitter/bookings/'+booking+'/receive','POST',{'photos':home_photos(1)},token=sitter['token'])
        server.setup()
        self.assertEqual(self.req('/api/bookings',token=customer['token'])['bookings'][0]['status'],'active')

    def test_address_identity_is_unambiguous_without_blocking_legacy_profile_edits(self):
        owner=self.login('998900010316')
        account=owner['account']
        account['profile'].update(first='TEST',last='Owner')
        home={'id':'home','address':'TEST Tashkent','lat':41.30,'lon':69.27}
        def save(rows,status=200):
            return self.req('/api/me','PUT',{**account,'addresses':rows},token=owner['token'],expected=status)
        save([home])
        for extra in ({**home,'label':'Other'}, {**home,'id':' home '},
                      {**home,'id':'   '}, {**home,'id':'new','address':'  '}):
            save([home,extra],400)
        self.assertEqual(self.req('/api/me',token=owner['token'])['account']['addresses'],[home])
        self.req('/api/admin/users/'+owner['userId'],'PUT',
                 {'account':{**account,'addresses':[home,home]}},admin=True,expected=400)
        old=[{**home,'address':'TEST historical','lat':39.65,'lon':66.97},home]
        with server.db() as con:
            con.execute('UPDATE users SET account=? WHERE id=?',(json.dumps({**account,'addresses':old}),owner['userId']))
        account['language']='ru'
        from unittest.mock import patch
        import service_area
        area=service_area.load(service_area.configuration({'MOMIQ_ENV':'production'}))
        with patch.object(server,'AREA',area):
            self.assertEqual(save(old)['account']['language'],'ru')
        save([*old,{**home,'label':'Third duplicate'}],400)
        self.assertEqual(save([old[1]])['account']['addresses'],[old[1]])

    def test_admin_users_loads_roles_once_and_keeps_empty_and_multiple_roles(self):
        from unittest.mock import patch
        account = json.dumps(server.default_account())
        with server.db() as con:
            con.executemany('INSERT INTO users VALUES(?,?,?,0,?)',
                            [(uid,'test-'+uid,account,server.now()) for uid in ('aa11','aa12')])
            con.executemany('INSERT INTO user_roles VALUES(?,?)',[('aa11','sitter'),('aa11','customer')])
        original_db = server.db
        queries = []
        def observed():
            con = original_db()
            con.set_trace_callback(queries.append)
            return con
        with patch.object(server,'db',observed):
            rows = self.req('/api/admin/users',admin=True)['users']
        roles = {row['id']:row['roles'] for row in rows}
        self.assertEqual(roles['aa11'],['customer','sitter'])
        self.assertEqual(roles['aa12'],[])
        self.assertEqual(sum('FROM user_roles' in sql for sql in queries),1)

    def test_one_damaged_legacy_name_does_not_hide_other_accounts_or_rewrite_storage(self):
        owner=self.login('998900011087')
        account=owner['account']
        account['profile']['first']='TEST'+chr(0xd800)+'🐾'
        original=json.dumps(account)
        def restore():
            with server.db() as con:
                con.execute('UPDATE users SET account=? WHERE id=?',(json.dumps(server.default_account()),owner['userId']))
        self.addCleanup(restore)
        with server.db() as con:
            con.execute('UPDATE users SET account=? WHERE id=?',(original,owner['userId']))
        other=self.login('998900011088')
        users={u['id']:u for u in self.req('/api/admin/users',admin=True)['users']}
        self.assertIn(other['userId'],users)
        self.assertEqual(users[owner['userId']]['account']['profile']['first'],'TEST�🐾')
        self.assertEqual(self.req('/api/me',token=owner['token'])['account']['profile']['first'],'TEST�🐾')
        self.req('/api/admin/users',token=other['token'],expected=401)
        with server.db() as con:
            self.assertEqual(con.execute('SELECT account FROM users WHERE id=?',(owner['userId'],)).fetchone()[0],original)

    def test_admin_block_only_edit_keeps_concurrent_profile_update(self):
        from unittest.mock import patch
        a=self.login('998900011044')
        original=server.Handler.body
        def edit_during_request(handler):
            data=original(handler)
            with server.db() as writer:
                writer.execute("UPDATE users SET account=json_set(account,'$.profile.first','New name') WHERE id=?",(a['userId'],))
            return data
        with patch.object(server.Handler,'body',edit_during_request):
            self.req('/api/admin/users/'+a['userId'],'PUT',{'blocked':True},admin=True)
        with server.db() as con:
            row=con.execute("SELECT json_extract(account,'$.profile.first'),blocked FROM users WHERE id=?",(a['userId'],)).fetchone()
            self.assertEqual(tuple(row),('New name',1))

    def test_repeated_block_request_records_one_transition(self):
        from concurrent.futures import ThreadPoolExecutor
        a = self.login('998900011057')
        path = '/api/admin/users/'+a['userId']
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _:self.req(path,'PUT',{'blocked':True},admin=True),range(2)))
        self.assertEqual(results,[{'ok':True}]*2)
        self.req(path,'PUT',{'blocked':False},admin=True)
        self.req(path,'PUT',{'blocked':False},admin=True)
        with server.db() as con:
            self.assertEqual(con.execute('SELECT blocked FROM users WHERE id=?',(a['userId'],)).fetchone()[0],0)
            self.assertEqual(con.execute("SELECT count(*) FROM audit WHERE action='update-user' AND target=?",
                                         (a['userId'],)).fetchone()[0],2)

    def test_revoked_operator_cannot_finish_profile_edit_or_leave_audit(self):
        from unittest.mock import patch
        a=self.login('998900011045')
        original=server.validate_account
        def revoke(data):
            with server.db() as writer:
                writer.execute("DELETE FROM sessions WHERE role='admin'")
            return original(data)
        with patch.object(server,'validate_account',revoke):
            self.req('/api/admin/users/'+a['userId'],'PUT',
                     {'account':{**a['account'],'profile':{'first':'Attempt','last':'TEST'}}},admin=True,expected=401)
        with server.db() as con:
            self.assertEqual(json.loads(con.execute('SELECT account FROM users WHERE id=?',(a['userId'],)).fetchone()[0]),a['account'])
            self.assertFalse(con.execute("SELECT 1 FROM audit WHERE action='update-user' AND target=?",(a['userId'],)).fetchone())
    def test_photo_settings_and_persistence(self):
        a=self.login('998907777777')
        from io import BytesIO
        from PIL import Image
        buffer=BytesIO(); Image.new('RGB',(2,2)).save(buffer,format='PNG')
        png=base64.b64encode(buffer.getvalue()).decode()
        account=a['account'];account['profile']={'first':'Madina','last':'Test','photo':png}
        account['notifications']['chat']=False
        account['favorites']=['hoji'];account['language']='ru'
        account['addresses']=[{'id':'home','lat':41.3,'lon':69.2,'address':'Toshkent','label':'Uy'}]
        account['pets']=[{'id':'cat','name':'Momi','type':'Mushuk','photo':png}]
        account['support']=[{'id':'support1','text':'Yordam kerak'}]
        self.req('/api/me','PUT',account,token=a['token'])
        again=self.login('998907777777')
        self.assertEqual(again['account'],account)
        self.req('/api/messages','POST',{'sitter':'hoji','image':png},token=a['token'])
        self.assertEqual(self.req('/api/messages',token=a['token'])['messages'][0]['image'],png)
        self.req('/api/messages','POST',{'sitter':'hoji','image':base64.b64encode(b'html').decode()},token=a['token'],expected=400)
    def test_static_admin_and_rate_limit(self):
        response=self.client.open(self.base+'/admin/')
        self.assertIn(b'loginForm',response.read())
        self.assertIn("frame-ancestors 'none'",response.headers['Content-Security-Policy'])
        for _ in range(15): self.req('/api/auth/login','POST',{'phone':'invalid','code':'0'},expected=401)
        self.req('/api/auth/login','POST',{'phone':'invalid','code':'0'},expected=429)

if __name__=='__main__': unittest.main()
