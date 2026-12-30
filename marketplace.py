"""Catalog, bookings and reviews built from real sitter accounts.

A catalog entry is one published listing: `<sitter user id>.<service type>`.
Bookings are requests without payment:
pending -> accepted (the sitter agreed) -> active (the sitter took the pet, with
photos) -> completed (the pet was handed back, with photos), or cancelled.
Each booking has its own chat, open while it is accepted or active.
"""
import json
import math
import re
import secrets
from datetime import date, datetime, timedelta, timezone

SERVICES = ('boarding', 'homeVisit', 'personal')
PET_NAMES = {'dog': 'It', 'cat': 'Mushuk'}
OPEN = ('pending', 'accepted', 'active')
CHAT_OPEN = ('accepted', 'active')
# Orders that hold a place at the sitter's: agreed ones, also before they start.
# A request still waiting for an answer holds nothing.
HELD = ('accepted', 'active')
EXPIRED = 'Enaga so‘rovga o‘z vaqtida javob bermadi'
FULL = 'Enaga bu sanalarda band bo‘ldi'
# Orders are taken for the coming month only.
AHEAD = 30
MAX_STEP_PHOTOS = 5
MAX_PETS = 3
_ID = re.compile(r'([a-f0-9]{1,64})\.(boarding|homeVisit|personal)')


