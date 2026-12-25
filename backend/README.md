# Backend Folder Structure

This document describes the folder structure for the `backend` portion of the `genshin-quests` project.

## Root Contents

- `.env` - environment variables file used by backend services.
- `.gitignore` - files and folders excluded from version control.
- `README.md` - this file.
- `requirements.txt` - Python package dependencies for the backend.
- `app/` - main backend application package.

## `app/` Structure

- `__init__.py` - package initializer.
- `database.py` - database connection and session utilities.
- `enums.py` - shared enum definitions used across the backend.

### `app/api/`

- `__init__.py` - package initializer.
- `router.py` - API router configuration.
- `v1/` - version 1 API routes.
  - `__init__.py` - package initializer.
  - `navigation.py` - navigation-related API endpoints.
  - `quest.py` - quest-related API endpoints.

### `app/core/`

- `config.py` - application configuration definitions and settings.

### `app/crud/`

- `__init__.py` - package initializer.
- `navigation.py` - database CRUD operations for navigation.
- `quest.py` - database CRUD operations for quests.

### `app/model/`

- `__init__.py` - package initializer.
- `navigation.py` - navigation data models.
- `quest.py` - quest data models.

### `app/schema/`

- `__init__.py` - package initializer.
- `navigation.py` - navigation request/response schemas.
- `quest.py` - quest request/response schemas.

### `app/service/`

- `__init__.py` - package initializer.
- `gating_engine.py` - service logic for gating quest progression.

### `app/tests/`

- `__init__.py` - package initializer for backend tests.

### `app/utils/`

- utilities and helper functions for the backend.

## Notes

- The backend is organized by feature area, with API, CRUD, models, schemas, and services separated into logical subpackages.
- Use `requirements.txt` to install the Python dependencies required to run the backend.
- `config.py` and `database.py` are central application setup files.

# Run app
Run this command to run the backend:
`uvicorn main:app --reload`


Run this command to install needed packages:
`pip install -r requirements.txt`

# Database (Docker)
The Postgres database runs in Docker. See [docs/docker-database.md](../docs/docker-database.md).
