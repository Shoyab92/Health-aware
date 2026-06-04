# HealthAware REST API

All API responses share the same envelope:

```json
{ "success": true, "message": "OK", "data": { ... } }
```

Errors look like:

```json
{ "success": false, "message": "Validation failed", "errors": { "email": "Invalid" } }
```

| Status | Meaning                                         |
| ------ | ----------------------------------------------- |
| 200    | OK                                              |
| 201    | Created                                         |
| 400    | Bad request                                     |
| 401    | Not authenticated (token missing / expired)     |
| 403    | Authenticated, but admin role required          |
| 404    | Resource not found                              |
| 409    | Conflict (e.g. duplicate email)                 |
| 422    | Validation failed (see `errors`)                |
| 500    | Server error                                    |

## Auth

The API accepts either:

- `Authorization: Bearer <jwt>` header, **or**
- A Flask session cookie (set by `/api/auth/login` and `/signup`)

`POST /api/auth/signup` and `POST /api/auth/login` set both, so a browser
that just calls the API gets a working cookie session for free.

---

### `POST /api/auth/signup`

Public.

```json
{ "name": "Ada", "email": "ada@example.com", "password": "hunter2" }
```

Response (201):

```json
{
  "success": true,
  "message": "Account created",
  "data": {
    "user": { "id": "...", "name": "Ada", "email": "ada@example.com", "role": "user" },
    "token": "eyJhbGc..."
  }
}
```

### `POST /api/auth/login`

```json
{ "email": "ada@example.com", "password": "hunter2" }
```

Response (200): same shape as signup. `401` if credentials are wrong.

### `POST /api/auth/logout`

Clears the server session (the JWT itself is stateless — clear it client-side).

### `GET /api/auth/me`

Auth: user. Returns `{ "user": { id, name, email, role } }`.

---

## Chat

### `POST /api/chat/ask`

Auth: user. Non-streaming JSON.

```json
{ "message": "I have fever and chills", "language": "en", "mode": "ai" }
```

- `language`: `en` | `hi` | `kn` (default `en`)
- `mode`: `ai` (Gemini, falls back to KB if not configured) | `rule` (KB only)

Response (200):

```json
{
  "success": true,
  "data": {
    "id": "65b...",
    "user_msg": "I have fever and chills",
    "bot_msg": "🔍 Possible Condition...",
    "language": "en",
    "mode": "ai",
    "created_at": "2026-05-08T08:34:11.512345+00:00",
    "ai_enabled": true
  }
}
```

### `POST /api/chat/stream`

Auth: user. Same body as `/ask`. Returns `text/event-stream`.

Events:

```
event: chunk
data: " 🔍 **Possible"

event: chunk
data: " Condition:** Viral fever..."

event: translated         # only if language ≠ en
data: "<full translated text>"

event: done
data: { "id": "65b...", "reply": "<final stored reply>" }
```

On any failure during streaming the server emits a single `event: error` with
a string `data` payload, and the partial chunks already sent stay rendered.

### `GET /api/chat/history`

Auth: user.

```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "...",
        "user_id": "...",
        "user_msg": "...",
        "bot_msg": "...",
        "language": "en",
        "mode": "ai",
        "created_at": "2026-05-08T08:34:11+00:00"
      }
    ],
    "ai_enabled": true
  }
}
```

### `DELETE /api/chat/history`

Auth: user. Deletes all chats for the current user.

### `DELETE /api/chat/<id>`

Auth: user. Deletes one chat the user owns. `404` if it isn't theirs.

### `GET /api/chat/status`

Public. `{ "ai_enabled": bool }` — whether the server has a Gemini key.

---

## Diseases

### `GET /api/diseases/`

Public. Returns `{ items: [...] }`.

### `GET /api/diseases/<id>`

Public. Returns the disease, or `404`.

### `POST /api/diseases/`

Auth: admin.

```json
{
  "name": "Dengue",
  "symptoms": "fever,joint pain,rash",
  "meaning": "Mosquito-borne viral infection.",
  "tips": "Drink fluids|Avoid self-medication|Consult doctor",
  "risk": "High"
}
```

### `PUT /api/diseases/<id>`

Auth: admin. Same body as `POST`.

### `DELETE /api/diseases/<id>`

Auth: admin.

---

## Contact

### `POST /api/contact/`

Public. Submit a contact message.

```json
{ "name": "Bob", "email": "bob@x.com", "message": "Loved the bot!" }
```

### `GET /api/contact/`

Auth: admin. Returns `{ items: [...] }`.

### `DELETE /api/contact/<id>`

Auth: admin.

---

## Admin overview

### `GET /api/admin/stats`

Auth: admin.

```json
{ "users": 12, "diseases": 9, "chats": 41, "contacts": 3 }
```

### `GET /api/admin/users`

Auth: admin. Returns users without their password hashes.

### `GET /api/admin/chats`

Auth: admin. Returns the 50 most recent chat records across all users.

---

## Validation rules (summary)

- `email` must parse as a valid address (RFC-style)
- `password` 4–128 characters
- `name` 2–80 characters
- `risk` is one of `Low`, `Medium`, `High`
- `chat.message` ≤ 2000 characters
- `contact.message` 5–4000 characters

A failure returns `422` with an `errors` map keyed by field name.