class Rejected(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


def now():
    return datetime.now(timezone.utc).isoformat()


def today():
    # Bookings use the Tashkent calendar (UTC+5, no daylight saving).
    return (datetime.now(timezone.utc) + timedelta(hours=5)).date()


def setup(con):
    con.executescript("""
    CREATE TABLE IF NOT EXISTS bookings(id TEXT PRIMARY KEY,
      customer_id TEXT NOT NULL REFERENCES users(id), sitter_id TEXT NOT NULL REFERENCES users(id),
      service TEXT NOT NULL, start TEXT NOT NULL, finish TEXT NOT NULL, pets INTEGER NOT NULL,
      status TEXT NOT NULL, data TEXT NOT NULL, request_id TEXT, created TEXT NOT NULL, updated TEXT NOT NULL,
      UNIQUE(customer_id,request_id));
    CREATE INDEX IF NOT EXISTS bookings_customer ON bookings(customer_id,created);
    CREATE INDEX IF NOT EXISTS bookings_sitter ON bookings(sitter_id,created);
    """)
    # 'active' used to mean "the sitter agreed"; it now means the pet is in care.
    for row in con.execute("SELECT id,data FROM bookings WHERE status='active'").fetchall():
        if 'received' not in json.loads(row[1]):
            con.execute("UPDATE bookings SET status='accepted' WHERE id=?", (row[0],))
    if 'booking' not in [r[1] for r in con.execute('PRAGMA table_info(messages)')]:
        con.execute('ALTER TABLE messages ADD COLUMN booking TEXT')
    con.execute('CREATE INDEX IF NOT EXISTS messages_booking ON messages(booking,time)')
    con.execute('CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    # Days a sitter takes off: no order may run through them.
    con.execute('CREATE TABLE IF NOT EXISTS days_off(sitter_id TEXT NOT NULL, day TEXT NOT NULL, PRIMARY KEY(sitter_id,day))')
    # Chats were kept per customer and listing; they belong to that pair's latest order.
    for customer, listing in con.execute('SELECT DISTINCT user_id,sitter FROM messages WHERE booking IS NULL').fetchall():
        target = parse_id(listing)
        found = target and con.execute(
            "SELECT id FROM bookings WHERE customer_id=? AND sitter_id=? AND service=? ORDER BY (status='pending'),created DESC LIMIT 1",
            (customer, *target)).fetchone()
        if found:
            con.execute('UPDATE messages SET booking=? WHERE booking IS NULL AND user_id=? AND sitter=?', (found[0], customer, listing))


def listing_id(owner, service):
    return owner + '.' + service


def parse_id(value):
    match = _ID.fullmatch(value) if isinstance(value, str) else None
    return match.groups() if match else None


def person(account):
    profile = account.get('profile') or {}
    return ' '.join(v for v in (profile.get('first', ''), profile.get('last', '')) if v).strip()


def listings(con, owner=None, active_only=True):
    """Yield (owner, listing, housing, account) for sitters who are not blocked."""
    query = 'SELECT l.user_id,l.data,u.account FROM listings l JOIN users u ON u.id=l.user_id WHERE u.blocked=0'
    rows = con.execute(query + (' AND l.user_id=?' if owner else '') + ' ORDER BY l.user_id', (owner,) if owner else ())
    for user_id, raw, raw_account in rows.fetchall():
        try:
            document, account = json.loads(raw), json.loads(raw_account)
        except (TypeError, ValueError):
            continue
        if not isinstance(account.get('sitterProfile'), dict) or not isinstance(document, dict):
            continue
        for item in document.get('listings') or []:
            if isinstance(item, dict) and item.get('type') in SERVICES and (item.get('active') or not active_only):
                yield user_id, item, document.get('housing', 'apartment'), account


def names(con, active_only=True):
    return {listing_id(owner, item['type']): person(account) or 'Enaga'
            for owner, item, _, account in listings(con, active_only=active_only)}


def capacity(item):
    if item['type'] == 'boarding':
        return item.get('capacity') or 1
    return MAX_PETS if item['type'] == 'homeVisit' else 1


def _ratings(con, owner=None):
    result = {}
    query = "SELECT sitter_id,data FROM bookings WHERE status='completed'"
    for sitter, raw in con.execute(query + (' AND sitter_id=?' if owner else ''), (owner,) if owner else ()):
        data = json.loads(raw)
        review = data.get('review')
        if isinstance(review, dict) and type(review.get('stars')) is int:
            result.setdefault(sitter, []).append({
                'stars': review['stars'], 'text': review.get('text', ''), 'date': review.get('date'),
                'author': (data.get('customer') or {}).get('first', ''), 'service': data.get('service')})
    return result


def _held(con, where='', args=()):
    """Orders holding a place from today on, as (id, sitter, service, start, finish, pets).

    A pet not handed back on its last day is still at the sitter's, so that
    order keeps its place until today.
    """
    day = today().isoformat()
    rows = con.execute("SELECT id,sitter_id,service,start,finish,pets,status FROM bookings "
                       "WHERE status IN ('accepted','active') AND (finish>=? OR status='active')" + where, (day, *args))
    return [(r[0], r[1], r[2], r[3], max(r[4], day) if r[6] == 'active' else r[4], r[5]) for r in rows]


def _busy(con):
    result = {}
    for _, sitter, service, start, finish, pets in _held(con):
        result.setdefault((sitter, service), []).append({'from': start, 'to': finish, 'pets': pets})
    return result


def expire(con):
    """Cancel requests the sitter left unanswered past their first day."""
    for row in con.execute("SELECT id,data FROM bookings WHERE status='pending' AND start<?", (today().isoformat(),)).fetchall():
        record = json.loads(row[1])
        record['cancelReason'], record['cancelledBy'] = EXPIRED, 'expired'
        con.execute("UPDATE bookings SET status='cancelled',data=?,updated=? WHERE id=?", (json.dumps(record), now(), row[0]))


def distance_km(origin, location):
    if origin is None or not isinstance(location, dict):
        return None
    lat1, lon1, lat2, lon2 = map(math.radians, (origin[0], origin[1], location['lat'], location['lon']))
    a = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return round(12742 * math.asin(min(1, math.sqrt(a))), 1)


def _near(location):
    try:
        return {'lat': round(location['lat'], 2), 'lon': round(location['lon'], 2)}
    except (KeyError, TypeError):
        return None


def catalog(con, origin=None, only=None):
    """Public catalog. `only` returns one entry with the whole gallery and its reviews."""
    wanted = parse_id(only) if only else None
    if only and not wanted:
        return []
    reviews, busy, result, closed = _ratings(con, wanted[0] if wanted else None), _busy(con), [], {}
    for owner, item, housing, account in listings(con, wanted[0] if wanted else None):
        if wanted and item['type'] != wanted[1]:
            continue
        sitter, profile = account['sitterProfile'], account.get('profile') or {}
        photos = [p for p in sitter.get('homePhotos') or [] if isinstance(p, str)]
        received = reviews.get(owner, [])
        pets = [PET_NAMES[p] for p in item.get('pets') or [] if p in PET_NAMES]
        entry = {
            'id': listing_id(owner, item['type']), 'sitterId': owner, 'name': person(account) or 'Enaga',
            'photo': profile.get('photo'), 'years': sitter.get('years'), 'about': sitter.get('about') or '',
            'housing': housing, 'service': SERVICES.index(item['type']), 'price': item.get('price'),
            # A sitter visiting the client's home also accepts other animals, as the app offers.
            'pets': pets + (['Boshqa'] if item['type'] == 'homeVisit' else []),
            'capacity': capacity(item), 'occupied': 0, 'busy': busy.get((owner, item['type']), []),
            'closed': closed.setdefault(owner, days_off(con, owner)) if owner not in closed else closed[owner],
            # A visiting sitter's own address stays private: the app gets a point
            # rounded to about a kilometre, enough to tell how near the sitter is.
            'location': None if item['type'] == 'homeVisit' else item.get('location'),
            'near': _near(item.get('location')),
            'distance': distance_km(origin, item.get('location')),
            'rating': round(sum(r['stars'] for r in received)/len(received), 1) if received else None,
            'reviews': len(received), 'homePhotoCount': len(photos),
            'homePhotos': photos if wanted else photos[:1],
        }
        if wanted:
            entry['reviewList'] = sorted(received, key=lambda r: r.get('date') or '', reverse=True)[:100]
        result.append(entry)
    if origin is not None:
        result.sort(key=lambda e: (e['distance'] is None, e['distance'] or 0))
    return result


def _day(value, label):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value[:10]):
        raise Rejected(400, label + ' noto‘g‘ri')
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        raise Rejected(400, label + ' noto‘g‘ri') from None


def days_off(con, sitter):
    """The days from today on that the sitter has closed."""
    return [r[0] for r in con.execute('SELECT day FROM days_off WHERE sitter_id=? AND day>=? ORDER BY day',
                                      (sitter, today().isoformat()))]


def set_days_off(con, sitter, data):
    """Replace the sitter's days off. A day with an agreed order cannot be closed;
    requests that now run into a closed day are declined."""
    days = data.get('days')
    if not isinstance(days, list) or len(days) > 400:
        raise Rejected(400, 'Kunlar noto‘g‘ri')
    first = today()
    chosen = sorted({_day(d, 'Kun').isoformat() for d in days})
    chosen = [d for d in chosen if first.isoformat() <= d <= (first + timedelta(days=366)).isoformat()]
    for _, _, _, start, finish, _ in _held(con, ' AND sitter_id=?', (sitter,)):
        taken = next((d for d in chosen if start <= d <= finish), None)
        if taken:
            raise Rejected(409, f'{taken[8:]}.{taken[5:7]} kuni buyurtmangiz bor, uni yopib bo‘lmaydi')
    con.execute('DELETE FROM days_off WHERE sitter_id=?', (sitter,))
    con.executemany('INSERT INTO days_off VALUES(?,?)', [(sitter, d) for d in chosen])
    _decline_unfit(con, sitter)
    return chosen


def _closed(con, owner, start, finish):
    return con.execute('SELECT 1 FROM days_off WHERE sitter_id=? AND day BETWEEN ? AND ? LIMIT 1',
                       (owner, start.isoformat(), finish.isoformat())).fetchone() is not None


def _items(con, sitter):
    return {item['type']: item for _, item, _, _ in listings(con, sitter, active_only=False)}


def _decline_unfit(con, sitter):
    """Decline the requests that can no longer be accepted, so their customers
    do not wait for nothing."""
    items = _items(con, sitter)
    for row in con.execute("SELECT * FROM bookings WHERE sitter_id=? AND status='pending'", (sitter,)).fetchall():
        item = items.get(row['service'])
        if item and _free(con, sitter, item, date.fromisoformat(row['start']), date.fromisoformat(row['finish']), row['pets']):
            continue
        record = json.loads(row['data'])
        record['cancelReason'], record['cancelledBy'] = FULL, 'full'
        con.execute("UPDATE bookings SET status='cancelled',data=?,updated=? WHERE id=?", (json.dumps(record), now(), row['id']))


def _outlook(con, sitter, rows):
    """For each request: whether it still fits, and how many other requests it
    competes with for the same place (only one of such a pair can be accepted)."""
    items, pending, result = _items(con, sitter), [r for r in rows if r['status'] == 'pending'], {}
    for row in pending:
        item = items.get(row['service'])
        start, finish = date.fromisoformat(row['start']), date.fromisoformat(row['finish'])
        rivals = 0
        for other in pending:
            if other['id'] == row['id'] or other['service'] != row['service']:
                continue
            first, last = max(row['start'], other['start']), min(row['finish'], other['finish'])
            if first > last:
                continue
            if not item or item['type'] != 'boarding' or not _free(
                    con, sitter, item, date.fromisoformat(first), date.fromisoformat(last), row['pets'] + other['pets']):
                rivals += 1
        result[row['id']] = (bool(item) and _free(con, sitter, item, start, finish, row['pets']), rivals)
    return result


def _free(con, owner, item, start, finish, pets, skip=None):
    if _closed(con, owner, start, finish):
        return False
    limit = capacity(item)
    rows = [(r[3], r[4], r[5]) for r in _held(con, ' AND sitter_id=? AND service=?', (owner, item['type']))
            if r[0] != skip and r[4] >= start.isoformat() and r[3] <= finish.isoformat()]
    if item['type'] != 'boarding':
        # One client at a time for visits and personal care.
        return not rows and pets <= limit
    day = start
    while day <= finish:
        text = day.isoformat()
        if sum(r[2] for r in rows if r[0] <= text <= r[1]) + pets > limit:
            return False
        day += timedelta(days=1)
    return True


def _text(value, limit, label):
    if not isinstance(value, str) or len(value) > limit:
        raise Rejected(400, label + ' noto‘g‘ri')
    return value.strip()


def create(con, customer, data, photo, require_area):
    """Insert a pending booking inside the caller's write transaction and return its row id."""
    target = parse_id(data.get('sitter'))
    if not target:
        raise Rejected(400, 'Enaga topilmadi')
    owner, service = target
    if owner == customer:
        raise Rejected(400, 'O‘z e’loningizga buyurtma bera olmaysiz')
    request_id = _text(data.get('requestId', secrets.token_hex(16)), 100, 'So‘rov')
    existing = con.execute('SELECT id FROM bookings WHERE customer_id=? AND request_id=?', (customer, request_id)).fetchone()
    if existing:
        return existing[0]
    found = [(item, housing, account) for _, item, housing, account in listings(con, owner) if item['type'] == service]
    if not found:
        raise Rejected(409, 'Enaga e’loni hozir faol emas')
    item, _, sitter_account = found[0]
    row = con.execute('SELECT phone,account FROM users WHERE id=?', (customer,)).fetchone()
    account = json.loads(row['account'])
    ids = data.get('petIds')
    if not isinstance(ids, list) or not 1 <= len(ids) <= MAX_PETS or len(set(map(str, ids))) != len(ids):
        raise Rejected(400, 'Hayvonni tanlang')
    owned = {p.get('id'): p for p in account.get('pets', []) if isinstance(p, dict)}
    if any(i not in owned for i in ids):
        raise Rejected(400, 'Hayvon topilmadi. Profilingizdagi hayvonni tanlang.')
    pets = [owned[i] for i in ids]
    allowed = {PET_NAMES[p] for p in item.get('pets') or [] if p in PET_NAMES}
    if service != 'homeVisit' and any(p.get('type') not in allowed for p in pets):
        raise Rejected(400, 'Enaga bu turdagi hayvonni qabul qilmaydi')
    start, finish = _day(data.get('from'), 'Boshlanish sanasi'), _day(data.get('to'), 'Tugash sanasi')
    if start < today() or finish < start:
        raise Rejected(400, 'Sanalarni tekshiring')
    if finish > today() + timedelta(days=AHEAD):
        raise Rejected(400, f'Buyurtmani {AHEAD} kun ichidagi sanalarga berish mumkin')
    if not _free(con, owner, item, start, finish, len(pets)):
        raise Rejected(409, 'Bu sanalarda enaga band. Boshqa sanani tanlang.')
    # A visiting sitter comes to the client; a personal sitter does either, as
    # the client chooses (an app that does not ask means the sitter's home).
    place = data.get('place', 'sitter') if service == 'personal' else 'customer' if service == 'homeVisit' else 'sitter'
    if place not in ('customer', 'sitter'):
        raise Rejected(400, 'Parvarish joyini tanlang')
    if place == 'customer':
        address = data.get('address')
        if not isinstance(address, dict):
            raise Rejected(400, 'Manzilni tanlang')
        lat, lon = address.get('lat', address.get('latitude')), address.get('lon', address.get('longitude'))
        if type(lat) not in (int, float) or type(lon) not in (int, float) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise Rejected(400, 'Manzilni tanlang')
        address = {'address': _text(address.get('address'), 1000, 'Manzil'), 'lat': lat, 'lon': lon}
        if not address['address']:
            raise Rejected(400, 'Manzilni tanlang')
        require_area(address)
    else:
        address = item.get('location')
    passports = data.get('petPassports', {})
    care = data.get('petInstructions', {})
    if not isinstance(passports, dict) or not isinstance(care, dict) or set(passports) - set(ids) or set(care) - set(ids):
        raise Rejected(400, 'Hayvon ma’lumotlari noto‘g‘ri')
    if any(not isinstance(v, dict) for v in care.values()) or len(json.dumps(care)) > 8000:
        raise Rejected(400, 'Parvarish ko‘rsatmalari noto‘g‘ri')
    profile = account.get('profile') or {}
    record = {
        'sitter': listing_id(owner, service), 'sitterName': person(sitter_account) or 'Enaga',
        'service': SERVICES.index(service), 'price': item['price'], 'pets': pets, 'pet': pets[0],
        'from': start.isoformat(), 'to': finish.isoformat(), 'address': address, 'place': place,
        'petPassports': {key: photo(value) for key, value in passports.items()},
        'petInstructions': care, 'instructions': {},
        'customer': {'first': profile.get('first', ''), 'last': profile.get('last', ''), 'phone': row['phone']},
    }
    booking = 'B' + secrets.token_hex(6).upper()
    stamp = now()
    con.execute('INSERT INTO bookings VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                (booking, customer, owner, service, record['from'], record['to'], len(pets), 'pending',
                 json.dumps(record), request_id, stamp, stamp))
    return booking


