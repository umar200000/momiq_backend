"""Momiq local API. Python 3.12+, SQLite; no third-party runtime dependencies."""
import request_json
from request_logging import access_record
import service_area
import sitter_availability
import profile_export
import marketplace
import photos
from marketplace import Rejected
from media_validation import MediaBusy, validate_photo as photo
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import time
from collections import Counter
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("MOMIQ_DATA_DIR", ROOT / "data"))
ADMIN = Path(os.environ.get("MOMIQ_ADMIN_DIR", ROOT.parent / "momiq_admin_panel"))
PRODUCTION = os.environ.get("MOMIQ_ENV") == "production"
AREA_CONFIG = service_area.configuration(os.environ)
AREA = service_area.load(AREA_CONFIG)
DEV_LOGIN = not PRODUCTION or os.environ.get("MOMIQ_ALLOW_TEST_LOGIN") == "1"
HOST = os.environ.get("MOMIQ_HOST", "127.0.0.1")
PORT = int(os.environ.get("MOMIQ_PORT", "8080"))

# git archive substitutes the exact commit before the deploy script extracts it.
_ARCHIVE_REVISION = "$Format:%H$"
RELEASE_SHA = _ARCHIVE_REVISION if re.fullmatch(r'[a-f0-9]{40}',_ARCHIVE_REVISION) else None


def ready():
    uri = (DATA/'momiq.sqlite3').resolve().as_uri()+'?mode=ro'
    from contextlib import closing
    with closing(sqlite3.connect(uri,uri=True,timeout=2)) as con:
        con.execute('BEGIN')
        for query in ('SELECT id,blocked FROM users LIMIT 1','SELECT id FROM sitters LIMIT 1',
                      'SELECT user_id,role FROM sessions LIMIT 1','SELECT user_id FROM listings LIMIT 1',
                      'SELECT id,user_id FROM messages LIMIT 1','SELECT username FROM admins LIMIT 1'):
            con.execute(query).fetchone()
        return con.execute('PRAGMA user_version').fetchone()[0]


def now():
    return datetime.now(timezone.utc).isoformat()

class ClosingConnection(sqlite3.Connection):
    def __exit__(self, *args):
        try:
            return super().__exit__(*args)
        finally:
            self.close()

def db():
    con = sqlite3.connect(DATA / "momiq.sqlite3", timeout=20, factory=ClosingConnection)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def password_hash(value, salt):
    return hashlib.pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), 200000).hex()

