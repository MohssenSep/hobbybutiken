# Hobbybutiken

Svenskspråkig hobbybutik byggd med vanilla HTML/CSS/JavaScript, Python FastAPI och PostgreSQL. Projektet innehåller inga betalnings-, frakt-, lager- eller CD-funktioner. Allt test- och exempeldata är syntetiskt.

## Förutsättningar

- Docker Desktop eller Docker Engine med Compose
- För lokal testkörning utan Docker: Python 3.12

## Starta med Docker Compose

```powershell
docker compose up --build
```

Öppna <http://localhost:8080>.

Tjänsterna startar automatiskt:

- Webbfrontend: port 8080
- API: via `http://localhost:8080/api`
- PostgreSQL: intern Compose-tjänst `db`

Data sparas i den Docker-volym som heter `hobbyshop-db`.

### Lokal administrationsinloggning

Standardvärden i Compose är uttryckligen endast för lokal utveckling:

- E-post: `admin@example.com`
- Lösenord: `Admin123!`

Ändra `ADMIN_EMAIL`, `ADMIN_PASSWORD` och `JWT_SECRET` i `docker-compose.yml` eller genom att skapa en miljöfil före ett nytt bygge. Public admin registration is intentionally excluded.

## Registrering och beställning

Skapa ett kundkonto via formuläret i frontend. En kund ser endast sina egna beställningar. Administratören ser alla beställningar och kan administrera produkter.

## Kör tester lokalt

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python -m ruff check app tests
```

Tester använder en temporär SQLite-databas. De använder endast syntetiska användare och produkter.

## API

- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/me`
- `GET /api/products`
- `GET /api/admin/products` — admin
- `POST /api/products` — admin
- `PATCH /api/products/{id}` — admin
- `DELETE /api/products/{id}` — admin
- `POST /api/orders`
- `GET /api/orders`
- `GET /api/orders/{id}`

Skyddade endpoints kräver `Authorization: Bearer <token>`. Kundens användar-ID tas från JWT, inte från klientens orderdata.

## Rensa/återställ lokal data

```powershell
docker compose down -v
docker compose up --build
```