def view(row, for_sitter=False, photos=None, full=False, phones=None, homes=None, outlook=None):
    data = json.loads(row['data'])
    if not full:
        # Lists stay light: the photos of both steps come with the single order.
        for step in ('received', 'returned'):
            if isinstance(data.get(step), dict):
                data[step] = {'time': data[step].get('time'), 'count': len(data[step].get('photos') or [])}
    result = {**data, 'id': row['id'], 'status': row['status'], 'created': row['created'], 'updated': row['updated']}
    # The two sides have each other's number only while the order is agreed
    # and under way: not before the sitter accepts, not after it ends.
    reachable = row['status'] in HELD
    # Orders from before the choice existed: visits are at the client's.
    result['place'] = data.get('place') or ('customer' if row['service'] == 'homeVisit' else 'sitter')
    if for_sitter:
        # How far the client's home is from the sitter's own, to decide on the trip.
        home = (homes or {}).get(row['service'])
        if result['place'] == 'customer' and home and isinstance(data.get('address'), dict):
            try:
                result['distance'] = distance_km((home['lat'], home['lon']), data['address'])
            except (KeyError, TypeError, ValueError):
                pass
        if row['id'] in (outlook or {}):
            result['fits'], result['rivals'] = outlook[row['id']]
        result['customerId'] = row['customer_id']
        result['customer'] = {**(data.get('customer') or {}), 'photo': (photos or {}).get(row['customer_id'])}
        if not reachable:
            result['customer'].pop('phone', None)
    else:
        # The customer's own phone is not echoed back with each order.
        result.pop('customer', None)
        if reachable and phones and phones.get(row['sitter_id']):
            result['sitterPhone'] = phones[row['sitter_id']]
    return result


