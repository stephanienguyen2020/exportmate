# ExportMate backend — API

What each endpoint does and where the app uses it. The live contract (exact field types) is the OpenAPI page at `/api/v1/docs`.

## Basics

- Prefix: `/api/v1`. The frontend calls it via `frontend/src/api.ts` (`VITE_BACKEND_API_URL`, default `/api/v1`; the website's nginx and the Vite dev server route it to this service).
- Auth: `Authorization: Bearer <Firebase ID token>` on every route except `/health`. Locally with `AUTH_MODE=dev`: `Bearer dev:lan@example.com` (`dev-unverified:<email>` simulates an unverified email).
- JSON is camelCase. Money is `valueMinor` (hundredths of the unit, for every currency: `2400000` = 24,000.00) + `currency`.
- Success: `{"data": ..., "meta": {...}}`. Error:
  ```json
  {"error": {"code": "invalid_input", "message": "Some fields are invalid.", "fieldErrors": {"name": "..."}, "requestId": "3f9c..."}}
  ```
- Every response has an `X-Request-ID` header (sent by the client or generated). Search logs with it.

**Roles**: `viewer` reads (and prepares reports). `editor` also uploads and edits. `owner` also edits the company, approves and sends, and manages the team. Each route below names the lowest role it accepts; the role comes from the caller's membership, checked on every request (`core/auth.py`), so a role change or removal applies at once. People join a company by onboarding it (they become its owner) or by accepting an owner's invitation (see Team).

**Errors any company route can return**

| Status | `code` | When |
| --- | --- | --- |
| 401 | `unauthenticated` | No token, or the token is bad or expired |
| 401 | `session_revoked` / `account_disabled` | Signed out everywhere / account disabled in Firebase |
| 403 | `email_not_verified` | The token's email is not verified |
| 403 | `onboarding_required` | The user has no company yet. The frontend sends them to `#/onboarding` |
| 403 | `forbidden` | The caller's role is too low |
| 404 | `not_found` | Missing, or it belongs to another company |
| 422 | `invalid_input` | Validation failed. `fieldErrors` holds one message per field |
| 429 | `rate_limited` | Hourly limit reached, counted per instance: uploads 60 per user (per upload type), analysis runs 60, report emails 20, team invitations 30, HS suggestions 60, requirement drafts 20, supplier message drafts 30; contact form 5 per visitor IP |
| 503 | `ai_unavailable` / `ai_not_configured` | An AI step (Gemini) failed or isn't set up (`GOOGLE_CLOUD_PROJECT`). Nothing was saved; try again |

## Index

| Endpoint | Role | Used by |
| --- | --- | --- |
| **Account** | | |
| `GET /health` | none | Uptime checks, `deploy.sh` |
| `GET /me` | signed in | Sign-in, every workspace load, Account settings; `ai/server` |
| `PATCH /me` | signed in | Account settings |
| `POST /me/logout` | signed in | `#/logout` |
| `POST /onboarding` | signed in, no company | Onboarding wizard |
| `PATCH /company` | owner | Account settings (About company) |
| **Team** | | |
| `GET /company/members` | viewer | Account: Team |
| `PATCH /company/members/{userId}` | owner | Account: Team, role menu |
| `DELETE /company/members/{userId}` | owner, or the member themselves | Account: Team, "Remove" / "Leave company" |
| `GET /company/invites` | owner | Account: Team, open invitations |
| `POST /company/invites` | owner | Account: Team, "Send invitation" / "Send again" |
| `DELETE /company/invites/{id}` | owner | Account: Team, "Withdraw" |
| `GET /me/invites` | signed in | Onboarding: "You're invited" |
| `POST /me/invites/{id}/accept` | signed in, no company | Onboarding: "Join …" |
| `DELETE /me/invites/{id}` | signed in | Onboarding: "Decline" |
| **Orders and import** | | |
| `GET /overview` | viewer | Dashboard |
| `GET /orders` | viewer | Every workspace load; Trade map (`checklist=all`); `ai/server` chat (`query_orders`) and News watch goods |
| `GET /orders/{id}/what-if` | viewer | Trade map: "What if" panel |
| `GET /orders/{id}` | viewer | Order detail page |
| `PATCH /orders/{id}` | editor | Order page: "Edit order", "Save changes" |
| `DELETE /orders/{id}` | editor | Order page: "Remove order", then "Remove <id>" |
| `PATCH /orders/{id}/status` | editor | Order page: Status panel, "Change status" |
| `PATCH /orders/status` | editor | Orders page: tick orders, "Change N orders" |
| `GET /order-statuses` | viewer | Every workspace load (badges, Orders filter tabs, Status panel) |
| `POST /imports` | editor | Upload screen |
| `GET /imports/{id}` | viewer | Upload screen (preview) |
| `POST /imports/{id}/commit` | editor | Upload screen ("Import") |
| **Playbook** | | |
| `GET /playbook/rules` | viewer | Every workspace load; `ai/server` chat (`get_playbook`) |
| `POST /playbook/rules` | editor | Playbook: add rule |
| `PATCH /playbook/rules/{id}` | editor | Playbook: on/off toggle, "Save conditions" |
| `DELETE /playbook/rules/{id}` | editor | Playbook: delete |
| `GET /playbook/fields` | viewer | Playbook: WHEN/THEN builder (add rule, "Add conditions") |
| **Trade map, suppliers and sites** | | |
| `GET /trade-map` | viewer | Trade map (markets, observations, the forms' lists) |
| `GET /market-requirements/changes` | viewer | Rules & news › Rule watch: "Coming up" |
| `GET /what-ifs` | viewer | Trade map: "What if" panel, "Saved what-ifs" |
| `POST /what-ifs` | editor | Trade map: "What if" panel, "Save what-if" / "Update" |
| `POST /what-ifs/suggest` | editor | Trade map: "What if" panel, "Suggest a note with AI" |
| `PATCH /what-ifs/{id}` | editor | (not yet: the panel re-saves through `POST`) |
| `DELETE /what-ifs/{id}` | editor | Trade map: "Saved what-ifs", delete |
| `GET /suppliers` | viewer | Trade map, workspace search, an order's analysis report (supplier form) |
| `GET /trade-risk/orders/{id}` | viewer | Order page: "Trade defence risk" (asks again every 10 s while pending); trade map: "What if" panel, the order's own market; assistant (`get_trade_risk`) |
| `GET /trade-risk` | viewer | Trade map: "What if" panel, the market compared with; assistant (`get_trade_risk`) |
| `POST /suppliers` | editor | Trade map: "Add supplier" / "Add a supplier record"; an order's analysis report: "Add … with its documents" |
| `PATCH /suppliers/{id}` | editor | Trade map: "Edit supplier"; an order's analysis report: "Record documents from …" |
| `DELETE /suppliers/{id}` | editor | Trade map: "Delete supplier" |
| `POST /suppliers/{id}/documents` | editor | Trade map supplier panel: "Upload certificate" |
| `POST /supplier-documents/{id}/confirm` | editor | Trade map supplier panel: "Confirm certificate" |
| `GET /sites` | viewer | Trade map, workspace search |
| `POST /sites` | editor | Trade map: "Add site" |
| `PATCH /sites/{id}` | editor | Trade map: "Edit site" |
| `DELETE /sites/{id}` | editor | Trade map: "Delete site" |
| **Regulations** | | |
| `POST /regulation-documents` | editor | Regulation library: add regulation / version |
| `GET /regulation-documents/{id}` | viewer | Regulation library |
| `GET /regulation-documents/{id}/file` | viewer | Regulation library |
| `GET /regulations` | viewer | Regulation library |
| `GET /regulations/{id}` | viewer | Regulation library |
| `POST /regulation-documents/{id}/requirements` | editor | Regulation page: "Draft requirements" (company regulations) |
| `GET /regulations/{id}/requirements` | viewer | Regulation page: market requirements of a version |
| `PATCH /market-requirements/{id}` | owner | Regulation page: requirement Edit, Approve, Reject |
| **Analysis** | | |
| `GET /company/cost-settings` | viewer | Account: cost settings |
| `PATCH /company/cost-settings` | owner | Account: "Save cost settings", "Reset to default" |
| `POST /runs` | editor | Orders: "Analyse orders"; order page: "Analyse this order" / "Analyse again" |
| `GET /runs/{id}` | viewer | Not used: `POST /runs` returns the finished run |
| `GET /reports/{id}` | viewer | Order page: analysis report (`latestReportId`) |
| `GET /orders/{id}/hs-suggestions` | viewer | Order page of an order without an HS code |
| `POST /orders/{id}/hs-suggestions` | editor | Order page: "Suggest HS code" |
| `POST /hs-suggestions/{id}/accept`, `/reject` | editor | Order page: "Accept", "Reject" |
| **Shareable reports** | | |
| `POST /report-drafts` | viewer | Order detail: "Prepare report"; Reports: "Generate company report" |
| `GET /report-drafts` | viewer | Reports: your reports |
| `GET /report-drafts/{id}` | viewer (author) | Report editor |
| `PATCH /report-drafts/{id}` | viewer (author) | Report editor: save (also before preview, download, email) |
| `GET /report-drafts/{id}/pdf` | viewer (author) | Report editor: "Preview PDF", "Download PDF" |
| `POST /report-drafts/{id}/email` | editor (author) | Report editor: "Email report" |
| **News watch: sources** | | |
| `GET /news-sources` | viewer, or signed out | News watch › Sources (the demo reads the shared sources signed out) |
| `POST /news-sources` | editor | News watch › Sources: "Add source" |
| `PATCH /news-sources/{id}` | editor | News watch › Sources: a source's switch |
| `DELETE /news-sources/{id}` | editor | News watch › Sources: "Remove" |
| `GET /news-settings` | viewer, or signed out | News watch › Sources: the age rule's switch |
| `PATCH /news-settings` | editor | the same |
| `GET /news-alerts` | viewer, or signed out | News watch, Alerts tab and scan bar; the dashboard's scan time; search |
| `GET /news-goods` | viewer, or signed out | News watch, Stock tab; alert chips; search |
| `POST /news-scans` | editor | News watch: "Scan now" |
| **News watch and orders** | | |
| `GET /news-matches` | viewer | News watch, Alerts tab: "Orders this may affect" on each alert, and the "Orders" filter |
| `GET /news-matches/accuracy` | viewer | Not used by the frontend yet (how often each way of suggesting, and each chain link, is confirmed) |
| `GET /knowledge-graph/chain` | viewer | Rules & news › Material chain |
| `GET /knowledge-graph/chain-versions` | chain admin | Rules & news › Material chain: "Chain versions to review" |
| `GET /knowledge-graph/chain-versions/{id}` | chain admin | the same: a draft's changes and flags |
| `POST /knowledge-graph/chain-versions/{id}/publish` | chain admin | the same: "Publish version N" |
| `POST /knowledge-graph/chain-versions/{id}/reject` | chain admin | the same: "Reject" |
| `GET /knowledge-graph/query` | viewer | Not called by the website: the assistant's `query_graph` tool (AI service, with the user's token) |
| `POST /internal/graph-sync` | Pub/Sub OIDC | Not called by the website: the push subscription of graph change events (Neo4j sync) |
| `PUT /news-matches/{impactId}/orders/{orderId}` | editor | News watch alert: "Affects this order" / "Not relevant", "Link order" |
| `DELETE /news-matches/{impactId}/orders/{orderId}` | editor | News watch alert: "Undo" |
| **Supplier messages and report actions** | | |
| `POST /reports/{id}/review` | owner | Order page: "Reviewed: OK to contact the supplier" |
| `POST /reports/{id}/feedback` | viewer | Order page: "Useful" / "Not useful" |
| `POST /supplier-messages` | editor | Order page: "Draft email to supplier" |
| `GET /orders/{id}/supplier-messages` | viewer | Order page: supplier messages |
| `GET /supplier-messages/{id}` | viewer | Not used: the order's list has every message |
| `PATCH /supplier-messages/{id}` | editor | Order page message: "Save changes" |
| `POST /supplier-messages/{id}/approve` | owner | Order page message: "Approve" |
| `POST /supplier-messages/{id}/send` | owner | Order page message: "Send" (one `Idempotency-Key` per message) |
| **Suggested solutions** | | |
| `GET /solutions` | viewer | Rules & news › Knowledge base |
| `GET /reports/{id}/solutions` | viewer | Order page: "Suggested solutions" |
| `POST /reports/{id}/solutions` | editor | Order page: "Suggest a solution", "Analyse again", "Ask AI for another" |
| `POST /reports/{id}/solutions/manual` | editor | Order page: "Write your own" › "Save solution" |
| `POST /solutions/{id}/use` | editor | Order page solution: "Use for <order>" |
| `POST /solutions/{id}/notes` | editor | Order page and Knowledge base solution: "Add note" |
| `POST /solutions/{id}/review` | editor | Order page and Knowledge base solution: "Adopt for this problem", "Reject" |
| **Audit log and contact** | | |
| `GET /audit-events` | owner | Account: activity log (filters, latest 10) |
| `GET /audit-events/export` | owner | Account: activity log "Download CSV" |
| `POST /contact` | none (rate limited) | Landing page "Get in touch" (no token) |
| [Planned](#planned) | | Later and phase 4 |

"Every workspace load" means `refresh()` in `frontend/src/workspace/store.ts`. It runs on entering the workspace, after a commit, and on "Retry". It calls `GET /me`, then `GET /orders`, `GET /playbook/rules`, `GET /overview` and `GET /order-statuses` in parallel (if the last fails, the workspace keeps its built-in labels). The browser-only demo session calls none of these: it uses localStorage.

---

## Health

### `GET /health`
Returns `{"data": {"status": "ok"}}`. No auth, no DB call. Logged at debug level only.

## Account

### `GET /me`
Who is calling and their company. On the first call it creates the user row from the token.

```json
{"data": {
  "user": {"id": "…", "email": "lan@example.com", "name": "Lan", "alerts": true, "digest": false},
  "company": {"id": "…", "name": "Binh Duong Wood Co.", "businessRole": "Manufacturer",
              "origin": "Vietnam", "transit": ["Singapore"], "destination": "European Union",
              "currency": "USD", "description": "…", "products": "…", "materials": "…",
              "certifications": "…", "website": "https://…", "foundedYear": 2009,
              "teamSize": "51-200", "updatedAt": "…"},
  "role": "owner",
  "onboarded": true}}
```
`company` and `role` are `null` until onboarding.

- **Sign-in** (`enterWorkspace`, `frontend/src/Account.tsx`): `onboarded` decides whether to go to `#/onboarding` or the page the user came from.
- **Workspace load**: the result is cached in `em-profile` (`cacheAccount`), which fills Account settings and the header.
- **`ai/server`**: calls it with the user's token to read the company ID and role before changing news sources or starting a scan (owner/editor only). It caches the result for 1 minute per token.

### `PATCH /me`
Body: any of `name` (1–200 chars), `alerts`, `digest`. Returns the same shape as `GET /me`.
Account settings → Save calls it first, then `PATCH /company` if the owner changed company fields, then `GET /me`.

### `POST /me/logout`
Revokes the user's Firebase refresh tokens, which signs them out on every device. Returns `{"signedOut": true}`. Other instances honour it within 60 s (their revocation check is cached). In dev mode it does nothing.
Called from `#/logout` in a live session, before the Firebase sign-out. If it fails, the page shows "Signed out locally. Could not revoke other sessions: …".

### `POST /onboarding`
Creates the company and makes the caller its `owner`. Returns `201` with the `GET /me` shape.

```json
{"companyName": "Binh Duong Wood Co.", "businessRole": "Manufacturer",
 "origin": "Vietnam", "transit": ["Singapore"], "destination": "European Union",
 "currency": "USD", "description": "Plywood and outdoor furniture for EU retailers."}
```
- `businessRole`: `Manufacturer` | `Buyer / trader`. `transit`: 0–3 stops in order (`[]` = direct). `currency`: an ISO code, default `USD`. The frontend always sends `USD`. `description` is required and must not be blank.
- `409 already_onboarded` if the user already has a company. Double submits are safe: the user row is locked.

Last step of the onboarding wizard (`frontend/src/Account.tsx`).

### `PATCH /company` (owner)
Changes only the fields sent. Optional fields (`website`, `foundedYear`, `teamSize`, and `products`/`materials`/`certifications` with `""`) are cleared with `null`. Required fields (`name`, `businessRole`, `origin`, `transit`, `destination`, `description`) can't be set to `null`. `transit` replaces all stops.
- `website` without a scheme gets `https://`. `foundedYear` is 1800 to this year. `teamSize` is `1-10` | `11-50` | `51-200` | `201-500` | `500+`.
- Returns the company. Editors and viewers get `403 forbidden` and see these fields read-only.

Account settings → About company. The frontend sends every field, with empty optional ones as `null`.

## Team

Who belongs to the company and with which role (`services/members.py`). A company always keeps at least one owner. v1 is one company per user: someone already in a company must leave it before accepting another invitation. Every change is audited (`member.invited`, `member.invite_revoked`, `member.invite_declined`, `member.joined`, `member.role_changed`, `member.removed`, `member.left`; object types `member` and `invite`); logs carry IDs and roles, never addresses.

### `GET /company/members` (viewer)
`[{"userId": "…", "name": "Lan", "email": "lan@example.com", "role": "owner", "joinedAt": "…", "you": true}]`, oldest member first.

### `PATCH /company/members/{userId}` (owner)
`{"role": "editor"}` → the member. `409 last_owner` when it would leave the company without an owner (an owner can step down once someone else is one). `404 member_not_found` for anyone outside the company. Memberships are locked while this runs, so two owners demoting each other at once can't both succeed.

### `DELETE /company/members/{userId}` (owner, or the member themselves)
Removes the membership → `{"deleted": true}`. Anyone may remove themselves (leave); removing someone else needs `owner` (`403 forbidden`). `409 last_owner` for the only owner. The person keeps their sign-in; their next request gets `403 onboarding_required`, so they can onboard a company or accept another invitation. Their report drafts and audit entries stay.

### `GET /company/invites` (owner)
`[{"id": "…", "email": "minh@example.com", "role": "editor", "invitedBy": {"id": "…", "name": "Lan"}, "createdAt": "…", "expiresAt": "…", "expired": false}]`, newest first, expired ones included.

### `POST /company/invites` (owner, rate limited)
`{"email": "Minh@Example.com", "role": "editor"}` → `201`, the invitation plus `"sandbox": true|false`. The address is trimmed and lower-cased. Emails the address a link to `#/login` (`APP_URL`) through Resend, with the owner as reply-to; `sandbox: true` means nothing was sent (no `RESEND_API_KEY`) and the owner has to tell the person. Valid for `MEMBER_INVITE_DAYS` (14). Inviting the same address again renews it (new role, new expiry, email again). If the email fails, nothing is saved.
- `409 already_member` (already in this company), `409 too_many_invites` (50 open), `422` for anything that isn't one address. 30 per owner per hour (`MEMBER_INVITES_PER_HOUR`).

### `DELETE /company/invites/{id}` (owner)
Withdraws it → `{"deleted": true}`.

### `GET /me/invites` (signed in)
Invitations to the caller's verified email address that haven't expired: `[{"id": "…", "companyName": "Binh Duong Wood Co.", "role": "editor", "invitedBy": {"id": "…", "name": "Lan"}, "expiresAt": "…"}]`. Works before onboarding. Firebase has verified the address, so matching on it is what proves the invitation is theirs.

### `POST /me/invites/{id}/accept` (signed in, no company)
Joins with the invitation's role and deletes it → the same body as `GET /me`. `409 already_in_company` if the caller already belongs to one; `404 invite_not_found` if it expired, was withdrawn, or is for another address. Locks the user row like onboarding, so accepting and onboarding at once can't both succeed.

### `DELETE /me/invites/{id}` (signed in)
Declines it → `{"deleted": true}`.

## Orders

### `GET /overview` (viewer)
```json
{"data": {"totalOrders": 12,
  "countsByStatus": {"awaiting_analysis": 9, "clear": 1, "exposed": 2, "needs_data": 0},
  "valueAtRiskByCurrency": {"USD": 4810000},
  "nearestAffectedShipDate": "2026-10-27",
  "sourcesCheckedAt": null}}
```
- `countsByStatus` always lists all 4 statuses. Value at risk and nearest date count only `exposed` orders, and the date only counts ship dates from today on.
- `sourcesCheckedAt` is always `null` until the crawler exists (phase 4, `GET /sources`). The dashboard takes its scan time from `GET /news-alerts`.

Dashboard tiles, loaded on every workspace load.

### `GET /orders` (viewer)
Query (filters combine with AND):

| Parameter | |
| --- | --- |
| `status` | `awaiting_analysis`, `clear`, `exposed` or `needs_data` |
| `q` | ≤100 chars, case-insensitive substring of id, product, supplier, destination or HS code |
| `id` | repeated, ≤50: these orders; `PO-2291`, `po 2291` and `po2291` are the same |
| `market` | destination market code (`EU`, `US`, …; any case), from the destination as the map places it |
| `checklist` | `none` (default), `gaps` (only `missing` / `mismatch` lines) or `all`: adds `checks[]` |
| `limit`, `cursor` | 1–200, default 50; the cursor from the previous page |

Sorted by `shipDate`, then `id`. `meta`: `{"total": 12, "nextCursor": "…" | null}`. A bad cursor gives `422 invalid_cursor`; an unknown `checklist`, `422 invalid_input`.

```json
{"id": "PO-2291", "product": "Acacia plywood · 18 mm", "supplier": "Binh Phu Wood",
 "destination": "Rotterdam, NL", "valueMinor": 2400000, "currency": "USD",
 "shipDate": "2026-10-27", "hsCode": "4412.33", "status": "exposed",
 "placement": {"city": "Rotterdam", "country": "NL", "market": "EU",
   "location": {"latitude": 51.92, "longitude": 4.4}, "approximate": false},
 "gapCount": 1, "checks": null}
```
`placement`: where the map puts the destination (`approximate` = at the country centre; `market` and `location` are `null` outside the map's markets). `gapCount` counts the checklist lines that are `missing` or `mismatch`; a supplier document that expires before the order's ship date is a `mismatch`.

`checks[]` (with `checklist`): `requirementKey`, `title`, `level` (`supplier` / `shipment` / `check`), `status` (`on_file` / `missing` / `mismatch` / `prepare` / `check` / `unknown`), `note`, `source`, `documentKind` (the supplier document that answers it, `null` for shipment paperwork and checks) and `acceptedStandards`. An analysis report's `findings[]` have the same shape; reports saved before `documentKind` was added don't carry it. `source` is the shared regulation version behind the requirement and the sentence that requires it: `regulationTitle`, `officialId`, `documentId` (→ `GET /regulation-documents/{id}/file`), `versionNumber`, `sourceUrl`, `quote`.

On every workspace load, `api.orders()` reads every page (`limit=200`) until `nextCursor` is null; the trade map reads them with `checklist=all`. Search and status filters on the Orders page then run in the browser. The assistant's `query_orders` tool (`ai/server/orders.js`) takes these filters as they are, with the chatting user's own token; News watch reads every page to build the company's goods.

### `GET /orders/{id}` (viewer)
`{id}` is the company's own order ID (`PO-2291`).
```json
{"data": {"order": {…as above…},
  "source": {"importId": "…", "rowNumber": 2, "rowHash": "…",
             "raw": {"id": "PO-2291", "product": "…", "value": "24000", "…": "…"}},
  "exposures": [{"reportId": "…", "requirementKey": "geolocation", "title": "Plot-level geolocation",
                  "status": "missing", "note": "Not on file from Binh Phu Wood.", "source": {…}}],
  "latestReportId": "…",
  "statusChanges": [{"id": "…", "fromStatus": "exposed", "toStatus": "clear", "source": "manual",
                     "note": "Buyer confirmed the plot geolocation by email.", "runId": null,
                     "changedBy": {"id": "…", "name": "Lan"}, "changedAt": "…"}]}}
```
`statusChanges` is the order's status history, newest first: changes by hand (`source: "manual"`, always with a `note`) and by analysis runs (`"analysis"`, with the `runId`; `changedBy` started the run). A run that leaves a status as it was adds nothing. Orders keep no entry for their first status (from the import or the seed).
`source` is the CSV row the order came from, or `null` for seeded orders. `exposures` are the `missing` and `mismatch` findings of the order's latest report (`GET /reports/{id}`); empty before its first run. `latestReportId` is that report (also for an order in the clear, which has no exposures), or `null` before its first run.
Opening `#/workspace/orders/<id>` in a live session.

### `PATCH /orders/{id}` (editor)
```json
{"supplier": "An Cuong Wood", "valueMinor": 5100050, "currency": "EUR", "shipDate": "2026-11-14"}
```
Changes only the fields sent: `product`, `supplier`, `destination`, `valueMinor`, `currency`, `shipDate`, `hsCode`, with the rules of a CSV row (required text up to the CSV's lengths, a positive value below the CSV's limit, an ISO currency, an HS code like `4412.33` or `""` to clear it). The order's `id` can't change (reports, solutions and the audit log name the order by it), and a sent `id` is ignored. A field can't be cleared with `null` (422). The CSV row it came from (`source`) stays as imported.
```json
{"data": {"detail": {…as GET /orders/{id}…}, "run": {…as POST /runs…}}}
```
The fields that differ are saved and audited as `order.updated` (`{"supplier": {"from": "Binh Phu Wood", "to": "An Cuong Wood"}, …}`), then the order is analysed again as `POST /runs` with its id would, since its latest report was made from the old facts: the run's status change, if any, is in `statusChanges`. `run` is `null` when the analysis failed (the change is saved; "Analyse again" tries again) and when no field differed (nothing saved, audited or run). Typing an HS code rejects that order's HS code suggestions still waiting for a decision. Errors: 422 with `fieldErrors` for a field that breaks a rule, 404 for another company's order. An order whose id is literally `status` can't be edited (`PATCH /orders/status` is the bulk status change).
The order's page (owners and editors): "Edit order" turns its facts into a form with the same checks as the CSV in the browser; "Save changes" sends only the fields that changed.

### `DELETE /orders/{id}` (editor)
Removes the order → `{"deleted": true}`. Its status history, analysis reports (with their supplier messages, report feedback and solution uses), HS code suggestions, saved what-ifs and news reviews go with it. Saved solutions stay in the knowledge base, without the report they were written from. Audited as `order.deleted`, with the order as it was (every field of `GET /orders` but `id`, which is the event's object). The id is free again, so importing the row again brings the order back as a new order. 404 for another company's order (or one already removed).
The order's page (owners and editors): "Remove order", which says what goes with it, then "Remove <id>"; the workspace goes back to the Orders page.

### `PATCH /orders/{id}/status` (editor)
```json
{"status": "clear", "note": "Buyer confirmed the plot geolocation by email."}
```
Sets the status by hand. `note` is required (1–1000 characters after trimming). Returns the order as `GET /orders/{id}` does, with the new entry first in `statusChanges`. The change is saved in `order_status_changes` and audited as `order.status_changed` (`{"from", "to", "note"}`). Errors: 422 for a missing note or a status whose `manual` is false (`status_not_settable`), 409 `status_unchanged` when the order already has that status, 404 for another company's order. The next analysis of the order sets its status again and records that change too.
The Status panel on an order's page (owners and editors).

### `PATCH /orders/status` (editor)
```json
{"orderIds": ["PO-2291", "PO-2292"], "status": "clear", "note": "Buyer confirmed the plot geolocation by email."}
```
Sets several orders' status by hand with one note, all of them or none. Each order changed gets its own entry in `order_status_changes` and its own `order.status_changed` audit event, as if changed one at a time. A repeated id counts once; at most `MAX_STATUS_CHANGE_ORDERS` ids (default 500).
```json
{"data": {"changed": [{"id": "PO-2291", "status": "clear", …}], "unchanged": ["PO-2292"]}}
```
`changed` are the orders as `GET /orders` lists them, in the order asked for; `unchanged` are those that already had the status (left alone, nothing recorded). Errors: 422 for a missing note, no ids, a status whose `manual` is false (`status_not_settable`) or too many ids (`too_many_orders`); 404 when any id isn't one of the company's orders (`fieldErrors.orderIds` names them; nothing is changed); 409 `status_unchanged` when every order already has the status.
The Orders page (owners and editors): tick orders, or "Select every order shown", then choose a status and write a note. Only ticked orders that the filter and search still show are sent.

### `GET /order-statuses` (viewer)
```json
{"data": [{"code": "exposed", "label": "Action needed", "description": "A document is missing or a rule changes before it ships.", "tone": "red", "manual": true, "retired": false}, …]}
```
Every order status from the `order_statuses` table, in display order: its label, a one-line description, its colour (`green`, `amber`, `red`), whether a person may set it by hand, and whether it is `retired` (no longer given to orders, only named in earlier status changes: `needs_data`, since missing data makes an order `exposed`). Retired statuses are not filter tabs. Loaded from `seed_data/reference.json` (`orderStatuses`) by `seed_reference_data`. The live workspace uses these labels for status badges, the Orders filter tabs and the Status panel; the browser demo keeps its own.

## CSV import

Upload screen, live session: choose file → `POST /imports` → `GET /imports/{id}` → show errors and preview → "Import" → `POST /imports/{id}/commit` → toast "N orders imported and analysed." with the count per status → workspace reload; the Orders page shows the import's run, with why each order needs data. The demo session parses the file in the browser instead (PapaParse, `frontend/src/order-csv.ts`, with the same checks).

### `POST /imports` (editor, rate limited)
`multipart/form-data` with `file`. `.csv` only, ≤4 MB, ≤10,000 rows. Columns: `id,product,supplier,destination,value,shipDate,hsCode` (+ optional `currency`, which defaults to the company's). An `hsCode` cell may be empty: analysis makes the order `exposed` with "Add the HS code" as its next step, and `POST /orders/{id}/hs-suggestions` suggests a code.
The file and every row are always saved. Row problems don't fail the request; they show up in `errors` and set `status: "invalid"`. Returns `201` with the import:

```json
{"id": "…", "filename": "orders.csv", "status": "invalid", "rowCount": 12,
 "errors": [{"row": 4, "field": "value", "message": "Row 4: value must be a positive number."},
            {"row": 7, "field": "id", "message": "Row 7: order PO-2291 already exists."},
            {"row": null, "field": null, "message": "Missing columns: hsCode. Download the template."}],
 "preview": [{"rowNumber": 2, "id": "PO-2310", "product": "…", "supplier": "…", "destination": "…",
              "valueMinor": 1250000, "currency": "USD", "shipDate": "2026-11-03", "hsCode": "4412.33"}],
 "duplicateOfImportId": "…" | null, "createdAt": "…", "committedAt": null}
```
- `status`: `validated` (can be committed) | `invalid` | `committed`.
- `duplicateOfImportId`: an earlier import of this company with the same file checksum. This is a warning, not an error.
- File-level failures: `422 invalid_file_type` / `file_too_large` / `empty_file`.

### `GET /imports/{id}` (viewer)
Same shape as the upload response. The frontend calls it straight after the upload.

### `POST /imports/{id}/commit` (editor)
All or nothing: creates one order per row, each `awaiting_analysis` and linked to its row, then analyses the new orders as `POST /runs` with their IDs would (not counted against the runs rate limit). Returns `{"importId": "…", "ordersCreated": 12, "run": {…as POST /runs…}}`. `run` is `null` when the analysis failed: the orders are saved anyway and stay `awaiting_analysis` until "Analyse orders".
- `409 already_committed`, `422 import_has_errors`, `409 orders_already_exist` (an order ID was added after validation).

Uploads never committed are deleted by `python -m app.cleanup_imports --older-than-days 30`.

## Playbook

Playbook page. Every change records a new playbook revision. Each response returns its number in `meta.revision`. A rule with `when` and `then` is **checked** by every analysis run; one without them is stored only.

```json
{"id": "…", "text": "Problems over USD 2,000 go to the owner", "category": "Threshold", "enabled": true,
 "when": [{"field": "estimated_cost", "op": "greater_than", "value": {"amountMinor": 200000, "currency": "USD"}}],
 "then": {"action": "owner_review", "note": null},
 "checked": true, "createdAt": "…"}
```

### `GET /playbook/rules` (viewer)
Every live rule in the shape above. Loaded on every workspace load.

### `POST /playbook/rules` (editor)
`{"text": "…", "category": "Policy" | "Threshold" | "Supplier" | "Watchlist", "enabled": true, "when": [...], "then": {...}}`. `text` is 1–500 chars; `when` (1–10 conditions) and `then` are optional but go together. Returns `201`. The frontend's "Add rule" form sends only text and category today.
- `422 invalid_rule` with the failing path, e.g. `{"when.0.field": "Unknown field. Use one of: …"}`: unknown field, a comparison the field doesn't allow, a value of the wrong type, an unknown market or document kind, or only one of `when`/`then`.

### `PATCH /playbook/rules/{id}` (editor)
Any of `text`, `category`, `enabled`, and `when` + `then` together (`null` for both makes the rule stored only). The UI sends only `{"enabled": <flipped>}` from the on/off switch.

### `DELETE /playbook/rules/{id}` (editor)
Returns `{"deleted": true}`. Delete button on a rule.

### `GET /playbook/fields` (viewer)
What the rule form's dropdowns offer:
```json
{"fields": [{"key": "days_until_ship", "label": "Days until ship date", "type": "number",
             "ops": {"less_than": "less than", "greater_than": "more than", "equals": "is"}, "options": null},
            {"key": "market", "label": "Market", "type": "text", "ops": {…},
             "options": [{"value": "EU", "label": "European Union"}, …]}, …],
 "actions": {"flag": "Add a note to the report", "owner_review": "…", "block": "…"},
 "noValueOps": ["is_empty", "is_not_empty"]}
```
Fields: `market`, `supplier`, `hs_code`, `order_value`, `days_until_ship`, `missing_documents`, `estimated_cost` (the problems' cost, without duties). Money values are `{"amountMinor", "currency"}` and only compare with amounts in the same currency.

## Trade map

`#/workspace/map` (`frontend/src/TradeMap.tsx`, lazy-loaded). Live sessions only; the demo shows "Sign in to your company workspace".

### `GET /trade-map` (viewer)
What the map draws besides the company's orders (`GET /orders?checklist=all`), suppliers (`GET /suppliers`) and sites (`GET /sites`), which the page reads alongside it:

| Key | Holds |
| --- | --- |
| `markets` | `code` (`EU`), name, hub point, `countryIds` (ISO numeric, matching world-atlas), `searchTerms` |
| `observations[]` | Satellite samples (`isSample: true`) with a GeoJSON `extent` and `nearby` suppliers/sites within `checkRadiusKm` (default 25). Order statuses never change because of them |
| `documentKinds`, `homeCountryIds`, `checkRadiusKm` | Labels, the countries to highlight (with the company's sites or suppliers), the flood check radius |
| `materials` | What sourcing can name: each material's `key`, `name`, `industry` and the chain steps (`forms[]`: `key`, `name`, `hsCodes`) it can be bought as |
| `countries` | `code` (alpha-2), `numericCode` (world-atlas id), `name`: the countries a supplier or site can be in. Includes sourcing countries outside any market (Laos, Cambodia, Thailand, …) |

### `GET /suppliers` (viewer)
`?orderId=` (repeated, any spelling): only the suppliers those orders name. The supplier list, then the supplier names orders use that have no record (matched by trimmed, lower-case name; `id`, `documents` and `sourcing` are `null`). Each has `name`, `place`, `country` (alpha-2 or `null`), `location`, `supplies`, `contactName`, `contactEmail`, `orderIds` (the orders that name it), `documents[]` (`kind`, `label`, `detail`, `standards`, `documentNumber`, `issuer`, `expiresOn`, `fromUpload`) and `sourcing[]`: what it buys, `material` (key, e.g. `acacia`), `materialName`, `country`, `form` (chain step, e.g. `roundwood`) and `formName`, `basis` (how we know). The knowledge graph walks from news about a material or country to these suppliers' orders.

### `GET /sites` (viewer)
Factories, ports, warehouses: `id` (for `PATCH`/`DELETE /sites/{id}`), `key` (made from the name, never changes, what observations' `nearby[].ref` uses), `kind`, `name`, `shortName`, `place`, `country`, `location`, `note`, `isRouteOrigin` (the company's route start).

`nearby[].distanceKm` estimates distance to the mapped polygon (including holes) using a local equirectangular projection. The proximity threshold is applied before rounding up to whole kilometres; zero means on or inside the extent. It is a screening estimate, not a survey measurement. The dashed overview circle is an approximate search-area illustration.

The market panel ("changes to check") is built in the frontend from the orders' checks.

### `GET /orders/{id}/what-if` (viewer)
One what-if at a time for one order. Send exactly one of `market`, `shipDate`, or `via`.

`/orders/PO-2291/what-if?market=US` — another market. Paperwork only.
```json
{"data": {"orderId": "PO-2291", "fromMarket": "EU", "toMarket": "US",
  "reuse":      [{"title": "FSC chain of custody", "note": "…", "tag": null}],
  "reevaluate": [{"title": "Lacey Act declaration", "note": "…", "tag": "New"}],
  "unknown":    [{"title": "Buyer requirements", "note": "…"}],
  "dropped":    ["EUDR due-diligence statement"]}}
```
`reuse` means matching supplier records are on file for review; it does not establish validity or shipment coverage. Shipment requirements always stay in `reevaluate`, even when the form is unchanged (`tag: "Prepare"`). Other tags are `New` and `Changes`. `dropped` means absent from the target checklist, not legally unnecessary.

- `422 unknown_market`, `422 same_market` (the order already goes there), `404` for an unknown order.
- `422 invalid_input` when the call sends none of, or more than one of, `market`, `shipDate`, and `via`.

`?shipDate=2027-02-01` compares the planned ship date with that day. `kind` is `ship_date`. Lines whose `effectiveOn` falls between the two dates are in `reevaluate` (`tag: "New"` when the new date is the one that brings them into force). A `changesOn` date between them is `tag: "Changes"`. Unchanged lines are evaluated against supplier evidence: only matching records enter `reuse`; missing or mismatched documents, shipment paperwork and manual checks stay in `reevaluate`, and absent supplier records stay in `unknown`. Arrival time and the buyer's window stay in `unknown`. `422 same_date` when the date is already the planned one.

`?via=SG` compares a routing. `via` is `direct`, `SG`, `MY`, `HK`, `AE`, or `LK`. `kind` is `route`. `routeSensitive` checklist lines (origin proofs) go to `reevaluate` when there is an intermediate stop. `routePoints` contains the ordered origin, optional stop and actual order destination used for both rendering and distance calculation. It is empty if an endpoint or stop cannot be located. `distanceKm` is the great-circle length of those segments; `assumptions` says it is not a voyage or a freight quote. Freight, sailing time, and congestion stay in `unknown`. Unchanged requirements use the same evidence classification as the ship-date comparison, including direct routes. `422 unknown_route`, `422 same_route` when the stop is already the destination country.

Checklists are scoped by HS prefix: wood lines (chapters 44 and furniture 9401/9403), food (chapters 01–23), textiles (50–63), and listed electronics headings. A prefix-less line, such as proof of origin or ISPM 15 packaging, still applies across those products. Each line still cites an official text.

Called from the order's "What if" panel each time the market, date, or route changes. A new call cancels the previous one.

### Saved what-ifs: `/what-ifs`
A what-if from the compare panel kept on record with a note: a proposal, not a change. Saving changes nothing on the order (status, ship date, destination, reports); nothing else reads it yet. Audited as `scenario.saved` / `scenario.deleted` (object: the order).

`POST` (editor) `{"orderId": "PO-2291", "kind": "route", "target": "SG", "note": "Buyer prefers Singapore."}`. `kind` is `market`, `ship_date` or `route`; `target` is a market code, an ISO date, or a `via` code as in `/orders/{id}/what-if`. The comparison is worked out again on the server (same errors as `/orders/{id}/what-if`: `422 unknown_market`, `same_market`, `same_date`, `unknown_route`, `same_route`, `invalid_input` for a bad date, `404` for an unknown order) and stored as it stood. Saving the same order, kind and target again replaces the note and the stored comparison. Note: up to 2,000 characters; blank is `null`.
```json
{"data": {"id": "…", "orderId": "PO-2291", "kind": "route", "target": "SG",
  "label": "Route via Singapore", "note": "Buyer prefers Singapore.",
  "comparison": {"kind": "route", "via": "SG", "reevaluate": […], "unknown": […], "…": "…"},
  "createdBy": {"id": "…", "name": "Lan"}, "updatedBy": {"id": "…", "name": "Lan"},
  "createdAt": "…", "updatedAt": "…"}}
```
`GET` (viewer) lists them, newest change first; `?orderId=` for one order (`404` for an unknown order). `PATCH /{id}` (editor) `{"note": "…"}` edits the note only. `DELETE /{id}` (editor). Another company's ID is `404`.

`POST /suggest` (editor, `SCENARIO_SUGGESTIONS_PER_HOUR`, default 30 per user) `{"orderId", "kind", "target"}`: Gemini (`scenario_note`) reads that comparison and returns a summary, up to 4 `nextSteps` and up to 3 `questions` for the buyer or supplier, each with the comparison line titles (`items`) it rests on, plus `note`, all of it as plain text. Code drops a point whose `items` name no line of the comparison, or that has a link or a figure not in the order or comparison; a summary that fails those checks is `503 ai_unavailable`. Nothing is saved.
```json
{"data": {"summary": "A stop in Singapore asks for a fresh look at origin proof.",
  "nextSteps": [{"text": "Ask the forwarder how the goods stay unaltered.", "items": ["Proof of origin"]}],
  "questions": [{"text": "Who pays any extra freight?", "items": ["Freight cost"]}],
  "note": "A stop in Singapore …\n\nNext steps:\n- …\n\nTo ask:\n- …"}}
```

### `GET /market-requirements/changes` (viewer)
`?days=` (optional, 1–365; default the `RULE_WATCH_DAYS` setting, 90). Checklist lines in force in the markets of the company's open orders (ship date today or later) that take effect (`effectiveOn`) or change (`changesOn`) between today and `until`, oldest first, each with the open orders to that market and HS prefix that ship on or after that day.
```json
{"data": {"start": "2026-10-15", "until": "2027-01-13", "days": 90,
  "changes": [{"on": "2027-01-01", "kind": "changes", "market": "US", "marketName": "United States",
    "requirementKey": "tariff", "title": "…", "whatChanges": "…", "orderIds": ["PO-6"],
    "source": {"documentId": "…", "quote": "…"}}]}}
```
The company report's "Checklist changes coming up" section is built from the same list (`trade_map.list_checklist_changes`). `422` for `days` outside 1–365.

### Suppliers and sites (editor)
Editors enter them in the map's side panel, or a supplier from an order's analysis report (its next moves open the same form); viewers don't see the controls. The location comes from a click on the 2D map (which also suggests the country) or from typed `latitude, longitude`. After a save or delete the page reloads the map (`GET /trade-map`, `/orders`, `/suppliers`, `/sites`), so order checks and flood proximity are recomputed. Each change writes an audit event (`supplier.created|updated|deleted`, `company_site.created|updated|deleted`).

`POST /suppliers` → `201`:
```json
{"name": "Dong Nai Veneer", "place": "Bien Hoa, Dong Nai", "country": "VN",
 "location": {"latitude": 10.95, "longitude": 106.82}, "supplies": "Acacia veneer",
 "documents": [{"kind": "formaldehyde", "detail": "Test report, May 2026", "standards": ["EN 717-1"]}]}
```
Only `name` (1–300) is required. `place` ≤200, `supplies` ≤1000 (blank is stored as `null`), `country` an alpha-2 code from `countries` (`UK` is read as `GB`), `location` −90..90 / −180..180, `contactName` ≤200 and `contactEmail` (one address; supplier messages are pre-filled with it), up to 20 `documents`, one per `kind` from `documentKinds` (`detail` 1–500, up to 10 `standards`, optional `documentNumber` ≤100, `issuer` ≤200, `expiresOn` `YYYY-MM-DD`). A typed document and one confirmed from an upload (`POST /supplier-documents/{id}/confirm`) are the same record; a kind kept in the list keeps its upload link (`fromUpload`). Returns the supplier with `id`, labelled `documents` and `analysedOrderIds`: the orders that name it (by the name key below) were analysed again, as `POST /runs` would, so their statuses and next steps follow the new record. Empty when no order names it, or when the run failed (the supplier is saved either way and the orders wait for "Analyse orders").
- `409 supplier_exists`: the company has a supplier with the same name, ignoring case and spacing. Orders match suppliers on that key, so a renamed supplier stops matching orders written with the old name.
- `422 invalid_input` with `fieldErrors.country` / `fieldErrors.documents` for an unknown country or document kind.
- `sourcing` (optional, ≤20): `[{"material": "acacia", "country": "VN", "form": "roundwood", "basis": null}]`, keys from the map's `materials`; one line per material and country; `basis` defaults to "Entered on the trade map". `422` with `fieldErrors.sourcing` for an unknown material, a country not on the map, or a form outside the material's chain. Saving sourcing analyses nothing again (analysis doesn't read it).

`PATCH /suppliers/{id}` changes only the fields sent; `null` clears `place`, `country`, `location`, `supplies`. `documents` and `sourcing` each replace the whole list (send `[]` to clear it). `name`, `documents` and `sourcing` can't be `null`. Same errors as `POST`. Sending `documents`, or a `name` with another key, analyses again the orders that matched before and after (`analysedOrderIds`); a new place, contact or location runs nothing.

`DELETE /suppliers/{id}` → `{"deleted": true, "analysedOrderIds": [...]}`. Its documents go with it, and the certificate files uploaded for it are deleted from Cloud Storage (kept 30 days as noncurrent versions); its orders stay, named on the order without a record (supplier checks become `unknown`), and are analysed again, so their next step is to add the supplier.

`POST /sites` → `201`:
```json
{"kind": "warehouse", "name": "Da Nang warehouse", "shortName": "Da Nang", "place": "Tien Sa port, Da Nang",
 "country": "VN", "location": {"latitude": 16.12, "longitude": 108.21}, "note": "", "isRouteOrigin": false}
```
`kind` (`factory` / `port` / `warehouse`), `name` and `place` (1–200) and `location` are required. `shortName` (≤60, the map label) defaults to the name; `note` ≤1000. The `key` is made from the name (`da-nang-warehouse`, then `-2`, …) and never changes. At most one site is the route origin: `isRouteOrigin: true` moves it from any other site. Returns the site in the `sites[]` shape.

`PATCH /sites/{id}` changes only the fields sent; only `country` can be `null`. `DELETE /sites/{id}` → `{"deleted": true}`; deleting the route origin leaves the map to start routes from the company profile's origin.

Both: `404` for another company's supplier or site.

## Trade defence risk
How likely a market is to open an anti-dumping or anti-subsidy case against the exporting country on a product in the next 12 months. The scores are made by the Order features job (`ml/trade_risk/order_features.py`), which writes `import_figures`, `trade_flow_features`, `trade_risk_scores` and `trade_cases`; these routes only read them (`services/trade_risk.py`). Saving, editing or importing an order keeps its pair (market, exporter, HS 6) in `order_trade_pairs` and starts the job (`--unscored-pairs`) for pairs with no score yet, so the score is usually ready before anyone asks; the row is deleted with the order. The exporting country is the company's route-origin site's country, else any site's, else the profile's origin. EU members are one market (`EU`), and so are the Eurasian Economic Union (`EAEU`) and the Gulf states (`GCC`). Scores and reasons only: the trade figures are never returned (UN Comtrade's terms); `sources` holds the credit lines.

### `GET /trade-risk/orders/{id}` (viewer)
The risk for the order's destination, the company's country and the order's HS code (first 6 digits). `404` for an unknown order.
```json
{"data": {"orderId": "PO-1", "market": "EU", "exporter": "VN", "hs6": "441233",
  "status": "scored", "level": "high", "score": 0.0143, "percentile": 0.991,
  "reasons": [{"feature": "import_value_vs_last_year", "text": "Imports grew 4.0× in a year"}],
  "note": null, "backfillStarted": false, "modelVersion": "2026-11-24",
  "dataFrom": "2025-09", "dataTo": "2026-08", "dataSource": "comtrade", "scoredAt": "…",
  "similarCases": [{"caseId": "…", "kind": "AD", "market": "EU", "exporter": "CN", "hs6": "441233",
    "year": 2024, "product": "Plywood", "outcome": "duty imposed", "dutyPct": 25.5}],
  "sources": ["Source: UN Comtrade", "CEPII BACI", "…"]}}
```
- `status: "scored"`: `level` is `high` (the top 1% of the model's reference rows: every trade flow of its latest year), `medium` (the next 4%) or `low`. `score` is the probability the model gives; it is small even when high, so show the level, not the number.
- `status: "pending"`: the pair has no score yet; the job is (re)started for it (`TRADE_RISK_JOB` in production, `TRADE_RISK_JOB_COMMAND` locally; `backfillStarted` false when neither is set, and the monthly run scores it). Ask again after about 10 seconds; a pair starts the job at most once in 10 minutes per instance. Reading an order's risk also updates its saved pair when it changed (e.g. the company's country).
- `status: "no_data"`: `note` says why (no 6-digit HS code, no company country, no recent imports of the product from that country, or imports under $1M a year).
- A market that has never opened a case is `level: "low"` with no `score` and a `note`.
- `dataSource` is `comtrade` (the latest 12 months, `dataFrom`/`dataTo` as months) or `baci` (a year, when Comtrade has no complete recent months).
- `similarCases`: up to 3 earlier cases, closest first (this market on the product against this exporter, then against others, then other markets on it, then related products in this market). `outcome` is `duty imposed`, `pending` (opened this year or last, no duty yet) or `no duty`.

### `GET /trade-risk` (viewer)
`?destination=KR&hsCode=4412.33[&exporter=ID]`: the same for any destination (a country code, or "Busan, KR"), from the company's country unless `exporter` (alpha-2) is given; `orderId` is null; a pair with no score starts the job with `--pair`. `422 bad_destination` without a country code.

## Supplier documents

A supplier's certificate uploaded as a file: AI reads it, a person confirms the fields, then it counts in the trade map and analysis.

### `POST /suppliers/{id}/documents` (editor, rate limited, AI)
`multipart/form-data` with `file`: `.pdf`, `.png`, `.jpg`/`.jpeg`, ≤4 MB, checked by its first bytes. The file is saved in Cloud Storage and Gemini reads it. Returns `201` with the draft:
```json
{"id": "…", "supplierId": "…", "filename": "geo.pdf", "contentType": "application/pdf", "sizeBytes": 51234,
 "status": "draft", "createdAt": "…", "confirmedAt": null,
 "extracted": {"kind": "geolocation", "documentNumber": "GEO-2026-118", "issuer": "…",
               "issuedOn": "2026-09-01", "expiresOn": "2027-10-14", "standards": [],
               "detail": "Plot coordinates for the 2026 acacia harvest, 4 plots", "notes": null,
               "sourcing": [{"material": "acacia", "materialName": "Acacia", "country": "VN", "form": "roundwood",
                             "formName": "Logs (wood in the rough)", "readAs": "Acacia mangium, logs, VN"}]}}
```
`sourcing`: materials the document names that the knowledge graph knows (species and broad words are matched to its materials, the form to a chain step), suggested for the supplier's sourcing; `country` is `null` when the document doesn't say or it isn't on the map. Others are dropped. A `kind` that isn't a known document kind and dates that aren't `YYYY-MM-DD` come back `null`. Nothing is saved when the AI step fails (`503`). `404` for another company's supplier; `422 invalid_file_type` / `file_too_large` / `empty_file` / `invalid_file`.

### `POST /supplier-documents/{id}/confirm` (editor)
`{id}` is the upload. Body: the fields as the person checked them: `kind`, `detail`, `standards`, `documentNumber`, `issuer`, `expiresOn`, and `sourcing` (the suggested materials the person kept, as in `POST /suppliers`): added to the supplier's sourcing with `basis` "From <document kind> (<file name>)", keeping lines it already has. Writes the supplier's document of that kind (replacing an older one) and returns it with its `uploadId`. `409 already_confirmed`, `422` for an unknown kind.

---

## Regulations

`#/workspace/regulations` (`frontend/src/Regulations.tsx`) lists regulations, uploads company texts, shows version history and downloads files with bearer authentication. Document deep links use `#/workspace/regulations/documents/{id}`; trade-map citations link there. Viewers can read/download; only owners/editors can upload.

A regulation has versions. Each version is one uploaded file. The list includes the company's own regulations plus shared official texts (`shared: true`, loaded by `seed_reference_data`: EUDR, Lacey Act, ISPM 15, …). Shared ones can be read and downloaded but not given new versions. Files live in Cloud Storage (`REGULATION_DOCUMENT_BUCKET`). Without storage access, uploads and downloads return `503 storage_not_configured`.

### `POST /regulation-documents` (editor, rate limited)
`multipart/form-data`: `file` (`.pdf` / `.html` / `.htm` / `.txt`, ≤4 MB, a PDF must start with `%PDF-`), `title` (1–300), optional `sourceUrl` (http(s), ≤2000, kept as a reference and never fetched), and either:
- no `regulationId` → a new regulation at version 1, with an optional `officialId` (≤100, e.g. `32023R1115`);
- `regulationId` → the next version of that company regulation (send no `officialId`).

Returns `201`:
```json
{"id": "…", "title": "EUDR consolidated text", "filename": "eudr.pdf", "contentType": "application/pdf",
 "sizeBytes": 812345, "checksum": "sha256…", "sourceUrl": "https://eur-lex.europa.eu/…",
 "regulationId": "…", "versionNumber": 2, "createdAt": "…"}
```
- `409 regulation_exists`: this company already uses the `officialId`. Upload the file as a new version of that regulation instead.
- `409 already_uploaded`: the same file is already a version of this regulation, or two uploads raced.
- `404`: `regulationId` is another company's or a shared regulation.
- `422 invalid_file_type` / `file_too_large` / `empty_file` / `invalid_pdf`.

### `GET /regulation-documents/{id}` (viewer)
Metadata of one version, same shape as the upload response. Works for the company's own and shared documents.

### `GET /regulation-documents/{id}/file` (viewer)
The file bytes. Always sent as `Content-Disposition: attachment` with `nosniff`, so uploaded HTML is never rendered on our domain. The trade map's `checks[].source.documentId` points here.

### `GET /regulations?officialId=` (viewer)
Every regulation, oldest first, with `versionCount` and `latestVersion`. With `officialId` it returns only the matching one, so an upload form can pre-select "new version of …".

### `GET /regulations/{id}` (viewer)
The regulation plus `versions[]`, newest first.

## Market requirements (drafted and reviewed)

What a regulation version requires, per market, with the sentence that says so. Shared ones come from the seed. A company's own are drafted by AI from its own regulation documents and reviewed by the owner. Only reviewed ones in a version with no drafts left are checked; then the earlier versions' requirements become `replaced`.

```json
{"id": "…", "marketCode": "EU", "requirementKey": "buyer_chain", "title": "FSC chain of custody (buyer policy)",
 "level": "supplier", "documentKind": "chain", "acceptedStandards": [], "form": null, "hsPrefixes": [],
 "why": "…", "sourceQuote": "Suppliers must hold an FSC chain-of-custody certificate for all solid wood.",
 "quoteVerified": true, "effectiveOn": null, "dutyRatePercent": null, "status": "draft", "shared": false,
 "regulationDocumentId": "…", "reviewedAt": null}
```

### `POST /regulation-documents/{id}/requirements` (editor, rate limited, AI)
Reads the version's text (PDF, HTML or plain text). A text longer than about 120,000 characters is cut down to the sections closest in meaning to an exporter's obligations (embeddings, nothing stored). Gemini drafts the requirements; code drops drafts with an unknown market or document kind, a bad key or HS prefix, or a quote that isn't in the text (word for word, ignoring line breaks, hyphenation and EU amendment markers; a quote joining passages counts when each sentence is there). A key over 40 characters is shortened. A scanned PDF (no text) is sent to Gemini as a file and its drafts have `quoteVerified: false`. Replaces earlier drafts of the version. Returns `201` with the `GET /regulations/{id}/requirements` shape plus `readAs` (`text` / `scanned_file`), `sectionsSelected` and `dropped` (counts by reason, e.g. `{"quote_not_in_document": 1}`).
- `403 shared_regulation`: shared official texts are maintained in the seed. `404`: another company's document.
- `409 already_reviewed`: the version already has reviewed or rejected requirements; upload a new version instead.

### `GET /regulations/{id}/requirements?version=` (viewer)
The requirements one version sets (default: the latest), and what changed from the previous version:
```json
{"regulationId": "…", "documentId": "…", "versionNumber": 2, "previousVersionNumber": 1, "inForce": false,
 "requirements": [ …market requirements… ],
 "changes": [{"marketCode": "EU", "requirementKey": "buyer_chain", "title": "…", "change": "changed", "fields": ["hsPrefixes"]},
             {"marketCode": "EU", "requirementKey": "buyer_formaldehyde", "title": "…", "change": "added", "fields": []}]}
```
`inForce`: no drafts left and at least one reviewed. `change`: `added` / `changed` / `removed`. Rejected requirements count as absent.

### `PATCH /market-requirements/{id}` (owner)
Edit a draft (`marketCode`, `title`, `level`, `documentKind`, `acceptedStandards`, `form`, `hsPrefixes`, `why`, `sourceQuote`, `effectiveOn`, `dutyRatePercent`) and/or decide it with `status`: `reviewed` | `rejected`. Editing `sourceQuote` marks it verified (the reviewer checked it against the file). Returns the requirement.
- `404` for shared requirements and other companies'. `409 already_reviewed` once decided. `409 requirement_exists` when an edit would duplicate a market + key in the version. `422` for an unknown market or document kind, HS prefixes that aren't 2–10 digits, or a supplier requirement without a document kind.

## Analysis (runs and reports)

A run checks orders against the market requirements, prices the problems, applies the checked playbook rules, suggests one action and audits the result. Plain code, no AI: it finishes inside the request.

### Cost settings

The numbers analysis uses when a regulation doesn't give one. Shared defaults are seeded (`reference.json` `costDefaults`); a company can set its own.

#### `GET /company/cost-settings` (viewer)
```json
[{"key": "delay_per_day", "label": "Delay: cost of each day an order waits (storage, late fees)",
  "unit": "USD", "value": 35000, "source": "company_setting", "defaultUnit": "USD", "defaultValue": 20000},
 {"key": "supplier_lead_days", "label": "Days a supplier needs to send a new document",
  "unit": "days", "value": 14, "source": "default", "defaultUnit": "days", "defaultValue": 14}, …]
```
Keys: `delay_per_day`, `missing_document`, `new_test` (money: `value` in hundredths of `unit`), `supplier_lead_days` (`unit` `days`).

#### `PATCH /company/cost-settings` (owner)
`{"settings": [{"key": "delay_per_day", "value": 35000, "unit": "USD"}]}`. `value: null` goes back to the default. A money setting may change currency; a days setting can't. Returns the full list. `422` for an unknown key or a bad unit.

### `POST /runs` (editor, rate limited)
Body optional: `{"orderIds": ["PO-2291"]}` (default: every order). Updates each order's `status` and returns `201` with the run:
```json
{"id": "…", "status": "done", "orderCount": 4, "playbookRevision": 3,
 "steps": [{"name": "relevance", "summary": "3 of 4 orders ship to a market with a checklist (EU, US)."},
           {"name": "exposure", "summary": "3 exposed (2 missing data), 1 clear. Checked against 30 market requirements."},
           {"name": "cost", "summary": "Estimated cost: USD 14,775.00."},
           {"name": "playbook", "summary": "2 checked rules (playbook revision 3) fired 2 times. …"},
           {"name": "plan", "summary": "4 orders have a suggested action."},
           {"name": "auditor", "summary": "4 of 4 reports passed the checks; 1 go to human review."}],
 "costSettings": [ …the values used… ], "error": null, "createdAt": "…", "finishedAt": "…",
 "reports": [{"id": "…", "orderId": "PO-2291", "state": "pass", "orderStatus": "exposed", "blocked": false,
              "costTotals": {"USD": 120000}, "missingData": []}]}
```
- `missingData`: why the order needs data (no HS code, no checklist for the destination, a supplier not on the map); empty otherwise.
- `422 unknown_orders`, `422 no_orders`. `500 analysis_failed`: the run is saved as `failed` and nothing else changes.

### `GET /runs/{id}` (viewer)
The same shape. Step summaries never include AI reasoning.

### `GET /reports/{id}` (viewer)
One order's report. Stored as it was written, so it reads the same after requirements, rules or settings change.

| Key | Holds |
| --- | --- |
| `state` | `pass`, `needs_human_review` (an `owner_review` rule fired or the audit failed), `rejected` (reserved) |
| `orderStatus`, `blocked` | What the order became: `exposed` (a document missing or mismatched, or `missingData`: no HS code, no checklist for the destination, or no supplier record; the suggested action names what to add) or `clear`. Reports and statuses from before may still say `needs_data`; `blocked` when a `block` rule fired |
| `order`, `orderSource` | The order as analysed and its CSV row (`importId`, `rowNumber`) |
| `findings[]` | Every requirement checked, as in the trade map's `checks[]`, each with its source and quote |
| `costLines[]` | `kind` (`missing_document` / `new_test` / `delay` / `duty`), `label`, `quantity`, `unitAmountMinor` or `baseAmountMinor` + `ratePercent`, `amountMinor`, `currency`, `formula` ("4 days × USD 200.00"), `basis[]` (`regulation` with its source, `company_setting` or `default`) |
| `costTotals`, `problemCostTotals` | By currency; the second leaves out duties (what playbook rules on `estimated_cost` compare) |
| `unpricedCosts[]` | Duties the regulation states but whose rate changes on or before the ship date (`changesOn`): `label`, `reason`, `source`, no amount, so the report never shows a rate it knows may be wrong |
| `rulesFired[]`, `rulesNotChecked` | Checked rules that fired (`ruleId`, `text`, `action`, `note`, `conditions` in words); enabled rules that are stored only |
| `suggestedAction` | `kind` (`complete_data` / `request_documents` / `move_ship_date` / `recheck_landed_cost` / `none`), `text`, `requestBy` |
| `audit` | `passed`, `problems[]`: every finding has a quote, every cost line re-computes and names its basis, totals add up, every rule exists |
| `missingData`, `daysUntilShip`, `market` | What's missing, days to the ship date at run time, the market |

## HS code suggestions

For orders imported without an HS code. A code from the CSV is never replaced.

### `POST /orders/{id}/hs-suggestions` (editor, rate limited, AI)
1. Retrieves candidates: the company's past orders with a code and a similar product name (word similarity, `pg_trgm`), and the 12 official tariff lines closest in meaning to the product name (embeddings of the seeded HS headings, pgvector; shared words when embeddings aren't available).
2. Gemini picks up to 3 codes, preferably from the candidates, citing the ones it used.
3. Code keeps codes that are real tariff lines (or a past order's code) and only the citations it was shown. Earlier pending suggestions become `rejected`.

Returns `201` with the list:
```json
[{"id": "…", "hsCode": "9403.40",
  "description": "Other furniture and parts thereof: Wooden furniture of a kind used in the kitchen",
  "reason": "Same product as PO-1: wooden kitchen furniture.",
  "basedOn": [{"type": "order", "ref": "PO-1", "text": "Wooden kitchen furniture set", "hsCode": "9403.40"},
              {"type": "heading", "ref": "9403.40", "text": "Other furniture and parts thereof: …", "hsCode": null}],
  "status": "pending", "createdAt": "…", "decidedAt": null}]
```
`409 has_hs_code` when the order already has one.

### `GET /orders/{id}/hs-suggestions` (viewer)
Every suggestion for the order, newest first, with its status.

### `POST /hs-suggestions/{id}/accept` (editor)
Sets the order's HS code, rejects the other pending suggestions, and analyses the order again. Returns `{"suggestion": {…}, "order": {…}, "run": {…as POST /runs…}}`. `409 already_decided`, `409 has_hs_code`.

### `POST /hs-suggestions/{id}/reject` (editor)
Returns the suggestion. `409 already_decided`.

## Shareable reports (report drafts)

A report is generated into a draft that only its author sees (`report_drafts`). The draft keeps the generated report (`original`) and an editable copy (`content`). Everything in `content` can be edited, but the PDF shades every line that differs from `original`, notes per section what was changed, added or left out and by whom, and says "contains edits by <name>" in the footer. Sending locks the draft. An order report is the shareable copy of the order's latest analysis report (`GET /reports/{id}`): analysis decides statuses and costs; this repeats them for a reader outside the app.

Content shape (camelCase): `{title, subtitle, summary, sections: [{id, layout: "facts"|"table"|"sources", heading, note, empty, columns, widths, toneColumn, included, rows: [{id, cells: [..one per column..], tone: "gap"|"warn"|null, included}]}]}`. A cell whose last line is only a URL renders as a link (`Publisher\nhttps://…`).

### `POST /report-drafts` (viewer)
`{"kind": "order", "orderId": "PO-2291"}` or `{"kind": "company", "days": 30}` (7–180). `201` with the draft:
```json
{"data": {"id": "…", "kind": "company", "title": "What's happening and what it affects", "scope": {"days": 30},
  "createdAt": "…", "updatedAt": "…", "sentAt": null, "sentTo": null,
  "companyName": "Binh Duong Wood Co.", "preparedBy": "Lan",
  "content": {…}, "original": {…},
  "edits": {"header": false, "sections": 0, "rowsEdited": 0, "rowsAdded": 0, "rowsRemoved": 0}}}
```
- Order: order facts, the document checklist exactly as `GET /orders?checklist=all` checks it, what the order's latest analysis found (`analysis`: next step, estimated cost, review state, playbook rules fired, missing data; `costs`: each cost line with its formula and basis, and unpriced duties), cited sources with quotes, the CSV row. Preparing a report never starts an analysis (that changes order statuses and needs an editor); without one the sections say "Not analysed yet", and they say so when the checklist has changed since the analysis. `404` for another company's order.
- Company: at a glance; checklist lines in the markets the company ships to that take effect or change in the next `days`, with the open orders shipping on or after that date; News watch alerts (high and medium, last `days`), as `GET /news-alerts` gives them to the caller (if News watch can't be read the section says so), an alert about a scored trade measure at the company's severity with its reason first in "Why it matters" (the same as `GET /news-matches` `severities`), each naming the orders someone confirmed it affects (`/news-matches`); floods within the check radius of suppliers and sites (last `days`); regulation versions added in the last `days` and the open orders whose checklists cite that regulation; open orders with document gaps; suppliers to follow up; sources.

### `GET /report-drafts` (viewer)
The caller's 30 most recently updated reports (summary fields only).

### `GET /report-drafts/{id}` (viewer, author only)
Another member's draft is `404`.

### `PATCH /report-drafts/{id}` (viewer, author only)
`{"content": {…}}` replaces the content. Sections can't be added, removed or reordered, and their `layout`, `widths`, `toneColumn` and column count can't change (`422 invalid_report`); generated lines are left out with `included: false`, not deleted. New lines need a new `id`. `409 report_already_sent` once sent.

### `GET /report-drafts/{id}/pdf` (viewer, author only)
The PDF of the saved content, `inline` for the preview; `?download=true` makes it an attachment.

### `POST /report-drafts/{id}/email` (editor, author only, rate limited)
```json
{"to": ["buyer@example.com"], "message": "Optional note, ≤1000 chars"}
```
```json
{"data": {"recipients": ["buyer@example.com"], "sandbox": false, "sentAt": "2026-10-15T09:12:00Z"}}
```
- `to`: 1–5 plain addresses (no display names), trimmed and de-duplicated. Replies go to the sender's own email. Subject: `<company>: <title>`.
- Optional `Idempotency-Key` header (the frontend sends a new one per dialog): Resend sends once per key for 24 hours. The draft is locked (`SELECT … FOR UPDATE`) while sending; a second send is `409 report_already_sent`.
- `sandbox: true` means `RESEND_API_KEY` isn't set: built and audited, not delivered.
- Writes a `report.emailed` audit event with the recipients, note and edit counts (logs only carry counts).
- `422 invalid_input` (bad addresses), `422 email_rejected`, `429 rate_limited` (`REPORT_EMAILS_PER_HOUR`, default 20 per user), `502 email_failed`, `503 email_unavailable`.

## News watch: sources

Moved from the AI service's `/api/sources` and `/api/scan-rules` (Phase 2). The records stay in
Firestore (`sources`, `companySources/{companyId}`, the project in `GOOGLE_CLOUD_PROJECT`), where
the AI service's news scan reads them; each scan also brings the sources' search records up to
date. Built-in sources are shared by every workspace; a company's own sources only it sees.
Signed out (the browser demo), the reads return the shared sources and the rule as configured.

### `GET /news-sources` (viewer, or signed out)
The sources the caller sees: `id`, `name`, `url`, `kind`, `builtIn`, `shared`, `enabled` (for the
caller's company: a shared source it switched off is `false`), `addedAt`, and from the latest scan
`lastFetchedAt`, `lastOk`, `lastCount`, `lastError`. Never another company's own source or owner IDs.

### `POST /news-sources` (editor)
`{name, url}`. Reads the feed once (public HTTPS only: every address the host resolves to must be
public, and the request connects to the checked address; at most 3 MB and 3 redirects) and returns
`{source, sample}` (its three newest articles). `400 feed_unreadable` with the reason,
`409 source_exists` (a feed the company already sees), `400 too_many_sources` (10 per company, 100
in all). Audited `news_source.added`.

### `PATCH /news-sources/{id}` (editor)
`{enabled}`. A shared source is switched off for the caller's company only; the company's own source
for real. Returns the source as the caller now sees it. Audited `news_source.enabled` / `.disabled`.

### `DELETE /news-sources/{id}` (editor)
The company's own source only (`400 built_in_source` / `shared_source` otherwise). Audited
`news_source.deleted`. Another company's source is `404`.

### `GET /news-settings` (viewer, or signed out)
`{maxAgeDays, skipOld}`: scans skip articles published more than `maxAgeDays` before them
(`SCAN_MAX_AGE_DAYS`, which must match the AI service's) unless the company set `skipOld` false.
`null` when the rule is off on this service.

### `PATCH /news-settings` (editor)
`{skipOld}`: for the caller's company only; then only it sees what old articles raise.
`400 no_age_rule` when the rule is off. Audited `news_settings.updated`.

### `POST /news-scans` (editor)
"Scan now". Moved from the AI service's `/api/scan` (Phase 2). Takes the scan lock (Firestore
`locks/scan`), writes the scan record and starts the Cloud Run job `exportmate-backend-news-scan`
(`NEWS_SCAN_JOB`; locally the scan runs in this process), then answers `202 {scan}` at once with
the record (`status: running`); `GET /news-alerts` shows it until it ends. `429 scan_blocked`
while a scan runs or within 10 minutes of the last one; `503 scan_unavailable` if the job
couldn't start. Audited `news_scan.started`. Cloud Scheduler starts the same job daily at 07:00
Asia/Ho_Chi_Minh. The scan (`services/news_scan.py`) reads the enabled sources, screens new
articles (patterns, then Model Armor with `MODEL_ARMOR_TEMPLATE`), asks Gemini which items each
affects in each company's goods (the demo company's are the sample stock), writes `articles`, `impacts` and the
scan, and adds them to the assistant's search (`RAG_BUCKET`, `core/rag_index.py`).

### `GET /news-alerts` (viewer, or signed out)
Moved from the AI service's `/api/impacts` (Phase 2). `{impacts, scan}`: the newest 60 alerts about
the caller's goods (signed out: the demo company's, `DEMO_COMPANY_ID`), as the news scan stored them in
Firestore `impacts` (fields passed through as they are), and the latest scan. An alert must come
from a source the caller sees and has switched on and pass the caller's age rule. In `scan`,
`impactsFound` counts the caller's alerts and other companies' own sources are left out.

An alert about a trade measure also carries `measure` (`news_scan_rules.clean_measure`), for the
harshness model: `kind` (`anti_dumping`, `anti_subsidy`, `safeguard`, `tariff`, `ban`, `quota`,
`other`), `stage` (`petition`, `opening`, `preliminary`, `final`, `review`, `revoked`, `unknown`),
`markets` and `origins` (2-letter codes; no origins: every country), `product` (the article's
words), `productHs` (4- or 6-digit codes, from Gemini's knowledge of the HS when the article
doesn't state them; unlike `mentions.hsCodes`), and `dutyPercent` when the article states one.
The article keeps the first measure any company's assessment gave (Firestore `articles`, and
Postgres `trade_measures`, one row per article), and the scan starts the Order features job with
`--unscored-measures` when there are anti-dumping, anti-subsidy or safeguard ones
(`core/trade_risk_job.start_unscored_measures`; the scan record's `measuresSaved` and
`measuresToScore`). The job's harshness model scores the measures with no score yet into
`harshness_scores`, one row per market, exporter and HS 6, shared by every company. No route serves
them yet.

### `GET /news-goods` (viewer, or signed out)
Moved from the AI service's `/api/inventory`. `{kind, items, owner, updatedAt, watchedSince}`.
`company`: one item per product and HS code from the company profile's products and its orders
(`sku` `G-…`, `name`, `hsCode`, `markets`, `orders`, `source` `profile`/`orders`, `supplier`), at
most 60, kept in Firestore `companyGoods/{companyId}` for the scan and rebuilt when 15 minutes
old; `watchedSince` is when the scan first read back news for them (`null`: from the next scan).
`sample` (signed out): the demo company's goods, the synthetic stock the AI service's
`npm run seed` writes to `companyGoods/<DEMO_COMPANY_ID>`, read as stored (with quantities and
values).

## Assistant

Moved from the AI service's `/api/chat`, `/api/audits` and `/api/memories` (Phase 2, step 4). The
agents still run on Agent Runtime (`ai/server/runtime.js`); these routes pass each turn to them
(`core/agents.py`: `AGENTS_AT=runtime` and `AGENT_RUNTIME`, or a local runtime.js's URL) and read
the audits they store in Firestore `audits`. Frontend: `frontend/ai/chat/agent-client.ts`.

### `POST /assistant/chat` (viewer, or signed out)
`{sessionId, messages, demo?}`: the conversation (at most the last 20 turns, 4000 characters
each), ending with the user's question. Streams NDJSON (`application/x-ndjson`): `{type: "step",
step}` as the agents work, then `{type: "done", reply, citations, audit}` or `{type: "error",
error}`. A company chat carries the company profile and sites, the company's News watch access
and the member's own token, which the agents use to read the company's orders and playbook from
this API; `demo` is ignored. Signed out it is the browser demo: the demo company's access and the
`demo` orders and rules the browser sent, which the agents check. One `chat.completed` log line per
answer (the chat metrics in `infra/terraform/ai_service.tf`). `400 invalid_chat`, `429
rate_limited` (`CHAT_LIMIT_PER_CLIENT` per client address and `CHAT_LIMIT_PER_INSTANCE` per
instance, per hour), `503 assistant_not_configured` (no `AGENTS_AT`).

### `GET /assistant/audits?session=` (viewer, or signed out)
The audit of every answer in a chat session, oldest first (steps without the model's raw
reasoning, citations, checks, usage). A company chat's audits also need a member of that company.
`400 invalid_session`.

### `GET /assistant/memories` (viewer)
`{memories: [{id, fact, updatedAt}], enabled, keepDays}`: what Memory Bank remembers about the
caller (Account › What the assistant remembers), `enabled` false without `AGENT_RUNTIME`.

### `DELETE /assistant/memories/{id}` (viewer)
Forgets one of the caller's memories. `404 not_found` for one that isn't theirs.

## News watch and orders

News watch (the AI service) matches each article to the company's goods (what its profile names and its orders ship), not straight to orders. The backend suggests which of the company's orders an alert may affect, and people decide (`news_order_reviews`, `services/news_matches.py`). Suggestions come from walking the knowledge graph (`services/knowledge_graph.py`, data in `app/knowledge_graph/`), only for orders that haven't shipped:
- **From what the article names** (the alert's `mentions`: `materials`, `hsCodes`, `originCountries`, `markets`): an order whose supplier buys a named material and/or from a named country (`supplier_sourcing`). The path follows the material chain from the form the supplier buys to the order's product; when the article names a product of the chain (logs, 4403), the order's product must be made from it. Named markets limit the orders to those shipping there.
- **From each item the alert names** (`GET /news-goods`): an order with the item's HS heading (first four digits) shipping to one of the item's markets (`EU`, `US`…; items with no export market, such as raw material, match on the heading alone). A suggestion is a guess until an owner or editor confirms or rejects it, and only confirmed links reach reports. Alerts and goods are read as the caller sees them. A review keeps a copy of the alert's headline and link, so it outlives the alert.

### `GET /news-matches` (viewer)
```json
{"data": {"newsAvailable": true, "matches": [
  {"impactId": "a1b2…", "orderId": "PO-2291", "product": "Acacia plywood · 18 mm", "destination": "Rotterdam, NL",
   "market": "EU", "shipDate": "2026-10-27", "suggested": true,
   "reason": "HS 4412 and ships to EU, like PLY-001 Acacia plywood 18 mm named in this alert.",
   "review": {"verdict": "relevant", "note": "Our EU lots.", "reviewedBy": {"id": "…", "name": "Lan"}, "reviewedAt": "…"},
   "path": [{"kind": "mention", "label": "HS 4412", "link": null, "sourceTitle": null, "sourceUrl": null, "quote": null},
            {"kind": "order", "label": "PO-2291 Acacia plywood · 18 mm", "link": "same HS heading", "sourceTitle": null, "sourceUrl": null, "quote": null}]}]}}
```
`path` is how the graph reached the order, in steps (`mention`, `supplier`, `product`, `order`); a supplier path reads e.g. *acacia logs, VN → Binh Phu Wood ("buys acacia from Vietnam (species document)") → Logs (HS 4403) → Veneer sheets (HS 4408, "used to make", with the FAO quote and link) → Plywood (HS 4412) → PO-2291*. Empty for an order a person linked. One entry per alert and order: every current suggestion (with its verdict, or `review: null` while it awaits one), plus orders a person linked or reviewed that are no longer suggested (shipped, HS code changed). Only alerts News watch returns now are listed. `newsAvailable: false` and no matches when the AI service can't be reached.

`severities`: each alert's severity for the caller's company, for alerts whose trade measure has a
harshness score (`harshness_scores`; services/alert_severity.py). The level is the harshness of the
row for one of the company's own orders (its market, exporting country and HS 6), else the case's
harshest row; one up when an open order the alert reaches ships within 90 days (not only through a
doubted link; a confirmed order always counts), one down when it reaches none:
```json
{"impactId": "a1b2…~co-1", "level": "high",
 "reason": "Medium harshness for Vietnam's HS 441233 into the US (your order's product); 1 open order it reaches ships within 90 days.",
 "harshness": {"market": "US", "exporter": "VN", "hs6": "441233", "level": "medium", "score": 0.31,
               "reasons": ["Imports grew 2.2× in a year"], "scoredBy": "model", "modelVersion": "2026-11-28"},
 "ownOrderRow": true, "ordersSoon": 1}
```
`harshness.scoredBy` is `model` for anti-dumping, anti-subsidy and safeguard measures and `gemini`
for the other kinds (rated by the Order features job from the same figures). Alerts with no score
(not scored yet, or no measure) are left out, and News watch shows the scan's level for them.

### `GET /news-matches/accuracy` (viewer)
```json
{"data": {"byWay": [{"via": "supplier", "confirmed": 1, "rejected": 1}, {"via": "hs", "confirmed": 4, "rejected": 3},
                     {"via": "linked", "confirmed": 1, "rejected": 0}],
          "byLink": [{"fromLabel": "Sawn wood (lumber) (HS 4407)", "toLabel": "Wooden furniture … (HS 9403.30, 9403.40)",
                      "link": "used to make", "confirmed": 0, "rejected": 1}]}}
```
The company's verdicts by how each suggestion was found (`supplier`: through a supplier's sourcing and the material chain; `hs`: same HS heading; `linked`: a person added the order), and by each chain link in the supplier paths people judged, most rejected first. A review keeps the way and path it was suggested with (`news_order_reviews.via`, `.path`).

Each `byLink` row also has `fromKey` / `toKey` (graph nodes; `null` for paths stored before steps had keys) and `doubt`.

### `GET /knowledge-graph/chain` (viewer)
```json
{"data": {"industries": [{"key": "wood", "name": "Wood", "version": 1, "publishedAt": "2026-10-18T06:00:00Z",
   "products": [{"key": "wood.roundwood", "name": "Logs (wood in the rough)", "hsCodes": ["4403"], "stage": "raw"}],
   "links": [{"fromKey": "wood.roundwood", "fromName": "Logs (wood in the rough)", "toKey": "wood.veneer", "toName": "Veneer sheets",
              "relation": "used_to_make", "secondary": false, "sourceTitle": "FAO …", "sourceUrl": "https://fao.org/…",
              "quote": "… sawlogs and veneer logs …", "basis": null,
              "aiCheck": {"verdict": "agree", "note": "…", "by": "Claude", "on": "2026-10-16"},
              "company": {"confirmed": 3, "rejected": 0}, "everyone": {"confirmed": 5, "rejected": 1}, "weight": 0.75, "doubt": null}]}],
 "materials": [{"key": "acacia", "name": "Acacia", "industry": "wood", "scientificNames": ["Acacia mangium"], "woodType": "non-coniferous"}],
 "byWay": [{"via": "supplier", "confirmed": 3, "rejected": 2}], "weightsUpdatedAt": "2026-10-18T18:30:00Z",
 "isChainAdmin": false, "draftsWaiting": 1}}
```
The shared material chain the knowledge graph walks, products from raw to finished, each link with its source, who checked it (`aiCheck`) and the verdicts on suggestions through it: this company's (`company`, live) and every company's (`everyone`, as of the nightly link weights job, `weightsUpdatedAt`; null before its first run). `weight` is the link's share of confirmations across companies, smoothed ((confirmed+1)/(judged+2); 0.5 when unjudged): between otherwise equally good paths, the walk prefers higher weights. `doubt` is set when people keep rejecting a link (at this company: ≥2 rejections and more rejected than confirmed; across companies: ≥5): the walk then takes an equally short path without it when there is one, and marks the steps it still needs (`path[].doubt` in `GET /news-matches`), listing those suggestions last.

### Chain versions (chain admin)
Each industry's material chain is kept as versions (`chain_versions`): the files in `data/industries/` are each industry's first published version, and a draft comes from the pipeline or a file changed in git (the reference seed adds it). Chain admins are the emails in `CHAIN_ADMIN_EMAILS` (matched on the verified sign-in email; anyone else gets `403 not_chain_admin`); the chain is shared by every company, so they review it for everyone.

`GET /knowledge-graph/chain-versions`: every version, drafts first, then each industry's newest first:
```json
{"data": [{"id": "…", "industry": "soya", "industryName": "Soya", "number": 2, "status": "draft", "origin": "seed",
           "note": "data/industries/soya.json changed in git", "productCount": 5, "linkCount": 4, "createdAt": "…",
           "reviewedBy": null, "reviewedAt": null, "reviewNote": null, "publishedAt": null}]}
```
`GET /knowledge-graph/chain-versions/{id}`: the same fields with `changes` (`productsAdded`, `productsRemoved`, `linksAdded`, `linksRemoved`, `linksChanged`, each link with its names, source, quote and, when changed, which of `source`, `quote`, `basis`, `secondary` changed) and `flagged` (what the pipeline couldn't keep). A draft is compared with the published version; a published or superseded one with the version it replaced. `404 chain_version_not_found`.

`POST /knowledge-graph/chain-versions/{id}/publish` `{"note": "…"}` (optional, ≤500): the draft becomes published, the industry's previous version superseded, and the graph is rebuilt from the published versions (News watch, the graph query API and the assistant walk it straight away). `POST …/reject` `{"note": "…"}` (required, ≤500). Both return the version; `409 chain_version_not_draft` for anything but a draft.

### `GET /knowledge-graph/query` (viewer)
`?material=acacia%20logs&country=VN&hsCode=4403&market=EU&includeShipped=false`, each list parameter repeatable, at most 8 of each:
```json
{"data": {"understood": {"materials": ["Acacia"], "products": ["Logs (wood in the rough)"], "countries": ["Vietnam"], "markets": [], "unknown": []},
 "ordersChecked": 4,
 "matches": [{"orderId": "PO-1", "product": "Acacia plywood 18 mm", "supplier": "Binh Phu Wood", "destination": "Rotterdam, NL",
              "market": "EU", "shipDate": "2026-10-28", "status": "exposed", "via": "supplier",
              "reason": "Binh Phu Wood buys acacia from Vietnam; Logs … → Veneer sheets … → Plywood …, this order's product.",
              "path": [{"kind": "mention", "label": "acacia logs, VN", "link": null, "sourceTitle": null, "sourceUrl": null, "quote": null}, "…"]}],
 "walkedOn": ["neo4j"]}}
```
Which of the company's orders a question's material (a species, a broad word such as "timber", or a chain product such as "plywood"), origin country, HS code or market reaches, each with its cited path: the walk `GET /news-matches` uses for an article, run for what a question names (GraphRAG; the assistant's `query_graph` tool calls it with the user's token). Open orders only unless `includeShipped`. `understood` says what the graph recognised and `unknown` what it didn't (a word no node names, a malformed HS code, a country or market we don't know), so an answer can say so instead of reporting "no orders". `walkedOn` says where the chain was walked: `neo4j` (the read model, while it holds the same chain as Postgres), `postgres`, or none when nothing needed a chain walk.

### `POST /internal/graph-sync` (Pub/Sub push)
A Pub/Sub push delivery (`{"message": {"data": "<base64 JSON>"}, "subscription": "…"}`) of a graph change event, `{"chain": true, "companyIds": [], "supplierIds": [], "everyCompany": false}`, published by the backend after a commit that changed the graph. Syncs what it names from Postgres into Neo4j and answers `204`. Needs an OIDC token for `GRAPH_SYNC_AUDIENCE` signed as `GRAPH_SYNC_INVOKER` (`401` / `403` otherwise; `404` when they aren't set). `503 graph_sync_failed` when Neo4j can't be written, so Pub/Sub delivers it again; an unreadable message is acknowledged and dropped.

### `PUT /news-matches/{impactId}/orders/{orderId}` (editor)
`{"verdict": "relevant" | "not_relevant", "note": "…"}` (note optional, ≤500). `orderId` is the order's own ID. Works for any order of the company, suggested or not: an order that wasn't suggested is stored with `suggested: false`. A new verdict replaces the last one, whoever gave it. Returns the match. Audited as `news.reviewed`. `404` for an alert News watch doesn't show this company or an order that isn't the company's; `503` if News watch can't be reached.

### `DELETE /news-matches/{impactId}/orders/{orderId}` (editor)
Removes the verdict: a suggestion goes back to awaiting review; a linked order is unlinked. Audited as `news.review_cleared`. `404` if there is no verdict.

## Supplier messages

From an analysis report to an email to the order's supplier. English only for now.

```json
{"id": "…", "reportId": "…", "orderId": "PO-2291", "supplierId": "…", "status": "approved",
 "recipient": "minh@binhphuwood.example.com", "subject": "PO-2291: plot geolocation needed", "body": "Dear Minh, …",
 "createdBy": {"id": "…", "name": "Lan"}, "createdAt": "…", "approvedBy": {"id": "…", "name": "Lan"},
 "approvedAt": "…", "approvedByAuthor": true, "sentAt": null, "sandbox": null, "error": null}
```
`status`: `draft` → `approved` → `sent`, or `failed` (the email service refused it; it can be sent again). Delivery confirmation (`delivered`) needs a Resend webhook: later.

### `POST /reports/{id}/review` (owner)
`{"note": "Ask them today."}` (optional). Clears a report a playbook rule sent to the owner (`needs_human_review`) so a message can be drafted from it. Returns the report with `review`. `409 no_review_needed`, `409 already_reviewed`, `409 report_failed_checks` (a failed audit can't be reviewed away: run the analysis again).

### `POST /reports/{id}/feedback` (viewer)
`{"useful": true, "note": "…"}`: one verdict per person (a new one replaces theirs). Returns `{"useful": 2, "notUseful": 0, "mine": true, "myNote": null}`. `GET /reports/{id}` also returns `feedback`, `review` and `messageBlockedReason` (why no message can be drafted, or `null`).

### `POST /supplier-messages` (editor, rate limited, AI)
`{"reportId": "…", "recipient": "…"}` (`recipient` optional: default the supplier's `contactEmail`). The report must be the order's latest, not blocked by a playbook rule, past its checks, reviewed if a rule asked for it, and have something missing; otherwise `409 message_not_allowed` with the reason. Gemini drafts subject and body from the report's facts only (order, product, missing documents and the regulation behind each, the date to ask by) and the company's playbook rules about writing; code checks it names the order and links only to sources the report cites (`503 ai_unavailable` otherwise). Returns `201` with the message.

### `GET /orders/{id}/supplier-messages`, `GET /supplier-messages/{id}` (viewer)
The order's messages (newest first), or one message.

### `PATCH /supplier-messages/{id}` (editor)
Any of `recipient`, `subject`, `body`, and `saveRecipientToSupplier: true` (also store the recipient as the supplier's contact email). Editing an approved message sends it back to `draft`. `409 message_sent` once sent.

### `POST /supplier-messages/{id}/approve` (owner)
Approves the exact recipient, subject and body (a SHA-256 is recorded). The owner may approve their own draft (`approvedByAuthor: true`, recorded in the audit log). `422` without a recipient; `409 not_a_draft`.

### `POST /supplier-messages/{id}/send` (owner)
Sends once: the row is locked and an optional `Idempotency-Key` header is passed to Resend. Replies go to the sender's own email. `sandbox: true` without `RESEND_API_KEY` (nothing delivered). Sending doesn't change the order's status. `409 not_approved`, `409 message_sent`, `409 changed_since_approval`; email errors (`422 email_rejected`, `502 email_failed`, `503 email_unavailable`) leave it `failed` with `error`.

## Suggested solutions

How to fix each problem an analysis report found (a document `missing` or `mismatch`), saved for later orders (`services/solutions.py`). A problem matches earlier solutions by market, requirement key and problem status, for any order. Every write is in the audit log (object type `solution`: `solution.suggested` with the full text and model, `solution.written` with the full text (a person wrote it; the event's user is the author), `solution.used`, `solution.note_added` with the note, `solution.adopted`, `solution.rejected`).

A solution expires the day after `validUntil` (`SOLUTION_VALID_DAYS` after it was written, default 90, or the day before the requirement's `changesOn`), when the requirement cites another regulation version, or when it leaves the checklist; `expiredReason` says which. Expired solutions are listed for reference but are never the default, and can't be used or adopted (`409 solution_expired`).

### `GET /solutions` (viewer)
The knowledge base: every solution the company saved, grouped by problem. Each entry has `market`, `requirementKey`, `problemStatus`, `title` (the requirement's title in force, else its key), `inChecklist` (false once the requirement left the market's checklist) and `solutions` (valid before expired; adopted, then suggested, then rejected; newest first; the same shape as below). Problems whose best solution is valid and adopted come first. Empty when nothing is saved.

### `GET /reports/{id}/solutions` (viewer)
One entry per problem: `requirementKey`, `title`, `problemStatus`, `note`, `default` (the solution chosen for this order if still valid, else the best valid one: written from this report, adopted, same HS heading, same supplier, newest; never expired or rejected), `inUse`, `others` (other valid ones, rejected last), `expired`, `needsAnalysis` (no valid solution). Each solution has `summary`, `steps`, `status` (`suggested`, `adopted`, `rejected`), `writtenFor` (order ID), `basis` (regulation, document version and quote it was written from), `validUntil`, `expired`, `expiredReason`, `model` (null when a person wrote it), `createdBy`, `reviewedBy`, `supersedesId`, `usedFor` (orders it was chosen for) and `notes` (oldest first). Empty when nothing is missing.

### `POST /reports/{id}/solutions` (editor, rate limited, AI)
`{"requirementKey": "geolocation"}`. Gemini writes a summary and up to 8 steps from the report's facts, the requirement's cited text, the company's notes on earlier solutions to the same problem and its expired solutions (marked outdated). Code checks every number in the answer appears in those facts and it links only to the regulation's address (`503 ai_unavailable` otherwise; nothing saved). A new solution after expired ones sets `supersedesId`. `422 not_a_problem`; `409 report_out_of_date` when the checklist changed since the report. Returns `201` with the problem's entry. `SOLUTION_SUGGESTIONS_PER_HOUR` (30).

### `POST /reports/{id}/solutions/manual` (editor)
`{"requirementKey": "geolocation", "summary": "…", "steps": ["…"]}`. A person writes the solution: no AI is called (so it works without Gemini and isn't rate limited) and none of the AI's checks apply, so numbers and links the report doesn't hold are allowed. Spaces are tidied, a leading "1. " or "Step 1:" is dropped and empty steps are removed; then the AI's limits apply: a summary is required, up to 500 characters, and at most 8 steps of up to 500 characters each (`422 validation_error`, naming `summary` or `steps`). It cites the requirement's text, expires and is offered for later orders like an AI one, with `model` null; after expired ones it sets `supersedesId`. Audited as `solution.written`. `422 not_a_problem`; `409 report_out_of_date`. Returns `201` with the problem's entry.

### `POST /solutions/{id}/use` (editor)
`{"reportId": "…"}`: record that this solution is followed for that report's matching problem (the latest choice wins). `422 wrong_problem`, `409 solution_expired`, `409 solution_rejected`. Returns the problem's entry.

### `POST /solutions/{id}/notes` (editor)
`{"text": "…"}` (up to 2,000 characters): how the company handles this problem. Notes can't be edited or deleted, are allowed on expired solutions, and are given to the AI next time. Returns the solution.

### `POST /solutions/{id}/review` (editor)
`{"verdict": "adopted" | "rejected", "note": "…"}` (`note` optional, saved as a note). Adopted solutions are offered first; rejected ones are never the default. Returns the solution.

## Audit log

### `GET /audit-events?objectType=&userId=&cursor=&limit=` (owner)
Who did what, newest first: imports, rule changes, uploads, reviews, approvals, sends. `[{"id", "action": "supplier_message.sent", "objectType", "objectId", "data": {…}, "user": {"id", "name", "email"} | null, "requestId", "createdAt"}]`; `meta.nextCursor` for the next page (`limit` 1–200, default 50). `user` is `null` for the system (the seed).

### `GET /audit-events/export?objectType=&userId=` (owner)
The whole log with the same filters as a CSV attachment (`exportmate-activity-YYYY-MM-DD.csv`, UTF-8 with a byte-order mark for Excel), newest first. Columns: `time_utc`, `person` (`System` for the seed), `email`, `action`, `object_type`, `object_id`, `details` (the event's `data` as JSON), `request_id`. Cells starting with `=`, `+`, `-`, `@`, tab or carriage return get a leading `'` so spreadsheets don't run them as formulas.

## Contact

### `POST /contact` (no sign-in, rate limited per visitor IP)
`{"name": "…", "email": "…", "company": "…", "message": "…", "website": ""}` → `202 {"received": true}`. Emailed to the ExportMate team (`CONTACT_INBOX`) with replies going to the visitor. `website` is a hidden field: when a bot fills it, nothing is sent but the answer is the same. `503 contact_unavailable` without `CONTACT_INBOX`; delivered only with `RESEND_API_KEY` (sandbox otherwise). 5 per IP per hour (`CONTACT_MESSAGES_PER_HOUR`).

## Planned

Not built. Shapes follow the requirements and may change.

| Endpoint | Phase | Role | Does | Will be used by |
| --- | --- | --- | --- | --- |
| `POST /internal/runs/{id}/execute` | later | Cloud Tasks only (OIDC) | Runs a run's work outside the request, if a step ever waits on AI. Runs and message drafts finish inside their requests today | Not the frontend |
| Resend webhook (`delivered`) | later | Resend (signed) | Marks a sent supplier message delivered or bounced | Message status |
| `GET /sources` | 4 | viewer | Rule sources the crawler watches and when each was last checked; fills `sourcesCheckedAt` | Dashboard "last checked" |
| `GET /watch-sources`, `POST`, `PATCH /watch-sources/{id}` | 4 | viewer / editor | The company's rule sources (RSS, Federal Register, EUR-Lex) for the daily crawl | Sources settings |
| `POST /regulations/{id}/follow`, `DELETE …/follow` | 4 | editor | Follow a shared regulation. Matching uses only followed ones | Rule library |
