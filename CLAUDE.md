# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Treadl is a monorepo for a collaborative weaving and textile pattern management platform. It contains:
- **api/** - Flask REST API (Python 3.13, MongoDB)
- **web/** - React SPA (Vite, Redux, Semantic UI)
- **mobile/** - Flutter app (iOS/Android)

## Common Commands

All commands use [Taskfile](https://taskfile.dev) (`brew install go-task`).

```bash
task init          # First-time setup: install deps + create api/envfile
task               # Start all services (API + Web + MongoDB)
task install-deps  # Reinstall all dependencies after pulling updates

task lint          # Lint all (web + api + mobile)
task lint-web      # Standard.js: npx standard --fix
task lint-api      # Ruff: format + check with auto-fix
task lint-mobile   # Dart: fix --apply + analyze

task build-docker  # Build all-in-one Docker image
task deploy        # Deploy web to S3 + API to Docker Hub
```

Individual services:
```bash
task run-web       # Vite dev server on localhost:8002
task run-api       # Flask debug server on localhost:2001
task start-db      # MongoDB via Docker on localhost:27017
```

## Architecture

### Backend (api/)

- Routes in `api/api/*.py`, registered in `app.py`
- Validation with `webargs` using `@use_args` decorators
- Auth: JWT tokens via `Authorization: Bearer` header, validated with `util.get_user()`
- Responses: Use `util.jsonify()` for consistent JSON formatting
- Permissions: `util.can_view_project()`, `util.can_edit_project()`, `util.is_root()`
- WIF parsing: `util/wif.py` handles Weavers' Information File format

Key modules:
- `accounts.py` - Registration, login, email verification, password reset
- `projects.py` - User projects (CRUD, WIF imports)
- `objects.py` - Pattern objects within projects
- `groups.py` - Groups, forums, feeds
- `uploads.py` - S3 file uploads

### Frontend (web/)

- API client in `src/api/` using XHR
- Redux for state: actions in `src/actions/`, reducers in `src/reducers/`
- Components: `src/components/main/` for authenticated pages
- Routing: React Router in `src/index.jsx`

### Mobile (mobile/)

- Provider pattern for state
- HTTP client in `lib/api.dart`
- Limited feature set compared to web

## Environment Configuration

Backend: Copy `api/envfile.template` to `api/envfile` (done by `task init`)
- Required: `MONGO_URL`, `MONGO_DATABASE`, `JWT_SECRET`
- Optional: `MAILGUN_*`, `AWS_*`, `SENTRY_DSN`

Frontend: `.env` in `web/`
- `VITE_API_URL` - Backend API URL

## Database

MongoDB with collections: `users`, `projects`, `objects`, `groups`

Projects have visibility: `public`, `private`, or shared with specific groups via `groupVisibility`.

## Adding New Features

**New API endpoint:**
1. Add/update module in `api/api/`
2. Define validation schema with webargs
3. Register route in `app.py`
4. Add corresponding method in `web/src/api/`

**New web feature:**
1. Create component in `web/src/components/main/`
2. Add Redux action and reducer if needed
3. Add API client method in `web/src/api/`