def _homes(con, sitter):
    """The sitter's own place per service, as set in the listings."""
    return {item['type']: item.get('location') for _, item, _, _ in listings(con, sitter, active_only=False)}


def _phones(con, rows):
    """The phone numbers of the sitters of these orders that are under way."""
    ids = {r['sitter_id'] for r in rows if r['status'] in HELD}
    return {i: found['phone'] for i in ids
            if (found := con.execute('SELECT phone FROM users WHERE id=?', (i,)).fetchone())}


def for_customer(con, customer):
    expire(con)
    rows = con.execute('SELECT * FROM bookings WHERE customer_id=? ORDER BY created DESC', (customer,)).fetchall()
    phones = _phones(con, rows)
    return [view(r, phones=phones) for r in rows]


def one(con, booking, user, for_sitter):
    """One order with the photos of its steps, for its customer or its sitter."""
    row = con.execute(f"SELECT * FROM bookings WHERE id=? AND {'sitter_id' if for_sitter else 'customer_id'}=?",
                      (booking, user)).fetchone()
    if not row:
        raise Rejected(404, 'Buyurtma topilmadi')
    return view(row, for_sitter, _photos(con, [row]) if for_sitter else None, full=True,
                phones=None if for_sitter else _phones(con, [row]),
                homes=_homes(con, user) if for_sitter else None,
                outlook=_outlook(con, user, con.execute("SELECT * FROM bookings WHERE sitter_id=? AND status='pending'", (user,)).fetchall())
                if for_sitter and row['status'] == 'pending' else None)


