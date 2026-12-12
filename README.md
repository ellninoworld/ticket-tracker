# Help Desk Ticket Tracker

A full-stack web app where employees report IT problems and help desk agents resolve them. I built it because I work in help desk every day, so I know how ticketing works in practice.

## Features

- Register and log in (passwords are hashed, login uses JWT tokens)
- Two roles with different permissions:
  - **Requester**: creates tickets, sees only their own tickets, comments on them
  - **Agent**: sees all tickets, assigns tickets, changes status, and writes a resolution note
- Create tickets with a category (Hardware, Software, Network, Account, Other) and priority
- Search tickets and filter by status and priority
- Ticket page with details, assignee, comment thread and resolution note
- A ticket cannot be marked **Resolved** without a resolution note
- 24 automated tests for the API

## Screenshots

**Login**

![Login page](docs/screenshots/login.png)

**Ticket list (agent view)**

![Ticket list](docs/screenshots/ticket-list.png)

**Ticket detail with comments and resolution note**

![Ticket detail](docs/screenshots/ticket-detail.png)

**Agent actions**

![Agent panel](docs/screenshots/agent-panel.png)

## Tech stack

| Part | Tools |
|---|---|
| Front end | React, Vite, React Router |
| Back end | Python, FastAPI, SQLAlchemy |
| Database | SQLite for local development |
| Auth | JWT, bcrypt |
| Tests | pytest |

## Run it locally

You need Python 3.10 or higher and Node.js 20.19 or higher.

**1. Start the API**

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python -m app.seed
    uvicorn app.main:app --reload

The API runs at http://127.0.0.1:8000 and its interactive docs are at http://127.0.0.1:8000/docs.

`python -m app.seed` creates a test agent for local use only: `agent@example.com` / `ChangeMe123!`. Requesters create their own accounts on the register page.

**2. Start the front end** (in a second terminal)

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173.

## Run the tests

    cd backend
    source .venv/bin/activate
    pytest

The tests use a fresh in-memory database for every test, so they never touch real data. They cover login, permissions (who can see or change what), validation and the resolution-note rule.

## API overview

| Method | Path | What it does |
|---|---|---|
| POST | /auth/register | Create a requester account |
| POST | /auth/login | Log in and get a token |
| GET | /auth/me | Current user |
| GET | /tickets | List tickets (filters: status, priority, q) |
| POST | /tickets | Create a ticket |
| GET | /tickets/{id} | Ticket detail with comments |
| PATCH | /tickets/{id} | Update status, assignee or resolution note (agents only) |
| POST | /tickets/{id}/comments | Add a comment |

## Project structure

    backend/
      app/
        main.py          FastAPI app and CORS
        models.py        Database tables
        schemas.py       Request and response shapes
        security.py      Password hashing and tokens
        deps.py          Login and role checks
        routes/          auth and tickets endpoints
      tests/             pytest tests
    frontend/
      src/
        api.js           All calls to the API
        AuthContext.jsx  Who is logged in
        pages/           Login, ticket list, new ticket, ticket detail

## Design decisions

- **Permissions are checked on the server**, not only hidden in the interface. A requester who asks for someone else's ticket gets a 404, so they cannot tell whether it exists.
- **Everyone who registers is a requester.** Agents are created by an admin script, so nobody can make themselves an agent.
- **Tests first for the rules that matter**: permissions and the resolution-note rule have their own tests.

## Known limitations and next steps

- The login token is stored in the browser's localStorage. This is simple, but a cookie-based session would be safer against XSS.
- The test agent password in the seed script is for local development only.
- No rate limiting on login yet.
- Planned: PostgreSQL, deployment, status history for each ticket, overdue flag by priority, and a dashboard with ticket counts.

## Author

Marcos Castanheira Raimundo Júnior. Computer Science student and help desk technician in Maputo, Mozambique.
