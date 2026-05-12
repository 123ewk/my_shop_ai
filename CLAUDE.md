# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A full-stack e-commerce backend management system. **Flask backend** + **Vue 3 frontend**, MySQL database, team-based multi-tenant data isolation, JWT authentication with role-based access control.

## Development Commands

### Backend (Flask)
```bash
# Enter the backend directory first
cd flask_shop

# Run the development server
python manager.py
```
- Runs on `http://127.0.0.1:5000`
- Entry point: `flask_shop/manager.py` — creates app with `create_app('development')`
- Debug mode is on by default
- Migrations managed by Flask-Migrate (Alembic) in `flask_shop/migrations/`

### Frontend (Vue 3)
```bash
cd vue_shop

# Start dev server (hot-reload)
npm run serve

# Production build
npm run build
```
- Dev server on `http://localhost:8080`
- Proxies API requests to the Flask backend at `http://127.0.0.1:5000`

### Database
- MySQL via PyMySQL: `mysql+pymysql://root:password@localhost:3306/flask_shop?charset=utf8mb4`
- Config in `flask_shop/Config.py` (DevelopmentConfig / ProductionConfig / TestConfig)
- Models defined in `flask_shop/flask_shop_1/models.py`

### AI Agent Subsystem
- Requires `.env` file at `flask_shop/agent_code/.env` with MiniMax API credentials
- Three skills: SQL query (NL→SQL), data analysis (pandas), web search (DuckDuckGo+Bing)

**Note: There are no automated tests in this project (neither backend nor frontend).**

## Architecture

### Backend Structure (`flask_shop/`)
```
flask_shop/
  manager.py                  # Entry point — creates app, sets up CORS, migrations, scheduler
  Config.py                   # Config classes (dev/prod/test)
  flask_shop_1/
    __init__.py               # create_app() factory — registers all blueprints
    models.py                 # All SQLAlchemy models
    user/                     # User blueprint (login, register, user/team CRUD)
    menu/                     # Navigation menu blueprint
    goods/                    # Goods/classify/attribute blueprints
    orders/                   # Orders blueprint
    analysis/                 # Data analysis/statistics blueprint
    agent_chat/               # AI Agent chat blueprint
    team_Invite/              # Team invitation blueprint
    scheduler/                # APScheduler (cleans expired invites every 3 days)
    utils/
      token.py                # JWT generation, verification, auth decorators
      sms_code.py             # SMS code manager (in-memory)
  agent_code/                 # AI Agent subsystem (skills, LLM config)
  migrations/                 # Alembic/Flask-Migrate migrations
  static/images/goods/        # Uploaded goods images
```

### Frontend Structure (`vue_shop/src/`)
```
vue_shop/src/
  main.js                     # Vue app entry point
  App.vue                     # Root component
  router/index.js             # Vue Router config + global beforeEach guard
  store/index.js              # Vuex store (user auth, menu state)
  api/
    base.js                   # API endpoint URL constants
    index.js                  # All API call functions
  utils/
    requests.js               # Axios instance with interceptors (token injection, error handling)
  views/                      # Page components (Layout, Login, Home, User, Goods, Orders, etc.)
  components/                 # Reusable components (Cascader, Toast, ConfirmDialog, etc.)
  composables/                # Vue composables
```

### Authentication System

Three decorator tiers in `flask_shop_1/utils/token.py`:
- `login_required` — any authenticated user (level 0 or 1)
- `admin_required` — level 0 only (super admin)
- `readonly_allowed` — level 0 or 1

Permissions are fetched from the database on every request (not cached from JWT), so role changes take effect immediately. Flask-RESTful resources use `method_decorators` dict to apply auth to specific HTTP methods.

### Key Patterns

1. **Blueprints + Flask-RESTful Resources**: Each functional area is a blueprint; views are classes inheriting from `Resource` with `get/post/put/delete` methods.

2. **Team-based data isolation**: All data (users, goods, orders) is scoped by `team_id`. Users can only access their own team's data.

3. **Application Factory**: `create_app(config_name)` in `flask_shop_1/__init__.py` creates and configures the Flask app.

4. **Vue 3 Composition API**: All views use `<script setup>` with `ref`, `reactive`, `computed`, `onMounted`.

5. **Vuex + localStorage**: Auth state persisted in localStorage, hydrated into Vuex on app mount via `initAuth()`.

6. **Frontend router guard**: `router.beforeEach` verifies JWT on every navigation, with `requiresAuth` and `requiresLevel` route meta properties.

### Permission Levels
- **level 0**: Super admin — full read/write access
- **level 1**: Regular user — read access, limited write
- **Other**: No permission (redirected/blocked)
