# Evently API

A Flask-based REST API for managing events and RSVPs with different access levels. This API is designed to teach web security best practices through incremental improvements.

## Features

- **Public Events**: Anyone can RSVP without authentication
- **Protected Events**: Requires user authentication to RSVP
- **Admin Events**: Requires admin role to RSVP

## Tech Stack

- Flask 3.0.0
- Flask-SQLAlchemy (SQLite database)
- Flask-CORS
- Flask-JWT-Extended (JWT authentication)

## Setup

1. Create and activate a virtual environment:

   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   **Linux/Mac:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## Swagger UI Documentation

The API includes interactive Swagger UI documentation. After starting the server:

1. Open your browser and navigate to: `http://localhost:5000/apidocs`

2. You'll see an interactive API documentation interface where you can:
   - Browse all available endpoints
   - See request/response schemas
   - Test endpoints directly from the browser
   - Authenticate using the "Authorize" button (enter your JWT token)

3. To use the "Authorize" button:
   - First, login via `/api/auth/login` to get your JWT token
   - Click the "Authorize" button at the top of the Swagger UI
   - Enter: `Bearer <your_jwt_token>` (replace `<your_jwt_token>` with your actual token)
   - Now you can test protected endpoints directly from Swagger UI

**Alternative**: You can also view the OpenAPI specification directly at `http://localhost:5000/apispec_1.json`

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register a new user
  ```json
  {
    "username": "user123",
    "password": "password123"
  }
  ```

- `POST /api/auth/login` - Login and get JWT token
  ```json
  {
    "username": "user123",
    "password": "password123"
  }
  ```

### Events

- `GET /api/events` - Get all events
- `GET /api/events/<id>` - Get a specific event
- `POST /api/events` - Create a new event (requires authentication)
  ```json
  {
    "title": "Python Meetup",
    "description": "Monthly Python developer meetup",
    "date": "2026-01-15T18:00:00",
    "location": "Tech Hub, Room 101",
    "capacity": 50,
    "is_public": true,
    "requires_admin": false
  }
  ```

### RSVPs

- `POST /api/rsvps/event/<event_id>` - RSVP to an event
  ```json
  {
    "attending": true
  }
  ```

- `GET /api/rsvps/event/<event_id>` - Get all RSVPs for an event

## Authentication

For protected endpoints, include the JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## Security Notes

This is a basic implementation designed for educational purposes. The following security considerations are intentionally simplified and can be improved in subsequent lessons:

- Password storage (currently using werkzeug, but can be improved)
- JWT token handling
- Input validation
- SQL injection prevention (SQLAlchemy helps, but can be improved)
- Rate limiting
- CORS configuration
- Error handling and information disclosure

## Database

The application uses SQLite by default. The database file (`events.db`) will be created automatically on first run.

**Note**: The first user registered automatically becomes an admin for demo purposes.


## Running the tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

`tests/test_models.py` holds unit tests (no HTTP, no database). `tests/test_api.py` holds integration tests that call a
running Events API over HTTP, by default at `http://localhost:5000`; set `EVENTS_API_BASE_URL` to test another address.

## Running in Docker

```bash
docker build -t events-api .
docker run -d --name events-api -p 5000:5000 -e JWT_SECRET_KEY=<secret> -e SECRET_KEY=<secret> events-api
curl http://localhost:5000/api/health
pytest -v            # the integration tests now talk to the container
docker rm -f events-api
```

The image runs the app with gunicorn on port 5000 as an unprivileged user. On macOS port 5000 is taken by the AirPlay
Receiver; map another host port instead (`-p 5050:5000`) and run the tests with `EVENTS_API_BASE_URL=http://localhost:5050`.

## Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request to `main`: it builds the Docker image, starts the
container on port 5000, waits for `/api/health`, installs `requirements-dev.txt`, runs `pytest -v` against the container
and always removes the container at the end, also when a step failed.

## Continuous deployment

The live API runs at **https://events-api.85.215.155.117.sslip.io** (for example
[`/api/health`](https://events-api.85.215.155.117.sslip.io/api/health) and
[`/apidocs`](https://events-api.85.215.155.117.sslip.io/apidocs)). It is a Coolify application on a Linux server that runs
the Docker Hub image [`dschemann/events-api`](https://hub.docker.com/r/dschemann/events-api) behind a Traefik proxy with a
Let's Encrypt certificate; the SQLite database lives on a persistent volume mounted at `/app/instance`.

After the `test` job is green on a push to `main`, the `deploy` job (GitHub environment `production`):

1. logs in to Docker Hub and pushes the image as `:latest` and `:<commit sha>`; the commit is baked into the image
   (`GIT_SHA` build argument) and reported by `/api/health` as `version`,
2. calls the deploy hook: an SSH key that can run exactly one command on the server (`restrict,command=` in
   `authorized_keys`), which pulls `:latest` and recreates the container,
3. smoke tests the deployment: it polls `/api/health` until it answers `healthy` with the new commit as `version` and
   fails the job if that does not happen within 5 minutes.

Secrets in the `production` environment: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`, `DEPLOY_HOOK_KEY`,
`DEPLOY_HOOK_KNOWN_HOSTS`, `DEPLOY_HOOK_HOST` and `DEPLOY_BASE_URL`.