def _photos(con, rows):
    photos = {}
    for customer in {r['customer_id'] for r in rows}:
        found = con.execute('SELECT account FROM users WHERE id=?', (customer,)).fetchone()
        photos[customer] = (json.loads(found[0]).get('profile') or {}).get('photo') if found else None
    return photos


def for_sitter(con, sitter):
    expire(con)
    rows = con.execute('SELECT * FROM bookings WHERE sitter_id=? ORDER BY created DESC', (sitter,)).fetchall()
    homes = _homes(con, sitter)
    outlook = _outlook(con, sitter, rows)
    return [view(r, True, _photos(con, rows), homes=homes, outlook=outlook) for r in rows]


def stamps(con, user):
    """Short fingerprints of a user's orders and chats, for both roles.

    Apps poll this instead of the lists, which carry photos, and reload a list
    only when its fingerprint changes.
    """
    def one(query, *args):
        return ':'.join(str(v or 0) for v in con.execute(query, args).fetchone())
    expire(con)
    mine = user + '.'
    return {
        'orders': one('SELECT COUNT(*),MAX(updated) FROM bookings WHERE customer_id=?', user),
        'chat': one('SELECT COUNT(*),MAX(time),SUM(deleted) FROM messages WHERE user_id=?', user),
        'sitterOrders': one('SELECT COUNT(*),MAX(updated) FROM bookings WHERE sitter_id=?', user),
        'sitterChat': one('SELECT COUNT(*),MAX(time),SUM(deleted) FROM messages WHERE substr(sitter,1,?)=?', len(mine), mine),
    }


