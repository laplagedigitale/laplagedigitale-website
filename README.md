# La Plage Digitale — website

The site for La Plage Digitale, a tiers-lieu in Strasbourg. It is a
[Sovrium](https://sovrium.com) app: the whole site — design system, languages,
components, pages and analytics — is declared in YAML, served by a long-running
Sovrium process and deployed to [Scalingo](https://scalingo.com).

## Projects

One repository, one Sovrium app, three projects on Sovrium Partner. Each
Partner project links to this repository and documents its own part of it:

| Partner project | Surface | Where it lives |
| --------------- | ------- | -------------- |
| **Site web** | the public site: Accueil, Formules et tarifs, Tiers-lieu, Infos pratiques, plus `/flex`, the blog and the legal pages | `config/pages/{home,formules-et-tarifs,tiers-lieu,infos-pratiques,flex,blog,blog-post,mentions-legales,confidentialite}.yaml`, `site-header`/`site-footer`, `config/redirects.yaml`, `lead-notify` |
| **Espace Membre** | the coworker space, `/espace-membre/*` | `config/pages/portal*.yaml`, `espace-membre-nav`, the Pennylane mirrors and the Flex automations |
| **Espace Opérationnel** | the association's administration, `/administration/*` | `config/pages/admin*.yaml`, `admin-nav`, the engines in `config/actions/`, the Notion imports and the scheduled reminders |

The three share one sign-in (`/connexion`), one database and one deployment.
The conventions every change has to respect are in `CLAUDE.md`; who the
product is for is in `PRODUCT.md`; the design system is in `DESIGN.md`.

## Layout

`app.yaml` is a table of contents. It holds the app's scalars, the `$ref` map,
the `env:` block, the connections and the automations; everything else lives in
`config/`, one file per singleton and one per entity.

```text
app.yaml                       # name, version, description, $ref map, env, connections, automations
config/
  design.yaml                  # colour tokens, radius, type scale (light only)
  auth.yaml                    # roles (coworker, admin, editor), no public sign-up
  languages.yaml               # FR / EN / DE and the $t: dictionary
  translations/                # the dictionary, split by area
  analytics.yaml
  favicons.yaml
  buckets.yaml                 # private file buckets (blog images, grant files)
  redirects.yaml               # 301s from the old WordPress and app addresses
  components/                  # site-header, site-footer, espace-membre-nav, admin-nav, account-forms
  pages/                       # one file per page (79)
    home.yaml … confidentialite.yaml   # the public site
    connexion.yaml             # the one sign-in page
    app-landing.yaml           # /app, forwards each role to its space
    portal*.yaml               # the Espace Membre (/espace-membre/*)
    admin*.yaml                # the Administration (/administration/*)
  forms/                       # declared forms: contact, flex-signup and every « nouveau » page
  tables/                      # 42 tables, one per file
  actions/                     # engines shared by several automations
    treasury-forecast-compute.yaml
    grant-budget-compute.yaml
    lieu-occupancy-compute.yaml
  automations/                 # one per file (37)
  connections/sovrium-admin.yaml
library/connection/            # pennylane, notion, slack — written by `sovrium library add`
seed/                          # demo data `sovrium dev` loads (generated, see below)
scripts/make-demo-seed.py      # generates seed/
templates/                     # the grant dossier (.docx) and budget (.xlsx) templates
public/                        # static files, served as is
```

A partial is the entity unwrapped — `config/pages/home.yaml` starts at
`name: home`, with no `pages:` key and no leading `-`. Adding a page means
writing the file *and* adding its `- $ref:` line to `app.yaml`; nothing scans
the directory, so an unreferenced file is never read. The `$ref` order in
`app.yaml` is the order the pages and components are in.

`$ref`s resolve into one object before validation, so errors still name the
partial they came from:

```text
Unknown property 'noindexx'
  at pages[3].meta  (mentions-legales.yaml)
```

## Espace Membre — the coworker space

`/espace-membre` (« Espace Membre ») is where a coworker administers their place
at La Plage: their formule, their Pennylane invoices (payment status and PDF),
their direct-debit mandate (Pennylane Compte Pro), the meeting rooms, the practical guide
and community life — everything that used to live in the Notion « Kit du
Plagiste ». It is an app shell: a sidebar (`espace-membre-nav`) beside

| Page | Path | Shows |
| ---- | ---- | ----- |
| Accueil | `/espace-membre` | formule badges and one card per formule held, the Flex check-in card, what is left to pay, latest invoices, mandate, first steps |
| Ma formule | `/espace-membre/formule` | what each formule held includes, how to change it |
| Factures / Prélèvement | `/espace-membre/factures`, `/prelevement` | invoices; the mandate and its request button |
| Salles de réunion | `/espace-membre/salles` | the four rooms; Google Calendar booking (Fixe) or the request form; room rules |
| Présences | `/espace-membre/presences` | the Flex check-in (sidebar entry for Flex members only) |
| Guide pratique | `/espace-membre/guide` | access, Wi-Fi, printing, kitchen, furniture, parking, lockers and mail, safety, contacts |
| Vie de la communauté | `/espace-membre/communaute` | Slack, Conseil de la Plage, rituals, events, the association |
| Règlement & documents | `/espace-membre/documents` | the gist of the rules and the four PDFs in `public/documents/` |
| Partenaires | `/espace-membre/partenaires` | partner discounts |
| Compte | `/espace-membre/compte` | language, display name, password, sign-out |

The old `/portal` and `/login` addresses redirect.

**In French, English or German.** A member picks the language on Compte
(« Langue », saved on the account with `POST /api/auth/update-user
{"language": "en"}`). It follows them to any browser and decides every
unprefixed page, `/espace-membre/…` included; an address starting with `/fr/`,
`/en/` or `/de/` keeps its own language. Every word of the pages comes from a
`member.*` / `portal.*` / `profile.*` / `community.*` / `account.*` key, in all
three dictionaries; a new member page adds its keys to all three, and its
`meta.title` is a key too (`member.meta.<page>.title`). The forms and buttons
that start an automation (room booking and cancelling, the mandate request and
check, the invoice recipients) send `language: $t:member.lang`, so the run's
message comes back in the page's language; without it (an AI client over MCP)
the run answers in French. The meeting-room day list is `booking_days.label`, a
translatable field the sync writes in the three languages. What is shared
stays French: the Google events, « Occupé » and « [Annulée] » in the room data,
and Pennylane's own mails. The Administration is not translated: the setting
is offered on the member Compte page only.

The sign-in mails (password reset, change of address, invitation,
verification) are the engine's, sent in the account's saved language. The
engine writes them in French and English only, so their German wording, and
their French in « tu », are ours: the `sovrium.email.*` keys at the end of
`config/translations/de.yaml` and `fr.yaml`. `displayName: La Plage Digitale`
(`app.yaml`) is the name they print. A first invitation goes out in French: the
account has no language until its owner saves one. The Google invitation for a
room booked from the app has its description in the booker's language; its
title (« what — who ») stays as typed. Pennylane's mails (invoices, the mandate
request) are Pennylane's, in French.

Locally, two `sovrium dev` servers on `localhost` share their cookies (cookies
ignore the port), so signing in to one signs you out of the other. Open the
second one as `http://<name>.localhost:<port>` instead.

**Personalised by formule.** `members.formules` (multi-select: `fixe`,
`nomade`, `flex`, `box`, `domiciliation`) says what the member rents.
`pennylane-sync` derives it from the member's active Pennylane subscriptions
(by amount, then by label), their Flex check-ins of the last 90 days and an
accepted Flex sign-up. An admin corrects it on `/administration/membres/:id`
with source « Fixée à la main », which the sync never overwrites. Every
coworker page binds the signed-in member's own row
(`dataSource: { table: members, mode: single, filter: email = $currentUser.email }`)
and gates its formule blocks with `visibility: { record: { field: formules, contains: … } }`.
Sovrium cannot gate on "does not contain", so nothing is shown *only* to
non-Flex members. **An account with no `members` row gets a 404** on these
pages: `member-sign-up` files one for every new coworker and admin; add it by
hand (the email is enough) for an older account.

**No code or password goes into these pages** — not the Wi-Fi password, nor a
door, alarm, locker or mailbox code: they stay on site, at reception.

The **Administration de l'association** (`/administration/*`) has the same
shape: one sidebar (`admin-nav`), three sections.

- **Membres** — the members, the invitations, one member's space read-only,
  and the Flex sign-ups to validate.
- **Finances** — an overview, every member invoice, the Flex check-ins to
  invoice (editable), the Compte Pro direct-debit mandates and requests, and the
  `pennylane-auto-match` log. All of it is a Pennylane mirror: read-only here,
  corrected in Pennylane. Plus the **Trésorerie & prévisionnel** (below): the
  cash position, the year's plan de trésorerie by scenario — the one place
  where an admin types figures — and the bank transactions with the
  accountant's monthly questions.
- **Contenu** — the blog: a dashboard, the post lists (all, drafts,
  published) and the editor. « Nouvel article » asks for the title and the
  address, creates the draft and opens it in the editor
  (`/administration/contenu/articles/:id`): a blank page — title, then the
  rich-text body, typeset as the blog prints it, images uploaded into
  `blog-images` — with the article's details (status, date, address,
  summary, categories, author, cover) in a column beside it. A draft saves
  itself as you type; a published article saves on « Mettre à jour » only.

