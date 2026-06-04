# HealthAware — AI-Driven Public Health Chatbot

> A full-stack health-awareness chatbot. Frontend stays as the existing
> Flask-rendered Jinja templates with vanilla JS / CSS glass UI; the backend
> has been rebuilt around a modular Flask architecture, **MongoDB** storage,
> **JWT auth**, and **Google Gemini** with streaming responses (and a safe
> rule-based fallback when no key is configured).

---

## ✨ Features

- ChatGPT-style chatbot with **server-streamed** Gemini responses
- Rule-based knowledge-base fallback (works even with no AI key)
- Persistent **MongoDB** storage for users, chats, diseases, contacts
- **JWT + session** authentication, bcrypt-hashed passwords
- Admin panel: stats, users, chats, contact messages, disease CRUD
- Multi-language replies (English / Hindi / Kannada) via deep-translator
- Voice input, quick-symptom shortcuts, typing indicator, toasts, skeletons
- Responsive (desktop / tablet / mobile) with the original glass theme intact
- Clean modular architecture: routes / controllers / services / models / middleware / utils / config / seeders

---

## 🧱 Project Structure

```
FinalProject/
├── app.py                       # Thin entry point (uses the app factory)
├── requirements.txt
├── .env.example                 # Copy to .env and fill in
├── README.md                    # ← you are here
├── docs/
│   └── API.md                   # Full REST reference
├── backend/
│   ├── __init__.py              # create_app() factory
│   ├── config/
│   │   ├── settings.py          # Type-safe env loader
│   │   └── database.py          # MongoDB connection + indexes
│   ├── models/                  # Persistence (PyMongo)
│   │   ├── user.py
│   │   ├── chat.py
│   │   ├── disease.py
│   │   └── contact.py
│   ├── services/                # Business logic
│   │   ├── auth_service.py
│   │   ├── chat_service.py      # AI vs KB orchestration
│   │   ├── gemini_service.py    # Streaming Gemini integration
│   │   ├── rule_based_service.py
│   │   ├── translation_service.py
│   │   ├── disease_service.py
│   │   ├── contact_service.py
│   │   └── admin_service.py
│   ├── controllers/             # HTTP handlers
│   │   ├── auth_controller.py
│   │   ├── chat_controller.py   # incl. SSE /stream
│   │   ├── disease_controller.py
│   │   ├── contact_controller.py
│   │   ├── admin_controller.py
│   │   └── page_controller.py
│   ├── routes/                  # Flask blueprints
│   ├── middleware/
│   │   ├── auth.py              # JWT + session decorators
│   │   └── error_handler.py
│   ├── utils/
│   │   ├── jwt_helper.py
│   │   ├── validators.py
│   │   ├── responses.py
│   │   ├── format.py            # Mongo ↔ JSON helpers
│   │   └── logger.py
│   └── seeders/                 # First-run data
│       ├── admin_seeder.py
│       └── disease_seeder.py
├── static/
│   ├── css/theme.css            # Shared toast / skeleton / theme tokens
│   └── js/
│       ├── api.js               # fetch() wrapper with JWT
│       ├── toast.js             # HA.toast notifications
│       └── auth-guard.js        # role-aware UI sync
└── templates/
    ├── login.html               # Wired to /api/auth/login & /signup
    ├── signup.html
    ├── home.html
    ├── chatbot.html             # SSE-streamed via /api/chat/stream
    ├── admin.html               # Live data via /api/admin & /api/diseases
    ├── edit_disease.html
    ├── about.html
    ├── know_more.html
    └── contact.html             # Wired to /api/contact
```

---

## 🚀 Setup

### 1. Prerequisites

- Python **3.10+**
- A running local MongoDB (default URI `mongodb://127.0.0.1:27017`).
  - Windows: download MongoDB Community Server from mongodb.com, install,
    and make sure the `MongoDB` service is running.
  - macOS (Homebrew): `brew tap mongodb/brew && brew install mongodb-community && brew services start mongodb-community`.
  - Linux: follow your distro's MongoDB Community install guide.