CHAT_CLOSED = 'Chat enaga buyurtmani qabul qilgach ochiladi'
CHAT_ENDED = 'Buyurtma tugagan, bu chatga yozib bo‘lmaydi'


def chat_of(con, booking, user, for_sitter):
    """(booking id, customer id, listing id) of an order whose chat is open to this user.

    The chat opens when the sitter accepts the request and ends when the pet is
    handed back or the order is cancelled.
    """
    row = con.execute(f"SELECT * FROM bookings WHERE id=? AND {'sitter_id' if for_sitter else 'customer_id'}=?",
                      (booking if isinstance(booking, str) else '', user)).fetchone()
    if not row:
        raise Rejected(404, 'Buyurtma topilmadi')
    if row['status'] not in CHAT_OPEN:
        raise Rejected(403, CHAT_CLOSED if row['status'] == 'pending' else CHAT_ENDED)
    return row['id'], row['customer_id'], listing_id(row['sitter_id'], row['service'])


def require_chat(con, customer, listing):
    """The open order of this customer and listing, for apps that name the listing only."""
    owner, service = parse_id(listing)
    row = con.execute(f"SELECT id FROM bookings WHERE customer_id=? AND sitter_id=? AND service=? AND status IN ({','.join('?'*len(CHAT_OPEN))}) "
                      'ORDER BY created DESC LIMIT 1', (customer, owner, service, *CHAT_OPEN)).fetchone()
    if not row:
        raise Rejected(403, CHAT_CLOSED)
    return row[0]