def setup():
    DATA.mkdir(parents=True, exist_ok=True)
    with db() as con:
        con.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS sitters(id TEXT PRIMARY KEY, profile TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, phone TEXT UNIQUE NOT NULL,
          account TEXT NOT NULL, blocked INTEGER NOT NULL DEFAULT 0, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS user_roles(user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, role TEXT NOT NULL, PRIMARY KEY(user_id,role));
        CREATE TABLE IF NOT EXISTS listings(user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, data TEXT NOT NULL, updated TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS admins(username TEXT PRIMARY KEY, salt TEXT NOT NULL, hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, role TEXT NOT NULL, expires REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
          sitter TEXT NOT NULL, mine INTEGER NOT NULL, text TEXT NOT NULL, image TEXT, time TEXT NOT NULL,
          request_id TEXT, deleted INTEGER NOT NULL DEFAULT 0, UNIQUE(user_id,request_id));
        CREATE INDEX IF NOT EXISTS messages_thread ON messages(user_id,sitter,time);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, actor TEXT, action TEXT, target TEXT, time TEXT);
        CREATE TABLE IF NOT EXISTS attempts(key TEXT PRIMARY KEY, count INTEGER, reset REAL);
        """)
        marketplace.setup(con)
        for row in con.execute("SELECT id,account FROM users WHERE id NOT IN (SELECT user_id FROM user_roles)").fetchall():
            account = json.loads(row['account'])
            role = 'sitter' if account.get('sitterProfile') is not None else 'customer'
            con.execute('INSERT INTO user_roles VALUES(?,?)', (row['id'],role))
        if not con.execute("SELECT 1 FROM admins").fetchone():
            password = os.environ.get("MOMIQ_ADMIN_PASSWORD") or secrets.token_urlsafe(16)
            salt = secrets.token_hex(16)
            con.execute("INSERT INTO admins VALUES(?,?,?)", ("admin", salt, password_hash(password, salt)))
            (DATA / "admin-login.txt").write_text("Username: admin\nPassword: " + password + "\n", encoding="utf-8")
            if os.name != "nt":
                (DATA / "admin-login.txt").chmod(0o600)

def operator_contacts(con):
    """Contacts entered by an operator; real sitters come from published listings."""
    return [dict(json.loads(r['profile']), id=r['id']) for r in con.execute('SELECT id,profile FROM sitters WHERE active=1 ORDER BY id')]

def sitter_profiles():
    with db() as con:
        return operator_contacts(con) + marketplace.catalog(con)

def sitter_names():
    # Includes paused listings so saved sitters and existing chats stay valid.
    with db() as con:
        return {**{s['id']: s.get('name', '') for s in operator_contacts(con)},
                **marketplace.names(con, active_only=False)}

def string(value, limit=100):
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError("Matn uzunligi noto‘g‘ri")
    return value.strip()

def bounded_fields(record, known):
    # Older mobile builds can send additional scalar metadata (e.g. display dates).
    if not isinstance(record,dict) or len(record)>32:
        raise ValueError('Invalid record')
    for key,value in record.items():
        if key not in known and (len(key)>100 or not (value is None or type(value) in (bool,int,float)
                or isinstance(value,str) and len(value)<=2000)):
            raise ValueError('Invalid extra field')


def default_account():
    return {"profile": {"first": "", "last": "", "photo": None}, "favorites": [],
            "addresses": [], "notifications": {"orders": True, "chat": True, "video": True}, "language": "uz", "pets": [], "support": [], "sitterProfile": None}

def validate_account(data):
    result = default_account()
    p = data.get("profile", {})
    if not isinstance(p,dict) or not isinstance(data.get('notifications',{}),dict): raise ValueError('Profil noto‘g‘ri')
    result["profile"] = {"first": string(p.get("first", "")), "last": string(p.get("last", "")), "photo": photo(p.get("photo"))}
    if not result["profile"]["first"] or not result["profile"]["last"]:
        raise ValueError("Ism va familiya majburiy")
    fav = data.get("favorites", [])
    if not isinstance(fav, list) or len(fav)>500 or not all(isinstance(x,str) and len(x)<=100 for x in fav):
        raise ValueError("Enaga noto‘g‘ri")
    result["favorites"] = list(dict.fromkeys(fav))
    addresses = data.get("addresses", [])
    if not isinstance(addresses, list) or len(addresses) > 30:
        raise ValueError("Manzillar soni noto‘g‘ri")
    for item in addresses:
        if not isinstance(item, dict):
            raise ValueError("Manzil noto‘g‘ri")
        bounded_fields(item,{'id','label','address','apartment','lat','lon'})
        for key in ["id", "label", "address", "apartment"]:
            string(item.get(key, ""), 500)
        lat, lon = item.get("lat"), item.get("lon")
        if type(lat) not in (int,float) or type(lon) not in (int,float) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise ValueError("Manzil koordinatalari noto‘g‘ri")
    result["addresses"] = addresses
    result["notifications"] = {k: data.get("notifications", {}).get(k, True) for k in ["orders", "chat", "video"]}
    if any(type(v) is not bool for v in result["notifications"].values()):
        raise ValueError("Sozlama noto‘g‘ri")
    result["language"] = data.get("language", "uz")
    if result["language"] not in ["uz", "ru", "en"]:
        raise ValueError("Til noto‘g‘ri")
    pets = data.get('pets', [])
    if not isinstance(pets, list) or len(pets) > 30: raise ValueError('Hayvonlar soni noto‘g‘ri')
    for pet in pets:
        if not isinstance(pet, dict) or pet.get('type') not in ['It','Mushuk','Boshqa']: raise ValueError('Hayvon turi noto‘g‘ri')
        bounded_fields(pet,{'type','photo','id','name','age','sex','breed','notes','otherType'})
        if not photo(pet.get('photo')): raise ValueError('Hayvon rasmi majburiy')
        for key in ['id','name','age','sex','breed','notes','otherType']:
            string(pet.get(key,''),2000)
        if pet['type'] == 'Boshqa' and not pet.get('otherType','').strip(): raise ValueError('Hayvon turini yozing')
    result['pets'] = pets
    support = data.get('support', [])
    if not isinstance(support,list) or len(support)>100: raise ValueError('Murojaatlar soni noto‘g‘ri')
    for item in support:
        bounded_fields(item,{'id','text'})
        string(item['id'],100)
        string(item['text'],4000)
    sitter = data.get('sitterProfile')
    if sitter is not None:
        if not isinstance(sitter, dict): raise ValueError('Enaga profili noto‘g‘ri')
        years = sitter.get('years')
        if years is not None and (type(years) is not int or not 0 <= years <= 80): raise ValueError('Tajriba noto‘g‘ri')
        homes = sitter.get('homePhotos', [])
        if not isinstance(homes, list) or len(homes) > 9: raise ValueError('Rasmlar soni noto‘g‘ri')
        housing = sitter.get('housing', 'apartment')
        if housing not in ['apartment','house']: raise ValueError('Uy turi noto‘g‘ri')
        result['sitterProfile'] = {'years': years, 'about': string(sitter.get('about',''),4000),
                                  'homePhotos': [photo(v) for v in homes], 'housing': housing}
        result['sitterProfile'].update(sitter_availability.calendar_fields(sitter))
    result['support'] = support
    return result

def validate_listings(data):
    housing = data.get('housing')
    items = data.get('listings')
    if housing not in ['apartment','house'] or not isinstance(items,list) or len(items)>3:
        raise ValueError('E’lonlar noto‘g‘ri')
    result, seen = [], set()
    for item in items:
        if not isinstance(item,dict): raise ValueError('E’lon noto‘g‘ri')
        kind = item.get('type')
        if kind not in ['boarding','homeVisit','personal'] or kind in seen: raise ValueError('Xizmat turi noto‘g‘ri')
        seen.add(kind)
        pets = item.get('pets')
        if not isinstance(pets,list) or not pets or len(pets)>2 or any(p not in ['dog','cat'] for p in pets) or len(set(pets))!=len(pets): raise ValueError('Hayvon turi noto‘g‘ri')
        if kind!='homeVisit' and len(pets)!=1: raise ValueError('Bitta hayvon turini tanlang')
        price, active, capacity = item.get('price'),item.get('active'),item.get('capacity')
        if type(price) is not int or not 0<price<=999999999 or type(active) is not bool: raise ValueError('Narx yoki holat noto‘g‘ri')
        if kind=='boarding' and (type(capacity) is not int or not 1<=capacity<=(1 if housing=='apartment' else 3)): raise ValueError('Sig‘im noto‘g‘ri')
        location = item.get('location')
        if location is not None:
            if not isinstance(location,dict): raise ValueError('Manzil noto‘g‘ri')
            lat, lon = location.get('lat'),location.get('lon')
            if type(lat) not in [int,float] or type(lon) not in [int,float] or not -90<=lat<=90 or not -180<=lon<=180: raise ValueError('Koordinata noto‘g‘ri')
            address = string(location.get('address'),1000)
            if not address: raise ValueError('Manzil majburiy')
            location = {'lat':lat,'lon':lon,'address':address}
        # Every service has the sitter's own place: it is where the pet stays, or
        # where the sitter sets out from to the client's home.
        if location is None: raise ValueError('Manzil majburiy')
        result.append({'type':kind,'pets':pets,'price':price,'active':active,'capacity':capacity if kind=='boarding' else None,'location':location})
    active = [i['type'] for i in result if i['active']]
    if 'personal' in active and len(active)>1: raise ValueError('Xizmatlar bir vaqtda faol bo‘la olmaydi')
    return {'housing':housing,'listings':result}

MIN_HOME_PHOTOS = 3

def roles_for(con, uid):
    return [r[0] for r in con.execute('SELECT role FROM user_roles WHERE user_id=? ORDER BY role',(uid,))]


def prepare_account_write(con,uid,account,incoming):
    row = con.execute('SELECT account FROM users WHERE id=?',(uid,)).fetchone()
    if not row: raise ApiError(404,'Mijoz topilmadi')
    previous = json.loads(row[0])
    if account.get('sitterProfile') is None and isinstance(previous.get('sitterProfile'),dict):
        # A write from the customer side, or from a client that lost its copy,
        # must not erase the sitter profile: without it the next sign-in would
        # ask a registered sitter to register again and hide their listings.
        account['sitterProfile'] = previous['sitterProfile']
    sitter_availability.preserve_omitted(previous,account,incoming)
    # A saved sitter whose listing was removed later must not block other profile edits.
    added = set(account.get('favorites',[]))-set(previous.get('favorites',[]))
    if added and not added.issubset(sitter_names()):
        raise ValueError('Enaga noto‘g‘ri')
    sitter = account.get('sitterProfile')
    if sitter is not None:
        before = previous.get('sitterProfile')
        stored = (before or {}).get('homePhotos') or []
        if isinstance(incoming.get('sitterProfile'),dict) and 'homePhotos' not in incoming['sitterProfile']:
            # A client that does not send the gallery must not erase it.
            sitter['homePhotos'] = stored
        # Sitters registered before this rule keep editing their other fields.
        if len(sitter['homePhotos'])<MIN_HOME_PHOTOS and (before is None or stored!=sitter['homePhotos']):
            raise ApiError(400,'Kamida 3 ta uy rasmini yuklang')
    addresses = account.get('addresses',[])
    existing = list(previous.get('addresses',[]))
    ids = Counter(a.get('id','').strip() for a in addresses)
    changed = []
    for address in addresses:
        if address in existing:
            # Match each persisted occurrence only once, including legacy duplicates.
            existing.remove(address)
            continue
        key = address.get('id','').strip()
        if not key or key!=address.get('id') or ids[key]>1 or not address.get('address','').strip():
            raise ValueError('Manzil ID yoki matni noto‘g‘ri')
        changed.append(address)
    service_area.changed_addresses(AREA,previous,{'addresses':changed},'production' if PRODUCTION else 'local')

class ApiError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message

class Handler(BaseHTTPRequestHandler):
    server_version = "MomiqLocal/1"
    def log_message(self, fmt, *args):
        # Parser diagnostics may interpolate an entire malformed request line.
        print('http diagnostic')
    def log_request(self, code='-', size='-'):
        if getattr(self,'_in_dispatch',False):
            self._response_code = int(code)
        else:
            # The parser can reject requests before dispatch sets any attributes.
            print(access_record(getattr(self,'command',''),getattr(self,'path',''),code))
    def reply(self, status, body, cookie=None):
        # The app fetches photos one by one; the admin panel takes them inline.
        if self.headers.get('X-Momiq-Photos') == 'refs' and status < 400:
            body = photos.outline(DATA, body)
        serialized = json.dumps(body, ensure_ascii=False)
        try:
            raw = serialized.encode()
        except UnicodeEncodeError:
            # Render damaged legacy text without changing the stored evidence.
            raw = request_json.surrogates.sub('\ufffd',serialized).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie + ("; Secure" if PRODUCTION else ""))
        self.end_headers()
        self.wfile.write(raw)
    def body(self):
        try:
            limit = 16*1024 if urlparse(self.path).path in ('/api/auth/login','/api/admin/login') else request_json.MAX_BYTES
            return photos.inline(DATA, request_json.read(self,max_bytes=limit))
        except photos.Missing:
            raise ApiError(400, "Rasm topilmadi. Uni qayta yuklang.")
        except (request_json.BodyError, ValueError):
            self.close_connection = True
            raise
    def session_token(self, role):
        # Both transports must choose one credential, including during logout.
        if role == "admin":
            values = []
            for header in self.headers.get_all('Cookie', []):
                if ',' in header:
                    raise ApiError(401,"Qayta kiring")
                for pair in header.split(';'):
                    name, sep, value = pair.strip().partition('=')
                    if sep and name.strip() == 'momiq_admin':
                        values.append(value.strip())
            if len(values) == 1 and re.fullmatch(r'[A-Za-z0-9_-]{1,128}', values[0]):
                return values[0]
        else:
            values = self.headers.get_all('Authorization', [])
            if len(values) == 1:
                match = re.fullmatch(r'Bearer +([A-Za-z0-9_-]{1,128})',values[0],re.ASCII|re.IGNORECASE)
                if match:
                    return match[1]
        raise ApiError(401,"Qayta kiring")

    def auth(self, con, role="client"):
        token = self.session_token(role)
        digest = hashlib.sha256(token.encode()).hexdigest()
        session = con.execute("SELECT user_id FROM sessions WHERE hash=? AND role=? AND expires>?", (digest,role,time.time())).fetchone()
        if not session:
            raise ApiError(401, "Qayta kiring")
        if role == 'admin' and not con.execute("SELECT 1 FROM admins WHERE username=?", (session["user_id"],)).fetchone():
            raise ApiError(401, "Qayta kiring")
        if role == "client":
            user = con.execute("SELECT blocked FROM users WHERE id=?", (session["user_id"],)).fetchone()
            if not user or user["blocked"]:
                raise ApiError(403, "Hisob bloklangan")
        return session["user_id"]
    def begin_write(self,con,user,role):
        con.execute('BEGIN IMMEDIATE')
        if self.auth(con,role)!=user:
            raise ApiError(401,'Qayta kiring')
    def session(self, con, user, role):
        token = secrets.token_urlsafe(40)
        con.execute("DELETE FROM sessions WHERE expires<?", (time.time(),))
        con.execute("INSERT INTO sessions VALUES(?,?,?,?)", (hashlib.sha256(token.encode()).hexdigest(), user, role, time.time()+86400*7))
        return token
    def client_ip(self):
        if PRODUCTION and self.client_address[0] in ('127.0.0.1', '::1'):
            return self.headers.get('X-Real-IP', self.client_address[0])
        return self.client_address[0]
    def throttle(self, con, key):
        con.execute('BEGIN IMMEDIATE')
        current = time.time()
        row = con.execute("SELECT * FROM attempts WHERE key=?", (key,)).fetchone()
        count = row["count"] if row and row["reset"] > current else 0
        reset = row["reset"] if count else current+60
        if count >= 15:
            raise ApiError(429, "Biroz kutib qayta urinib ko‘ring")
        con.execute("INSERT OR REPLACE INTO attempts VALUES(?,?,?)", (key,count+1,reset))
        con.commit()
    def audit(self, con, action, target):
        con.execute("INSERT INTO audit(actor,action,target,time) VALUES(?,?,?,?)", ("admin",action,target,now()))
    def messages(self, con, user):
        return [{"id": r["id"], "sitter": r["sitter"], "booking": r["booking"], "mine": bool(r["mine"]),
                 "text": "Xabar o‘chirildi" if r["deleted"] else r["text"],
                 "image": None if r["deleted"] else r["image"], "time": r["time"]}
                for r in con.execute("SELECT * FROM messages WHERE user_id=? ORDER BY time,rowid", (user,))]
    def handle_request(self):
        if len(self.path.encode("utf-8")) > 4096:
            raise ApiError(414,"So‘rov manzili juda uzun")
        target = urlparse(self.path)
        if target.query.count("&") >= 32:
            raise ApiError(400,"So‘rov parametrlari juda ko‘p")
        path = target.path
        origin = self.headers.get("Origin")
        host = self.headers.get('Host', '')
        if (len(self.headers.get_all('Origin', [])) > 1 or len(self.headers.get_all('Host', [])) > 1
                or re.search(r'[\s,/@?#\\]', host)):
            raise ApiError(403, "Origin ruxsat etilmagan")
        allowed_origins = (f'https://{host}',) if PRODUCTION else (f'https://{host}', f'http://{host}')
        if origin is not None and (not host or origin not in allowed_origins):
            raise ApiError(403, "Origin ruxsat etilmagan")
        if self.command == "GET" and not path.startswith("/api/"):
            name = {"/": "index.html", "/admin": "index.html", "/admin/": "index.html", "/admin/app.js": "app.js", "/admin/style.css": "style.css"}.get(path)
            if not name or not (ADMIN / name).is_file():
                raise ApiError(404, "Topilmadi")
            raw = (ADMIN / name).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(name)[0] + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(raw)
            return
        if self.command == "GET" and path in ("/api/health","/api/ready"):
            result = {"ok":True,"mode":"production" if PRODUCTION else "local","releaseSha":RELEASE_SHA}
            if path == "/api/health":
                result.update(sms=False,clientLoginEnabled=DEV_LOGIN,testLogin=DEV_LOGIN,
                              serviceAreaSha256=AREA_CONFIG.get('MOMIQ_AREA_SHA256'))
            else:
                try:
                    result["schemaVersion"] = ready()
                except (OSError,sqlite3.Error):
                    self.reply(503,{"ok":False})
                    return
            self.reply(200,result)
            return
        if self.command == "GET" and path.startswith("/api/photos/"):
            # A photo by its reference: the name is the hash of its content,
            # known only to who was already given the photo, and never changes.
            found = photos.picture(DATA, path[len("/api/photos/"):])
            if not found:
                raise ApiError(404, "Rasm topilmadi")
            self.send_response(200)
            self.send_header("Content-Type", found[1])
            self.send_header("Content-Length", str(len(found[0])))
            self.send_header("Cache-Control", "private, max-age=31536000, immutable")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(found[0])
            return
        with db() as con:
            if path == "/api/sitters" and self.command == "GET":
                self.reply(200, {"sitters": sitter_profiles()})
                return
            if path == '/api/support' and self.command == 'GET':
                self.reply(200, marketplace.support(con))
                return
            if path.startswith("/api/sitters/") and self.command == "GET":
                found = marketplace.catalog(con, only=path[len("/api/sitters/"):])
                if not found:
                    raise ApiError(404, "Enaga topilmadi")
                self.reply(200, {"sitter": found[0]})
                return
            if path == "/api/auth/login" and self.command == "POST":
                if not DEV_LOGIN:
                    raise ApiError(503, "SMS orqali kirish hali ulanmagan. Keyinroq urinib ko‘ring.")
                data = self.body()
                self.throttle(con, "client:" + self.client_ip())
                phone = re.sub(r"\D", "", string(data.get("phone", ""), 30))
                if not re.fullmatch(r"998\d{9}", phone) or data.get("code") != "111111":
                    raise ApiError(401, "Telefon yoki kod noto‘g‘ri")
                user = con.execute("SELECT * FROM users WHERE phone=?", (phone,)).fetchone()
                if not user:
                    uid = secrets.token_hex(12)
                    con.execute("INSERT INTO users VALUES(?,?,?,0,?)", (uid,phone,json.dumps(default_account()),now()))
                    user = con.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
                if user["blocked"]:
                    raise ApiError(403, "Hisob bloklangan")
                role = data.get('role')
                if role is not None and role not in ['customer','sitter']: raise ValueError('Rol noto‘g‘ri')
                if role is None and not roles_for(con,user['id']):
                    role = 'sitter' if json.loads(user['account']).get('sitterProfile') else 'customer'
                if role:
                    con.execute('INSERT OR IGNORE INTO user_roles VALUES(?,?)',(user['id'],role))
                token = self.session(con,user["id"],"client")
                con.commit()
                self.reply(200, {"token": token, "userId": user["id"], "account": json.loads(user["account"])})
                return
            if path == "/api/admin/login" and self.command == "POST":
                data = self.body()
                self.throttle(con, "admin:" + self.client_ip())
                username = string(data.get("username",""))
                password = string(data.get("password",""),200)
                credentials = "SELECT salt,hash FROM admins WHERE username=?"
                row = con.execute(credentials,(username,)).fetchone()
                digest = password_hash(password, row['salt'] if row else '0' * 32)
                if not hmac.compare_digest(digest, row['hash'] if row else '0' * 64) or not row:
                    raise ApiError(401,"Login yoki parol noto‘g‘ri")
                con.execute('BEGIN IMMEDIATE')
                if con.execute(credentials,(username,)).fetchone() != row:
                    raise ApiError(401,"Login yoki parol noto‘g‘ri")
                token = self.session(con,username,"admin")
                con.commit()
                self.reply(200, {"ok":True}, "momiq_admin="+token+"; HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=604800")
                return
            admin = path.startswith("/api/admin/")
            role = "admin" if admin else "client"
            if self.command=='GET':
                con.execute('BEGIN')
            user = self.auth(con,role)
            if path in ["/api/auth/logout", "/api/admin/logout"] and self.command == "POST":
                token = self.session_token("admin" if admin else "client")
                con.execute('DELETE FROM sessions WHERE hash=?', (hashlib.sha256(token.encode()).hexdigest(),))
                con.commit()
                self.reply(200,{"ok":True}, "momiq_admin=; HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=0" if admin else None)
                return
            if path == '/api/me/profile-export':
                if self.command!='GET': raise ApiError(405,'GET yuboring')
                if target.query: raise ValueError('Profile export accepts no query')
                result=profile_export.read(con,user)
                con.commit()
                self.reply(200,result)
                return
            if path == "/api/me" and self.command in ["GET","PUT"]:
                if self.command == "PUT":
                    data = self.body()
                    account = validate_account(data)
                    self.begin_write(con,user,role)
                    prepare_account_write(con,user,account,data)
                    con.execute("UPDATE users SET account=? WHERE id=?", (json.dumps(account),user))
                    if account.get('sitterProfile') is not None:
                        con.execute("INSERT OR IGNORE INTO user_roles VALUES(?,'sitter')",(user,))
                row = con.execute("SELECT * FROM users WHERE id=?", (user,)).fetchone()
                con.commit()
                self.reply(200,{"userId":user,"phone":row["phone"],"account":json.loads(row["account"])})
                return
            if path == '/api/me/listings' and self.command in ['GET','PUT']:
                if self.command == 'PUT':
                    initial = json.loads(con.execute('SELECT account FROM users WHERE id=?',(user,)).fetchone()[0])
                    if not initial.get('sitterProfile'): raise ApiError(403,'Avval enaga profilini to‘ldiring')
                    data = validate_listings(self.body())
                    for listing in data['listings']:
                        if listing['active']:
                            service_area.require(AREA,listing['location'],'production' if PRODUCTION else 'local')
                    self.begin_write(con,user,role)
                account = json.loads(con.execute('SELECT account FROM users WHERE id=?',(user,)).fetchone()[0])
                if self.command == 'PUT':
                    if not account.get('sitterProfile'): raise ApiError(403,'Avval enaga profilini to‘ldiring')
                    con.execute('INSERT INTO listings VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET data=excluded.data,updated=excluded.updated',(user,json.dumps(data),now()))
                row = con.execute('SELECT data FROM listings WHERE user_id=?',(user,)).fetchone()
                result=json.loads(row[0]) if row else {'housing':(account.get('sitterProfile') or {}).get('housing','apartment'),'listings':[]}
                con.commit()
                self.reply(200,result)
                return
            if path == '/api/admin/listings' and self.command == 'GET':
                items = []
                for r in con.execute('SELECT l.*,u.phone,u.account,u.blocked FROM listings l JOIN users u ON u.id=l.user_id ORDER BY l.updated DESC'):
                    data = json.loads(r['data'])
                    for item in data['listings']:
                        items.append(dict(item,id=r['user_id']+':'+item['type'],userId=r['user_id'],phone=r['phone'],profile=json.loads(r['account'])['profile'],blocked=bool(r['blocked']),housing=data['housing'],updated=r['updated']))
                con.commit()
                self.reply(200,{'listings':items})
                return
            detail = re.fullmatch(r'/api/(admin/|sitter/)?bookings/(B[A-F0-9]{12})',path)
            if detail and self.command == 'GET':
                side, booking_id = detail.groups()
                result = (marketplace.admin_detail(con,booking_id) if side == 'admin/'
                          else marketplace.one(con,booking_id,user,side == 'sitter/'))
                con.commit()
                self.reply(200,{'booking':result})
                return
            if path == '/api/admin/support' and self.command in ('GET','PUT'):
                if self.command == 'PUT':
                    data = self.body()
                    self.begin_write(con,user,role)
                    result = marketplace.set_support(con,data.get('telegram'))
                    self.audit(con,'support',result['telegram'])
                else:
                    result = marketplace.support(con)
                con.commit()
                self.reply(200,result)
                return
            closing = re.fullmatch(r'/api/admin/bookings/(B[A-F0-9]{12})/close',path)
            if closing and self.command == 'POST':
                data = self.body()
                self.begin_write(con,user,role)
                marketplace.close(con,closing[1],data.get('note'))
                self.audit(con,'close-order',closing[1])
                result = marketplace.admin_detail(con,closing[1])
                con.commit()
                self.reply(200,{'booking':result})
                return
            if path == '/api/admin/bookings' and self.command == 'GET':
                result = marketplace.for_admin(con)
                con.commit()
                self.reply(200,{'bookings':result})
                return
            if path == '/api/bookings' and self.command in ('GET','POST'):
                created = None
                if self.command == 'POST':
                    data = self.body()
                    passports = data.get('petPassports')
                    if isinstance(passports,dict):
                        for value in passports.values(): photo(value)
                    self.begin_write(con,user,role)
                    created = marketplace.create(con,user,data,lambda value:value,
                        lambda address: service_area.require(AREA,address,'production' if PRODUCTION else 'local'))
                result = {'bookings':marketplace.for_customer(con,user)}
                if created: result['id'] = created
                con.commit()
                self.reply(200,result)
                return
            booking = re.fullmatch(r'/api/(sitter/)?bookings/(B[A-F0-9]{12})/([a-z]+)',path)
            if booking and self.command == 'POST':
                sitter_side, booking_id, action = booking.groups()
                if sitter_side and action == 'complete':
                    raise ApiError(409,'Ilovani yangilang: hayvonni topshirish endi rasm bilan tasdiqlanadi')
                if action not in (('accept','reject','cancel','receive','handover') if sitter_side else ('cancel','review')):
                    raise ApiError(404,'Topilmadi')
                data = self.body()
                self.begin_write(con,user,role)
                marketplace.change(con,booking_id,user,action,data,photo,bool(sitter_side))
                result = marketplace.for_sitter(con,user) if sitter_side else marketplace.for_customer(con,user)
                con.commit()
                self.reply(200,{'bookings':result})
                return
            if path == '/api/sync' and self.command == 'GET':
                result = marketplace.stamps(con,user)
                con.commit()
                self.reply(200,result)
                return
            if path == '/api/sitter/bookings' and self.command == 'GET':
                result = marketplace.for_sitter(con,user)
                con.commit()
                self.reply(200,{'bookings':result})
                return
            if path == '/api/sitter/days-off' and self.command in ('GET','PUT'):
                if self.command == 'PUT':
                    data = self.body()
                    self.begin_write(con,user,role)
                    try: marketplace.set_days_off(con,user,data)
                    except marketplace.Rejected as e: raise ApiError(e.status,e.message)
                result = marketplace.days_off(con,user)
                con.commit()
                self.reply(200,{'days':result})
                return
            if path == '/api/sitter/reviews' and self.command == 'GET':
                result = marketplace.reviews(con,user)
                con.commit()
                self.reply(200,{'reviews':result})
                return
            if path == '/api/sitter/messages' and self.command == 'GET':
                result = self.sitter_messages(con,user)
                con.commit()
                self.reply(200,result)
                return
            if path == '/api/sitter/messages' and self.command == 'POST':
                self.sitter_reply(con,user,self.body())
                return
            if path == "/api/messages" and self.command == "GET":
                messages=self.messages(con,user)
                con.commit()
                self.reply(200,{"messages":messages})
                return
            if path == "/api/messages" and self.command == "POST":
                self.save_message(con,user,True,self.body())
                return
            if path == "/api/admin/users" and self.command == "GET":
                roles = {}
                for uid,role_name in con.execute('SELECT user_id,role FROM user_roles ORDER BY user_id,role'):
                    roles.setdefault(uid,[]).append(role_name)
                users = [{"id":r["id"],"phone":r["phone"],"blocked":bool(r["blocked"]),"created":r["created"],"roles":roles.get(r["id"],[]),"account":json.loads(r["account"])} for r in con.execute("SELECT * FROM users ORDER BY created DESC")]
                con.commit()
                self.reply(200,{"users":users,"sitters":sitter_names()})
                return
            profile_match = re.fullmatch(r"/api/admin/users/([a-f0-9]+)/profile",path)
            if profile_match and self.command == 'PUT':
                self.edit_profile(con,user,profile_match[1],self.body())
                return
            match = re.fullmatch(r"/api/admin/users/([a-f0-9]+)(/messages)?", path)
            if match:
                uid, chat = match.groups()
                row = con.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
                if not row:
                    raise ApiError(404,"Mijoz topilmadi")
                if chat and self.command == "GET":
                    messages=self.messages(con,uid)
                    con.commit()
                    self.reply(200,{"messages":messages})
                    return
                if chat and self.command == "POST":
                    if row['blocked']:
                        raise ApiError(409,"Hisob bloklangan")
                    self.save_message(con,uid,False,self.body())
                    return
                if not chat and self.command == "PUT":
                    data = self.body()
                    if not data or data.keys()-{'account','blocked'} or type(data.get('blocked',False)) is not bool:
                        raise ValueError('Holat noto‘g‘ri')
                    account = validate_account(data['account']) if 'account' in data else None
                    blocked = int(data['blocked']) if 'blocked' in data else None
                    self.begin_write(con,user,role)
                    current = con.execute('SELECT blocked FROM users WHERE id=?',(uid,)).fetchone()
                    if not current:
                        raise ApiError(404,'Mijoz topilmadi')
                    if account is not None:
                        if blocked is not None and current[0]!=blocked:
                            raise ApiError(409,'Hisob holati o‘zgargan. Sahifani yangilang.')
                        prepare_account_write(con,uid,account,data['account'])
                    if account is not None or current[0]!=blocked:
                        con.execute("UPDATE users SET account=COALESCE(?,account),blocked=COALESCE(?,blocked) WHERE id=?",
                                    (json.dumps(account) if account is not None else None,blocked,uid))
                        self.audit(con,'update-user',uid)
                    con.commit()
                    self.reply(200,{"ok":True})
                    return
            match = re.fullmatch(r"/api/admin/messages/([a-f0-9]+)",path)
            if match and self.command == 'DELETE':
                self.begin_write(con,user,role)
                changed = con.execute("UPDATE messages SET deleted=1,text='',image=NULL WHERE id=? AND deleted=0", (match[1],)).rowcount
                if changed:
                    self.audit(con,'delete-message',match[1])
                elif not con.execute('SELECT 1 FROM messages WHERE id=?',(match[1],)).fetchone():
                    raise ApiError(404,'Xabar topilmadi')
                con.commit()
                self.reply(200,{"ok":True})
                return
            raise ApiError(404,"Topilmadi")
    def edit_profile(self,con,operator,uid,data):
        if set(data) != {'before','after'}:
            raise ValueError('Profil maydonlari noto‘g‘ri')
        before,after = data['before'],data['after']
        if (not isinstance(before,dict) or not isinstance(after,dict) or not before
                or before.keys()!=after.keys() or before.keys()-{'first','last','photo'}):
            raise ValueError('Profil maydonlari noto‘g‘ri')
        changes = {key:photo(value) if key=='photo' else string(value) for key,value in after.items()}
        self.begin_write(con,operator,'admin')
        row = con.execute('SELECT account FROM users WHERE id=?',(uid,)).fetchone()
        if not row:
            raise ApiError(404,'Mijoz topilmadi')
        account = json.loads(row[0])
        profile = account['profile']
        current = {key:profile.get(key,None if key=='photo' else '') for key in changes}
        if current != changes:
            if current != before:
                raise ApiError(409,'Profil o‘zgargan. Yangilab, qayta urinib ko‘ring.')
            profile.update(changes)
            if not profile.get('first') or not profile.get('last'):
                raise ValueError('Ism va familiya majburiy')
            con.execute('UPDATE users SET account=? WHERE id=?',(json.dumps(account),uid))
            con.execute('INSERT INTO audit(actor,action,target,time) VALUES(?,?,?,?)',
                        (operator,'update-user',uid,now()))
        con.commit()
        self.reply(200,{'ok':True})

    def sitter_messages(self,con,sitter):
        """Threads of the sitter's own listings, seen from the sitter's side."""
        rows = con.execute('SELECT * FROM messages WHERE substr(sitter,1,?)=? ORDER BY time,rowid',
                           (len(sitter)+1,sitter+'.')).fetchall()
        customers = {}
        for uid in {r['user_id'] for r in rows}:
            found = con.execute('SELECT account,blocked FROM users WHERE id=?',(uid,)).fetchone()
            account = json.loads(found['account']) if found else {}
            customers[uid] = {'name':marketplace.person(account) or 'Mijoz',
                              'photo':(account.get('profile') or {}).get('photo'),
                              'blocked':bool(found and found['blocked'])}
        return {'customers':customers,'messages':[
            {'id':r['id'],'customer':r['user_id'],'sitter':r['sitter'],'booking':r['booking'],'mine':not r['mine'],
             'text':'Xabar o‘chirildi' if r['deleted'] else r['text'],
             'image':None if r['deleted'] else r['image'],'time':r['time']} for r in rows]}

    def sitter_reply(self,con,sitter,data):
        booking = data.get('booking')
        if booking is None:
            # Earlier app builds name the customer and the listing.
            listing = marketplace.parse_id(data.get('sitter'))
            customer = data.get('customer')
            if not listing or listing[0]!=sitter or not isinstance(customer,str) or not re.fullmatch(r'[a-f0-9]{1,64}',customer):
                raise ValueError('Suhbat topilmadi')
        text = string(data.get('text',''),4000)
        image = photo(data.get('image'))
        if not text and not image: raise ValueError('Xabar yoki rasm kiriting')
        # Customer and sitter retries share one unique column; keep their IDs apart.
        request_id = 's:'+string(data.get('requestId',secrets.token_hex(16)),90)
        self.begin_write(con,sitter,'client')
        if booking is None:
            thread = data['sitter']
            booking = marketplace.require_chat(con,customer,thread)
        else:
            booking, customer, thread = marketplace.chat_of(con,booking,sitter,True)
        recipient = con.execute('SELECT blocked FROM users WHERE id=?',(customer,)).fetchone()
        if not recipient: raise ApiError(404,'Mijoz topilmadi')
        if recipient['blocked']: raise ApiError(409,'Hisob bloklangan')
        existing = con.execute('SELECT * FROM messages WHERE user_id=? AND request_id=?',(customer,request_id)).fetchone()
        if existing:
            if existing['sitter']!=thread or existing['text']!=text or existing['image']!=image:
                raise ApiError(409,'So‘rov identifikatori takrorlangan')
        else:
            con.execute('INSERT INTO messages(id,user_id,sitter,mine,text,image,time,request_id,booking) VALUES(?,?,?,?,?,?,?,?,?)',
                        (secrets.token_hex(16),customer,thread,0,text,image,now(),request_id,booking))
        result = self.sitter_messages(con,sitter)
        con.commit()
        self.reply(200,result)

    def save_message(self,con,user,mine,data):
        sitter, booking = data.get('sitter'), data.get('booking') if mine else None
        if booking is None and sitter not in sitter_names(): raise ValueError('Enaga topilmadi')
        listing = marketplace.parse_id(sitter)
        if listing and not mine: raise ApiError(403,'Haqiqiy enaga nomidan yozib bo‘lmaydi')
        if listing and listing[0]==user: raise ValueError('O‘zingizga yozib bo‘lmaydi')
        text = string(data.get('text',''),4000)
        image = photo(data.get('image'))
        if not text and not image: raise ValueError('Xabar yoki rasm kiriting')
        request_id = string(data.get('requestId',secrets.token_hex(16)),100)
        con.execute('BEGIN IMMEDIATE')
        sender = self.auth(con,'client' if mine else 'admin')
        if mine and sender!=user:
            raise ApiError(401,'Qayta kiring')
        if booking is not None: booking, _, sitter = marketplace.chat_of(con,booking,user,False)
        elif listing: booking = marketplace.require_chat(con,user,sitter)
        if not mine:
            recipient = con.execute('SELECT blocked FROM users WHERE id=?',(user,)).fetchone()
            if not recipient: raise ApiError(404,'Mijoz topilmadi')
            if recipient['blocked']: raise ApiError(409,'Hisob bloklangan')
        existing = con.execute('SELECT * FROM messages WHERE user_id=? AND request_id=?',(user,request_id)).fetchone()
        if existing:
            if (bool(existing['mine']) != mine or existing['sitter'] != sitter
                    or existing['text'] != text or existing['image'] != image):
                raise ApiError(409,'So‘rov identifikatori takrorlangan')
        else:
            con.execute('INSERT INTO messages(id,user_id,sitter,mine,text,image,time,request_id,booking) VALUES(?,?,?,?,?,?,?,?,?)',
                        (secrets.token_hex(16),user,sitter,int(mine),text,image,now(),request_id,booking))
            if not mine: self.audit(con,'reply',user)
        result = self.messages(con,user)
        con.commit()
        self.reply(200,{'messages':result})
    def dispatch_response(self):
        try:
            self.handle_request()
            return 'rejected' if self._response_code>=400 else 'ok'
        except (BrokenPipeError,ConnectionResetError):
            raise
        except service_area.OutsideArea as e:
            status,message,outcome = 400,str(e),'invalid_input'
        except service_area.AreaUnavailable as e:
            status,message,outcome = 503,str(e),'rejected'
        except MediaBusy as e:
            status,message,outcome = 503,str(e),'media_busy'
        except (ApiError,request_json.BodyError,Rejected) as e:
            status,message,outcome = e.status,e.message,'rejected'
        except (ValueError,KeyError,TypeError):
            status,message,outcome = 400,'Ma’lumotlarni tekshiring','invalid_input'
        except sqlite3.OperationalError as e:
            if (getattr(e,'sqlite_errorcode',0) & 255) in (sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED):
                status,message,outcome = 503,'Xizmat vaqtincha band. Biroz kutib qayta urining.','database_busy'
            else:
                status,message,outcome = 500,'Server xatosi','server_error'
        except Exception:
            status,message,outcome = 500,'Server xatosi','server_error'
        self.reply(status,{'error':message})
        return outcome

    def dispatch(self):
        started = time.monotonic()
        self._in_dispatch = True
        self._response_code = 0
        outcome = 'server_error'
        try:
            outcome = self.dispatch_response()
        except (BrokenPipeError,ConnectionResetError):
            outcome = 'disconnected'
        finally:
            self._in_dispatch = False
            print(access_record(self.command,self.path,self._response_code,
                                elapsed_seconds=time.monotonic()-started,outcome=outcome),flush=True)
    do_GET = do_POST = do_PUT = do_DELETE = dispatch

if __name__ == '__main__':
    setup()
    print(f'Momiq API: http://{HOST}:{PORT}/api/health')
    print(f'Admin: http://{HOST}:{PORT}/admin/ | credentials: {DATA / "admin-login.txt"}')
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
