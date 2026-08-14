# WorkHub — Personal Company Work Management Portal

A private Django application for organizing company work: projects, standalone tickets, standalone CRs, milestone CRs inside projects, SQL/Command Prompt snippets, and personal tasks.

There is no login. Open the app and start working.

## Setup

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

Install:

```bash
pip install -r requirements.txt
```

Environment:

```bash
copy .env.example .env
```

On macOS / Linux:

```bash
cp .env.example .env
```

Migrations:

```bash
python manage.py migrate
```

Run:

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000
```

## Default URLs

```text
/                    dashboard
/projects/
/tickets/
/change-requests/
/commands/
/tasks/
/archive/
/settings/
/settings/backup/
/search/
/admin/                optional Django admin
```
/tickets/
/change-requests/
/commands/
/resources/
/notes/
/links/
/tasks/
/favorites/
/tags/
/archive/
/settings/
/settings/backup/
/search/
/admin/
```

## Configuration

`.env` values:

```env
DEBUG=True
SECRET_KEY=change-me-to-a-long-random-string
DATABASE_URL=
ALLOWED_HOSTS=localhost,127.0.0.1
MAX_UPLOAD_SIZE_MB=25
TIME_ZONE=Asia/Karachi
```

Leave `DATABASE_URL` empty to use SQLite (`db.sqlite3` in the project root).

## Switching to PostgreSQL

Set `DATABASE_URL` in `.env`:

```env
DATABASE_URL=postgres://USER:PASSWORD@HOST:5432/workhub
```

Then:

```bash
pip install psycopg[binary]
python manage.py migrate
```

Do not point PostgreSQL at an existing SQLite file. Create a new database and migrate.

## File storage

Uploads go to `media/` using standard Django file storage:

```text
media/
    projects/
    tickets/
    change_requests/
    resources/
    attachments/
```

Resource files are stored under `media/resources/<project-code>/`.

## Backup

### From the app

Open **Settings → Backup** and download a ZIP named like `workhub-backup-2026-08-14.zip`.

The ZIP contains:

- `db.sqlite3`
- `media/`
- `BACKUP.txt`

WorkHub does **not** restore automatically. Restoring by replacing live files is easy to get wrong, so restore is manual.

### Manual backup

1. Stop the server.
2. Copy `db.sqlite3`.
3. Copy the `media/` folder.
4. Store both somewhere safe.

### Manual restore

1. Stop the server.
2. Replace `db.sqlite3` with the backup copy.
3. Replace `media/` with the backup folder.
4. Start the server.

If you use PostgreSQL, use `pg_dump` / `pg_restore` instead of copying `db.sqlite3`.

## Clearing demo data

Demo records are only created when you run `seed_demo`. To remove them, delete the demo projects in the UI (or restore from a backup taken before seeding). There is no automatic reset.

A clean start (destroys all local SQLite data):

```bash
# stop the server first
del db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

Only do this if you intend to wipe the database.

## Keyboard shortcuts

- `Ctrl + K` — focus global search
- `N` then `T` — new ticket
- `N` then `C` — new CR
- `N` then `P` — new project

## Tests

```bash
python manage.py test
```

## Security notes

- All application pages require login.
- Do not store passwords, API keys, private keys, or production credentials in commands, notes, or environment records. Use a credential reference to your password manager instead.
- Keep `DEBUG=False` if the app is ever reachable beyond localhost.
- Never commit `.env` or `db.sqlite3`.