def for_admin(con):
    """Every order for the operator, without photos so the list stays light."""
    expire(con)
    rows = con.execute('SELECT b.*,s.phone AS sitter_phone FROM bookings b JOIN users s ON s.id=b.sitter_id '
                       'ORDER BY b.created DESC LIMIT 2000').fetchall()
    result = []
    for row in rows:
        data = json.loads(row['data'])
        address = data.get('address')
        result.append({
            'id': row['id'], 'status': row['status'], 'created': row['created'], 'updated': row['updated'],
            'service': row['service'], 'price': data.get('price'), 'from': row['start'], 'to': row['finish'],
            'pets': [{'name': p.get('name', ''), 'type': p.get('otherType') or p.get('type', '')} for p in data.get('pets', [])],
            'address': address.get('address') if isinstance(address, dict) else None,
            'customerId': row['customer_id'], 'customer': data.get('customer') or {},
            'sitterId': row['sitter_id'], 'sitterName': data.get('sitterName', ''), 'sitterPhone': row['sitter_phone'],
            'cancelReason': data.get('cancelReason'), 'cancelledBy': data.get('cancelledBy'), 'review': data.get('review'),
            'accepted': data.get('accepted'), 'adminClosed': data.get('adminClosed'),
            'received': (data.get('received') or {}).get('time'), 'returned': (data.get('returned') or {}).get('time'),
        })
    return result


def admin_detail(con, booking):
    """Everything about one order for the operator: both steps' photos and the chat."""
    row = con.execute('SELECT b.*,s.phone AS sitter_phone,s.account AS sitter_account FROM bookings b '
                      'JOIN users s ON s.id=b.sitter_id WHERE b.id=?', (booking,)).fetchone()
    if not row:
        raise Rejected(404, 'Buyurtma topilmadi')
    data = json.loads(row['data'])
    sitter = json.loads(row['sitter_account']).get('profile') or {}
    return {
        **{k: v for k, v in data.items() if k != 'petPassports'},
        'id': row['id'], 'status': row['status'], 'created': row['created'], 'updated': row['updated'],
        'service': row['service'], 'customerId': row['customer_id'], 'sitterId': row['sitter_id'],
        'sitterPhone': row['sitter_phone'], 'sitterPhoto': sitter.get('photo'),
        'customer': {**(data.get('customer') or {}), 'photo': _photos(con, [row])[row['customer_id']]},
        'messages': [{'id': m['id'], 'fromCustomer': bool(m['mine']), 'deleted': bool(m['deleted']),
                      'text': '' if m['deleted'] else m['text'], 'image': None if m['deleted'] else m['image'], 'time': m['time']}
                     for m in con.execute('SELECT * FROM messages WHERE booking=? ORDER BY time,rowid', (booking,))],
    }


def _step(data, photo):
    photos = data.get('photos')
    if not isinstance(photos, list) or not 1 <= len(photos) <= MAX_STEP_PHOTOS:
        raise Rejected(400, 'Hayvonni rasmga oling')
    photos = [photo(p) for p in photos]
    if not all(photos):
        raise Rejected(400, 'Hayvonni rasmga oling')
    return {'time': now(), 'photos': photos}


SUPPORT_DEFAULT = 'Rakhmdjonov'


def support(con):
    """Telegram username the apps open for support; empty when the operator removed it."""
    row = con.execute("SELECT value FROM settings WHERE key='supportTelegram'").fetchone()
    return {'telegram': row[0] if row else SUPPORT_DEFAULT}


