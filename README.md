# inventory-crud
Django + DRF inventory management system, built to practice OOP and REST API design.

## Setup

Requires Python 3, Docker, and Docker Desktop running.

1. Clone the repo and enter the directory
   ```bash
   git clone <repo-url>
   cd inventory-crud
   ```

2. Create a virtualenv and install dependencies
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy the env file and adjust values if needed
   ```bash
   cp .env.example .env
   ```

4. Start Postgres
   ```bash
   docker compose up -d
   ```

5. Run migrations and create an admin user
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Start the dev server
   ```bash
   python manage.py runserver
   ```

Visit `http://localhost:8000/admin/` to confirm everything is working.

### Stopping

```bash
docker compose down        # stop Postgres
deactivate                 # exit the virtualenv
```
