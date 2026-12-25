# Running the database in Docker

The backend uses PostgreSQL. This moves it from a locally installed Postgres
(`localhost:5432`) to a Docker container (`localhost:5433`) with a persistent volume.

## Files
- `docker-compose.yml` – Postgres 18 service, named volume `pgdata`, healthcheck.
- `.env.example` – compose variables (copy to `.env`, git-ignored).
- `backend/.env.example` – `DATABASE_URL` for the app (copy to `backend/.env`).

## 1. Start the container
```bash
cp .env.example .env                   # then edit POSTGRES_PASSWORD
cp backend/.env.example backend/.env   # keep password in sync
docker compose up -d
docker compose ps                      # wait for "healthy"
```

## 2. Migrate existing data from the local Postgres
Dump the old DB (local `genshin_quests` on 5432). `*.sql` is git-ignored.
`pg_dump` must be the same major version as the server (local and container are both 18;
on Homebrew use `/opt/homebrew/opt/postgresql@18/bin/pg_dump`):
```bash
pg_dump -h localhost -p 5432 -U halinez --no-owner --no-privileges genshin_quests > genshin_quests.sql
```
Load it into the container:
```bash
docker compose exec -T db psql -U genshin -d genshin_quests < genshin_quests.sql
```
Verify tables/rows:
```bash
docker compose exec db psql -U genshin -d genshin_quests -c '\dt'
```
(To start empty instead: the app creates tables on startup via `create_all`;
`python seed.py` loads sample quests while the API is running.)

## 3. Point the backend at it
In `backend/.env`:
```
DATABASE_URL='postgresql://genshin:<password>@localhost:5433/genshin_quests'
```
Then run `uvicorn main:app --reload` as usual.

## Everyday commands
```bash
docker compose stop        # stop, keep data
docker compose up -d       # start again
docker compose logs -f db
docker compose down        # remove container, keep data volume
docker compose down -v     # DESTROYS the data volume
```

## Backup / restore
```bash
docker compose exec -T db pg_dump -U genshin genshin_quests > backup.sql
docker compose exec -T db psql -U genshin -d genshin_quests < backup.sql
```

## Notes
- Port is bound to 127.0.0.1 only.
- Tests use an isolated SQLite DB and don't need the container.
- After verifying the migration, the old local database can be dropped.