def set_support(con, value):
    if not isinstance(value, str):
        raise Rejected(400, 'Telegram username noto‘g‘ri')
    name = re.sub(r'^(https?://)?(t\.me/|telegram\.me/)?@?', '', value.strip())
    if name and not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,31}', name):
        raise Rejected(400, 'Telegram username noto‘g‘ri: 4–32 ta lotin harfi, raqam yoki _')
    con.execute("INSERT INTO settings VALUES('supportTelegram',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (name,))
    return {'telegram': name}


def close(con, booking, note):
    """The operator ends an order for the two parties, always with a note.

    A pet already in care makes it a completed order ended early; otherwise it
    is cancelled. Either way its chat closes.
    """
    row = con.execute('SELECT * FROM bookings WHERE id=?', (booking,)).fetchone()
    if not row:
        raise Rejected(404, 'Buyurtma topilmadi')
    if row['status'] not in OPEN:
        raise Rejected(409, 'Bu buyurtma allaqachon yopilgan')
    note = _text(note if isinstance(note, str) else None, 1000, 'Izoh')
    if not note:
        raise Rejected(400, 'Izoh yozing')
    record = json.loads(row['data'])
    record['adminClosed'] = {'time': now(), 'note': note, 'from': row['status']}
    if row['status'] == 'active':
        status = 'completed'
    else:
        status = 'cancelled'
        record['cancelReason'], record['cancelledBy'] = note, 'admin'
    con.execute('UPDATE bookings SET status=?,data=?,updated=? WHERE id=?', (status, json.dumps(record), now(), booking))


def change(con, booking, actor, action, data, photo=lambda value: value, sitter_side=None):
    """Apply one status change inside the caller's write transaction."""
    if sitter_side is None:
        sitter_side = action not in ('cancel', 'review')
    column = 'sitter_id' if sitter_side else 'customer_id'
    row = con.execute(f'SELECT * FROM bookings WHERE id=? AND {column}=?', (booking, actor)).fetchone()
    if not row:
        raise Rejected(404, 'Buyurtma topilmadi')
    record, status = json.loads(row['data']), row['status']
    if action == 'review':
        stars = data.get('stars')
        if status != 'completed':
            raise Rejected(409, 'Fikrni buyurtma tugagach qoldirish mumkin')
        if type(stars) is not int or not 1 <= stars <= 5:
            raise Rejected(400, 'Bahoni 1 dan 5 gacha tanlang')
        text = _text(data.get('text', ''), 2000, 'Fikr')
        # One review per order, for good; a repeated send of the same one is fine.
        given = record.get('review')
        if given and (given.get('stars'), given.get('text')) != (stars, text):
            raise Rejected(409, 'Bu buyurtmaga baho qo‘yilgan, uni o‘zgartirib bo‘lmaydi')
        record['review'] = given or {'stars': stars, 'text': text, 'date': now()}
    elif action in ('cancel', 'reject'):
        # Either party may cancel until the sitter has the pet; after that only
        # the operator can end the order. A reason is always required.
        if status not in ('pending', 'accepted'):
            raise Rejected(409, 'Hayvon enagada: buyurtmani yakunlash uchun supportga murojaat qiling'
                           if status == 'active' else 'Bu buyurtmani bekor qilib bo‘lmaydi')
        reason = _text(data.get('reason', ''), 1000, 'Sabab')
        if not reason:
            raise Rejected(400, 'Sababni yozing')
        record['cancelReason'] = reason
        record['cancelledBy'] = 'sitter' if sitter_side else 'customer'
        status = 'cancelled'
    elif action == 'accept':
        if status != 'pending':
            raise Rejected(409, 'Bu so‘rov allaqachon ko‘rib chiqilgan')
        # A request holds no place, so the place may have gone to another order.
        item = next((i for _, i, _, _ in listings(con, row['sitter_id'], active_only=False) if i['type'] == row['service']), None)
        if item and not _free(con, row['sitter_id'], item, date.fromisoformat(row['start']), date.fromisoformat(row['finish']),
                              row['pets'], skip=booking):
            raise Rejected(409, 'Bu sanalarda joyingiz to‘lgan. So‘rovni rad eting yoki avval boshqa buyurtmani yakunlang.')
        record['accepted'] = now()
        status = 'accepted'
    elif action == 'receive':
        if status != 'accepted':
            raise Rejected(409, 'Hayvonni faqat qabul qilingan buyurtmada qabul qilish mumkin')
        if row['start'] > today().isoformat():
            raise Rejected(409, 'Buyurtma hali boshlanmagan')
        record['received'] = _step(data, photo)
        status = 'active'
    elif action == 'handover':
        if status != 'active':
            raise Rejected(409, 'Avval hayvonni qabul qiling')
        # The pet goes back on the last day; ending earlier is the operator's call.
        if row['finish'] > today().isoformat():
            raise Rejected(409, 'Topshirish kuni hali kelmadi. Muddatidan oldin topshirish uchun supportga yozing.')
        record['returned'] = _step(data, photo)
        status = 'completed'
    else:
        raise Rejected(404, 'Topilmadi')
    con.execute('UPDATE bookings SET status=?,data=?,updated=? WHERE id=?', (status, json.dumps(record), now(), booking))
    if action == 'accept':
        # The place is taken: requests that no longer fit are declined at once.
        _decline_unfit(con, row['sitter_id'])


def reviews(con, sitter):
    return sorted(_ratings(con, sitter).get(sitter, []), key=lambda r: r.get('date') or '', reverse=True)