- (Optional) A Gemini API key — get a free one at
  [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
  Without a key the app gracefully falls back to the local knowledge base.

### 2. Install + configure

```bash
# Clone / cd into the project
cd FinalProject

# (Recommended) virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# Copy and edit env
cp .env.example .env
# (Windows PowerShell: Copy-Item .env.example .env)
```

Edit `.env` and set at least:

```env
SECRET_KEY=...something-long-and-random...
JWT_SECRET=...something-long-and-random...
MONGO_URI=mongodb://127.0.0.1:27017
MONGO_DB=healthaware
GEMINI_API_KEY=your-key-here    # optional
```

### 3. Run

```bash
python app.py
```

Then open **http://127.0.0.1:5000**.

On first boot the app will:

1. Connect to MongoDB and create indexes.
2. Seed the disease knowledge base if it's empty.
3. Upsert the admin account from `ADMIN_EMAIL` / `ADMIN_PASSWORD`.

Default admin (override via `.env`):

- Email: `admin@gmail.com`
- Password: `admin123`

---

## 🔑 How auth works

- `POST /api/auth/signup` and `/login` return both a **JWT** (stored client-side
  in `localStorage` by `static/js/api.js`) **and** a Flask session cookie
  (set on the server). Either one is accepted by the auth middleware.
- API calls send `Authorization: Bearer <jwt>` automatically via `HA.api`.
- Page routes (e.g. `/home`, `/chatbot`, `/admin`) rely on the cookie session,
  so direct browser navigation works without JS.

If a request hits an authenticated endpoint without credentials, the API
returns `401` and the frontend (`api.js`) clears local auth and redirects to
`/login`.

---

## 🤖 Chat pipeline

```
User types →
  POST /api/chat/stream  (Server-Sent Events)
    ├── chat_controller.stream_ask
    ├── chat_service.stream_and_persist
    │     ├── gemini_service.stream  (streams chunks)
    │     │     fallback → rule_based_service.respond  (full reply)
    │     ├── translation_service.translate (only if language ≠ en)
    │     └── chat_model.create  (persist to MongoDB)
    └── frontend renders chunks live, then refreshes history
```

Events emitted on the SSE channel:

- `event: chunk` — one streamed token/segment (string)
- `event: translated` — full translated message (only if non-English)
- `event: done` — `{ id, reply }` once persisted
- `event: error` — string error

There's also `POST /api/chat/ask` for a non-streaming JSON variant.

---

## 🌐 Quick API tour

| Method   | Path                     | Auth   | Description                           |
| -------- | ------------------------ | ------ | ------------------------------------- |
| `POST`   | `/api/auth/signup`       | none   | Create account, returns JWT           |
| `POST`   | `/api/auth/login`        | none   | Login, returns JWT                    |
| `POST`   | `/api/auth/logout`       | none   | Clear server session                  |
| `GET`    | `/api/auth/me`           | user   | Current user                          |
| `POST`   | `/api/chat/ask`          | user   | Single-shot AI/KB reply               |
| `POST`   | `/api/chat/stream`       | user   | Streamed reply (SSE)                  |
| `GET`    | `/api/chat/history`      | user   | Last 50 chats for current user        |
| `DELETE` | `/api/chat/history`      | user   | Clear all current-user chats          |
| `DELETE` | `/api/chat/<id>`         | user   | Delete one chat                       |
| `GET`    | `/api/chat/status`       | none   | `{ ai_enabled }`                      |
| `GET`    | `/api/diseases/`         | none   | List diseases                         |
| `POST`   | `/api/diseases/`         | admin  | Create disease                        |
| `GET`    | `/api/diseases/<id>`     | none   | Get disease                           |
| `PUT`    | `/api/diseases/<id>`     | admin  | Update disease                        |
| `DELETE` | `/api/diseases/<id>`     | admin  | Delete disease                        |
| `POST`   | `/api/contact/`          | none   | Submit contact message                |
| `GET`    | `/api/contact/`          | admin  | List contact messages                 |
| `DELETE` | `/api/contact/<id>`      | admin  | Delete contact message                |
| `GET`    | `/api/admin/stats`       | admin  | Counts overview                       |
| `GET`    | `/api/admin/users`       | admin  | List users                            |
| `GET`    | `/api/admin/chats`       | admin  | Recent chat logs (any user)           |

Full schemas and example payloads are in [docs/API.md](docs/API.md).

---

## 🗃️ Data schema (MongoDB)

All collections track `created_at` / `updated_at` (ISO datetimes).
Indexes are created automatically by `Database._ensure_indexes`.

### `users`

| Field      | Type     | Notes                              |
| ---------- | -------- | ---------------------------------- |
| `_id`      | ObjectId |                                    |
| `name`     | string   |                                    |
| `email`    | string   | **unique index**                   |
| `password` | string   | bcrypt hash (never returned in API)|
| `role`     | string   | `user` or `admin`                  |

### `diseases`

| Field      | Type     | Notes                                                  |
| ---------- | -------- | ------------------------------------------------------ |
| `name`     | string   | **unique index**                                       |
| `symptoms` | string   | Comma-separated keywords (matches user message tokens) |
| `meaning`  | string   | One-line description                                   |
| `tips`     | string   | Pipe (`|`)-separated recovery tips                     |
| `risk`     | string   | `Low` / `Medium` / `High`                              |

### `chats`

| Field        | Type     | Notes                              |
| ------------ | -------- | ---------------------------------- |
| `user_id`    | ObjectId | Reference to `users._id` (indexed) |
| `user_msg`   | string   | The user's question                |
| `bot_msg`    | string   | Final reply (post-translation)     |
| `language`   | string   | `en` / `hi` / `kn`                 |
| `mode`       | string   | `ai` / `rule`                      |
| `created_at` | datetime | UTC timestamp                      |

### `contacts`

| Field     | Type   | Notes |
| --------- | ------ | ----- |
| `name`    | string |       |
| `email`   | string |       |
| `message` | string |       |

---

## 🧪 Smoke-testing

```bash
# 1) backend boots
python -c "from backend import create_app; create_app(); print('OK')"

# 2) hit the REST API
curl -s http://127.0.0.1:5000/api/chat/status
# → {"success": true, "data": {"ai_enabled": false}, ...}

# 3) signup
curl -s -X POST http://127.0.0.1:5000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"name":"Ada","email":"ada@example.com","password":"hunter2"}'
```

---

## 🛠️ Troubleshooting

- **`pymongo.errors.ServerSelectionTimeoutError`** — MongoDB isn't running.
  Start the `mongod` service or fix `MONGO_URI` in `.env`.
- **Login redirects keep looping** — clear `localStorage` (`HA.auth.clear()`
  in DevTools) and the cookie for `127.0.0.1`.
- **Gemini banner says "key not configured"** — that's fine; the bot uses the
  knowledge-base fallback. Add `GEMINI_API_KEY` to `.env` and restart to
  enable AI mode.
- **Translation does nothing** — `deep-translator` calls Google Translate
  over the public web; some networks block it. The reply still arrives in
  English; translation just becomes a no-op.

---

## 📜 License

MIT — see source. Includes a strict medical disclaimer: HealthAware is a
public-health awareness tool only and does not provide medical diagnosis.
