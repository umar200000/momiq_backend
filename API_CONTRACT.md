# Current API contract

Admin write confirmations are checked before success notices or form reloads. Account PUT, legacy message DELETE and review moderation keep their explicit `{ok:true}` contract. Listing moderation, platform settings, top-up review/correction, chat moderation, dispute/incident decisions and assignment/escalation validate the response fields against the serialized request (identity/revision/decision/amount where returned). This does not add missing identity or request-ID fields to existing responses. A successful HTTP status with a missing or contradictory receipt is uncertain, not proof of failure; the operator keeps the draft/retry and can refresh the state. Assignment retry validates the original event while allowing a newer current assignment. `tool/check_admin_write_receipts.py` verifies all twelve routes using temporary-database HTTP tests and the actual admin validator.

The branch contains migrations through version 30. Migration 28 adds private video reporting. Migration 29 rejects replacement of an existing platform settings version on insert, preserving the QR and commission terms referenced by earlier transactions. Migration 30 adds immutable versions of administrator legal drafts and organization details. Check the deployed database separately with the readiness endpoint.

`GET/PUT /api/admin/legal-documents` and `GET /api/admin/legal-documents/history` are administrator-only. The initial draft is version 0. PUT requires the loaded integer `version`, exact `organization` and `documents` fields, and a reason. It atomically appends version+1 with an audit event; stale writes return 409. GET history is audited and paginated. These Uzbek templates remain drafts, are not publicly served, and are not a consent or publication workflow. Updating legal text does not change booking, finance, retention or scheduling code. Restoring a hidden review or approving a rejected/suspended listing requires the administrator role; hiding and initial listing moderation keep their existing role rules.

Client authentication accepts one Bearer credential. Administrator authentication accepts one `momiq_admin` cookie. Ambiguous credentials and raw bearer tokens return 401. Logout validates and revokes the same credential that authenticated the request.

A notification read acknowledgement contains `ok`, `noticeId`, the original `readAt` and the current `unreadCount`. Hosted mobile builds check the `notice-read-receipts-v1` capability and match the ID before navigating. Pages are strictly descending by notification ID and a later page starts below its requested cursor. Older local builds can still consume the original fields. New support tickets bind their confirmation to the submitted subject, topic, booking and reported content. Appeals additionally match the captured source revision.

Mobile notice actions belong to the current visible row and source route. An acknowledgement may update that row while another route is above it, but cannot open a dialog or destination over the newer route. A refreshed/removed row's retained callback cannot issue a read request. Returning to a confirmed read does not repeat its POST. Language and notification preference callbacks also bind their source store and session; a late settings save cannot apply a language after the session changes, and a late failure cannot show on another route.

JSON request bodies must use UTF-8 and contain Unicode scalar values. Unpaired surrogate escapes in a key or value return 400 before a mutation. Valid surrogate pairs and literal backslash text are preserved. If an older record already contains a lone surrogate, the JSON response renders U+FFFD at that position without rewriting the stored record.

Client and admin logout, client logout-all, role selection and pet archive accept up to 16 KiB of JSON each. A larger declared body receives 413 before the reader consumes any bytes. The existing size limits for profile and media requests still apply.

Account, client message history and operator identity reads check the session within their SQLite read transaction. Revocation committed before that snapshot returns 401. A profile save and a pet archive or archive retry capture the returned account revision before committing. A later edit appears on subsequent reads. A legacy operator reply checks that the recipient can receive messages after acquiring the writer lock. A blocked recipient receives no message and the operator gets 409.

The mobile pet archive/restore page treats an unconfirmed response as uncertain: it keeps the last confirmed pet state and disables further archive/restore actions until a current account refresh is applied. A lost response after a committed archive is recovered by reading the account, without automatically repeating the write. Skipped, superseded and failed refreshes do not count as recovery. Confirmation dialogs belong to their source page/store/session; late failures remain on that page, and raw exception payloads are not displayed. Role-switch failures also use localized public error text.

Mobile profile, pet and address drafts bind the store, API, session and edited record that opened the form. Replacing that source invalidates the old form instead of writing its controllers into a new record. A delayed save/delete cannot pop a newer route or display a failure over it. Photo-source sheets belong to their form and close on disposal or source/session invalidation; late photo results are ignored. Known API validation messages remain visible, while unexpected parser/state exceptions use a localized generic error without discarding the entered fields. These checks complement the server account revision; they do not change its optimistic concurrency or archived-pet preservation rules. The store’s original session generation is also checked: mounting a new widget cannot authorize an expired store. Profile/pet/address forms and pet/address/settings pages hide private fields when the session is invalidated, without relying on a parent rebuild.

The customer home also binds its injected sources and the store’s original session. Expiration hides private tabs and offers explicit session recovery. Logout confirmation captures its account/session before opening; a newer login cannot be signed out by that old confirmation. Successful logout navigates only for the exact cleared generation on its own foreground route. Late catalog and location results never prompt or show failure over another route. Location permission dialogs close with their owning home; these lifecycle checks do not change provider integration or OS permission policy.

Top-up summaries in the sitter list, sitter detail and operator queue read metadata only. Receipt images are fetched through the existing authenticated receipt routes. The sitter detail checks the session within its read transaction. The operator review acknowledgement returns the status and revision captured inside its own transaction, even if the sitter resubmits immediately after commit.

An authenticated booking participant can request review of a resolved dispute using `POST /api/support` with `topic=dispute_appeal`, the booking ID, the observed integer `appealRevision`, a reason and the normal idempotency fields. Another participant's support thread remains private. An open or missing decision returns 404. A changed revision returns 409. The immutable ticket topic and booking reference identify the one resolved dispute and its immutable decision event. The response adds `disputeAppeal`. Limited support operators see only its booking ID, revision and event ID and may route the ticket to an administrator. On closure an administrator must supply `reviewedDisputeEventId` and a reason. A missing or incorrect event returns 428 or 409. The audit links the closure message and decision event. This records the response without changing the adjudicated booking, commission or customer service payment.

## Liveness, readiness and release identity

`GET /api/health` is public process liveness and does not open or create a database. It retains `ok`, `mode`, `instanceId`, `sms`, `clientLoginEnabled` and `testLogin`, and adds `releaseSha`. A development checkout returns null for the SHA; an archived deployment reads its trusted `.release-sha` once when the worker imports the application. A subsequent symlink change does not make an old worker claim the new release. Missing SMS integration remains explicit.

`GET /api/ready` opens the existing SQLite database in read-only/query-only mode with a two-second lock timeout and a consistent read transaction. It checks the environment, the exact set of migration checksums and essential table/column reads. Success is `{ok:true, mode, releaseSha, schemaVersion}`; unavailable, missing, incompatible or unreadable data returns HTTP 503 with only `{ok:false}`. It never creates a missing database, migrates, logs in or writes business records. Neither endpoint proves disk writeability, complete database integrity, media/provider health, backup freshness or production eligibility. Both use `no-store` and `nosniff`.

## Audited booking oversight

`GET /api/admin/bookings` is admin-cookie-only and accepts the same strict `status`, `bucket`, `q` and `before` filters as participant booking indexes. It returns at most 20 rows in descending immutable sequence order. Search matches booking ID and frozen party names; it does not index private addresses, care notes, contact data or media. Customer/sitter tokens cannot use this surface.

`GET /api/admin/bookings/{id}` returns read-only frozen terms, role identities, current state/revision/deadline, the latest 30 booking events, related commission debit/refund journal entries and an optional dispute reference. It never impersonates a participant or enables generic state/amount editing. Exact addresses follow the existing booking status visibility policy. `/history?before=revision` and `/care?before=id` each page 30 immutable records; care is explicitly owner/sitter-reported information, not independently verified care. Authorized oversight remains possible when a participant has been blocked. Detail/history/care access appends actor/action/booking-ID/time to the audit, without copying private content; the read and audit share a transaction. POST/PUT/DELETE on these routes return 405 without changing bookings, balances or care. Policy-bound dispute decisions remain in the separate dispute API. Booking oversight and dispute decisions require the administrator role; support, moderation and finance operators cannot use these routes. MFA and hosted role acceptance remain M092 release work.

This document describes implemented behavior, not future checklist items. JSON API responses use `Cache-Control: no-store`; private media routes return authorized binary content. Errors use `{ "error": "user-facing message" }`; callers branch on HTTP status, not translated text. Timestamps are UTC ISO-8601; care-calendar days use Asia/Tashkent. Wallet amounts use integer minor units; customer service payments remain outside Momiq.

## Session lifecycle

- `POST /api/auth/login`: local/test login (or explicitly enabled isolated staging) accepts phone, code and optional `customer`/`sitter` role. Production rejects test login at configuration load. SMS remains deferred. Returns `token`, `userId`, `account`.
- Bearer tokens expire after seven days; there is no silent refresh. Multiple devices may remain signed in until expiry or revocation.
- `POST /api/auth/logout`: revokes this token. Mobile clears local data even when the network is unavailable; an offline server token expires normally.
- `POST /api/auth/logout-all`: revokes all client tokens for the authenticated account. Other accounts/admin sessions are unaffected. Mobile requires server confirmation before claiming success.
- Admin blocking revokes all client sessions. Unblocking requires a new login; old tokens do not revive.
- The app stores one credential envelope in OS secure storage, scoped to environment/API/user. Old plaintext preference tokens are discarded and require one fresh login. iOS Keychain records without matching installation metadata are discarded. Android backup/device transfer excludes private app data.

`POST /api/me/role` takes exactly `{role: "customer"|"sitter"}` under the existing client token. It idempotently enrolls only that caller in the requested self-service role and returns `userId`, selected `role`, all enrolled `roles` and current `account`. A new enrollment is audited once. It never changes profile revision, listings, identity verification, moderation, bookings, balances or session privileges; admin roles/other user IDs/extra fields are rejected. Existing blocked/deleted/expired-session checks apply. Role selection is a local navigation preference, not a global cross-device mode or an authorization grant. Mobile changes mode only after server success, invalidates outgoing stores and clears the navigation stack while retaining the same token and encrypted wallet retry drafts. Failed or late responses do not switch another session. Restart reopens the selected role and routes incomplete identity/sitter registration back to its form, prefilled with saved server fields. Unsaved keystroke drafts remain M124; sitter publishing still requires independent completeness/moderation checks.

## Sitter profile session boundaries

Sitter profile, availability, notification and language forms retain the API instance and session generation that loaded the account. They do not restore a different account at submit time. A replacement login or role generation invalidates subsequent submits and late responses; old GET/PUT results cannot update another account cache, global language or navigation. Disposed controllers and late photo-picking results are ignored. The sitter home profile refresh also rejects older overlapping reads. API-enabled sessions without credentials cannot silently fall back to mock profile data. These guards do not cancel an HTTP write already accepted by the original account's server, persist unsaved keystrokes or claim every other app screen has completed M124 acceptance.

Sitter registration follows the same bound API/session rule for initial account load, photo picking, submit and navigation. It preserves existing calendar/schedule fields when completing the sitter profile. A successfully saved profile response becomes the next retry's account snapshot/revision if a later listing-housing/cache step fails; already acknowledged profile data is not rolled back or falsely resubmitted using its original revision. Authenticated registration does not write preview `mock.profile` identity keys. Live sitter registration saves the full profile only; it does not create or update listings while the application awaits admin approval. Explicit offline mock mode retains its local housing draft.

`ListingStore` binds reads/writes to its session and reset generation, starting before preference restoration. Reset/disposal invalidates pending loads and mutations; an old load completion cannot clear the replacement load's future or mark it loaded, and an old mutation's cleanup cannot clear the replacement operation's busy state. Guards run after request/preference waits and before applying a result. A new session must reset or recreate the store; a stale store cannot acquire authority merely by starting another method call.

## Profile concurrency

The customer account store invalidates an older refresh as soon as a profile/pet/message mutation starts, including when the write finishes before the old read returns. A stale refresh cannot replace the account revision, archived pets, global account cache or language, or publish an obsolete error. Initial loads share one in-flight read and can retry after failure. Session generation and disposal are checked after API/cache waits; a stale caller cannot start another request, repopulate a cleared cache or report a successful save. An API-enabled build without credentials requires login instead of loading a mock account. This does not persist unsaved form keystrokes or undo a server write already accepted for the original account.

Concurrent credential restores share one API instance, wait for local logout cleanup and reject a credential read invalidated by logout or a replacement session. A delayed logout response is bound to its original API/session and cannot clear a replacement login. Startup account validation similarly discards old success/401/403 responses before cache updates or destructive cleanup; it offers recovery/retry if the session changed. These are client-side lifecycle guards, not token refresh or provider integration.

`GET /api/me`, login and admin user detail return `account._revision` (integer, initially zero). Admin index rows are noneditable summaries. Every full-account `PUT /api/me` must echo the revision from the snapshot being edited. Successful writes increment it and return the authoritative account.

Admin `PUT /api/admin/users/{id}` accepts `account` and/or `blocked`, plus top-level `_revision` from that user's account and a required nonblank `reason` of at most 1000 characters. Unknown fields and non-boolean `blocked` are rejected. Omitting `blocked` preserves its existing value. Both profile and block changes increment the same revision. A block-only edit never replaces a newer profile snapshot. The authenticated actor, reason, changed fields, before/after revision/block state and account hashes are audited atomically; audit failure rolls back profile, listing and session changes. Profile name changes additionally record old/new names and photo hashes, never raw photos or the entire account.

Legacy `DELETE /api/admin/messages/{id}` takes exactly `{reason}` with the same reason bounds. It redacts text/image and audits actor, reason and before/after hashes in the same transaction. Retrying an already redacted message succeeds without another audit entry. This legacy redaction is irreversible; no recoverable evidence/appeal archive is implied. These reason-required mutations need the contract-1 admin panel; older forms receive HTTP 400 and must reload the matching panel.

- `409`: stale revision; no mutation is committed. Reload and let the user reapply their edits. Never retry automatically with a fresh revision.
- `428`: missing revision; update the client and reload.
- `400`: invalid payload/revision.
- `401`: missing, expired or revoked token.
- `403`: disallowed access or blocked account.

The compare-and-increment and account mutation share a transaction. Polling does not authorize an already open edit form to overwrite changes from another device: forms keep their original revision. Account metadata is generated by the server and is not persisted from client JSON.

### Operator login

`POST /api/admin/login` accepts only a JSON object with `username` and `password`, with no query parameters. An unknown username, wrong credential or unavailable operator gets HTTP 401 and no cookie. Credential derivation happens outside the SQLite writer transaction. Before issuing the session the server acquires the writer lock, rechecks the credential and enabled role, and commits before returning the cookie.

## Upgrade compatibility

Hosted mobile releases declare the API capabilities they consume in `AppEnvironment.requiredMobileFeatures`. Deploy the server implementation and verify its advertised capability before promoting a client that requires it. Keep existing field types, nullability, units, pagination order and retry semantics for supported clients. An incompatible change gets a new capability and an explicit client transition. Retain the earlier representation while a supported build still consumes it. The schema migration number and the Git SHA identify the server and do not substitute for capability negotiation.

The four QA client revisions `1d2fe79`, `a3c33a5`, `36b9d69` and `42edbb2` require four through seven capabilities respectively. Each original Dart validator accepted the current local preview response. In a staging fixture with the same feature set each accepted the additional capabilities, then rejected removal of one of its own requirements and rejected a mismatched environment. This exercise covers the anonymous compatibility check. Individual routes have their own payload and replay tests below.

### Canonical account shape

Release one supports dog/cat bookings only, for all three services. The sitter's chosen species further narrows that set; home visits no longer imply every species. `Boshqa` animals may remain in the private account but cannot be selected for a new quote/request or via restored mobile drafts. Existing confirmed agreements are not deleted by this rule. Listing API uses `dog`/`cat`, customer accounts/public listing projection use `It`/`Mushuk`. Booking policy exposes `supportedPetTypes`. Boarding/personal listing selects one species; home visit may select one or both. Personal booking capacity is always one. Listing location is required for residential/personal, optional for home visit, but any supplied location must validate (finite coordinates and non-empty address ≤1000 Unicode code points); mobile enforces the same limits.

Full-account writes use the same validator for owner and admin. Required text is trimmed and non-empty; limits below count Unicode code points before trimming. Unknown top-level/profile fields are not stored. Invalid types (including boolean-as-integer), missing required fields, duplicates and limits return 400 and leave both data and revision unchanged. Valid defaults below are materialized in the response, login and subsequent GET; creating a new login is the sole exception allowing an unfinished profile with empty first/last names.

