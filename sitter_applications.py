"""Server-owned sitter approval, bound to the exact profile reviewed by an admin."""
import hashlib
import json
from datetime import datetime, timezone


def fingerprint(account):
    sitter = account.get('sitterProfile')
    fields = None if sitter is None else {key: sitter.get(key) for key in
                                          ('years', 'about', 'housing', 'homePhotos')}
    return hashlib.sha256(json.dumps({'profile': account.get('profile'), 'sitter': fields},
                                     sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def state(con, uid, account=None):
    if account is None:
        row = con.execute('SELECT account FROM users WHERE id=?', (uid,)).fetchone()
        if not row:
            from catalog import CatalogError
            raise CatalogError(404, 'Enaga topilmadi')
        account = json.loads(row[0])
    row = con.execute('SELECT * FROM sitter_applications WHERE user_id=?', (uid,)).fetchone()
    return describe(account, row)


def describe(account, row):
    digest = fingerprint(account)
    status = 'pending' if account.get('sitterProfile') is not None else 'draft'
    reason = ''
    if row and row['profile_hash'] == digest and status != 'draft':
        status, reason = row['status'], row['reason']
    return {'status': status, 'reason': reason, 'revision': row['revision'] if row else 0,
            'profileHash': digest, 'identityVerified': False}


def sync(con, uid, before, after):
    if fingerprint(before) == fingerprint(after):
        return
    if after.get('sitterProfile') is None and before.get('sitterProfile') is None:
        return
    status = 'pending' if after.get('sitterProfile') is not None else 'draft'
    con.execute("""INSERT INTO sitter_applications(user_id,status,profile_hash,revision,reason,updated)
        VALUES(?,?,?,1,'',?) ON CONFLICT(user_id) DO UPDATE SET status=excluded.status,
        profile_hash=excluded.profile_hash,revision=revision+1,reason='',updated=excluded.updated""",
        (uid, status, fingerprint(after), datetime.now(timezone.utc).isoformat()))


def require_approved(con, uid, account=None):
    if state(con, uid, account)['status'] != 'approved':
        from catalog import CatalogError
        raise CatalogError(403, 'E’lon yaratish uchun enaga arizasini admin tasdiqlashi kerak.')


def decide(con, uid, data, actor, *, resubmit=False):
    from catalog import CatalogError, completeness
    allowed = {'revision', 'profileHash'} if resubmit else {'revision', 'profileHash', 'decision', 'reason'}
    if set(data) != allowed or type(data.get('revision')) is not int or data['revision'] < 0:
        raise ValueError('Ariza maydonlari noto‘g‘ri')
    if not resubmit and (data['decision'] not in ('approve', 'reject') or
                        not isinstance(data['reason'], str) or not 1 <= len(data['reason'].strip()) <= 1000):
        raise ValueError('Qaror va sabab majburiy')
    con.execute('BEGIN IMMEDIATE')
    row = con.execute('SELECT account,blocked FROM users WHERE id=?', (uid,)).fetchone()
    if not row:
        raise CatalogError(404, 'Enaga topilmadi')
    account = json.loads(row['account'])
    current = state(con, uid, account)
    if current['revision'] != data['revision'] or current['profileHash'] != data['profileHash']:
        raise CatalogError(409, 'Ariza o‘zgargan. Yangi ma’lumotlarni ko‘rib, qayta urinib ko‘ring.')
    if row['blocked'] or current['status'] == 'draft':
        raise CatalogError(409, 'Avval enaga profilini to‘ldiring; hisob bloklanmagan bo‘lishi kerak.')
    if resubmit:
        if current['status'] != 'rejected':
            raise CatalogError(409, 'Faqat rad etilgan arizani qayta yuborish mumkin.')
        status, reason = 'pending', ''
    else:
        status = {'approve': 'approved', 'reject': 'rejected'}[data['decision']]
        reason = data['reason'].strip()
        if status == 'approved':
            missing = completeness(account, {'type': 'homeVisit'})
            if missing:
                raise CatalogError(409, 'Profilni to‘ldiring: ' + ', '.join(missing))
    stamp = datetime.now(timezone.utc).isoformat()
    con.execute("""INSERT INTO sitter_applications(user_id,status,profile_hash,revision,reason,updated)
        VALUES(?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET status=excluded.status,
        profile_hash=excluded.profile_hash,revision=excluded.revision,reason=excluded.reason,updated=excluded.updated""",
        (uid, status, current['profileHash'], current['revision'] + 1, reason, stamp))
    con.execute('INSERT INTO audit(actor,action,target,time) VALUES(?,?,?,?)',
                (actor, 'sitter-application-' + ('resubmit' if resubmit else data['decision']),
                 json.dumps({'userId': uid, 'before': current['status'], 'after': status,
                             'profileHash': current['profileHash'], 'revision': current['revision'] + 1,
                             'reason': reason}), stamp))
    result = state(con, uid, account)
    con.commit()
    return result