Admins see all of it. The `editor` role sees only « Contenu » and its account
page; every other admin page refuses it.

Both spaces share one sign-in, `/connexion`, which sends everyone to `/app`.
That page forwards each role straight to its space: a coworker to
`/espace-membre`, an admin to `/administration`, an editor to
`/administration/contenu`. An admin whose `members` row is linked to Pennylane
— a coworker too — gets « Mon Espace Membre » in the Administration's sidebar,
and every admin gets « Administration de l'association » in the Espace Membre's.
The old `/editor/*`, `/espace-membre/membres` and `/espace-membre/flex`
addresses redirect. A page cannot
call an external API while it renders, so Pennylane is **mirrored into tables**
and the pages read those tables:

| Automation                | When                 | Does                                                                 |
| ------------------------- | -------------------- | -------------------------------------------------------------------- |
| `member-sign-up`          | account created      | files a `members` row for a `coworker` or `admin` account            |
| `pennylane-sync`          | every 15 min         | links each unlinked member to the Pennylane customer with that email, mirrors every linked member's invoices and Compte Pro mandates (one row per Pennylane customer), and derives each member's formules (Fixe, Nomade, Flex, Box, Domiciliation) from their subscriptions and check-ins |
| `request-mandate`         | the mandate button   | asks Pennylane to email the coworker the link to sign a Compte Pro SEPA mandate |
| `update-billing-emails`   | the recipients form on Factures | writes the addresses a coworker's invoices go to into their Pennylane customer (`emails`), then `members.billing_emails` |
| `member-email-sync`       | e-mail confirmed, sign-in | when a coworker confirmed a new sign-in address, moves their `members` row, every `member_email` copy and their Pennylane recipients to it (followed by `members.user_id`) |
| `pennylane-direct-debit`  | daily 05:52          | moves every monthly subscription (any amount) whose customer has an active Compte Pro mandate to Compte Pro direct debit (`pro_account_sepa_core`), and mails the treasurer what changed |
| `flex-check-in`           | a Flex check-in      | dates the new `checkins` row, keeps one row per member per day (a full day replaces the half day) and stamps its amount HT |
| `flex-signup-validate`    | « Valider » on a sign-up | finds or creates the Pennylane customer, links the member to it, invites them as a coworker |
| `flex-invoicing`          | 1st of month 06:22   | creates one Pennylane invoice per linked member for last month's Flex days, marks them `invoiced`, mails the treasurer |
| `management-reminders`    | daily 09:00          | reminds the Calendrier de gestion's deadlines in Slack (N days before, then on the day), mentioning the owner, and creates the Notion card when asked |
| `management-deadline-done`| « Marquer comme fait » | moves a deadline to its next occurrence (or switches a one-off off) |
| `pennylane-treasury-sync` | hourly (:07)         | mirrors the Pennylane bank accounts, categories and transactions (each filed on a budget line, with the accountant's attention flags) and the open invoices as dated items — writing only the rows that changed —, then recomputes the plan when a figure moved or once a day |
| `treasury-forecast`       | « Recalculer le prévisionnel » | runs the forecast engine (`config/actions/treasury-forecast-compute.yaml`) for one scenario or all |
| `treasury-forecast-on-*`  | a budget cell, an adjustment, a dated item edited | recompute that scenario (debounced by the engine) |
| `treasury-scenario-init`  | a scenario created   | copies the model's budgets, adjustments and dated items onto it, then computes it |
| `treasury-seed`           | one-off, by hand     | loads the chart of lines, the mapping rules, the baseline scenario, the Livret A and the first dated items |

**Isolation is the tables' job, not the page's.** Every portal table has a
row-level rule matching the row's email to the signed-in user's email, so the
records API, the page and an automation the coworker starts all serve only
their own rows; another coworker's record answers `404`. Only admins and the
automations write.

**Onboarding a coworker:**

1. Invite them from **`/administration/membres`** (admins only: « Inviter un
   membre ») — or from `/_admin/users` with the role **`coworker`**. The
   invitation creates the account at once, which fires `member-sign-up` and
   files their `members` row, so the sync starts before they accept.
2. Within 15 minutes they are linked to the Pennylane customer whose emails
   include their login email, and all their invoices (every status but
   drafts and proformas) appear in the Espace Membre. If none or several match, the row reads
   `not_found`: set `pennylane_customer_id` yourself and `match_status` to
   `manual` in `/_admin` — the matcher then leaves it alone.
3. An account switched to `coworker` *after* it was created fires nothing — add
   its `members` row by hand (the email is enough).

**Members pages (admins only).** `/administration/membres` lists every member
with their Pennylane link and the pending invitations (resend, revoke); a row
opens `/administration/membres/:id`, that member's space read-only — their
invoices, what is left to pay, their mandate and their Flex check-ins. No
session is swapped and nothing can be sent on the member's behalf. The members
table also carries the « Adhérent » box (`association_member`).
`/administration/inscriptions-flex` lists the Flex sign-ups, and
`/administration/finances/facturation/flex` every Flex check-in (editable).

Pennylane's invoice PDF link (`public_file_url`) expires 30 minutes after it is
issued; the 15-minute sync rewrites it, so the link on screen still opens.

The Pennylane connection lives in `library/connection/pennylane.yaml`, where
`sovrium library add` wrote it. Leave it there unedited so later
`sovrium library add pennylane/<operation>` calls can keep extending it.

Sovrium 0.30 behaviours the config works around, each noted where it applies:
the `signIn` auth event does not fire on an email-and-password sign-in; neither
an auth- nor a cron-triggered run may call another automation; a row rule
through a relationship (`member.email`) fails on list reads; and an `or` filter
on an automation `list` step matches nothing.

## Flex — the day pass

Flex (14 € HT a full day, 7 € HT a half day, no booking) used to run on a
Notion page and an Airtable form. It now runs here:

1. **Sign-up** — a newcomer fills the form on **`/flex`**; it lands in
   `flex_signups` (visitors write, only admins read). On
   **`/administration/inscriptions-flex`** an admin presses **« Valider »** on the sign-up,
   and `flex-signup-validate` does the rest in one run:
   - reuses the Pennylane customer whose emails include the sign-up's e-mail,
     or creates it (a company customer when a company or SIRET is given, an
     individual one otherwise) with the billing address, phone, SIRET and VAT
     number. Several customers with that e-mail stop the run: link the member
     by hand;
   - links the `members` row to it at once (`match_status: manual`, so the
     sync never unlinks it) and ticks `association_member` if they joined the
     association;
   - invites the person as a `coworker` — the same e-mail as « Inviter un
     membre » — unless the address already has an account;
   - sets the sign-up's « Suivi » to « Invité·e » and keeps the customer id.

   A Pennylane error leaves everything as it was; pressing again after any
   failure picks up where the run stopped, never creating a second customer.
   « Refuser » sets « Sans suite ». A sign-up sent before the address was
   split in parts is read from its single address line (« … 67000
   Strasbourg »); if that fails, fill in postal code and city on the row.
2. **Check-in** — each visit, the coworker opens **`/espace-membre/presences`**
   and picks half day or full day. The day is set by `flex-check-in`; checking in
   again as a full day replaces the morning's half day. A billing-details change
   goes through contact+flex@ (no per-check-in override).
3. **Invoicing** — on the 1st at 06:22, `flex-invoicing` bills every check-in
   still `to_invoice` dated before the 1st: one finalized Pennylane invoice per
   member, dated that day, due 15 days later, then `pennylane-sync` mirrors it
   into the member's Factures. An association member's first full day of the
   year is `offered` (0 €). A member not linked to Pennylane is skipped and
   named in the treasurer's mail; their days are billed once they are linked.
   A billed row carries its invoice id and is never billed twice, and each
   invoice carries `external_reference` `flex-<member id>-<YYYY-MM>` so a rerun
   reuses it. The run does not e-mail the invoice (Pennylane needs a few minutes
   to build the PDF): send it from Pennylane.

Set `FLEX_INVOICING_APPLY=false` to preview: the run then only logs and mails
what it would create. An admin can also start it by hand:
`POST /api/automations/flex-invoicing/trigger` with `{"dryRun": true}` (and
`"month": "YYYY-MM"` to bill up to the end of another month).

## Calendrier de gestion

`/administration/calendrier` (admins) holds what the association has to think
of each year — activity report, general assembly, fire extinguishers, summer
offers… — on a month calendar coloured by pôle, with the same rows as a list.
Each deadline has its own page (`/administration/calendrier/:id`) where it is
edited, with its procedure and a link to its Notion page; new ones are added on
`/administration/calendrier/nouvelle`. The dashboard shows what is overdue and
the next 60 days.

A row carries the date of its **next** occurrence, a recurrence (year,
semester, quarter, month, once), how many days ahead to warn and an owner's
e-mail. Every morning at 09:00 `management-reminders` posts in the channel
`DEADLINES_SLACK_CHANNEL_ID`:

1. **N days before** — « Dans N jours », the owner mentioned (Slack
   `users.lookupByEmail`), the procedure's first lines; with « Créer une carte
   Notion » ticked, a `[Calendrier] …` card is created in the Notion task
   database with the owner and the date, so the Monday digest follows it;
2. **on the day** — « C'est aujourd'hui ».

Nothing moves the date by itself: « Marquer comme fait » on the deadline's page
moves it to the next occurrence (a 31st stays a month-end) or switches a
one-off deadline off. A deadline nobody marked stays overdue on the dashboard
and is not reminded again. Each message is stamped on the row once Slack
accepted it, so a replay never sends twice.

To test (admin session, see the curl under « Automations » in `CLAUDE.md`):

```bash
POST /api/automations/management-reminders/trigger
{"dryRun": true, "today": "2027-03-17", "channel": "C0123456789"}
```

`DEADLINES_APPLY=false` makes every run a dry run. The Slack bot must be in the
channel.

## Trésorerie & prévisionnel

Three admin pages under **Finances** replace the « Trésorerie - La Plage
Digitale » spreadsheet and the script that filled it:

- **Trésorerie** (`/administration/finances/tresorerie`) — the balance of each
  bank account (the Pennylane ones synced hourly, the Crédit Agricole Livret A
  keyed in by hand with its statement date), the month's cash in and out, the
  baseline balance curve, and the « Points comptables » the accountant lists
  every month: debits without a supplier invoice, uncategorised transactions,
  receipts not allocated to an invoice.
- **Prévisionnel** (`/administration/finances/previsionnel`) — the scenarios:
  the baseline (what Pennylane says, projected to year end) and the simulations
  an admin creates (« Embauche en septembre », « Budget directeur »…). A
  scenario's page shows its year-end cash, low point, runway and gap to the
  baseline, the monthly plan (réalisé in blue, prévu in orange), the detail per
  budget line, and three things to edit: the **budget grid** (one row per line,
  twelve month cells — a filled cell replaces the projection), the
  **adjustments** (a monthly amount from one month to another; a hire or a
  raise on the pay line adds its employer charges) and the **dated items** (an
  IS instalment, a loan repayment, a subsidy expected on a date). Every edit
  recomputes the scenario within seconds; « Recalculer le prévisionnel » does
  it on demand. Its « Plan de trésorerie » reads like the old spreadsheet:
  one row per poste, one column per month (réalisé for a closed month, prévu
  after), a total per group and per section, then the soldes — exportable as
  CSV.
- **Transactions** (`/administration/finances/operations`) — the mirrored
  bank transactions, one tab per accountant question; a row opens the
  transaction in Pennylane, where it is corrected.

How a month is computed (`config/actions/treasury-forecast-compute.yaml`): a
past month is the Pennylane actual per budget line; a coming month is the
line's projection — a blend of the year-to-date and trailing-12-month averages,
the same month last year for subsidies and cotisations, an estimate of the VAT
due (paid the 24th) — read prudently (a charge at its highest average, a
product at its lowest, less the scenario's haircut; a probable receipt only when
the scenario says so), plus the dated items and adjustments, overridden by a
budget cell. Balances roll from today's Pennylane balance less the year's net
flows; the Livret A sits beside them as a reserve. Every past month carries
`check_delta` = Pennylane net − lines net, which must read 0.

A transaction finds its line through `category_mappings`: the Pennylane
category first (one row per category, created by the sync — an admin fills its
line once, view « Catégories Pennylane sans ligne » in `/_admin`), then the
manual rules (regex on the category or bank label), then the catch-all line of
its sign. A row re-filed by hand (`manual_line_override`) keeps its line.

First run, after deploy (admin session, see the curl in `CLAUDE.md`):

```bash
POST /api/automations/treasury-seed/trigger            {"dryRun": "true"}  then  {}
POST /api/automations/pennylane-treasury-sync/trigger  {"since": "2025-01-01", "until": "2025-06-30"}
POST /api/automations/pennylane-treasury-sync/trigger  {"since": "2025-07-01", "until": "2025-12-31"}
POST /api/automations/pennylane-treasury-sync/trigger  {"since": "2026-01-01"}
POST /api/automations/treasury-forecast/trigger        {"dryRun": "true"}
```

The backfill goes in slices of about six months — a whole year in one run held
too much in memory for the M container — and gives the trailing-12 baseline its
year N-1; the sync's log names the Pennylane category families and ids. The
router cuts the HTTP answer after a minute while the run goes on: read it in
`/_admin` › Runs. Then fill the lines of the Pennylane
categories, run the sync again, and the forecast follows.

## Subventions, Communauté, Lieu, Gouvernance

Four more sections of the Administration, each detailed in `CLAUDE.md`:

- **Subventions** (`/administration/subventions`, `/administration/subventions/association`)
  replace the Notion grant tracker and the hand-assembled dossiers: the
  association's profile, people and documents, the funders, each application
  with its sections, actions, costs and quotes. `grant-budget-compute` fills the
  CERFA budget (from the prévisionnel for an operating grant, from the costs for
  a project, from the quotes for an investment); `grant-export` produces the
  Word dossier and the Excel budget from `templates/`.
- **Communauté** — contacts (people and structures) and the yearly
  adhésions, imported from Notion by `notion-import-communaute`.
- **Lieu** (`/administration/lieu`) — rooms, desks, lockers, the space
  contracts (bureau, box, casier, domiciliation) and the meeting-room bookings.
  `lieu-occupancy-refresh` recomputes who occupies what every morning;
  `notion-import-lieu` brings the Notion history in.
- **Gouvernance** (`/administration/gouvernance`) — CA, AG and bureau sittings
  with their agenda, minutes and attendance, and the decisions put to the vote,
  imported from Notion by `notion-import-gouvernance`.

Every Notion import is manual, admin-only, a dry run unless called with
`{"dryRun": "false"}`, and only fills empty fields, so an admin's edit is never
overwritten.

## Meeting rooms — booking by Fixe members

Fixe members book Crevette (6), Requin (8), Baleine (16) and Tortue (phone box,
4) themselves, three ways: the form on `/espace-membre/salles`, their own AI
client (Claude…) connected to the app's MCP server, or Google Calendar directly.
Narval is never bookable by members. Other formules keep the request link.

- **Where the truth lives.** Each room is a Google Workspace resource calendar.
  A booking is an event in contact@'s calendar with the room and the member as
  guests (the member gets the invitation). The app keeps `room_bookings` (one
  row per booking a member made, from the app or seen in Google) and
  `room_occupancy` (every event of the four rooms, whoever made it: what the
  « Qui a quelle salle » calendar shows, with the title and who booked).
- **Three tools** — `room-availability`, `room-book`, `room-cancel`: manual
  automations a coworker may start, so they are the page's buttons and the
  member's MCP tools alike. Each files a `room_requests` row as the member; the
  engine `room-booking-engine` (record trigger, one at a time) answers it as the
  system and the member's run returns the answer. Only Fixe members book; a
  member cancels only what they booked from the app (a Google-made booking is
  cancelled in Google).
- **Sync** — `room-calendar-sync` reads the four calendars every five minutes
  (each in full over yesterday → 90 days ahead, recurring events expanded in
  that window only; a member books at most 90 days ahead), also from the
  « Synchroniser avec Google » button
  on `/administration/lieu/salles`, and keeps the day list of the form.
- **Without Google** — a room with no `google_calendar_id` is booked in the app
  only, checked against `room_occupancy`. That is how `sovrium dev` runs.

### Google setup (once, before members book)

1. In Google Cloud (the La Plage Workspace project), create an OAuth client
   « Web application », consent screen **Internal**, scopes
   `calendar.events` and `calendar.freebusy`. Authorized redirect URIs:
   `<BASE_URL>/api/connections/google/callback` and
   `<BASE_URL>/api/admin/connections/google/callback`.
2. `scalingo env-set GOOGLE_CLIENT_ID=… GOOGLE_CLIENT_SECRET=…`, then deploy.
3. In the Google Admin console (Buildings and resources), give contact@ « Make
   changes to events » on the four resource calendars, and set each resource to
   auto-accept invitations and decline conflicting ones.
4. Signed in as an admin, connect the `google` connection **as
   contact@laplagedigitale.fr** (console › Connections).
5. On `/administration/lieu/salles` › « Réservation par les membres », paste
   each room's resource address (`c_…@resource.calendar.google.com`) in
   « Agenda Google », then tick « Réservable ». Narval stays unticked.
6. Press « Synchroniser avec Google » and check the calendar on
   `/espace-membre/salles`.

A member connects their AI client to `https://laplagedigitale.fr/mcp`, signs in
with their Espace Membre account and chooses « Read and change »: the three room
tools appear, and only what their account may do.

## Payment matching

`pennylane-auto-match` runs every morning at 06:37 (Europe/Paris), before
Pennylane's dunning emails go out, so a client who has paid is not reminded.
It reads the bank transactions still to allocate (`outstanding_balance` not
zero — a transaction already matched is never reused) and matches them on two
sides with the same rules:

- **customer** — incoming transfers against open customer invoices;
- **supplier** — outgoing payments (transfers, card payments, direct debits)
  against open supplier invoices in euros we have paid but Pennylane has not
  matched yet.

A pair is matched in Pennylane only when the amount is exact and either the
bank label carries the invoice number or the amount, counterparty name and
date clearly agree ahead of any other candidate. On the customer side the
number also counts by its 7-digit sequence alone, which survives a missing "F"
or a wrong month; a supplier's number follows its own format, so only the
number as written counts. The name is recognised from the label or, more
reliably, from the customer or supplier Pennylane has already attached to the
transaction. Doubtful pairs are never written: they land in `payment_matches`
as `review`.

Each run logs every pair in `payment_matches` (its `side` column says which)
and mails a summary to `TREASURER_EMAIL` when something was matched, failed,
or is newly to review. Set `AUTOMATCH_APPLY=false` to make the whole run a dry
run (pairs logged as `would_apply`, nothing written to Pennylane). The supplier
side is a dry run until `AUTOMATCH_SUPPLIER_APPLY=true`.

## Setup

Sovrium ships as a self-contained binary. There is no runtime and no package
manager to install first, and the project has no dependencies.

```bash
curl -fsSL https://sovrium.com/install | sh
```

## Commands

```bash
sovrium dev                      # dev server on a fresh SQLite database seeded from seed/
sovrium start app.yaml --watch   # dev server on http://localhost:3000, no demo data
sovrium validate app.yaml        # check app.yaml against the schema
```

**Demo data.** `sovrium dev` loads `seed/`: one file per table plus
`seed/users.yaml` (an editor, six coworkers, and the dev admin, who is also a
`fixe` member). Everything but `seed/posts.yaml` is generated: edit
`scripts/make-demo-seed.py` and re-run it (`python3 scripts/make-demo-seed.py`,
needs PyYAML), never the files. The cast is fictional — the repository is
public — and dates are anchored on 2026-11-25.

Run `sovrium validate app.yaml` before every commit. Since v0.22.0 an
unrecognised property fails the config rather than being ignored, so the
validator names anything that no longer exists.

## Going live on the real domain

Requests 813 and 814. Production answers on `https://laplagedigitale.fr` (the
apex; `BASE_URL` is set to it) and, since 2026-12-06, the seven public pages
(`home`, `formules-et-tarifs`, `tiers-lieu`, `infos-pratiques`, `flex`,
`mentions-legales`, `confidentialite`) are indexable; `blog`, `blog-post`,
`/connexion`, `/app`, `/404` and both signed-in spaces stay `noindex` (a
`noindex` page is left out of `/sitemap.xml`). What is left:

1. **`www`.** `www.laplagedigitale.fr` — the address of the old WordPress
   site, so the one old links and search results use — is not attached to the
   app and does not answer. `scalingo --app <app> domains-add www.laplagedigitale.fr`,
   add its DNS record, wait for the certificate.
2. **One host.** Make `laplagedigitale.fr` the canonical domain in Scalingo so
   `www` and the `osc-fr1.scalingo.io` address redirect to it — until then the
   same pages answer on two hosts (each names the apex as its canonical).
   The structured data and `llms-full.txt` name the apex: if the canonical
   host ever changes, change `BASE_URL`, `config/schema/lieu.yaml`, the
   `schema.url.*` keys and `scripts/make-llms-full.py` together.
3. **Check.**
   ```bash
   curl -s https://laplagedigitale.fr/sitemap.xml | grep -c '<loc>'   # 21: seven pages × three languages
   curl -s https://laplagedigitale.fr/robots.txt | tail -1            # Sitemap: https://laplagedigitale.fr/sitemap.xml
   curl -sI https://laplagedigitale.fr/llms.txt | head -1
   curl -sI https://laplagedigitale.fr/llms-full.txt | head -1
   curl -sI https://laplagedigitale.fr/espace-cowork | head -3        # 301, from config/redirects.yaml
   ```
   Then paste the source of Accueil, Formules et tarifs and Infos pratiques into
   Google's Rich Results test: the JSON-LD is emitted as written, unchecked.
4. **Search engines.** Add the property in Google Search Console and Bing
   Webmaster Tools (Bing also feeds ChatGPT search) and submit
   `https://laplagedigitale.fr/sitemap.xml` in both.
5. **Blog.** The old WordPress posts were never loaded in production and the
   archive was dropped (2026-12): the ~870 old article addresses redirect to
   `/blog`. `/blog` and its posts stay `noindex` until the blog carries enough
   new posts (Publications, `blog-retro-seed`); then remove `noindex` from
   `blog` and `blog-post` and add `/blog` to `llms.txt`.

### What search engines and AI assistants read

- **Head tags.** Title, description, Open Graph and Twitter cards on each page
  (`meta`), a 1200×630 image per page in `public/images/og/`. With `BASE_URL`
  set the engine writes the canonical link and the `hreflang` alternates
  (`x-default` is the French address) by itself.
- **Structured data.** `meta.schema` on the public pages: the place
  (`config/schema/lieu.yaml`, a `LocalBusiness` with address, hours, phone and
  social profiles, `$ref`'d by Accueil, Formules et tarifs and Infos pratiques),
  the formules as an `OfferCatalog`, a breadcrumb per page. Each key of
  `meta.schema` becomes its own JSON-LD script, so each block carries its own
  `@context`. A `$t:` key resolves only as a whole value — hence the
  `schema.url.*` keys holding full addresses per language.
- **`/sitemap.xml` and `/robots.txt`** are the engine's. The robots policy
  cannot be changed: search and answer crawlers are allowed (OAI-SearchBot,
  Claude-SearchBot, PerplexityBot…), training crawlers are refused (GPTBot,
  ClaudeBot, Google-Extended…), with `Content-Signal: search=yes, ai-input=yes,
  ai-train=no`.
- **`public/llms.txt`** is the hand-written summary (pages in three languages,
  prices, contact), linked from the footer; update its prices and phone number
  when they change. **`public/llms-full.txt`** is the text of the pages in
  Markdown, French then English, generated by `python3 scripts/make-llms-full.py`
  — re-run it after editing a public page.

### Visitor consent

`config/consent.yaml` declares one purpose, `analytics`: the built-in tracker
waits until the visitor presses « Tout accepter » in the banner, on every page.
The choice stays in the browser for 180 days; the `consent-choice` control on
`/confidentialite#mesure-audience` (footer: « Gérer la mesure d'audience »)
changes it. Global Privacy Control and Do Not Track stop the tracker even after
an acceptance. Expect the measured audience to drop to the visitors who accept.
The banner does not reach iframes: Infos pratiques links to the map instead of
embedding it, and nothing on the public pages is loaded from another site.

## Deployment

Scalingo builds with buildpacks, and four files drive it:

| File               | Role                                                             |
| ------------------ | ---------------------------------------------------------------- |
| `.buildpacks`      | Selects the Sovrium buildpack.                                   |
| `.sovrium-version` | Pins the release to download. Bump this file to upgrade.         |
| `Procfile`         | Boots the binary the buildpack installed into `bin/`.            |
| `scalingo.json`    | Declares the environment every instance of this app needs.       |

The buildpack verifies the release checksum before installing it, and a version
that does not exist fails the build rather than deploying something unexpected.

### The environment

`scalingo.json` declares four variables, each for a reason:

- **`SOVRIUM_ENCRYPTION_KEY`** (`generator: secret`) — Sovrium generates its own
  key when none is given, but Scalingo rebuilds the container filesystem on
  every deploy and restart, so a self-generated key would be new each time. The
  session-signing secret derives from it, so there is no `AUTH_SECRET` to set.
- **`BASE_URL`** (`generator: url`) — the public origin, filled in with the
  app's own address. A non-loopback value is also what switches on secure
  cookies and CSRF enforcement.
- **`NODE_ENV=production`** — turns on immutable caching for content-hashed
  assets. Without it every asset is returned `no-store` and the browser
  refetches the whole bundle on each page view.
- **`TRUSTED_PROXY_HOPS=1`** — accounts for Scalingo's router, so rate limits
  count per visitor instead of lumping every request onto the router's address.
  Raise it only if you put your own CDN in front of Scalingo.

`PORT` is injected by Scalingo and read by Sovrium; no wiring needed.

- **`PENNYLANE_API_TOKEN`** — a Pennylane *company* API token with **read and
  write** access (Settings › Connectivity › Developers). Write access is what
  lets the portal send a mandate request and `pennylane-auto-match` match
  payments to invoices. The app refuses to boot without it. The Trésorerie
  also needs the token to carry the **`bank_accounts:readonly`** and
  **`categories:readonly`** scopes (Pennylane answers `403 … requires scope
  "bank_accounts:all bank_accounts:readonly"` otherwise, and
  `pennylane-treasury-sync` stops at its first step): check them on the
  token before the first sync, and add them if the token predates the tool.
- **`AUTOMATCH_APPLY`** — optional, default `true`. `false` turns the payment
  matching into a dry run.
- **`AUTOMATCH_SUPPLIER_APPLY`** — optional, default `false`: the supplier side
  of the payment matching only logs `would_apply` until this is `true`.
- **`FLEX_INVOICING_APPLY`** — optional, default `true`. `false` turns the
  monthly Flex invoicing into a dry run (nothing created in Pennylane, no
  check-in marked).
- **`DIRECT_DEBIT_APPLY`** — optional, default `true`. `false` turns
  `pennylane-direct-debit` into a dry run (it mails what it would switch).
- **`GOOGLE_CLIENT_ID`** / **`GOOGLE_CLIENT_SECRET`** — optional: the OAuth
  client of the `google` connection the room booking uses (see « Meeting rooms »
  above). Unset, every room is booked in the app only.
- **`INVITE_API_KEY`** — an API key minted in `/_admin` (API keys) by an
  **admin** account. `pennylane-sync` reads the account directory
  (`/api/admin/users`, at `BASE_URL`) with it to fill `members.user_id`;
  without it that backfill is skipped. The Flex invitation no longer uses it:
  since Sovrium 0.46 an API key is answered 404 on `/api/auth/*`, and
  `flex-signup-validate` invites through the built-in `inviteUser` auth action.
  A key minted since 0.46 expires after a year, and resetting its owner's
  password (or turning on two-step verification) revokes it: mint a new one.
- **`FLEX_SIGNUP_APPLY`** — optional, default `true`. `false` makes « Valider »
  a dry run: the run says which customer it would reuse or create and writes
  nothing.
- **`DEADLINES_SLACK_CHANNEL_ID`** — the channel (`C…`) the Calendrier de
  gestion reminders go to. Required: set it before deploying, and invite the
  bot there.
- **`DEADLINES_APPLY`** — optional, default `true`. `false` turns
  `management-reminders` into a dry run (it logs the messages it would send).
- **`TREASURER_EMAIL`** — optional, default `tresorerie@laplagedigitale.fr`:
  where the payment-matching, direct-debit and Flex invoicing summaries go
  (needs the `SMTP_*` variables).
- **`LEADS_NOTIFY_EMAIL`** — optional, default `contact@laplagedigitale.fr`:
  where `lead-notify` mails each contact-form submission, reply-to set to the
  visitor (needs the `SMTP_*` variables). The requests are also listed on
  `/administration/demandes`.
- **`PENNYLANE_COMPANY_ID`** — optional, default `21901400`: builds the link
  that opens a transaction in Pennylane from the Transactions page.
- **`TREASURY_SYNC_SINCE_DAYS`** — optional, default `120`: how far back
  `pennylane-treasury-sync` re-reads the bank transactions each hour (a
  backfill passes `since` in the trigger body instead).
- **`TREASURY_COMFORT_THRESHOLD`** — optional, default `10000`: the balance
  under which a scenario's low point reads « tendu ».

Two more variables seed the first administrator:

- **`AUTH_ADMIN_EMAIL`** — `contact@laplagedigitale.fr`.
- **`AUTH_ADMIN_PASSWORD`** (`generator: secret`) — generated per app, so a
  review app never shares production's admin credentials. Read it back with
  `scalingo --app <name> env`.

Seeding runs only against a *fresh* database and only when both variables are
set; on later boots it no-ops rather than duplicating or modifying an existing
user. The startup banner confirms it with an `Admin:` line.

> [!NOTE]
> **The site stays public.** Every page except `/espace-membre/*` and `/administration/*` is
> readable without a session; `/espace-membre` admits the `coworker` and `admin`
> roles, `/administration` the `admin` role — and the `editor` role on
> `/administration/contenu/*` and `/administration/compte` only. `allowSignUp` is
> `false`, so nobody can create their own account; the default is `true`, which
> would let anyone sign up on a public site. Coworkers are invited.

`addons` provisions PostgreSQL (`postgresql-starter-512`). Scalingo injects
`DATABASE_URL` from the add-on, which is why that variable is not declared in
`env` — Sovrium switches from its embedded SQLite to Postgres on seeing it.
The add-on is **required now that auth is on**: Scalingo rebuilds the container
filesystem on every deploy, so a SQLite database would throw away every user
account on each release.

**Email is required by the portal.** Coworker invitations and password resets
are mailed, so set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`,
`SMTP_FROM` (and optionally `SMTP_FROM_NAME`, `SMTP_SECURE`) with
`scalingo env-set`. Until then the startup banner says mail is not sent. (The
mandate email itself is sent by Pennylane, not by this app, to the customer's
Pennylane e-mails.)

The `formation` pins one **L** container (1 GiB). Do not size it back down.
An `S` container crashes on deploy: Sovrium compiles the stylesheet at boot,
and that does not fit. Under 0.48.2 the `M` (512 MiB) sat at 99 % at rest,
froze for 10–50 s at each Pennylane sync (503s on every route) and was killed
for memory on 2026-12-07 during `pennylane-treasury-sync`. Two variables keep
the process under the limit: `BUN_JSC_forceRAMSize` (the size the heap is
sized against: three quarters of the container, `805306368` on L; change it
with the size) and `ECO_PAGE_CACHE_MAX_MB=48` (the page cache; 32 until the
2026-12 review). Both are in
the manifest; on the running app set them once:

```bash
scalingo --app la-plage-digitale env-set BUN_JSC_forceRAMSize=805306368 ECO_PAGE_CACHE_MAX_MB=48
```

`scalingo --app la-plage-digitale stats` shows the current and highest memory.

Since 0.50 the server also reports its own memory at `/api/metrics`
(Prometheus text): `process_memory_rss` (what the container limit counts),
`runtime_heap_size`, `runtime_heap_capacity` and `runtime_eventloop_delay`
(how late the server got back to waiting work — the freezes). The address
answers only when `SOVRIUM_METRICS_TOKEN` is set (32 characters or more, no
space) and the request carries it as a bearer token; otherwise it is a 404.
It is optional and not in the manifest:

```bash
scalingo --app la-plage-digitale env-set SOVRIUM_METRICS_TOKEN="$(openssl rand -hex 32)"
curl -s -H "Authorization: Bearer $SOVRIUM_METRICS_TOKEN" https://laplagedigitale.fr/api/metrics | grep -E '^(process_memory|runtime_)'
```

To see *what* fills the heap, `sovrium heap-snapshot` writes a snapshot of a
running server (open it in the browser developer tools, Memory tab). It
holds everything in memory, secrets included: treat it as one, and delete it
after. Locally, against `sovrium dev`:
`SOVRIUM_DATA_DIR=.sovrium/dev sovrium heap-snapshot`. On Scalingo it cannot
reach the web container (`scalingo run` starts a separate one).

> [!IMPORTANT]
> **The manifest applies at app *creation*, not on every deploy.** Scalingo
> reads `scalingo.json` when it creates an app — a review app, or a one-click
> deploy — and not on a `git push` to an app that already exists. An app created
> before this file landed still needs its environment set once:
>
> ```bash
> scalingo --app laplagedigitale env-set \
>   SOVRIUM_ENCRYPTION_KEY="$(openssl rand -hex 32)" \
>   BASE_URL=https://laplagedigitale.osc-fr1.scalingo.io \
>   NODE_ENV=production \
>   TRUSTED_PROXY_HOPS=1
> ```
>
> `scalingo env-set` echoes values to your terminal. Generate secrets inline as
> shown rather than pasting them.

### Review apps

Enable review apps on the parent app and each pull request gets its own
instance, configured from `scalingo.json`. A manifest variable **replaces** what
the parent app holds, which is the behaviour you want here: a review app
generates its own encryption key instead of inheriting production's, and its
`BASE_URL` points at itself rather than at the live site.

> [!WARNING]
> `PENNYLANE_API_TOKEN` has no value in the manifest, so a review app asks for
> one. Do not give it production's token: its crons would read the real
> company's invoices, and its mandate button would email real customers.

### Deploy

Scalingo deploys from `master`, while this repository's default branch is
`main` — push explicitly:

```bash
git push scalingo HEAD:refs/heads/master
```

Then check it is up:

```bash
curl -fsS https://laplagedigitale.osc-fr1.scalingo.io/ >/dev/null && echo "up"
```

### Upgrading to 0.50

0.49 and 0.50 share the database: push `main` like any change (take a
database backup first). Nothing in the config changes and no variable is
required. 0.50 stops writes spinning the processor when the server falls
behind, caps the log-ingest runs waiting for a slot, and adds the memory
metrics and `sovrium heap-snapshot` (see the L container note above).

### Upgrading to 0.49

0.48 and 0.49 servers can share the PostgreSQL database, so 0.49 deploys
like any change: push `main` (take a database backup first).

- `aiAccess` is removed: the tables' MCP descriptions moved to their
  top-level `description`, and an AI client now does exactly what its account
  can do (tables by `permissions`, manual automations by `requiredRole`).
- **Re-mint the MCP key right after the deploy**, read-only and MCP-only
  (CLAUDE.md › MCP server), point the `laplage` connection at it, and revoke
  the old key in `/_admin`: under 0.49 a key without a scope lets Claude
  write every table and start the admin automations.
- `auth.loginPage: /connexion` is now declared, so the engine's built-in
  sign-in page is not served and AI clients sign in on ours.
- No new environment variable is needed.

### Upgrading to 0.48

0.48 cannot be deployed as a rolling update on PostgreSQL: the 0.47 server
must be stopped before the 0.48 one starts. Production is down for the few
minutes this takes.

```bash
scalingo --app <app> scale web:0        # stop 0.47
git push scalingo HEAD:refs/heads/master            # build with .sovrium-version = 0.48.2
scalingo --app <app> scale web:1:L      # start 0.48
```

- The first start builds the indexes the engine now derives from the pages
  (the `indexed` / `indexes:` keys are gone). They are built in the
  background: large tables answer slowly until they exist.
  `sovrium advise --database` then names any old index a derived one covers.
- No new environment variable is needed.
- After the start, open a member, a demande and a room booking in the
  Administration and check nothing is saved by itself (see the two 0.48.2
  form defects in CLAUDE.md), then run `pennylane-treasury-sync` and
  `management-reminders` with `{"dryRun": "true"}`.