| Field | Accepted value / default |
| --- | --- |
| `profile` | Required object: `first` and `last` strings, each 1–100 after non-empty check; `photo` validated image or missing/null → null. Names allow Unicode, spaces, apostrophes and hyphens. |
| `favorites` | Missing → []; array of known string sitter IDs, deduplicated in order. Archived/unavailable known contacts remain valid references, without granting booking eligibility. Null, objects and unknown IDs are rejected. |
| `addresses` | Missing → []; at most 30 objects, unique non-empty `id`, non-empty `address`; id/label/address/apartment strings ≤500, omitted/null optional label/apartment → ''. Finite numeric lat −90…90, lon −180…180, never booleans. |
| `notifications` | Missing → object; omitted orders/chat/video → true. Supplied values must be boolean; null object/flags rejected. |
| `language` | Missing → uz; exactly uz/ru/en. |
| `pets` | Missing → []; at most 30 including retained archived animals. Unique trimmed id ≤100; mandatory decoded photo and type It/Mushuk/Boshqa. Optional name/age/sex/breed/notes/otherType strings ≤2000; missing/null → ''. Other type requires non-empty otherType. Age/sex and care facts follow the rules below. archived defaults false on creation; existing archive state uses its dedicated endpoint. |
| `sitterProfile` | Missing/null → null; otherwise object. years missing/null or integer 0–80; about missing → '', string ≤4000 (explicit null rejected); homePhotos missing → [], max 9 validated non-null images; housing missing → apartment, enum apartment/house. Optional schedule rules below. |
| `support` | Legacy owner archive only, missing → []; max 100 objects with unique trimmed id (1–100) and non-empty trimmed text (≤4000). Unknown legacy fields are discarded, no delivery/admin status is inferred. New support messages use `/api/support`. |

All container fields require the documented object/array type; explicit null is only accepted where stated. An omitted optional pet care field preserves its previous value during owner updates; explicit empty/null clears it. IDs are normalized before this merge, so surrounding whitespace cannot bypass preservation or cause a server error. Media byte/pixel/type limits are documented in the upload section. Sitter profile editing accepts unspecified experience/about without inventing experience; customer and sitter name editors enforce the 100-code-point limit before sending. Existing legacy media that fails decoding is not silently accepted.

Optional pet strings (`name`, `age`, `sex`, `breed`, `notes`, `otherType`) and address strings are normalized to strings on accepted writes, including missing/null optional values. Pet/address IDs must be non-empty and unique within the account. A pet age, when supplied, is an integer string in 0–100; sex is empty, `Erkak` or `Urg‘ochi`. Boolean coordinates and malformed nested objects are rejected. Media decoding/storage still has separate work outstanding.

Sitter account preferences share `notifications` (`orders`, `chat`, `video`) and `language` (`uz`, `ru`, `en`) with the customer role. Optional `sitterProfile.schedule` has seven boolean `days` starting Monday and integer minute offsets `start < end`, both 0–1439, with server-owned timezone `Asia/Tashkent`. The enabled weekdays and inclusive hour endpoints apply only to arrival/departure, never every instant of care: an overnight stay may cross nonworking days. At an ending boundary of 18:00, 18:00:00 is allowed but 18:00:00.000001 is not. Null/missing schedule adds no hour restriction and does not guarantee vacancy or automatic acceptance. All-false days disable new handovers.

Optional `sitterProfile.closedDates` is a sorted unique list of at most 366 valid `YYYY-MM-DD` dates. Only the local **start date** of a new booking is blocked; ongoing care and departure may cross/fall on a closed date. Omitted closedDates from older clients preserves the saved calendar; an explicit empty list clears it. Account CAS protects concurrent edits. Schedule/calendar-only edits preserve a currently valid approved/suspended listing hash without reviving a stale approval; other public profile changes still require moderation. Existing accepted/active obligations are not cancelled or blocked by later schedule edits.

Quote creation, new request creation and pending acceptance check the current calendar under the write transaction before any commission debit. Exact retries of previously recorded actions retain their normal idempotency. `GET /api/sitters?startsAt=<zoned ISO>&endsAt=<zoned ISO>` filters by this same policy; both endpoints are required, unique, zoned, increasing and at most 365 days apart. Public listings include `availability` with schedule/closedDates/timezone and explicit `hoursApplyTo=endpoints`, `closedDatesApplyTo=start`, `overnightAllowed=true`. Without a date interval, `availabilityKnown=false`; with dates the capacity rules below apply. The app calendar and search use these server values and Tashkent time independent of the device zone. A successful settings save must use the returned account/revision; local mock settings never overwrite server data.

The mobile availability card requires both `availabilityKnown=true` and an integer `freeCapacity` in 0–30. Missing or invalid capacity is shown as unconfirmed; it never falls back to locally inferred booking counts. Zero home-visit capacity is unavailable. Capacity, weekdays, handover/overnight rules and the non-reservation explanation are localized in Uzbek, English and Russian; displayed interval times remain Tashkent time.

### Discovery pages and availability

`GET /api/sitters` returns at most 20 `sitters`, opaque `nextCursor` (null when exhausted), and server `asOf`. Pass the cursor as `after` with the same filters. Ordering is stable by `(userId, service)`; removed/paused/underfunded listings are rechecked on every page, and refresh starts a new traversal. A cursor is a read-only position, not an authorization grant or a reservation. It is bound to normalized filters and, for favorites, the authenticated account. Unknown/duplicate/malformed query parameters are 400. Each page uses one DB read snapshot. Older clients without cursor handling see only the first page; the production rollout requires the matching mobile version.

Optional filters: `service=boarding|homeVisit|personal`, `pet=cat|dog`, integer UZS `minPrice`/`maxPrice` (0–999999999), `animals` (1–30, default 1), `verified=0|1` (actual identity verification only, TEST approval never qualifies), `minRating=0|4.8`, `q` (public name case-insensitive substring, max 100), and paired future zoned `startsAt`/`endsAt` (up to 365 days). `favorites=1` requires a valid client bearer session and reads only that account's saved listing IDs; it never restores an ineligible listing or searches other accounts' favorites. Street addresses, phone, pet/care details and private media are not search fields.

With dates, eligibility uses the sitter calendar plus the same capacity calculator used under the acceptance write lock. Accepted/active/disputed overlapping care reduces capacity using **peak occupancy**, not the sum of disjoint stays. Adjacent intervals do not overlap. Different services and overlapping home visits are exclusive; an overdue active stay conservatively blocks new care. Pending/expired/rejected/cancelled requests do not reserve capacity. A matching result includes `availabilityKnown=true`, integer `freeCapacity`, and `availabilityInterval` (UTC endpoints); without dates no vacancy count is invented. This does not reserve a place or bypass owner-animal conflicts, balance or acceptance checks. The app displays the server count and Tashkent dates, pages on demand, deduplicates IDs, preserves existing rows on page failure, and discards late responses after filter/session changes.

Optional paired `lat`/`lon` must be finite and within ±90/±180. Both mobile and server quantize the search origin to two decimals; the server computes Haversine distance using only the already-public two-decimal listing point, never private home coordinates. `distance` is approximate straight-line kilometers (one decimal), with `distanceApproximate=true`; missing origin/listing point yields null/false. With an origin, the entire eligible catalog is ordered by `(distance, userId, service)`, unknown distances last, with a bounded 21-entry heap. The cursor also binds origin and distance position. This scans eligible listings per proximity page; indexing/load optimization remains M099/M131. Changes to listings between pages can require refresh; this is not a multi-request snapshot.

`region=tashkent` is the sole supported region/default. Without GPS the app offers the Toshkent catalog and no distance; the coverage is Tashkent city and Tashkent region (M001/M029). Optional `maxDistance` (1–50 km) requires coordinates and is only a customer search preference; unknown distances remain visible with an explicit explanation. There is **no sitter service radius and no homeVisit distance rejection inside Toshkent**. No route length or travel time is claimed. Deploying the approved combined boundary remains a release gate.

### Operator account and listing indexes

`GET /api/admin/users` and `/api/admin/listings` require the admin cookie and return at most 20 metadata rows (`users` or `listings`) and `nextCursor`. Send it as `after` with the same filters. User order is stable by ID; listing order by `(userId, service)`. Query `q` searches ID, current public name and phone (max 100); private addresses, care notes and pet details are excluded. Users accept `role=all|customer|sitter` and `status=all|active|blocked`; listings accept `service=all|boarding|homeVisit|personal` and moderation `status=all|draft|pending|approved|rejected|suspended|archived`. Unknown, repeated or cross-kind filters/cursors are 400. All pages are read snapshots. Stats in the panel explicitly count loaded rows, not all matching accounts.

Rows have `_summary=true`. User `account` contains only name fields and null photo; it is **not an editable account document**. Listing indexes omit private location and media. `GET /api/admin/users/{id}` returns `{user, sitters}` with the full account/revision and names of that account's existing legacy chat contacts. `GET /api/admin/listings/{userId}/{service}` returns `{listing}` with the current listing revision, private address, completeness and actual moderation state. Each successful detail read appends operator/action/target/time to audit without private content. The panel loads detail before enabling edit/review forms, rejects stale responses after selection/filter changes, and retains rows plus a retry on page failure. Existing mutation CAS/reason rules remain mandatory; there is no summary-based blind write.

The admin top-up queue now includes minimal `owner={name,phone}` per record, independent of the currently loaded accounts page; client top-up responses do not include this operator metadata. Receipt evidence still loads separately. Personal operator accounts/RBAC and broader audit policy remain M092/M097.

This branch changes the write contract. Old applications/admin pages without `_revision` can read but cannot update profiles. Deploy the matching admin and mobile builds together in staging, then enforce a minimum supported app version before production rollout. Do not bypass the precondition to support old writers: that would restore lost-update bugs.

## Database upgrades

`migrations.py` applies ordered, checksummed migrations inside one SQLite write transaction. Repeated runs do nothing; altered history or a database newer than the application is rejected. Migration 1 adds account revisions without rewriting existing JSON, users, roles, chat or listings.

Dry-run uses a SQLite online backup (including committed WAL pages), never the source database:

```powershell
python migrations.py .local/preview/momiq.sqlite3
```

Before applying to a hosted database, stop writers, make an independent verified backup, and use a new backup path:

```powershell
python migrations.py <database> --apply --backup <new-backup-file>
```

Then start the matching application and run smoke checks. A code rollback does not roll back schema/data. Restore a database backup only with writers stopped and an explicit decision about writes since the backup. The production deploy script still needs the coordinated stop/backup/migrate/restart workflow installed on the host; this document does not claim it has been deployed.

Secure storage configuration follows the package maintainer's [Android/iOS instructions](https://pub.dev/packages/flutter_secure_storage). Actual iOS Keychain validation remains pending macOS/device access and final signing.

## Manual Paynet Xolis balance (migrations 2, 4–7)

All financial amounts are **integer minor UZS units**, 100 = 1 so‘m. Commission is integer basis points: 1000 = 10%, range 0–10000. No customer service payment, bank withdrawal or automatic payment-provider integration is exposed.

- `GET /api/wallet`: authenticated sitter's balance, latest 50 ledger entries and current QR/config. `balanceEligible` means only balance >= 1,500,000 minor units; catalog and first-chat eligibility also require this threshold; booking acceptance is still pending.
- `GET /api/wallet/topups`: own request history. `POST` requires `requestId`, `amountMinor`, base64 `receipt`, displayed `qrVersion`, `termsVersion=balance-no-refund-v1`, `acceptNonRefundable=true`, and at least one of `payerReference` or explicitly zoned `paidAt`. Pending request returns 201 without crediting balance. Identical retry returns 200; same ID/different payload or duplicate image hash returns 409.
- `GET /api/wallet/topups/{id}/receipt`: own receipt plus `revision` and original `paymentSnapshot`; another sitter's ID returns 404.
- `GET/PUT /api/admin/platform-settings`: admin cookie; PUT requires loaded `version` and `reason`. Optional `commissionBps`, `qrImage`, `recipientName`, `paymentInstructions`, `qrActive`, `testOnly` append a version; stale version is 409. Production rejects test QR configuration. Old requests retain their QR version.
- `GET /api/admin/topups`: request metadata, never bulk receipt images. Optional `status=pending|needs_info|approved|rejected|all`. Both topup lists return up to 20 records and `nextCursor`; supply `cursor` for the next page. Own-list cursors are ownership checked.
- `GET /api/admin/topups/{id}/receipt`: admin-only lazy receipt retrieval.
- `POST /api/admin/topups/{id}/review`: loaded `revision`, `decision=approve|reject|request_info`, nonempty `reason`. Approval additionally requires `fundsVerified=true`, exact `receivedAmountMinor` and unique `transferReference`. References are trimmed/uppercased. Status, ledger entry, balance and audit commit together. A missing revision returns 428; a stale revision returns 409. Repeating the same unchanged decision returns 200 without another credit; conflicting decision or reused transfer reference returns 409. Rejection never credits funds.

Ledger entries cannot be updated or deleted. Compensation must append a new entry; commission/reversal business routes are still outstanding. Seed cleanup refuses accounts with financial history; use a new isolated preview directory. Receipt photos remain private Base64 DB data pending object storage. Image hashes detect identical bytes; altered/fake/another person's receipt still requires manual verification against the actual provider statement. Encrypted device-bound drafts are implemented in the app; clarification, recipient snapshots and transactional in-app review notices are implemented. External push remains pending.

- `GET /api/wallet/topups/{id}`: current owner-scoped metadata, including revision and status.
- `POST /api/wallet/topups/{id}/amend`: only `needs_info` or `rejected`; requires current `revision`, a new stable `requestId`, complete valid evidence/payer metadata and renewed consent. Original `qrVersion` cannot change. Appends `pending` revision without credit; an identical retry returns the current row, changed retry is 409.
- `GET /api/{wallet|admin}/topups/{id}/history?before=<revision>`: up to 20 immutable evidence/decision revisions; `nextCursor` continues history. Admin includes actor identity. `GET .../history/{revision}/receipt` lazily returns that revision's private image. Replaced evidence hashes remain claimed by the original request.

Operators must compare recipient, time, amount and the provider's unique incoming transfer reference against the actual provider statement. An image, payer-entered reference, or matching visual appearance is not proof of funds. Re-encoded/cropped images can have different hashes; the verified incoming reference is unique across all sitters, with atomic approval protecting concurrent reviews. Do not invent another reference to bypass a duplicate conflict. If details differ, request clarification instead of crediting.

## Image validation

Uploads are decoded using pinned Pillow 13.0.0: PNG, JPEG or WebP, at most 3 MiB, 12 million pixels, 8192 pixels per dimension, single frame. Both structural verification and full pixel loading must succeed. Fake magic headers and truncated images return 400. Decoder concurrency is bounded to two per process; saturation returns retryable 503. Original receipt bytes are retained for audit/hash matching; approved catalog images use resized, oriented public derivatives stripped of EXIF; other media lifecycle work remains in M104. Existing corrupt legacy images must be replaced when writing affected profiles. Validation follows [Pillow's image verification and decompression limits](https://pillow.readthedocs.io/en/stable/reference/Image.html).


## Legacy support conversation attribution

The existing `/api/messages` and admin reply endpoints now expose server-derived `senderRole=customer|support`. The legacy backend has no real sitter-authored messages; admin responses must display as Momiq support, never as the sitter. A caller-supplied sender role is ignored. Reusing an existing request ID requires the same sender side, conversation, text and image; changed payload returns 409. The admin composer reuses its in-memory request ID after a failed response, until content changes or succeeds. The new participant conversation API below is separate. Legacy support history is retained; individual support/administrator permission checks now protect legacy operator access; MFA, operational acceptance and broader moderation custody remain open.


## Participant conversations (migration 8)

- `POST /api/conversations` with canonical `listingId=userId:service` creates or returns the unique customer/sitter/service conversation. New contacts require the customer role, first/last name and currently discoverable approved sitter listing (including >=15,000 UZS balance). Self-contact is rejected. Existing conversations remain accessible below the balance threshold. Booking-specific linkage is not yet implemented.
- `GET /api/conversations?before=<activity:sequence>` returns up to 30 own conversations and `nextCursor`, sorted by latest server message sequence, then conversation sequence. Snapshots expose only the peer's first name/last initial, service, last message metadata, unread count and `peerReadThrough`; no phone or address. Refresh the first page for new activity; deduplicate IDs when combining pages.
- `GET /api/conversations/{id}/messages`: latest 30 messages, chronologically ordered. `before=<id>` loads older history; `after=<id>` returns the next 30 in ascending sequence. They are mutually exclusive. `hasMore` describes that direction. Global integer IDs are monotonic; timestamps do not establish ordering. The response includes current conversation/read metadata. An empty page is valid.
- `POST .../messages` requires a stable 16–100 character alphanumeric/underscore/hyphen `requestId`, text <=4,000 characters and/or a bounded validated image. Sender identity/role is derived by the server, never trusted from the body. `(sender, requestId)` is unique; an identical retry returns the original message, changed content or conversation is 409. Create/send/read operations are transactional. Limits per account/minute: 10 new conversations, 60 messages and 10 image messages. Known identical retries do not spend quota. A blocked account cannot send; another participant can retain history but cannot send to it.
- Message pages expose `hasImage`, never bulk base64. `GET .../messages/{messageId}/image` loads an attachment only for a participant of that exact conversation. Strangers receive 404 for thread, history, image, send and read operations.
- `POST .../read` with `throughId` requires an existing message from that conversation. The read marker only advances; an older device acknowledgement cannot clear later arrivals. “Sent” means the server accepted the message, not that the peer device received it. “Read” is the peer's persisted acknowledgement.

The app uses this API for both role inboxes and a listing contact button. Active chat fetches delta pages every five seconds; the active inbox refreshes its first page every ten seconds. Background/covered routes do not poll. The former global three-second full account/message poll is removed. An outgoing request is encrypted before POST using account/API/conversation-bound storage; lost response/restart reuses exact content and ID. Local sends do not advance the incoming delta cursor (otherwise a concurrent incoming message could be skipped). Unsubmitted typing/image selection is still in memory; durable persistence starts on Send. Images load on demand and are not exported to the gallery.

Migration 8 creates new tables without importing legacy admin messages as sitter messages. Seed cleanup refuses fixture accounts with any new conversation history. Booking context, push, physical device chat verification and full operator role separation remain open; this is not a public-release-ready chat claim.


## Chat safety (migration 9)

`POST /api/conversations/{id}/block` accepts boolean `blocked` and the loaded `revision` from `blockRevision`. The authenticated participant controls only their own block. Blocks apply to the account pair across services, stop both directions of new messages and prevent opening another service conversation. They do not erase history or cancel bookings. `blockedByMe` and aggregate `canSend` are returned in the summary; the peer's independent block is not cleared by unblocking yours. Identical previous-version retry succeeds; stale conflicting changes return 409. Already-accepted message retries return the original result without redelivery.

`POST .../reports` requires an incoming message ID from that conversation, a reason <=1,000 characters and stable request ID. Own or foreign messages cannot be reported through this route. A reporter/message pair is unique; exact retries do not duplicate reports, changed evidence/reused ID returns 409. Initial report and immutable history commit together; 10 new reports/account/minute. `GET .../reports?before=<id>` returns only the caller's reports, 20 per page, with status, revision and moderator reason. Reporting alone does not block the peer.

Admin cookie endpoints:
- `GET /api/admin/chat-reports?status=open|removed|dismissed|all&before=<id>`: 20 metadata rows and next cursor, no bulk message images.
- `GET .../{id}/evidence`: the reported message, declared server sender role, current report and immutable decision history. `GET .../{id}/image` separately retrieves its original attachment. Both successful reads record actor/action/report ID in audit; they do not expose the entire private conversation.
- `POST .../{id}/review`: loaded integer `revision`, `decision=remove|dismiss` and nonempty reason. Missing revision is 428; conflicting/parallel review is 409. A same-actor, same-content retry returns the saved decision. `remove` atomically hides the message, appends a redaction event, report decision/history and audit. `dismiss` retains the message. Original evidence remains available only through the audited report evidence route; participant media retrieval becomes 404.

Messages include `hidden`. Hidden text is empty and `hasImage=false`. Delta requests may also pass `changesAfter=<cursor>`; responses return up to 30 `redactedIds` and `changeCursor`, independently of newly posted message IDs. The app processes this change stream even when there are no new messages, removes loaded text/image widgets and does not let a delayed stale page resurrect a hidden message. Older clients without this change cursor must refresh history; coordinated app rollout/minimum-version enforcement remains M125. The current production deployment has not been switched to these branches.

Blocking/reporting controls and own report history are available in the app; a pending uncertain outbox can be explicitly cleared with a warning that this does not recall an already-accepted message. Moderation uses individually authenticated administrator/moderation sessions with actor audits; MFA, operational acceptance and retention policy remain open.


## Booking transaction core and local/test API (migration 10)

The owner approved `elapsed-24h-v1` on 2026-10-28: each started 24 hours is one billable day (16h/24h = 1, 25h = 2). Integer microseconds avoid float boundary errors. Home visits use the per-animal daily price regardless of time spent during a visit; no fixed visit count/duration or hourly surcharge is promised. Both caller and database environments must be local/test. Production and hosted staging still fail closed while the remaining service lifecycle is integrated. Quotes expire after ten minutes or at the service start, whichever is earlier; an already submitted booking retains its agreed amount.

The server reads owned pets, approved listing price, capacity and versioned commission, and freezes integer-minor-unit totals, per-animal rates, dates, care text, pet metadata and private handover address. Migration 11 stores immutable private photo/passport objects by hash and links them to the quote; snapshots expose only `hasPhoto`/`hasPassport`. Quotes are immutable; quote views reveal only the city. A quote produces at most one booking even across different retry keys. Every mutation uses a fresh `BEGIN IMMEDIATE` transaction; the connection context commits or rolls back the booking, event, request fingerprint, audit and wallet journal together. Callers must not catch an error inside that context and commit a partial operation.

Acceptance rechecks eligible accounts/listing, pair blocks, threshold `max(15,000 UZS, commission)`, peak interval occupancy and cross-sitter animal conflicts. Pending requests do not reserve capacity. Intervals are half-open; differing services conservatively cannot overlap until their shared scheduling rules are approved. Accepted bookings retain quoted rates/settings when new rates/settings are published. Zero commission still requires the 15,000 UZS threshold and does not create a zero-value ledger entry.

Pending reject/cancel/expiry charge nothing. Prestart accepted cancellation appends one internal commission reversal, frees the reservation and records the reason. Automatic cancellation at/after start is refused for admin review. There is no customer service-money refund or payout. Retrying an accepted action returns current booking state; changed payload/reused action ID or stale revision conflicts. Expiry is persisted in bounded batches and on attempted pending actions, surviving restarts. The local/test server starts the persisted-deadline worker described below. Exact handover address is visible only in accepted/active/completed/disputed participant views; cancelled/pending views redact it. The mobile request/list/detail/accept/reject/cancel paths are connected behind the catalog `bookingEnabled` flag. In-app notifications, two-party service confirmation and no-show adjudication are described below; external push and final retention remain open. Home visits conservatively allow only one overlapping customer interval; a finer visit-slot scheduler is not implemented.

Migration 10 adds empty tables without changing existing account, wallet or chat rows. Seed cleanup refuses even an uncharged quote so booking history cannot be removed through fixture cleanup. Migration 10/11 were dry-run and then applied with the preview writer stopped and a fresh backup; the previous 27 tables remained unchanged. Subsequent migration evidence is recorded in the checklist; the preview used for that check was on schema 17.


Authenticated client routes (local/test only):

- `GET /api/bookings/policy`: billing policy, supported services, fixed-price visit terms, test flag, quote validity and direct customer-to-sitter payment flag.
- `POST /api/bookings/quotes`: `listingId`, unique owned `petIds`, explicitly zoned `startsAt`/`endsAt`, optional `instructions` and `petPassports` mapping selected pet IDs to validated images; visiting additionally requires an owned saved `addressId`. Unknown pricing/day/commission fields are rejected. Returns 201 and the immutable quote. At most 30 successful new quotes/minute/account.
- `POST /api/bookings`: `quoteId` and stable `requestId` (16–100 alphanumeric/underscore/hyphen). Returns current booking state, including on retry. Known identical retries are free; new action keys are bounded to 20/minute. One quote can never create two bookings.
- `GET /api/bookings?before=<sequence>&status=<state|all>`: 20 participant-scoped metadata records and `nextCursor`. Detail/address is not bulk returned. Reading also triggers a bounded due-expiry catch-up batch; the local/test background worker is described below.
- `GET /api/bookings/{id}`: participant-only agreement and ordered immutable history; another user's ID returns 404.
- `POST /api/bookings/{id}/{accept|reject|cancel}`: loaded integer `revision`, stable `requestId`, `reason` required for rejection/cancellation. Sitter alone can accept/reject; either participant may cancel according to the prestart rule. A missing revision is 428; a stale/conflicting request is 409. An elapsed pending request returns its persisted `expired` state, never accepted success. Debit/reversal and state are committed before the response.

`POST /api/me/pets/archive` requires `petId`, boolean `archived` and `_revision`. It archives/restores only the caller's pet, with account CAS and audit. Exact immediately previous-revision retry returns the saved state without another revision or audit. Other stale operations return 409. Generic `PUT /api/me` preserves existing archive flags and omitted pet records for old-client safety; archive state changes use the explicit route. The limit is 30 total retained pets including archived records. Mobile active lists exclude archived pets; the archive list permits restore. Existing booking metadata remains frozen. The preview now runs these endpoints.


`GET /api/bookings/{id}/pets/{url-encoded-pet-id}/{photo|passport}` returns a single private snapshot image only to a booking participant. Unknown animal/media or stranger returns 404. No image payload is included in quote/list/detail metadata. Identical image content is stored once; both object and quote-reference tables reject update/delete. The whole quote's base64 media is capped at 16 MiB in addition to the per-image decoder limits. Production retention/object storage are still open.

Mobile request steps are owned pet selection, explicitly zoned start/end plus saved visiting address, care text/optional passport, and the server-calculated quote. Uncertain outgoing requests are persisted with their exact quote ID and request ID before POST; they lock edits until resolved or explicitly cleared with a warning. The result screen uses returned status (including expired/cancelled), not a fabricated success. Action controllers likewise persist the loaded revision, reason and action ID. Both role inboxes fetch 20 metadata rows, deduplicate pages, retain visible data on failed refresh and reload after returning from detail; there is no perpetual full-history polling. Media loads only on explicit tap. The native acceptance walkthrough is tracked separately in the checklist.

### Booking conversation context (local/test)

`POST /api/bookings/{id}/conversation` takes `{}` and returns the existing or atomically created customer/sitter/service conversation. Both booking participants can open it, including after balance falls below the acquisition threshold. A blocked pair cannot create a new chat; an existing chat is returned with `canSend=false`. Rejected/expired/cancelled requests that were never accepted cannot create a new conversation. No commission or booking status is changed.

`GET /api/conversations/{id}/bookings?before={sequence}` returns up to 20 related bookings and `nextCursor`. It checks conversation participation and filters by all three stored customer/sitter/service values. Items contain booking metadata and name/service/pet-name/price context described below; private details remain behind the booking detail endpoint. A conversation ID never grants access to unrelated bookings.

### Approved state ownership and deadlines

| From | Trigger / responsible party | Result / deadline | Commission |
|---|---|---|---|
| Quote | Customer submits owned valid quote | Pending; reply deadline = earlier of creation + 2h and service start | None |
| Pending | Assigned sitter accepts before deadline, after fresh eligibility/capacity/balance checks | Accepted | Frozen commission debited once |
| Pending | Assigned sitter rejects, or either participant cancels with reason | Rejected / cancelled | None |
| Pending | Server deadline reached | Expired, including acceptance attempted at the exact boundary | None |
| Accepted | Either participant cancels strictly before start | Cancelled; under 24h is a confirmed late cancellation, with emergency review available | Full charged commission returned internally |
| Accepted | Each participant separately confirms start in `[start,end)` | First stays accepted; second becomes active | None |
| Accepted | Server reaches start + 15 / 30 minutes without both start confirmations | Contact reminder / ability to report no-show; never an automatic finding | None |
| Active | Each participant separately confirms completion at/after actual start | First stays active; second becomes completed; early mutual completion allowed | No price recalculation/refund |
| Accepted / active | Participant reports eligible no-show / service dispute | Disputed; administrator review due within 48h; start/complete frozen | No money moves on report |
| Disputed | Administrator records supported decision | Not-started → cancelled; service cancellation → cancelled; continue → previous accepted/active | Bounded actual commission compensation per dispute rules |
| Any existing agreement | Change animals/dates/price or extend stay | Agreement is immutable; API refuses in-place amendments. Existing prestart cancellation policy then a separate request applies; active problems go to support/dispute | No silent repricing or automatic extra charge |

Completion, no-show liability and overdue dispute resolution are never automatic. Three distinct confirmed late cancellations/no-shows within 30 days require operator review; emergencies are excluded, no automatic fine/block. A new confirmation cannot be invented for a late handover, and continuing a dispute does not extend dates. Terminal records are retained; exact retries are idempotent. Customer-to-sitter service money is never handled/refunded by Momiq. These state rules are implemented/tested in isolated HTTP/core tests; blocked native two-party M055 verification and public production activation remain separate release gates.

### Booking notices and expiry

Every committed booking event atomically creates one `kind=booking` in-app notification for each participant. The target is the booking ID and the source includes the booking revision and recipient; retry cannot duplicate notices or balances. Notice failure rolls back the booking event and wallet mutation. No external push/SMS is sent by this path.

The local/test server starts a booking expiry worker on startup, checks every 30 seconds, and commits at most five batches of 200 due requests per tick. Restart catches up from persistent deadlines. A transient failure rolls back that batch, logs only its exception type and retries next tick. Hosted staging/production remain gated. Acceptance also checks the deadline atomically. Detail reads expire their exact booking, so other accounts' backlog cannot postpone that check. Pending requests do not reserve capacity. Each tick also processes at most five batches of 200 accepted bookings for each no-show reminder stage: at 15 minutes (`contact_reminder`) and at 30 minutes (`complaint_available`). Each stage creates one atomic in-app notice per participant, uniquely keyed by booking/stage/recipient; no booking revision, incident, status or ledger mutation occurs. An incomplete two-party start confirmation is described as incomplete, never as proof that somebody failed to arrive. Active/disputed/terminal bookings receive no new no-show alert. A restart after 30 minutes skips the stale contact-stage alert and delivers only the actionable reporting prompt. Concurrent workers/retries cannot duplicate notices, and recipient failure rolls the batch back. Opening the notice only marks it read and opens the authenticated booking; the separate dispute flow still requires a participant report and admin evidence review. External push remains deferred to M081–M085.

### Two-party service confirmation (local/test)

`POST /api/bookings/{id}/start` and `/complete` use the same revision and stable request ID protocol as other booking actions. Either stored participant may confirm only for themselves. Detail responses expose `confirmations.start` and `confirmations.complete` with `mine`/`peer` flags; each confirmation is a new immutable event and atomic participant notice.

A start confirmation is accepted only while the booking is `accepted` and the server clock is within `[startsAt, endsAt)`. The first confirmation keeps `accepted`; the second changes it to `active`. Late handover beyond the agreed interval requires a separate admin review, which remains under development. A completion confirmation requires `active`; the first keeps it active, the second changes it to `completed`. Completion before the scheduled end requires both parties and does not recalculate the agreed price or create a refund. The service is never completed by the expiry worker. Disputed, cancelled or otherwise incompatible statuses cannot be completed through these endpoints.

An active booking past its scheduled end conservatively blocks that sitter's new acceptance until completion/review; an animal in overdue active care cannot be accepted elsewhere. Existing obligations and their chat remain available. No extra commission is charged by start/complete, and request replay cannot add another confirmation.

### Booking index and immutable amendments

`GET /api/bookings` and the conversation-scoped `/api/conversations/{id}/bookings` accept `bucket=all|pending|ongoing|history`, exact `status`, `q` (up to 80 characters), and the existing `before` sequence cursor. Ongoing includes accepted/active/disputed; history includes completed/cancelled/rejected/expired. Search is a Unicode NFKC/casefold literal substring of booking ID, the other participant's snapshot display name, or a pet's snapshot name. SQL wildcard characters are literal. Care notes, addresses, phones and media are not searched. Every query retains participant and, where relevant, conversation/service ownership predicates. Pages contain at most 20 items plus a cursor, with service/name/date/pet-name/total context but no private address or care notes.

The policy endpoint reports `agreementEditable=false`, `amendmentMode=new_quote_and_request`, and `newRequestCancelsPrevious=false`. Participant PUT/PATCH/DELETE of a booking, and POST to `/change` or `/extend`, return 409 explaining that a new quote and separate request are required; a foreign participant gets 404. Creating a new request does not change the previous agreement, status or balance. Normal cancellation remains a separate explicit action governed by its existing rules.

### Owner supplied pet safety information

`PUT /api/me` accepts optional pet strings `vaccinations`, `allergies`, `medications`, `behavior` (each at most 2000 characters), `emergencyName` (120), and `emergencyPhone` (16). Missing/null defaults to unknown empty text; nothing infers vaccination verification, health, diagnosis or treatment. A nonempty phone is canonical international `+` followed by 8–15 digits, first digit nonzero. Invalid types/control characters/overlength data are rejected. Explicit empty/null clears a field; omission by an older client preserves that pet's stored value under the existing account revision check.

Care facts are frozen in each new booking quote and stay unchanged after profile edits. They are available only in the owner's account and participant-only booking details, never booking indexes/search or public sitter catalogs. Emergency name/phone are redacted for the sitter outside accepted/active/disputed status; the owner can still view their own snapshot. Passport images continue to use the selected-pet booking attachment and private image endpoint. Mobile forms explain unknown values and passport attachment, and detail screens label these facts as supplied by the owner, without medical automation.

### Platform settings audit history

Schema 29 prevents replacement of an existing settings version even from a standard SQLite connection with recursive triggers disabled. Application connections enable recursive triggers so replacement through a secondary unique key also runs the table’s delete protections. Readiness checks the actual six append-only trigger definitions on the audit and platform settings tables.

A successful settings update returns the version committed by that operation. New `platform-settings` audit entries contain `previousVersion`, `version` and `changedFields`. Look up the version in the settings history for the operator’s reason. Older entries retain their original free-text target.

`GET /api/admin/platform-settings/history?before=<version>` requires the existing admin session and returns at most 20 version-descending records plus `nextCursor`. Each record has `version`, `commissionBps`, `actor`, `reason`, UTC `effectiveAt`, `testOnly`, and `qrActive`; no QR image, receipt or payer details are returned. Invalid, repeated or unknown cursor parameters are rejected. Settings changes take effect immediately for new quotes; existing agreed rates remain frozen. Commission accepts integer basis points 0–10000 (0–100%, precision 0.01%), with nonempty reason and current-version CAS. Migration 12 makes historical platform settings rows immutable; changes append a new version.

### Sitter overview

`GET /api/me/dashboard` requires a sitter role and derives its response from one DB read snapshot. It includes `asOf`, the Asia/Tashkent `localDate`, profile presence, per-service moderation/test status and missing fields, balance/threshold eligibility, pending/active/disputed counters, and active animal count. An elapsed pending deadline is excluded from the pending counter without claiming that the overview itself performs an expiry mutation. Accepted bookings are not counted as actual active care.

`today` and `upcoming` each contain at most five chronological metadata items and `hasMore`; the main bookings index remains the full list. Today uses UTC+05 day boundaries and also keeps overdue active care visible for resolution. Items include stored participant display name, service, status, animal names, dates and overdue flag, without addresses, care notes, contact information or media. Low balance hides no existing obligation. Identity status is explicitly `not_integrated` until the deferred MyID work, and TEST listing approval is not identity verification.

### Device delivery acknowledgement

`POST /api/conversations/{id}/received` accepts a `throughId` that exists in that conversation. Only participants may acknowledge; foreign conversation/message IDs and zero/future IDs are rejected. Delivery and read watermarks are monotonic across devices, and read implies delivery. Conversation summaries expose `peerDeliveredThrough` alongside `peerReadThrough`. A received acknowledgement never reduces unread counts; only the existing read endpoint advances the read watermark. Migration 13 preserves old read markers and adds separate delivery state.

The app acknowledges only incoming message IDs it actually fetched, independently of rendering a visible read receipt. Receipt failure does not block message display or create a send error; a later poll retries the highest fetched incoming ID. Local outgoing sends do not advance this watermark. Bubbles distinguish Sent, Delivered and Read; read remains tied to a visible, bottom-scrolled conversation.


### Booking care journal (local/test, migration 14)

`GET /api/bookings/{id}/care?day=YYYY-MM-DD` returns the server date in Asia/Tashkent, participant role, write capabilities, frozen original booking instructions and pets, current customer instruction version and daily sitter reports. Omitting day selects the server's today; future/invalid/repeated/unknown queries are rejected. No entry means unreported, not completed or skipped. Accepted/active/completed/disputed/cancelled parties can read; unrelated or blocked accounts cannot. Balance does not revoke existing care access.

`POST /api/bookings/{id}/care` requires exactly `petId`, `kind`, `day`, `category`, `revision`, `requestId`, `payload`. `kind=instructions` uses empty day/category and payload keys `food`, `water`, `walk`, `medicine`, `other`, `reason`. Each category describes instructions and schedule in free text (up to 2000 characters); reason is required (500). Only the customer of an accepted/active booking can append instructions. They do not replace the original quote or change price/dates.

`kind=report` uses the server's current Tashkent date, one of those five categories, and `{state: done|skipped|undone, note}`. Only the active booking's sitter may report. Notes are required for skipped/undone or a correction; an initial undone without a previous report is rejected. Reports are self-reported daily category summaries, not independent service verification. Video and scheduled per-occurrence tasks remain separate work.

Revision 0 creates a first entry; later writes require the exact current revision. Transactional CAS and actor/request ID deduplication prevent double writes. An exact known retry returns its original entry even after completion; changed content with the same ID conflicts. New writes are limited to 60/minute per account. All records and their UTC times are immutable; corrections append. Generic audit stores record IDs, not care/medical text. `GET .../care/history?before=id` returns 30 entries with a cursor, newest first. Mobile retry requests are encrypted and scoped to account, API origin and booking. Device time never authorizes a report; server date is refreshed on resume and every visible minute.

Chat and care writes publish a single recipient-owned in-app notice in the same transaction. Kinds `conversation` and `care` use validated 32-hex internal conversation/booking targets. `reason` is empty: message text, care details and media are never copied. Known retries do not emit duplicates; notice failure rolls back the originating write. Opening a notice marks that notice read, then the destination API rechecks the session and ownership. It does not bypass chat read visibility or grant care edit permission. Existing records are not backfilled. External push remains disabled/pending.
### Immutable booking reviews (local/test)

Migration 15 adds one review per completed booking, immutable content and identity, append-only history and stable request deduplication. `GET /api/bookings/{id}/review` is participant-only and returns `review`, `canCreate`, `canWithdraw`, `canRestore`, and `canEdit=false`. Only the booking customer can submit; sitter/self/foreign/pending requests are rejected.

`POST /api/bookings/{id}/review` requires exactly `stars` (integer 1–5), `text` (up to 2000 characters, optional empty content), `revision` (0 initially), `action` (`save`, `withdraw`, `restore`), and stable `requestId`. A first save is final: no editing period exists. Replaying identical content with the same key is safe; any later save or changed key payload conflicts. Withdrawal/restoration only changes public visibility and must carry the original text/rating. Restoration never clears moderator hiding. Current revisions use CAS. Mobile persists the exact pending request in account/origin/booking-scoped encrypted storage before sending; uncertain submissions lock the editor until retry or explicit draft clearing.

Anonymous `GET /api/sitters/{URL-encoded-listing-id}/reviews?before=<id>` returns up to 20 visible reviews, `nextCursor`, genuine review `count` and average `rating` rounded to one decimal. Public items exclude booking/account identifiers. TEST reviews are labelled in local/test and excluded from reputation in every environment; production excludes TEST rows completely. Discovery eligibility still controls public listing access. Hidden and author-withdrawn reviews are excluded from both list and aggregate; catalogs use the same calculation. No client-local draft contributes to ratings.

Existing admin authentication protects `GET /api/admin/reviews`, `GET /api/admin/reviews/{id}/history?before=<revision>` and `POST /api/admin/reviews/{id}/moderate`. Moderation requires `revision`, stable `requestId`, boolean `hidden` and nonempty `reason` (max 500). It changes visibility only, with an immutable history entry and audit. Cursor parameters are strict and pages contain at most 20 rows. Individual operator roles and user appeals remain separate unfinished tasks. Production booking/review creation remains gated with booking rollout; this does not enable production demo reviews.

### Listing edits with outstanding care

Listing writes serialize with booking acceptance. Accepted, active and disputed bookings preserve their frozen price/address even if the listing is paused or archived. While such residential care is outstanding, listing/profile/admin edits cannot change housing type or replace an agreed care location. Boarding capacity cannot fall below peak occupancy of outstanding intervals; adjacent end/start boundaries do not overlap. Re-adding an archived listing applies the same check. Conflicts return 409 without consuming account/listing revisions. Price changes for future bookings and visibility pause/archive remain possible, and existing participants can still start/complete their agreed care. An unresolved old booking is deliberately retained as an obligation until completion or reviewed resolution.

### Private support tickets (migration 16)

Authenticated owners use `GET/POST /api/support` and `GET/POST /api/support/{32-hex-id}`. Either booking participant can create their own private ticket; a booking link does not grant the other participant access. A ticket has subject (1–120), topic (`general`, `booking`, `payment`, `account`, `safety`), optional owned booking ID, state and revision. Booking topic requires a booking. Messages contain text (up to 4000), optional validated PNG/JPEG/WebP image (3 MB), server timestamp and explicit `owner`/`support` author role. No operator impersonation is possible.

Create requires `subject`, `topic`, `bookingId`, `text`, `image`, `revision=0`, `action=reply`, stable `requestId`; the only optional field is `target` described below. Subsequent writes omit the first three fields and `target`, and require the current revision. Admin uses `/api/admin/support` and `/api/admin/support/{id}` under existing admin authentication; admins cannot create on an owner's behalf. Reply sets `waiting_user`, resolve requires a reason and sets `resolved`; an owner reply reopens the ticket. Closing support never changes booking state, commission, balance or a dispute decision. Dedicated disputes and operator assignment/roles have separate APIs; formal appeals remain open.

Messages and ticket identity are immutable. Exact request retries are deduplicated before quota/CAS checks; changed payload with a reused ID conflicts. Owner writes are limited to 10/minute, admin to 30/minute. Reply, history, audit and owner notice commit atomically. `support` notices contain only the target/status, no text/image. Mobile retries persist exact payload in encrypted account/origin/thread-scoped storage; new-ticket retries retain their original booking context across restart.

Lists support strict `before` sequence and optional `status`, with 20 rows/page. Details return the latest 20 messages in chronological order and a cursor for older messages. `/support/{id}/messages/{message-id}/image` (and admin equivalent) returns authenticated JSON `{image: base64}` on explicit request; no public media URL exists. Admin image reads are audited. Historical account `support` entries remain a separately labelled read-only owner archive (`legacyItems` on first list page); no delivery status or operator reply is fabricated. Android gallery picker interruption/recovery and full unsent draft persistence remain under M124/M139; support drafts are persisted when Send is pressed, not on each keystroke.

Mobile support pages are bound to their original API/ticket/report target/controller. Reusing a page with another source replaces private state; obsolete load, create, picker completion and navigation cannot populate that new source. Session invalidation hides history on rebuild, without claiming instant removal of already rendered pixels. A supplied controller must match the API, ticket and target.

Before replacing visible support history, the client validates the full page: at most 20 rows, ticket identity/status/nonnegative revision, bounded Unicode code-point text, timestamps, ordered unique numeric message IDs and valid backwards pagination. A detail response must match the requested ticket and cannot regress its known revision. A send acknowledgement must advance beyond the submitted revision before the pending retry is cleared. Malformed responses preserve the last valid history and the original encrypted retry payload/request ID; they never imply a successful send. Historical optional resolution snapshots retain their separate safe-rendering fallback. This does not change the wire contract or add automatic mutation retries.

### Public content reports through support (migration 26)

Ticket creation may include exactly `target: {kind: "listing"|"review", id: string}`. A listing ID identifies both the listing and its public sitter profile; review IDs are positive decimal strings. Reports require nonblank reason text even with an image. Client snapshots, unknown kinds/fields, null targets and changing a target on a subsequent reply are rejected with 400. The server resolves a currently published, environment-visible source inside the creation transaction; absent, hidden, withdrawn or ineligible content returns 404. TEST content is never resolved in production.

The immutable `support_targets` record stores source kind/ID, capture time and a server-selected public-text snapshot/revision. Listing snapshots include public display name, description, service, prices/species/capacity/experience and TEST marker. Review snapshots include public author name, stars, text, revision/times and listing ID. No private account, booking identity, exact address or media bytes are copied. UPDATE/DELETE/REPLACE are blocked by database triggers. Snapshots survive later source edits/hiding; this is not an archive of the original image/video. Users can attach an image through the existing private support attachment route.

Detail/reply results include a top-level `target` object with `kind`, `id`, `snapshot`, `capturedAt`, or null for ordinary tickets. Lists omit snapshots. Only the ticket owner and existing authorized support/administrator roles can read it; admin detail disclosure requires the existing committed audit. Other users and moderation/finance roles gain no support access. Report creation, source snapshot, message, retry record, quota and audit share one transaction. Exact retries recover the original ticket even after its source becomes hidden; changed target/body with the same request ID returns 409. Submission never automatically changes publication, review rating, booking or money.

Mobile listing/profile and public review screens open this form with a fixed target. Encrypted retry storage is additionally scoped to target kind/ID; retries keep the original target and reason. Support and review refreshes reject obsolete sessions; report controls cannot navigate after a session replacement. The admin thread displays source identity and historical text as inert text. Closing/reopening the thread does not overturn a moderation decision. Decision-linked appeals and immutable closure snapshots are described below. Decision-bound closure and support-to-administrator queue handoff are specified below. Private-media reports/evidence retention, dispute appeals and operational acceptance remain M090 work; these increments do not close that parent item.

### Disputes and repeat incidents (local/test, migration 17)

`GET /api/bookings/{id}/dispute` returns server time, booking revision, case state, refundable commission and capabilities. Accepted bookings show a contact reminder at 15 minutes and permit a no-show report at 30 minutes after scheduled start; active bookings permit a service dispute. Phone time cannot authorize either. A participant can open one case per booking with `POST` carrying exactly `action=report`, `kind=no_show|service`, `revision=0`, `bookingRevision`, required `text` (4000), optional validated image and stable `requestId`. A new case atomically changes booking status to `disputed`, freezes start/complete, sets a 48-hour review deadline, appends immutable private evidence and publishes a generic booking notice. No money moves on a report. Deadline expiry is an overdue flag, never an automatic adjudication.

While open, either participant may append their own evidence with `action=evidence`, current case and booking revisions, the same kind, required text, optional image and a new stable request ID. Evidence is visible only to its author and authenticated admins; shared admin decisions are visible to both parties. The private image path is `/bookings/{id}/dispute/evidence/{eventId}/image`, returning JSON `{image: base64}` after ownership checks. Detail pagination uses strict `before` and 20 visible messages; no original complaint text/image is copied to notices or generic audit. Write limit is 10/minute per owner. Encrypted mobile retry payloads retain original action/content/revisions after restart; clearing a retry draft never closes a case.

Admin `GET /api/admin/disputes?status=open|resolved&before=seq`, detail `/api/admin/disputes/{bookingId}`, and private evidence `/evidence/{eventId}/image` use existing admin authentication. Detail includes both role identities and recorded start/complete confirmations for evidence review. `POST .../{bookingId}/resolve` requires `revision`, `bookingRevision`, `requestId`, `outcome`, `reason` (1000; visible to both parties), `fault=none|customer|sitter`, boolean `emergency`, and integer `refundMinor`. Outcomes:

- `not_started`: cancel and restore all remaining actually charged commission to the sitter's internal balance. In a no-show case, a named responsible party creates one confirmed incident; an emergency excludes it from repeat counts.
- `continue`: restore the case's prior accepted/active state, with zero refund, no fault and no emergency flag. Existing start/end time guards still apply; this does not invent handover confirmations or extend dates.
- `cancel_service`: service-dispute-only cancellation; reasoned refund from zero through remaining charged commission, no no-show attribution. This does not refund the customer's direct service payment.

Decision, commission compensation, immutable evidence/audit, booking transition, incidents and notices share one transaction. Stale case/booking versions conflict; exact retries return the current saved result. Concurrent operators cannot refund twice. The existing unique `booking:{id}:refund` journal source prevents duplicate compensation. Resolved decisions are immutable; appeals/manual correction remain separate work. No card withdrawal, payout or customer payment reversal exists.

Confirmed accepted-booking cancellations inside 24 hours are recorded automatically. Migration 17 reconstructs prior accepted-to-cancelled events using exact integer microsecond differences (versioned migration helper), not floating date subtraction. Each booking/account pair is unique. `/api/admin/incidents?before=seq` shows a rolling inclusive 30-day distinct-booking count and `reviewRequired` at 3; no automatic fine/block follows. Only actual late cancellations and explicitly confirmed no-shows count. Admin `/incidents/{bookingId}/{userId}/excuse` requires revision, stable request ID, boolean `excused` and reason; it toggles emergency exclusion and appends immutable history, available at `/history?before=id`. It never changes money. Historical emergency status is not inferred from free text; operators can record an exception.

Operator staffing, assignment and alert delivery remain M092/M096; the UI records and exposes the 48-hour obligation but cannot guarantee human response. Automatic push/reminder delivery remains M081–M085. Live native end-to-end handover testing remains separately blocked (M055); no new live preview booking was created for this implementation.


## Private daily videos (schema 18, local/test)

- `GET /api/bookings/{id}/videos?day=YYYY-MM-DD`: participant-scoped metadata, immutable booking pet names, server UTC/Tashkent day and slot capabilities. Omitted day uses the server's today; no future dates. A missing report means not submitted, never proof that care did/did not occur.
- `POST /api/bookings/{id}/videos?petId=...&day=...&slot=morning|evening&requestId=...` accepts raw MP4/MOV bytes. It requires one decimal Content-Length from 12 to 33,554,432 and one Content-Type of video/mp4, video/quicktime or application/octet-stream. Ambiguous length or any Transfer-Encoding header returns 400. A length outside the range returns 413 and an unsupported or repeated media type returns 415. The complete body must arrive within 60 seconds or the upload returns 408. The active assigned sitter has six attempts per minute, with two simultaneous transfers or decoders per process. The server measures the video duration and submission time.
- `GET /api/bookings/{id}/videos/{videoId}/playback|poster`: current participant bearer session required for every request. Single byte Range supported (206; invalid range 416), private/no-store, no public paths or token query URLs. Upload metadata contains no filesystem paths or playback tokens. Other accounts cannot enumerate files.

Slots are half-open 07:00–11:00 and 18:00–22:00, Asia/Tashkent, on the current server calendar date. Both preflight and publication recheck active ownership and the window; finishing after closure is rejected. 10 and 60 seconds are inclusive. Exactly one immutable report per booking/pet/day/slot. Stable request IDs bind booking, pet, date, slot and SHA-256 source bytes. An exact committed retry can recover after the window closes, but another payload conflicts. Parallel identical retries publish one report, one directory and one notice. Other state/slot conflicts do not charge money or modify care checklist entries.

The actual source is probed and fully decoded: one H.264/HEVC video stream, up to 1080p/60fps, finite measured duration. Output is bounded H.264/AAC MP4 plus JPEG poster, stripped metadata; source files are temporary. Encoding occurs outside the SQLite write lock; final ownership, slot and state checks, audit and notification commit atomically. Files are flushed before references commit. Failed publication removes only this request's private directory; crash-orphan reconciliation remains M104. Filesystem and SQLite cannot form one ACID transaction, so orphan reconciliation and verified media backups are release gates.

The mobile outbox encrypts original bytes and the exact retry identity, bound to API origin/account/booking, clears on logout, and never marks uploaded before server acknowledgement. Cancel interrupts transfer but cannot retract a request already committed; refresh/retry recovers its result. Server history can be reopened by day, with authenticated poster and playback. Durable picker intent now requires explicit re-selection after process death; native acceptance, real-device codec/playback and iOS verification remain M078; no successful native active-booking upload is claimed. Retention and audited administrator viewing use the schema 19 rules below. Hosted APIs retain the existing booking release gate.


Mobile video and missed-report explanation outboxes are restored independently. Exact local field sets, request identity, date/slot, timestamp, explanation type/length and bounded media encoding must validate before publication. A format/authentication failure preserves the damaged file and the valid companion. Until both stores restore, new drafts and retry POST/upload are disabled; a retained overview cannot open the explanation editor either. Each damaged draft has its own confirmed local-clear action; clearing one forces both stores to be read again rather than bypassing an unread companion. Failed deletion remains a visible storage error. Plain storage availability errors allow refresh without treating the file as malformed. Recovery UI is tested in Uzbek, English and Russian at 320px/2x text; encrypted temporary-file integration does not replace native acceptance.

After a valid video or explanation acknowledgement and successful local draft deletion, an unsuccessful overview refresh is a confirmed-save/refresh-needed state, not a failed submission. The UI hides stale report status and shows a localized refresh notice. Further draft creation, picker intents and retries remain disabled until a validated overview for the acknowledged request’s day loads. An explicit request for another day cannot clear that requirement. The companion outbox remains unchanged. Invalid acknowledgements and failed local deletion retain the original request for an idempotent retry instead; no new confirmation is inferred from an HTTP success alone.

### Video retention and operator oversight (schema 19)

`available`/`expiresAt` accompany video metadata. Completed/cancelled reports expire exactly 30 days after the later of the terminal booking update or dispute resolution. Active/disputed service has no expiry; an open dispute holds media. `GET playback|poster` returns 410 after expiry, including before physical cleanup. Expiry is irrevocably recorded in `video_retirements`; immutable booking/video records remain. Cleanup commits the retirement before deleting only known private derivatives, retries failed deletion and audits successful retirement/purge. Unknown files and symbolic links are preserved for investigation.

`GET /api/admin/bookings/{id}/videos?day=YYYY-MM-DD` and `.../{videoId}/playback|poster` require the existing HttpOnly admin session; client bearer credentials cannot access this namespace. Metadata and each media access are audited. Administrator upload/delete/status overrides are absent. Individual support/moderation/finance privileges and MFA remain M092; this endpoint uses the existing administrator authority.

Backup creation holds the same filesystem lock as media retirement and excludes retired/expired references, while preserving report metadata. Manifests bind the snapshot and referenced file hashes. Managed backup bundles expire at the earlier of their existing 14-day DB backup limit and any included video's expiry; only verified generated bundles are pruned. New readonly snapshot verification uses SQLite immutable mode to avoid stray WAL/SHM files. Offsite/manual copies require operational retention enforcement (M115).

The phone stores video outboxes separately from wallet evidence. Successful authenticated video-list refresh supplies the timestamp for new draft files and deletes video drafts aged 30 days; it never uses a changed phone clock to authorize upload. Logout removes both draft namespaces. Expired server videos show history without thumbnail/playback. Picker copies in the app's temporary directory are removed only after encrypted draft persistence; external gallery originals are never removed. OS-held or process-interrupted transient caches still require the M078/M104 device/crash checks; no arbitrary cache path or original is deleted.


### Missed video follow-up (schema 20)

A second participant's start confirmation atomically schedules up to two checks per service calendar date, using the actual activation time and the frozen planned service end. Only windows intersecting that service interval apply: starting after 11:00 creates no morning obligation for that date. A window partly overlapping care retains its normal 11:00/22:00 deadline; a reminder scheduled before activation becomes due at activation. Early completion or a dispute stops future windows based on immutable event time, not later administrative updates. An unfinished checklist is not evidence that care occurred or failed.

The bounded local/test worker sends `care/video_reminder` to the sitter from 30 minutes before deadline, and `care/video_missing` to both participants after deadline if any booked animal still lacks that slot's video. Durable schedule/check rows and unique notification source keys share a transaction. Restart catches up missed checks; it suppresses already-stale pre-deadline reminders and alerts more than 30 days old. A saved video suppresses its missing status. No incident, penalty, refund, booking state or wallet entry is created. External device push remains M081–M085; these are authenticated in-app notices.

`GET .../videos` also returns `followups`: slot, dueAt, missingPetIds, canExplain and immutable explanations (petId, reason, emergency, created). Participants and the audited admin video viewer can read these. `POST /api/bookings/{id}/videos/explanations` accepts exactly petId, day, slot, reason (1–1000 characters after trimming), emergency (boolean), requestId. Only the assigned sitter can explain a missing, elapsed, applicable window. One immutable explanation per pet/day/slot; exact retries return `{ok:true}`, changed retry keys or duplicate explanations conflict (409), another participant is forbidden (403), another account sees 404. Submission and a generic customer notice commit together; private reason text is absent from notification payloads and audit metadata. Further updates/evidence go through the booking-linked private support thread.

The app keeps a separate encrypted explanation outbox with exact-ID retry after an uncertain response. A picker intent is saved before launching camera/gallery; process death shows an interrupted selection and requires the user to reselect, rather than consuming an unscoped global picker result from another flow. Capture completion stays bound to the original pet/date/slot even after a date refresh. Clearing either draft cannot delete a server report/explanation. Native camera/process-death and real iPhone acceptance remain M078/M139.


Legacy `/api/admin/users/{id}/messages` reads now audit the authenticated operator identity before returning the transcript. Legacy replies always return `senderRole: support`, regardless of submitted `senderRole`/`mine`; operator reply, message deletion and profile moderation audits name the actual authenticated username. Administrator cookie credentials do not authorize participant `/api/conversations` routes. New support threads similarly expose server-owned `authorRole: support`. Schema24 adds named operator provisioning and least-privilege roles as described below; MFA and hosted operator acceptance remain M092.

Each authorized `GET /api/admin/support/{id}` page commits a `support-view` audit before returning private text. The record contains the authenticated operator, ticket ID, optional numeric `before` cursor and UTC time; it does not copy the subject, body, photo, phone or address. Failure to commit the audit fails the read without disclosing the transcript. Owner reads, unauthorized reads and missing tickets do not create operator-view records. This leaves ticket state/revision, messages, notices and financial records unchanged. Private support images retain their separate `support-image-view` audit; audit retention and external review remain release work.

The same commit-before-disclosure rule applies to `GET /api/admin/topups/{id}/receipt`, `/history`, and `/history/{revision}/receipt`, with `topup-receipt-view`, `topup-history-view` and `topup-history-receipt-view` actions. Targets contain only top-up ID and numeric evidence revision or history cursor; receipt bytes, recipient/payer data, reference and phone are excluded. Each read uses one transaction for ownership/evidence and audit; failure rolls it back. Owner endpoints remain owner-scoped and do not create operator audit records. History accepts only one optional `before` value (0–999999999); receipt endpoints accept no query fields. Duplicate, empty, unknown or invalid parameters return400. Reading evidence never credits a top-up or changes the balance/history.

`GET /api/admin/reviews` includes hidden/withdrawn review text and therefore audits each page as `review-list-view`; `/api/admin/reviews/{id}/history` audits `review-history-view`. Metadata is only the optional numeric cursor and, for history, review ID. Read/audit commit before replying; audit failure discloses no review or moderation reason. Existing support/moderation/finance/administrator allowlists are unchanged. This expands specific private-read coverage, not a claim that every possible operator action or audit-retention obligation is complete.

### Erroneous top-up correction (schema 21)

`POST /api/admin/topups/{id}/corrections` accepts exactly `amountMinor` (positive integer UZS hundredths, at most 100,000,000,000), `reason` (nonblank, at most 1000 characters, visible to the sitter), `requestId` (nonblank, at most 100 characters), and `expectedCorrectedMinor` (the cumulative correction amount from the loaded history). The authenticated admin identity is server-owned. Only an approved top-up with a matching original positive ledger entry can be corrected; accumulated corrections cannot exceed that original credit. The current spendable balance must cover the whole debit: insufficient balance returns 409 with no debt or partial debit, and must be handled through support separately.

One immediate transaction appends an immutable negative `topup_correction` ledger entry, immutable source/entry linkage, actor/time/reason audit and an owner notice (`wallet_topup/corrected`). Original receipt, incoming reference, approval and positive entry remain unchanged. Exact retries, including after a lost response, return the same correction (200); changed payload/actor or stale cumulative amount returns 409. Missing source is 404, malformed fields 400, client credentials cannot access the admin namespace (401). A later deposit does not increase the correction ceiling of an earlier top-up. This is an accounting correction, not a withdrawal, card refund, customer service payment or commission refund.

`GET /api/admin/topups/{id}/corrections` and owner-only `/api/wallet/topups/{id}/corrections` return `items`, `nextCursor`, `correctedMinor`, `originalAmountMinor`, `balanceMinor`, `transferReference`. Each item contains id, topupId, originalEntryId, entryId, amountMinor, reason and created; actor and transfer reference are visible only to admin (owner transferReference is null). Pages contain 20 records, newest `(created,id)` first; `?before={correctionId}` is validated against that same top-up. `POST` to the owner route is 405. `/api/wallet` correction entries additionally include `topupId` for navigation; no client mutation is offered. Admin forms freeze uncertain request payloads and explicitly reload source history before a new correction. The app offers read-only paginated correction history with retry and distinguishes corrections from top-up credits.

### Listing publication checks

Listing publication completeness is rechecked at administrator approval, including legacy persisted accounts: nonblank first/last names up to 100 characters, a valid profile photo, integer experience 0–80, nonblank description up to 4000, supported housing and up to 9 valid home photos. Boarding/personal require home photos; home visits permit an absent legacy homePhotos field and expose an empty list. Invalid completeness returns 409 without changing review revision, audit or notifications. Actual images are decoded before committing approval. Local TEST moderation never grants MyID verification, and production approval/publication remains closed pending M038.

### Shared JSON transport limits

The shared HTTP/WSGI handler admits a request target of up to 4,096 UTF-8 bytes and up to 32 ampersand-separated query fields. Longer targets return 414 and excess fields return 400 before opening a database transaction. Each endpoint still enforces its own smaller field allowlist. A hosting proxy can reject an oversized raw request line earlier. The JSON body scanner counts opening containers and commas outside quoted strings. More than 65,536 of these structural tokens returns HTTP 413 before the JSON decoder allocates the object graph. The existing byte and nesting limits also apply.

All JSON mutation bodies require exactly one decimal Content-Length (1–32,000,000 bytes), exactly one Content-Type with media type application/json, UTF-8 and a top-level object. Transfer-Encoding is not accepted on these API routes. Duplicate keys (including escaped-equivalent keys), NaN/Infinity, overflowing floats, nesting beyond 64 containers and incomplete/malformed JSON return 400. Wrong media type returns 415; a zero/oversize declared body returns 413. Up to two readers per process hold the read/decode permit; contention after one second returns 503. The body is read in 64 KiB chunks with a 60-second elapsed budget and a 30-second maximum socket wait for local HTTP; timeout returns 408. Invalid/partial bodies close the local HTTP connection instead of reusing unread bytes. Hosted WSGI shares validation and elapsed checks, but interruption of a blocked WSGI read depends on the proxy/server transport timeout; real hosted configuration acceptance remains M113. Video uploads retain their separate binary transport, validation and limits.

Schema 22 preserves existing operator audit rows and permits append only: UPDATE, DELETE and replacement of an existing identity abort. Audit failures roll back their caller's business transaction. This protects against accidental application SQL mutation, not a database administrator who can change the schema/files. Named operator roles exist in schema24. MFA, full before/after event coverage, retention exceptions and external tamper evidence remain M092/M097/M108 work.


### Named operators and aggregate reports (schema 23–24)

`GET /api/admin/me` returns `{username, role, panels}` from a live enabled grant joined to the current administrator credential. Missing/revoked sessions return 401; authenticated disallowed methods/routes return 403. Support can read/reply to support tickets; moderation can review listings, reviews and reported chat; finance can review/correct top-ups and read financial aggregates; administrator retains the broader administration routes. Unlisted limited-role routes fail closed. Credential and permission changes revoke sessions. `manage_operators.py` requires an existing enabled administrator's password in a trusted console; audit includes the actual actor, reason and before/after role/enabled state, never passwords/hashes. Transaction-bound revalidation for in-flight requests is described below; MFA and complete hosted/native role acceptance remain release work.

`GET /api/admin/metrics` and `GET /api/admin/metrics.csv` are finance/administrator-only, accept no query parameters and audit the actual operator/scope before replying. Finance receives all-time wallet ledger sums (credit/commission/refund/correction and total current balances), top-up status counts and oldest pending age. Administrator also receives booking/support/dispute statuses, overdue dispute count, oldest open support age, and first support response mean/count for tickets that received a response. Empty ages/means are null. JSON money is decimal integer strings in hundredths of UZS; counts/seconds are integers. CSV is UTF-8 BOM, fixed metric/value/unit/as_of_utc columns, attachment, no-store and nosniff. Each download is a fresh snapshot. No user identifiers, addresses, receipts, incoming references or message text are exported. Top-up rejection is not a bank transfer failure; these reports do not calculate customer service payments, fiscal liability or platform profit.

### Staff work queue (schema 25)

Support/moderation work metadata is separate from source replies and decisions. Kinds: `support` (ticket hex ID), `listing` (owner:service), `chat_report` (positive report ID). Administrators access all kinds; support accesses support; moderation accesses listing/chat_report; finance and customer credentials cannot access this queue. Targets in paths must be URL-encoded. `GET /api/admin/work-queue?kind=...&filter=all|mine|unassigned|overdue` returns `{kind,filter,items,nextCursor}`, each item containing `source` (target/title/status/revision/active) and `assignment` (assignee/dueAt/revision/updatedBy/updated/assigneeActive/overdue). Only non-resolved tickets, pending listings and open reports appear. Pages have 20 entries ordered by stable target, not by age; `after=nextCursor` continues the same kind/filter. Duplicate/unknown query fields or invalid cursors return 400.

`GET /api/admin/work-queue/{kind}/{target}` also returns immutable assignment history in `items`: id/revision/actor/reason/created/before/after. `before=nextCursor` reads older history, 20 rows in descending event ID. Closed sources remain readable; source closure does not erase assignment/history. A disabled/deleted/ineligible assignee is displayed with assigneeActive=false rather than silently reassigning the work. Administrator-only `GET /api/admin/work-queue/operators?kind=...` lists enabled eligible usernames/roles.

`POST /api/admin/work-queue/{kind}/{target}` requires exactly `revision`, `sourceRevision` (nonnegative integers), `assignee` (eligible username or null), `dueAt` (timezone-aware ISO date or null), `reason` (1–1000 trimmed characters), `requestId` (stable retry identity). Dates normalize to UTC; accepted years are 2020–2100. The administrator explicitly chooses/clears a deadline; there is no implied universal SLA or automatic escalation/penalty. Limited staff can only take unassigned work themselves and cannot change its deadline or another operator's assignment. Stale assignment/source revisions, closed source, ineligible operator or changed retry payload return 409; forbidden assignment returns 403; unchanged/malformed fields return 400; unknown source 404. Up to 30 changes/minute/operator. Assignment, immutable before/after/reason event and operator audit commit atomically. Exact retry returns the original event and current assignment, even after subsequent changes. History UPDATE/DELETE and replacement through ID or either unique key abort. This is application-level immutability, not protection against a database owner altering the schema.

The panel freezes an uncertain submission and retries the identical request. A definite 400/403/409 prompts a source refresh rather than overwriting another operator. Source links open the existing support answer/listing review/chat evidence flow. Assigning work never sends a customer reply, changes a booking, credits/debits a wallet or decides moderation. Shared support deadlines, staffing, MFA and hosted/native operator acceptance remain separate release gates.

Queue, assignment-history and eligible-operator GETs now commit a minimal audit record before returning data: `work-queue-view` (kind/filter/after), `work-history-view` (kind/target/before) and `work-operators-view` (kind). The actual authenticated operator is recorded, but ticket subjects, assignment reasons and response bodies are not copied into audit. Source reads and audit are one transaction; audit failure discloses no response. Invalid or forbidden reads do not create a successful-view event. This protects private support subjects and assignment explanations in the queue as well as ticket details.


### Reasoned legacy administrator changes

`PUT /api/admin/users/{id}` now accepts only `account`, `blocked`, `_revision`, `reason`, and requires at least account or blocked. A trimmed nonblank reason of at most 1,000 characters is mandatory; invalid/missing reason or unknown fields return 400 before mutation. Existing account revision/CAS and profile completeness/media validation remain authoritative. The reason is an internal operator audit explanation, not a customer-facing moderation notice. Old admin forms without reason must reload the paired panel; they fail closed rather than silently performing unaudited changes.

Body/profile/media validation happens before BEGIN IMMEDIATE; the current row/revision is rechecked under the write lock. The authenticated actor, target, reason, old/new blocked flag, account revisions, changed top-level field names and canonical account SHA-256 are recorded atomically. Actual first/last-name values and photo hashes are included only when the profile changes. Raw photos, full addresses, pets, message bodies, passwords and session tokens are not copied into this event. Hashes identify state but cannot restore it. Audit failure rolls back the profile, revision, listing invalidation and client-session revocation together. Existing historical audit rows remain unchanged; prior minimal target strings are not retroactively converted into invented history.

`DELETE /api/admin/messages/{id}` now requires the JSON object `{reason}` (same 1–1000 character rule); extra fields are rejected. Administrator-only legacy removal serializes the source check, redaction and audit in one transaction. Before/after deleted state and text/image hashes are recorded without copying content into the audit. The existing legacy redaction still removes stored text/image and is not a new evidence-retention or appeal system. A retry against an already deleted message succeeds without another audit/mutation. Missing message returns 404; audit failure leaves the original text/image visible and unchanged. The paired panel asks for a reason and states that legacy redaction is not reversible. Wider M090/M097/M108 coverage and retention review remain open.


## In-flight authorization and login counters

After successful authentication, the request connection retains the authenticated principal and a transaction authorization callback. Each explicit BEGIN revalidates the same session, expiry, account block state and current operator route permission. For BEGIN IMMEDIATE this happens AFTER acquiring the writer lock. Current implicit INSERT/UPDATE/DELETE/REPLACE and executemany request paths first acquire an immediate transaction and revalidate. Failure rolls back before business writes. Authenticated request SQL scripts are rejected; application SQL remains fixed internal code, not a user-supplied SQL interface. Background jobs, initial login/bootstrap and independent database connections do not inherit a request principal.

This prevents a revoked/expired client from completing a slow profile save, a disabled/downgraded/recredentialed operator from completing a queued redaction, and a revoked finance operator from crediting a pending receipt. Profile revision, message evidence, balances, journal/audit/notifications remain unchanged on rejection. Existing valid requests and idempotent financial retries still use their established transactions. Authorization is checked at transaction acquisition, not continuously: a transaction that acquired its snapshot/writer lock before revocation can finish in that order. This does not cancel committed operations, rewind already sent responses, replace object ownership checks or claim every native/hosted boundary has completed acceptance.

Existing login counters remain 15 attempts per IP key per 60-second window, but now their read/increment is serialized under BEGIN IMMEDIATE. Parallel callers cannot overwrite one another's counts; expired windows reset at the exact boundary and independent keys remain independent. SMS provider/OTP delivery is still deferred. Reverse-proxy IP trust, distributed limits and full hosted abuse testing remain release work.

## Owner appeals of listing/review moderation

Support creation also accepts `target` with exactly `{kind,id,purpose,revision}`, where kind remains `listing` or `review`, purpose is `appeal`, and revision is a positive decimal **string**. The two-field `{kind,id}` public-report contract remains unchanged. No client snapshot, actor or moderation outcome is accepted. A nonblank reason in support `text` is mandatory.

The listing owner receives an `appealTarget` inside `/me/listings` moderation state only for a rejected/suspended decision with a recorded moderator and reason. A self-paused or edited listing is not such a decision. The review author receives `moderation` (reason, decision revision, decidedAt) and `appealTarget` in the owned booking-review response when the review is hidden by moderation; the other booking participant receives null for these fields. Actor identity is not disclosed. The target revision is the current listing/review object revision, which can differ from the review's original moderation-event revision.

Server capture verifies ownership, current decision and environment within the support transaction: unknown/non-owned/no-longer-appealable or TEST-in-production sources return404; stale source revision409; malformed target400. The schema26 immutable snapshot stores the decision and sourceRevision, with review text/rating for a review appeal. It remains private to the ticket owner and authorized support/administrator. Exact request retries return the original result even after a newer moderation decision; changed retry payload conflicts. The source-linked encrypted mobile draft is additionally scoped by appeal purpose and revision.

Support detail includes target `purpose` (`report` or `appeal`) and `canResolve`. Support staff may read, reply and use existing assignment workflows for appeals. Only an administrator can resolve an appeal (403 for a support operator even with a forged action); a reason is required. The panel omits resolution when canResolve=false. Submission, reply, assignment, resolution or reopening never restores/hides source content, changes rating, booking or money. A content-visibility change is performed separately through its existing audited, revision-checked moderation endpoint. Schema 27 closure linkage and support-to-administrator queue handoff are specified below. Private-media evidence custody, dispute appeals and operational acceptance remain M090 work; this is not an automatic overturn or a new appeal deadline/penalty policy.

## Mobile login publication and serialized local session writes

Only one login attempt runs per process at a time; another attempt fails instead of sharing a different phone/account's result. Health/login responses are bound to the original session version and API instance. An obsolete response or disposed OTP form cannot publish credentials. Response token/user/account shape is checked before changing local session state. SMS/provider behavior is unchanged and remains deferred.

The credential/cache publication, role cache writes, account cache writes and logout cleanup share a local serial queue. Logout invalidates active readers immediately, then removes storage after any already-started platform write settles. Login claims a new session version before persistence, clears obsolete in-memory pet/listing/image state, writes the scoped account/role/credential records, and exposes `active` only after all required writes acknowledge success. Restore waits for the entire login publication/cleanup rather than reading a partially saved session. Failed publication clears that attempt's partial local session only while it still owns the session version; it never clears a replacement account. This is fail-closed cleanup, not an atomic transaction across SharedPreferences and native secure storage or restoration of an overwritten old login.

Each queued operation rechecks its session at storage boundaries; a role change cannot finish into a new account. Idle queues release completed futures. The OTP success timer also rechecks the verified session/API before navigation. Cancellation does not revoke a server token already issued; an unpersisted token is not used and follows server expiry. Native storage failure/lifecycle acceptance remains open under M124. Tests use isolated fake HTTP/platform implementations, not the live TEST booking or an external SMS provider.

## Legacy mutation field allowlists

The following existing mutations reject unexpected JSON keys or any URL query with400, before media decoding or business writes. Existing required-field validation, ownership, revision conflicts and retry semantics remain authoritative; missing revision still uses the endpoint's existing status (e.g.428). Clients must not echo full GET responses into these mutations.

| Mutation | Accepted keys |
| --- | --- |
| `PUT /admin/platform-settings` | version, commissionBps, qrImage, testOnly, reason, recipientName, paymentInstructions, qrActive |
| `POST /wallet/topups` | amountMinor, receipt, requestId, payerReference, paidAt, qrVersion, termsVersion, acceptNonRefundable |
| `POST /wallet/topups/{id}/amend` | The create keys plus revision |
| `POST /admin/topups/{id}/review` | decision, reason, revision, transferReference, receivedAmountMinor, fundsVerified |
| `POST /me/listings/{service}/archive` | _revision |
| `POST /admin/listings/{owner}/{service}/review` | decision, reason, testOnly, _revision |
| `POST /admin/chat-reports/{id}/review` | revision, reason, decision |

Paths above are relative to `/api`. Optional existing fields stay optional; the allowlist is not permission to bypass incoming-funds verification, change a receipt owner, grant verification, select an audit actor, override a balance, or apply an unsupported outcome. The current app/admin send these accepted envelopes. Unknown fields were formerly ignored on these legacy routes; they now fail explicitly. Valid original retries still deduplicate, and a rejected envelope writes no financial/evidence/moderation/audit state.

## Additional private operator read audit

Account/listing indexes, booking indexes, chat-report indexes, dispute lists/details and incident lists/history commit an audit record before returning data. Source reads and audit share the transaction; an audit failure returns no private response and rolls back the read event. Records identify the authenticated operator, endpoint scope, validated status/bucket/role/service and stable ID/numeric cursor where applicable. Account/booking search is recorded only as `searchPresent`; raw search terms (which may contain a phone or name), subjects, report/evidence text, images and credentials are not copied into audit.

Actions are `admin-users-index`, `admin-listings-index`, `admin-booking-index`, `chat-report-list`, `dispute-list-view`, `dispute-detail-view`, `incident-list-view`, and `incident-history-view`. Existing audited detail/image routes retain their actions. Participant dispute reads do not create operator events. Existing role allowlists remain unchanged. Chat-report listing accepts only one optional `status` and one `before`; unknown/duplicate/blank-invalid parameters fail400. An audit read does not change booking, finance, dispute, incident or moderation state. Retention, external audit integrity and full operational coverage remain separate release work.

The same rule covers `support-list-view` (status/before), `topup-list-view` (status/cursor), `topup-corrections-view` (topupId/before), `platform-settings-view` (version) and `platform-settings-history-view` (before). Payment references, owner names/phones, correction reasons, recipient QR and instructions are never copied into these audit events. Top-up listing now accepts only one optional status and cursor, rejects unknown/duplicate fields and empty/invalid cursors, and preserves owner filtering. Current platform-settings GET accepts no query. No audit-read path credits/debits money or changes settings. Participant support/finance reads retain their ownership rules and do not become operator audit events.

## Mobile private-image lifecycle

Support attachments, chat images and booking pet photos/passports use explicit authenticated reads bound to the original API instance, session version, exact endpoint and widget generation. Reusing a widget for a different message/animal clears its previous bytes and invalidates the old request. A late response/error/finally cannot replace the new source or its busy state. Changing only the endpoint cannot revive an expired account; API changes must match the active session. Repeated taps while a read is pending do not issue another GET. Failed base64/format decoding has a safe retry UI rather than exposing raw server errors or throwing through the page.

Images are not fetched automatically and their bytes are not written to a new persistent cache. Rebuilding an expired widget hides its old content; normal navigation/session cleanup still owns removal of already rendered routes and Flutter's image cache. This is not a claim of instantaneous pixel erasure without a rebuild, cancellation of bytes already in transit, screenshot prevention or completed physical-device acceptance.

## Transient database contention and request diagnostics

SQLite BUSY/LOCKED primary or extended result codes now produce HTTP503 with a generic user-facing message. Other operational/storage failures remain HTTP500 with no raw SQL/path details. A 503 is not proof that no earlier transaction in a multi-stage request committed; retry a financial/booking/message mutation only using its original idempotency identity and payload. No automatic financial replay was added.

Native and WSGI handlers emit one `event=http` JSON record per dispatched request with allowlisted `method`, coarse `group`, numeric `status`, `durationMs` and `outcome`. Outcomes are ok, rejected, invalid_input, database_busy, media_busy, disconnected or server_error. Zero status means no response status was prepared before disconnection. Duration covers application dispatch/response preparation, not proxy queues or delivery of all bytes to the client. Logs omit raw paths/IDs, queries, IPs, credentials, headers, bodies and exception text. Readiness, scoped metrics and work-queue routes have fixed group labels. Existing Nginx/Gunicorn access logs are separate transport records, not extra application request counts. External collection, alerts, log retention and mobile crash reporting remain M116/M108 work.


## In-app notification acknowledgements

`GET /api/notifications` returns at most 20 newest-first owner notices, `nextCursor` (last returned decimal ID when more exist, otherwise null), and the owner's current `unreadCount`. The only permitted query is one optional `before` positive decimal ID (up to 18 digits). Empty, duplicate or unsupported filters return 400. Items include `id`, `kind`, `targetId`, `status`, `reason`, `created` and nullable `readAt`.

`POST /api/notifications/{id}/read` requires `{}` and no query. It returns `{ok:true,readAt,unreadCount}` from the committed owner-scoped write. The first read timestamp is stable on retries; the unread count is a snapshot at that transaction, so another device can change it between requests. An unknown/other-owner ID returns 404; client-supplied timestamps, counts and owner fields are rejected before mutation. Reads do not send external push or modify the source decision.

The app validates a complete page before replacing displayed history/cursor. Invalid refreshes retain the previous history and show retry. Acknowledgements update the displayed timestamp/count only after validation. For compatibility, a legacy server response containing only `{ok:true}` retains the old local count estimate until refresh; partial extended acknowledgements are rejected. New server responses are authoritative snapshots, not a continuously synchronized badge.

Loads, read receipts, errors, busy state, dialogs and internal navigation are tied to the originating API/session generation. Rebinding the page removes its owned old dialog; a session-invalid page hides history on rebuild. Listing notices create their own authenticated store rather than relying on a global instance. Unknown future kinds are inert generic notices and never URLs. Long dialog titles/content scroll at enlarged text sizes. External push, OS delivery/deep links and real-device lifecycle acceptance remain open.


## Participant chat envelopes and stale private views

Participant conversation creation accepts only `listingId`; message writes accept only `requestId`, optional `text` and optional `image`; delivery/read acknowledgement accepts only `throughId`. Blocking accepts only `blocked` and `revision`; reporting accepts only `messageId`, `reason`, `requestId`. Existing mandatory-field validation, ownership, revisions and exact-retry semantics remain unchanged. Unknown JSON keys, including caller-supplied sender/owner/status, return 400 before business/receipt/quota/notice mutation. The legacy `/api/messages` API has its separately documented compatibility contract.

Conversation index reads allow only one `before`. Message reads allow `before` or `after`, plus optional `changesAfter`; duplicates, unknown keys and invalid/empty cursors fail. Detail/image reads take no query; participant report history accepts one valid `before`. Related-booking reads retain the booking-index filter contract. Participant chat writes, support writes, review moderation and JSON booking writes reject query overrides. Binary video upload retains its explicit metadata query; it was not converted to a JSON envelope.

Mobile receipt-history/correction pages validate all display fields and cursor identity before replacing prior content. Malformed pages preserve existing history/totals with retry. Loads, receipts, dialogs, amendment navigation and finalizers retain the original API/session/top-up identity; changing only a target cannot revive an expired account. Receipt content is bounded before decoding and decode errors remain visible and retryable.

Operator profile/QR/receipt/correction/support forms and private evidence retain their source view. Late replies cannot reopen an obsolete panel, old file selections cannot replace newer attachments, and obsolete errors/finalizers do not change the current view. Selecting a QR/profile image blocks submit until its current read completes. Cancellation/removal invalidates the pending selection. Server-accepted requests still commit normally for their original principal; these UI guards neither reverse a committed operation nor substitute for server permissions.


Core account and session requests do not accept query overrides: `/api/me`, `/api/me/role`, `/api/me/dashboard`, `/api/me/listings`, `/api/me/pets/archive`, legacy `/api/messages`, `/api/admin/me`, legacy admin user details/messages/removal and the three logout routes return400 for a query after authentication/role checks. Pet archive accepts only `petId`, `archived`, `_revision`; valid one-revision retry keeps its original result. Logout and logout-all require the JSON object `{}`; unsupported fields never revoke a session. Current mobile/admin callers already send `{}`. This does not change legacy message sender-field compatibility: legacy caller-supplied sender labels remain ignored and the server determines authorship. New participant conversation writes use the strict contract above. SMS challenge/provider behavior is unchanged and deferred.


## Appeal closure decision linkage (schema27)

For an appeal, the administrator-only support detail includes `decisionContext: {version, snapshot, sourceEvent}`. `version` is a64-character SHA-256 of the server-captured current source and decision reference. A listing snapshot distinguishes current effective publication status from the last recorded moderation decision; a review snapshot separates moderator `hidden` from author `withdrawn`. `sourceRevision` and `decisionRevision` need not be equal. Missing sources are explicitly unavailable; existing original appeal snapshots remain unchanged. Current operator names, account details and private media are not copied into the resolution.

`POST /api/admin/support/{id}` with `action=resolve` on an appeal additionally requires `decisionVersion`. Missing version returns428, malformed version400 and a changed decision409 before quota/message/notice/audit changes. Ordinary replies and non-appeal closures reject this field. Existing support/administrator role checks and ticket revisions still apply. Client owners cannot supply resolution snapshots or decide an appeal.

After exact request-id/fingerprint retry validation, a new closure checks the current decision inside its write transaction. `support_resolutions` stores the snapshot and available source event reference, linked to both the immutable support target and the exact closure message. UPDATE/DELETE/REPLACE and linking to an owner reply are rejected. The support audit records the resolution message, source version and event reference. A resolution insert failure rolls back ticket state, message, request, quota, audit and notification together.

Each paginated message may contain `resolution: {snapshot, created}`. Authorized operator responses also include its `version` and `sourceEvent`; owner responses omit internal references. `sourceEvent` is an existing listing `audit:<id>` or review `review:<id>:<revision>` when present; null means no existing event could be linked and is not a fabricated decision. Historical closures before schema27 have no resolution field. Reopening and subsequent closures append separate messages/snapshots. Exact retries never replace the recorded snapshot with a later source state. No content visibility, booking, dispute or wallet mutation is implied by closure.


The operator panel serializes login/logout submissions within that tab. Starting a login invalidates the startup identity and private view before the credential request; obsolete startup responses cannot reopen the previous account. The password input is cleared at submission. A matching401 remains visible after session invalidation, while unrelated obsolete failures do not overwrite a newer view. Confirmed logout clears private panel state; this is not a cross-tab lock or MFA implementation. Server transaction authorization remains authoritative.


### Source-bound chat and validated acknowledgements

Mobile conversation inboxes, threads, report history and report dialogs are tied to their API/source and session. Changing only a target does not revive an expired session; this boundary also covers support threads. Replaced sources discard visible/editor state, stop old polling and remove only their own dialog. A late create/send/picker/report completion cannot open or clear another source. Report acknowledgement removes its own route rather than popping a newer route. Session invalidation hides history on rebuild; native picker/process-death acceptance remains open.

Incoming conversation pages are fully checked before merging: matching 32-hex conversation ID, typed role/capability/block revision/unread and receipt fields, at most 30 ordered unique numeric message IDs, bounded Unicode text, timestamps, redaction IDs and consistent message/change cursors. Inbox cursors retain the two-number activity/sequence contract. Hidden messages never render supplied text/image. Report history validates its descending 20-row page and cursor; send acknowledgements must match the requested message/reason. A message send acknowledgement must be owned by the current caller and match the original requestId before its encrypted outbox is cleared. Malformed responses preserve prior visible history/cursors and retry data. The wire contract is unchanged; test fixtures now use actual server-shaped IDs and report responses.

A poll captured before or during a local block update cannot replace the confirmed block capability afterwards. Block/discard/send storage boundaries are serialized where they conflict; an expired controller cannot clear a retry draft. Delivery/read acknowledgements require `ok:true`; false/incomplete responses remain retryable without claiming delivery/read. No automatic message/financial mutation replay is added.

### Encrypted local draft read failures

The AES-GCM draft format and owner/origin/scope binding are unchanged. Reads consume at most the configured plaintext limit plus nonce/MAC overhead and one overflow-detection byte. Truncated or oversized envelopes, failed authentication, unavailable/malformed keys and invalid/non-object JSON produce recoverable format errors without plaintext or key material in `FormatException.source`. Files are preserved and a missing key is never generated during a read. Ordinary filesystem/secure-storage availability errors and expired-session errors remain distinct; explicit recovery does not weaken owner/scope authentication or silently clear an unreadable draft. This is local recovery behavior, not key rotation, migration or native secure-storage acceptance.

### Mobile chat and care recovery

Chat restores only a complete `{text, image, requestId}` outbox with bounded text, a stable 16–100 character request ID and an optional bounded, decodable base64 image. Invalid local data is preserved without POST or editor assignment. The recovery screen can reread it or clear it after explicit confirmation; a successful clear initializes the conversation again. A failed clear does not replace the original request. Server payload and permission checks remain authoritative.

For care writes, a validated acknowledgement followed by successful local draft cleanup confirms the write independently of the subsequent overview GET. If that GET fails or is malformed, the UI reports that the entry was saved and requires an overview refresh before another write. History pagination cannot unlock that write guard. Cached history is invalidated as soon as the write is confirmed. A failed local cleanup instead retains the original request for exact idempotent retry; an unvalidated acknowledgement is never treated as success.

### Mobile support retry drafts

The mobile support retry draft is validated before populating editors or issuing a retry. Required field types, owner `reply` action, stable request ID, revision, creation context, optional confirmation fields and decodable bounded image are checked without normalizing the stored payload. An unreadable draft remains on disk and cannot be replaced by a new send; the user can retry reading it or explicitly clear it. A failed clear retains both the original payload and the visible storage error. This does not change the server wire contract, perform automatic replay or grant new support/moderation permissions.

### Support-to-administrator content handoff

This additive workflow uses existing schema25 assignment/history tables and required no additional migration beyond schema 27. For an active support ticket with an immutable listing/review target (ordinary report or appeal), a support operator may hand unassigned or self-assigned work to an enabled administrator. The administrator already has support/moderation access; this does not grant support access to finance, accounts or another role's private namespace.

- `GET /api/admin/work-queue/support/{ticketId}` adds `canEscalate` for the current actor/source/assignment. It is false for ordinary untargeted tickets, another operator's assigned work, closed tickets and other roles.
- `GET /api/admin/work-queue/support/{ticketId}/escalation-operators` is support-only and requires the same eligibility. It returns only enabled administrators' username/role. The minimal `work-escalation-operators-view` audit commits before disclosure; a failed audit returns no data.
- `POST /api/admin/work-queue/support/{ticketId}/escalate` takes exactly `{revision,sourceRevision,assignee,dueAt,reason,requestId}`. Both revisions must match current assignment/ticket state, `dueAt` must preserve the existing deadline and assignee must still be an enabled administrator. Reason is internal and required. Unknown fields/query return400, a wrong role403, stale/ineligible source/assignment/deadline/assignee409; unsupported action methods return405 after authorization.

One write transaction updates assignment, appends immutable assignment history (`after.escalated=true`), quota and a `work-escalation` audit with the actual support actor. It does not append a customer message/notice, change the ticket revision/status, decide moderation, change a booking or move money. The chosen administrator sees the item in the existing `mine` queue. An exact requestId/payload retry returns the original event even after reassignment/closure; its current assignment is returned separately. Changed payload or reusing that ID for a normal assignment conflicts. Concurrent handoffs yield one winner; audit failure rolls all effects back.

The panel preserves deadline seconds and freezes administrator/reason/revisions/requestId after an uncertain result. Definite400/403/409 requires a fresh source before another decision. Obsolete replies/errors cannot change a new panel. An empty eligible list never claims assignment. Support still cannot close an appeal: the administrator must review its current decision and use the separate version-bound resolution action. The handoff is an internal queue assignment, not an external notification, SLA acceptance, direct support-to-moderator grant, private-media custody policy or completed M090 operational acceptance.

The shared JSON body reader releases its bounded reader slot even if socket timeout inspection or restoration fails. A closed socket during timeout restoration is marked non-reusable without masking the original parse result/error; subsequent independent requests retain reader capacity. Body size, nesting, MIME, total read deadline and concurrency limits are unchanged.

### Booking source boundaries and explicit review/care acknowledgements (2026-10-30)

Review, care, dispute and video screens bind state to the API instance, booking identity and supplied controller. Replacing one creates fresh inner state; an expired API cannot be revived by only changing the booking/controller. A controller for another API/booking is refused. Owned confirmations, date pickers and video source sheets close when their originating state is disposed, without popping a newer unrelated route. Late loads, picker callbacks, errors and editor updates do not populate the replacement screen. Native process-death/playback acceptance remains separate.

Owner review GET/POST includes `bookingId`. A successful participant POST additionally includes `acknowledgement: {requestId, reviewId, revision, action}`. The receipt revision identifies the original successful mutation; the returned review can have a later revision/visibility because exact retries return current owner state. GET does not claim a write acknowledgement. The review text/rating remains immutable. The client validates source, capabilities, complete review/moderation/appeal shape and immutable content before replacing state; it clears a persisted retry only when request/action/review ID and original revision match. A newer moderation/withdrawal does not invalidate the original receipt.

Care POST returns its original entry plus `bookingId` and `requestId`; an exact retry still returns that immutable entry after later corrections. Overview/history do not expose another participant's request IDs. The client validates the entire overview and history page before replacing data, including pet ownership within the view, dates, kinds, actor roles, payload shapes, revisions, unique categories and descending history cursors. A malformed page never partially appends history. A POST acknowledgement must match booking/request/pet/day/category/kind, the next revision and server-normalized payload before clearing the encrypted retry.

These fields are additive for older clients. The updated app requires these confirmations: against an older backend it preserves the unconfirmed draft and offers retry/refresh instead of claiming success. Release the compatible backend before this app; removing confirmation validation is not a compatibility fallback. No schema migration, live booking creation, refund policy or provider call is added by this change.

Participant dispute POST now returns `acknowledgement: {requestId, messageId, revision, action, kind}` for the immutable evidence event tied to the verified request fingerprint. The original event is returned in the receipt after resolution or later evidence even when it is outside the current 20-message page. The response still contains current case state; GET has no write receipt. Opposing participant evidence remains excluded. The app validates all case/capability/money/message/cursor fields before merging a page, and matches the receipt to its persisted request before clearing evidence. Missing/malformed receipts preserve retry data and never imply a refund or adjudication.

Video upload POST adds `bookingId`/`requestId` to stored video metadata, including both replay paths. Overview remains free of upload request IDs. The client checks the original booking/request/pet/day/slot, a valid video identity, supported duration/size/dimensions and creation timestamp before deleting its encrypted copy. A replay proves the original accepted upload; it does not guarantee a subsequently expired media file is still playable.

Missing-video explanation POST returns `{ok, bookingId, requestId, petId, day, slot, reason, emergency, created}` from the committed immutable explanation row. Exact retries return the original row. Only the authenticated sitter may receive this write acknowledgement; existing participant-scoped follow-up views and retention rules remain unchanged. The app validates source/request/normalized reason/emergency before clearing an explanation draft. No new automatic fine, refund or notification policy is introduced.


### Video overview and local retry recovery (2026-10-30)

The mobile video page validates the complete GET response before replacing its prior state: booking/day, current Tashkent server clock and both half-open report windows, capabilities, unique booking pets, media metadata/retention state, missing-video follow-ups and explanations. Historical `day` remains distinct from the current policy `today`; historical browsing cannot enable uploading. Malformed or source-mismatched results preserve the last valid page and saved upload request. Raw technical exceptions are not displayed in this page. This is client contract enforcement; server ownership/window/format checks remain authoritative.

Review, care and dispute draft format failures expose an explicit local-clear action. No malformed retry is posted or silently deleted. Clearing does not delete any committed server record; a successful clear reloads server state before allowing a new write. A failed local clear retains the error and draft instead of masking it with an automatic refresh. This recovery handles malformed stored JSON/field shapes; native secure-storage, device process-death and I/O acceptance remain separate.

### Participant booking receipts and mobile agreement checks, 2026-10-31

Creating a booking returns the current participant view and an `acknowledgement` with `action=request`, `requestId`, `quoteId` and `bookingId`. A successfully processed accept, reject or cancel command includes the original request ID, booking ID, requested action, committed event action and event revision. Expiry at the deadline yields `eventAction=expire`. Replaying an exact request after a later decision returns its original event receipt beside the current booking state. GET responses omit write receipts. Deploy the compatible API before releasing the updated mobile client.

The client matches the listing, selected animals, dates, instructions and quote validity window. It checks the server's integer per-animal rates, started 24-hour periods, total and commission rounding before showing a price. An invalid quote cannot be submitted. Invalid list rows or cursors preserve the prior page. A mismatched write receipt keeps the pending request retryable. Booking detail, review, animal image and policy reads reject unexpected query parameters.

### Public photo reports and account requests

Support and administrator ticket details advertise `canRequestReportedPhoto: true` for a reported public image. On explicit click, `GET /api/admin/support/{ticket}/reported-photo` checks the current discovery eligibility, saved photo slot and SHA-256 of the approved public derivative. Success returns `ticketId`, `slot`, `sha256` and `image`. A missing ticket or photo report returns 404. A removed, changed or unavailable source returns 410. The read and the audit event share a transaction. Only a successful read records the operator, ticket, slot, digest and time. No second copy of the photograph is stored.

A new private support ticket may use the existing listing target plus `media` and `sha256`. The slot is `portrait` or `home:N` with a zero-based index. The digest identifies the bytes of the approved public JPEG shown in the app. The server checks current visibility and the slot before capturing the digest and slot in the immutable support snapshot. Missing media returns 404. A replaced photo returns 409. Exact retries retain the original ticket after later moderation. A reporter can attach evidence through the existing private support image field.

The owner can submit a privately authenticated ticket with `topic=account_deletion`, `confirmAccountRequest=true` and `bookingId=null`. The session identifies the owner. Submission and support closure are intake actions. Actual erasure, reauthentication for irreversible action, active obligations, retention, external access and recovery reconciliation are still release gates.

A repeated top-up approval confirms the original decision only for the original operator and matching revision, verified amount, reference and reason. Another operator receives 409. Rejection and clarification reject approval-only verification fields.

### Wallet evidence confirmation and account changes

A successful top-up create or amendment returns the current owner-facing `topup` and a separate `acknowledgement`. It contains the original request ID, top-up ID, evidence revision, amount in minor UZS units, QR version and SHA-256 of the submitted receipt bytes. Create uses evidence revision zero and amendment uses the submitted revision plus one. A replay after later approval retains the original evidence receipt. Owner reads omit this write confirmation. Acknowledgement confirms receipt submission. Only the manual operator review can credit the balance.

The updated wallet checks these fields before clearing the payment attempt. It keeps a newly submitted ambiguous attempt read-only and retries with the original evidence. Previously saved version-one drafts remain readable. The account, API, top-up ID and storage scope bind the wallet form, reads, payment and receipt selection. Replacing a displayed QR dismisses its old enlargement and an older gallery-save completion cannot announce success for the replacement QR.

### Saved home-visit addresses and service boundaries

Home-visit quotes return the calling customer's selected `snapshot.addressId`. Street, coordinates and apartment remain redacted in the quote. The current mobile build compares the returned identifier with its draft. Roll out the compatible API before this app. A new request for an expired, removed or relocated visit address requires a fresh quote. A request already committed under the same idempotency key retains its original agreement. Earlier requests and accepted bookings keep the frozen address. JSON transport rejects redirects without forwarding credentials, health checks or writes.

With an operator-approved boundary for Tashkent city and Tashkent region, creating or relocating a saved customer address, publishing an active residential/personal listing, quoting, requesting and accepting a new booking all check the exact service point before commit. Coordinates outside return 400. Missing hosted geometry returns 503 on operations requiring a new location check. An account may still remove an old address, save unrelated fields or read an existing obligation. Home visits use the customer's address. The sitter has no travel-radius cutoff. Current independent booking-environment gates still apply.

Successful operator sign-in/sign-out commit `operator-login`/`operator-logout` audit events with actor, time and fixed target `admin-session`. No password, cookie or session digest is copied into audit.

### Support write receipts and mobile compatibility

Each successful participant or operator support POST returns `acknowledgement` containing ticketId, requestId, original messageId, action and resulting message revision. An exact retry returns this same receipt and the current ticket view, even after later replies or closure. Read endpoints never disclose request IDs. The app and admin require a matching receipt before clearing an uncertain submission.

Health advertises discrete `mobileFeatures` for booking receipts, home-visit address identity, wallet receipts and support receipts. The hosted app checks process health, environment and supported features anonymously before its first authenticated JSON operation, and repeats the check after five minutes. Concurrent first calls share the probe. Failed checks can be retried and keep credentials on-device. Production also requires SMS enabled and test login disabled. Older clients ignore additive fields. Deploy the compatible API and pinned admin pair before distributing the newer mobile app.

### Private video safety reports (schema 28)

A signed-in booking participant can create a support ticket with topic `safety`, bookingId, reportVideoId and a non-empty reason. The server verifies the participant, video/booking pair and current availability in the same transaction as the ticket. A foreign source returns 404, an expired video returns 410 and an invalid envelope returns 400. The original request fingerprint still resolves an exact retry after expiry. The private reference is immutable. The response adds optional `videoReport: {id, day, slot}`. Older consumers can render the ordinary support thread. The report creates no media copy or new playback authority. Existing video retention and dispute holds apply. Support can escalate this ticket to an authorized administrator with the existing audited work queue. The hosted mobile feature name is `private-video-report-v1`.

Gunicorn serves video/poster ranges from the already authorized file descriptor in chunks of at most 64 KiB and releases it on disconnect. The mobile JSON API and private poster reader reject redirects. Poster reads require HTTP 200, JPEG content type, valid framing and a maximum of 2 MiB.

### Owner profile export

Optional legacy address/pet collections that are null or not arrays are treated as unreadable and exported as empty arrays. Non-object members are skipped; only allowlisted scalar fields are copied, with non-finite numbers omitted so the result remains standard JSON. Other valid profile fields remain exportable. This is a best-effort read of the existing profile, not a repair or migration: the stored account is never rewritten.

`GET /api/me/profile-export` accepts an authenticated customer/sitter session and no query parameters. The server derives the owner exclusively from the session. It returns format `momiq-profile-v1`, ownerId, UTC generatedAt, basic profile and phone, saved addresses, pet/care fields, sitter profile text and preferences. Photos, passports, chat, support, financial history and credentials are excluded from this profile-only export. Older clients continue to use `GET /api/me`. If a sitter has saved services, `sitterProfile.services` contains their service types, rates in UZS, supported pets, active flags and boarding capacities. The server reads only listings belonging to the authenticated owner and omits listing locations, media and moderation data. A missing or damaged listing document does not prevent export of the remaining profile.

Under Help, the account owner confirms the scope before the app requests the export. A matching owner and session are required before passing bytes to the native Save dialog. Only the selected destination is reported as saved. The app cleans its own iOS picker staging file after the picker returns and removes interrupted staging files on a subsequent launch. User-saved copies are controlled by their destination. Full data-subject export, erasure, retention exceptions and backup tombstone policy remain separate release work.


## HTTP method and route index

This index enumerates the supported method and path combinations in the current dispatcher. Braces denote a single path segment. Service values are `boarding`, `homeVisit` and `personal`. The response column records the success status exercised using isolated HTTP or WSGI fixtures. Five booking amendment attempts intentionally return 409 to an authorized participant. Payload fields, authorization, error conditions and retry rules are specified in the feature sections above.

| Method | Route | Exercised result |
| --- | --- | --- |
| GET | `/api/admin/bookings` | 200 |
| GET | `/api/admin/bookings/{booking}` | 200 |
| GET | `/api/admin/bookings/{booking}/care` | 200 |
| GET | `/api/admin/bookings/{booking}/history` | 200 |
| GET | `/api/admin/bookings/{booking}/videos` | 200 |
| GET | `/api/admin/bookings/{booking}/videos/{video}/playback` | 206 |
| GET | `/api/admin/bookings/{booking}/videos/{video}/poster` | 200 |
| GET | `/api/admin/chat-reports` | 200 |
| GET | `/api/admin/chat-reports/{report}/evidence` | 200 |
| GET | `/api/admin/chat-reports/{report}/image` | 200 |
| POST | `/api/admin/chat-reports/{report}/review` | 200 |
| GET | `/api/admin/disputes` | 200 |
| GET | `/api/admin/disputes/{booking}` | 200 |
| GET | `/api/admin/disputes/{booking}/evidence/{event}/image` | 200 |
| POST | `/api/admin/disputes/{booking}/resolve` | 200 |
| GET | `/api/admin/incidents` | 200 |
| POST | `/api/admin/incidents/{booking}/{owner}/excuse` | 200 |
| GET | `/api/admin/incidents/{booking}/{owner}/history` | 200 |
| GET | `/api/admin/listings` | 200 |
| GET | `/api/admin/listings/{owner}/{service}` | 200 |
| POST | `/api/admin/listings/{owner}/{service}/review` | 200 |
| POST | `/api/admin/login` | 200 |
| POST | `/api/admin/logout` | 200 |
| GET | `/api/admin/me` | 200 |
| DELETE | `/api/admin/messages/{message}` | 200 |
| GET | `/api/admin/metrics` | 200 |
| GET | `/api/admin/metrics.csv` | 200 |
| GET | `/api/admin/platform-settings` | 200 |
| PUT | `/api/admin/platform-settings` | 200 |
| GET | `/api/admin/platform-settings/history` | 200 |
| GET | `/api/admin/reviews` | 200 |
| GET | `/api/admin/reviews/{review}/history` | 200 |
| POST | `/api/admin/reviews/{review}/moderate` | 200 |
| GET | `/api/admin/support` | 200 |
| GET | `/api/admin/support/{ticket}` | 200 |
| POST | `/api/admin/support/{ticket}` | 200 |
| GET | `/api/admin/support/{ticket}/messages/{message}/image` | 200 |
| GET | `/api/admin/support/{ticket}/reported-photo` | 200 |
| GET | `/api/admin/topups` | 200 |
| GET | `/api/admin/topups/{topup}/corrections` | 200 |
| POST | `/api/admin/topups/{topup}/corrections` | 200 |
| GET | `/api/admin/topups/{topup}/history` | 200 |
| GET | `/api/admin/topups/{topup}/history/{revision}/receipt` | 200 |
| GET | `/api/admin/topups/{topup}/receipt` | 200 |
| POST | `/api/admin/topups/{topup}/review` | 200 |
| GET | `/api/admin/users` | 200 |
| GET | `/api/admin/users/{owner}` | 200 |
| PUT | `/api/admin/users/{owner}` | 200 |
| GET | `/api/admin/users/{owner}/messages` | 200 |
| POST | `/api/admin/users/{owner}/messages` | 200 |
| GET | `/api/admin/work-queue` | 200 |
| GET | `/api/admin/work-queue/chat_report/{item}` | 200 |
| POST | `/api/admin/work-queue/chat_report/{item}` | 200 |
| GET | `/api/admin/work-queue/listing/{item}` | 200 |
| POST | `/api/admin/work-queue/listing/{item}` | 200 |
| GET | `/api/admin/work-queue/operators` | 200 |
| GET | `/api/admin/work-queue/support/{item}` | 200 |
| POST | `/api/admin/work-queue/support/{item}` | 200 |
| POST | `/api/admin/work-queue/support/{item}/escalate` | 200 |
| GET | `/api/admin/work-queue/support/{item}/escalation-operators` | 200 |
| POST | `/api/auth/login` | 200 |
| POST | `/api/auth/logout` | 200 |
| POST | `/api/auth/logout-all` | 200 |
| GET | `/api/bookings` | 200 |
| POST | `/api/bookings` | 200 |
| GET | `/api/bookings/policy` | 200 |
| POST | `/api/bookings/quotes` | 201 |
| DELETE | `/api/bookings/{booking}` | 409 (immutable booking) |
| GET | `/api/bookings/{booking}` | 200 |
| PATCH | `/api/bookings/{booking}` | 409 (immutable booking) |
| PUT | `/api/bookings/{booking}` | 409 (immutable booking) |
| POST | `/api/bookings/{booking}/accept` | 200 |
| POST | `/api/bookings/{booking}/cancel` | 200 |
| GET | `/api/bookings/{booking}/care` | 200 |
| POST | `/api/bookings/{booking}/care` | 200 |
| GET | `/api/bookings/{booking}/care/history` | 200 |
| POST | `/api/bookings/{booking}/change` | 409 (immutable booking) |
| POST | `/api/bookings/{booking}/complete` | 200 |
| POST | `/api/bookings/{booking}/conversation` | 200 |
| GET | `/api/bookings/{booking}/dispute` | 200 |
| POST | `/api/bookings/{booking}/dispute` | 200 |
| GET | `/api/bookings/{booking}/dispute/evidence/{event}/image` | 200 |
| POST | `/api/bookings/{booking}/extend` | 409 (immutable booking) |
| GET | `/api/bookings/{booking}/pets/{pet}/passport` | 200 |
| GET | `/api/bookings/{booking}/pets/{pet}/photo` | 200 |
| POST | `/api/bookings/{booking}/reject` | 200 |
| GET | `/api/bookings/{booking}/review` | 200 |
| POST | `/api/bookings/{booking}/review` | 200 |
| POST | `/api/bookings/{booking}/start` | 200 |
| GET | `/api/bookings/{booking}/videos` | 200 |
| POST | `/api/bookings/{booking}/videos` | 200 |
| POST | `/api/bookings/{booking}/videos/explanations` | 200 |
| GET | `/api/bookings/{booking}/videos/{video}/playback` | 206 |
| GET | `/api/bookings/{booking}/videos/{video}/poster` | 200 |
| GET | `/api/conversations` | 200 |
| POST | `/api/conversations` | 200 |
| GET | `/api/conversations/{chat}` | 200 |
| POST | `/api/conversations/{chat}/block` | 200 |
| GET | `/api/conversations/{chat}/bookings` | 200 |
| GET | `/api/conversations/{chat}/messages` | 200 |
| POST | `/api/conversations/{chat}/messages` | 200 |
| GET | `/api/conversations/{chat}/messages/{message}/image` | 200 |
| POST | `/api/conversations/{chat}/read` | 200 |
| POST | `/api/conversations/{chat}/received` | 200 |
| GET | `/api/conversations/{chat}/reports` | 200 |
| POST | `/api/conversations/{chat}/reports` | 200 |
| GET | `/api/health` | 200 |
| GET | `/api/me` | 200 |
| PUT | `/api/me` | 200 |
| GET | `/api/me/dashboard` | 200 |
| GET | `/api/me/listings` | 200 |
| PUT | `/api/me/listings` | 200 |
| POST | `/api/me/listings/{service}/archive` | 200 |
| POST | `/api/me/pets/archive` | 200 |
| GET | `/api/me/profile-export` | 200 |
| POST | `/api/me/role` | 200 |
| GET | `/api/messages` | 200 |
| POST | `/api/messages` | 200 |
| GET | `/api/notifications` | 200 |
| POST | `/api/notifications/{notice}/read` | 200 |
| GET | `/api/ready` | 200 |
| GET | `/api/sitters` | 200 |
| GET | `/api/sitters/{listing}/reviews` | 200 |
| GET | `/api/support` | 200 |
| POST | `/api/support` | 200 |
| GET | `/api/support/{ticket}` | 200 |
| POST | `/api/support/{ticket}` | 200 |
| GET | `/api/support/{ticket}/messages/{message}/image` | 200 |
| GET | `/api/wallet` | 200 |
| GET | `/api/wallet/topups` | 200 |
| POST | `/api/wallet/topups` | 200, 201 |
| GET | `/api/wallet/topups/{topup}` | 200 |
| POST | `/api/wallet/topups/{topup}/amend` | 200 |
| GET | `/api/wallet/topups/{topup}/corrections` | 200 |
| GET | `/api/wallet/topups/{topup}/history` | 200 |
| GET | `/api/wallet/topups/{topup}/history/{revision}/receipt` | 200 |
| GET | `/api/wallet/topups/{topup}/receipt` | 200 |

### Replaying historical clients

From the backend checkout, run the following with the paired app repository and its project Dart SDK. The check uses a disposable database and a loopback server. It runs the original Dart payload validators from each named commit against fresh quote, booking index, chat inbox, message history, notification history, support index and ticket detail responses. It also requires each version to reject a ticket belonging to a different requested identity. The booking index is empty in this fixture. No booking is created by the replay.

```
python tool/verify_mobile_contracts.py --app ../momiq_app --dart <path-to-dart-executable> 1d2fe79 a3c33a5 36b9d69 3784f78
```

For new fields and version transitions, follow **Upgrade compatibility** above. Consumers preserve null and absent-field distinctions defined per endpoint. Financial ledger fields ending in `Minor` are integer tiyin (100 per so‘m). A listing's `price` is per animal in whole so‘m. Use the timestamp or local-date format of the specific endpoint and return the server-issued cursor unchanged for the same filters. The historical replay covers these seven payloads. The method index covers the larger service surface through the backend tests.


### Pending account erasure requests

An owner may confirm an `account_deletion` support request while either participant has an accepted, active or disputed booking or an open case. The existing ticket represents the request. Its detail is recalculated in the current database snapshot. `deletionReview.state` is `waiting_for_obligations` when either `openBooking` or `openDispute` is true and becomes `awaiting_verification` on the same ticket once both are false. A new request ID for a second outstanding request is rejected with HTTP 409. An exact retry returns the original acknowledgement. Operator replies keep the request open. Generic ticket resolution cannot erase the account or remove it from this queue. Actual erasure still requires ownership verification and the retention/recovery policy. Historical resolved tickets require a fresh owner confirmation for a new request.

### Wallet snapshots and local payment drafts

The candidate mobile wallet validates a full balance/config/ledger snapshot before publishing it. It checks money types, QR configuration, the supported non-refundable terms and displayed ledger fields. Top-up pages must have unique IDs ordered by descending `(created,id)` and cannot overlap previously loaded rows; a continuation cursor identifies the final row of a full 20-row page and must advance. A malformed page preserves the existing rows and cursor for retry. Invalid stored payment configuration or pending-attempt flags leave the original draft untouched and disable submission; they never start a replacement payment automatically. These checks are client guards and do not replace owner authorization or the server ledger.

### Client deadlines and incomplete error responses

The candidate admin client applies one 60-second deadline across sending the request, receiving headers and parsing the JSON body. Expiry aborts its transport and releases the busy control. It never automatically resends a mutation. A timed-out mutation may already have committed; refresh the authoritative state before deciding whether to retry. A current HTTP 401 clears the private view as soon as its headers arrive, even if its body is malformed or stalls. An old response cannot clear a newer operator session.

The mobile JSON client retains an already received HTTP error status (400 or greater) if body transfer disconnects or exceeds its existing 15-second decode deadline. The binary video sender also preserves known error status when the error body is malformed, oversized, disconnected or times out. Video acknowledgement bodies remain bounded to 64 KiB and now have a 30-second total read deadline; a trickle of bytes cannot restart that deadline. Incomplete success bodies never acknowledge a write. These client deadlines do not roll back a server transaction, change booking retry IDs or replace the separate native/hosted acceptance checks.


### Mobile primary booking draft recovery (2026-11-11)

Saved booking timestamps must also fit the server datetime year range (1–9999) before UI timezone arithmetic. For otherwise valid saved dates outside a calendar's selectable interval, only the initial calendar cursor is clamped, using calendar-day comparisons. Cancelling the picker preserves the original date and evidence; opening it neither submits a booking/payment nor rewrites retry IDs. The booking list and booking-chat opening errors use localized retry text instead of displaying exception strings or parser sources.

The request composer validates the saved envelope and every UI-consumed form field before publication. Partial forms remain allowed; unknown fields, malformed pet/date/address/instruction/passport values and invalid retry keys are retained on disk but blocked from UI/POST. Stale quote data can be discarded while a valid pending request retains its exact quote/request IDs. Booking actions require their exact action/body shape with nonnegative revision, bounded reason and valid retry identity. Both flows expose confirmed local recovery for malformed JSON or authenticated-file failure. Ordinary storage availability failures permit retry without automatically deleting evidence. Clearing an uncertain action disables writes until authoritative booking reload succeeds. Recovery does not cancel a server booking. The local tests use fake transport and temporary ciphertext files, not a live handover flow.


### Mobile catalog source ownership (2026-11-12)

Catalog search, saved listings, filters and date selection retain their originating store/session and route. Rebinding or session invalidation hides private saved state, cancels pending debounce and dismisses owned child pages/pickers. Retained callbacks cannot submit favorites or apply filters through a replacement source; late failures do not place messages over another route. Returned date ranges must contain two future, ordered endpoints at most 365 days apart before a dated search. Time input remains in Tashkent time (UTC+5); this does not change pricing or server availability rules. These guards do not undo an already accepted server write and do not replace hosted/native acceptance.

For catalog date/time dialogs, effective text scaling above 1.5 uses localized numeric input instead of the dense calendar/clock dial; the chosen day and 24-hour Tashkent time retain the same conversion and validation. The time dialog accounts for the keyboard inset once and can scroll. This adaptation is scoped to catalog discovery; other owned date dialogs keep their default calendar mode.


### Operator acknowledgements and redirects (2026-11-12)

The candidate admin client refuses automatic HTTP redirects for every API request, including credential and mutation bodies. Login/logout require an object acknowledgement whose `ok` is exactly boolean true. A current 401 still clears the view immediately; an incomplete/invalid successful logout receipt leaves the outcome unconfirmed and allows explicit retry. Operator identity must have a nonblank username of at most 100 characters, a supported role and unique supported panel names before private indexes are fetched. Following login, identity must match the submitted, trimmed username snapshot, not later input edits. Server authorization remains authoritative.

The candidate profile editor retains the existing revision-and-reason PUT contract; it does not call the field-patch endpoint present only in the older main-line release. No-op profile edits send nothing, profile edits omit the separate blocked field, and an explicit acknowledgement precedes success/reload. Uncertain results preserve the form; a retry after a committed write may receive a revision conflict and require reload. Existing stable reply identities and frozen uncertain chat payloads are retained. This candidate reconciliation does not deploy or change the server login/provider policy.


## Sitter application approval (2026-12-03)

`account.sitterApplication` in login, `GET /api/me`, and admin user detail is server-owned: `{status, reason, revision, profileHash, identityVerified:false}`. Listing documents include the same status. States are `draft`, `pending`, `approved`, `rejected`. Existing sitter profiles without a review are pending, never implicitly approved. Client account PUT cannot grant approval.

Only an administrator may `POST /api/admin/users/{userId}/sitter-review` with `{decision:"approve"|"reject", reason, revision, profileHash}`. The admin screen displays the full registration profile and every uploaded profile/home photo, and requires a review acknowledgement plus reason. The revision and hash must match the reviewed snapshot (409 otherwise). Missing required profile fields prevent approval. Decision and audit entry commit atomically; the response is the exact resulting application snapshot.

A rejected sitter may `POST /api/me/sitter-application/resubmit` with `{revision, profileHash}`. This only returns the application to pending; it never approves it. Profile identity, experience, description, housing or photo changes reset approval to pending. Calendar and language/preferences alone do not. MyID identity verification remains a separate deferred integration.

Any nonempty `PUT /api/me/listings` requires current application approval, including inactive listings (403 otherwise). Discovery and listing moderation approval also require a currently approved profile hash. Listing publication still requires its separate moderation, eligibility and wallet rules. The mobile app displays pending/rejected state and the rejection reason instead of creation forms, with profile editing, refresh and rejected-application resubmission. Existing bookings are not cancelled by an application decision.

`GET /api/admin/users?role=sitter&status=pending|approved|rejected|draft` filters applications; existing active/blocked filters remain supported. Approval endpoints do not grant access to support/finance/moderation operators.


### Profile housing consistency (2026-12-03 follow-up)

The sitter profile is the authority for housing. Saving a changed housing type updates existing listing housing in the same account transaction and advances the listing revision; switching to apartment caps boarding capacity at one, retaining service, animals, price and location. Existing accepted/active residential care prevents incompatible housing changes and rolls the transaction back. The normal application and listing re-review rules still apply. Saving the profile also reconciles legacy listing/profile housing mismatches without granting approval. A stale listing PUT with different housing is rejected (409); mismatched legacy listings cannot be approved or discovered until reconciled. The mobile registration editor prefills housing and experience from the account snapshot and does not let late listing-cache reads overwrite them or a user's typed draft.
