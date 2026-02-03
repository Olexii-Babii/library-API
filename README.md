# library-API

Api service for library management written on DRF

# Installing using GitHub and preparing
Execute these commands

```
git clone https://github.com/Olexii-Babii/library-API.git
cd library-API
python -m venv venv
source venv/bin/activate
pip install -r requrements.txt
echo "POSTGRES_PASSWORD=<your password>" > .env
echo "POSTGRES_USER=<your user>" >> .env
echo "POSTGRES_DB=<your db>" >> .env
echo "POSTGRES_HOST=<your host>" >> .env
echo "POSTGRES_PORT=<your port>" >> .env
echo "PGDATA=<your route>" >> .env

echo "SECRET_KEY=<your_key>" >> .env
echo "TELEGRAM_API_TOKEN=<your_bot_token>" >> .env
echo "CHAT_ID=<your_chat_id>" >> .env
echo "CELERY_BROKER_URL=<your_url>" >> .env
echo "CELERY_RESULT_BACKEND=<your url>" >> .env
```

# Run with docker
Docker should be installed
```
docker compose build
docker compose up
```

# Getting access

- create user via /api/user/register/
- get access token via /api/user/token/

# Features
- Implemented telegram notification for new created borrowing
- Implemented scheduled task with Celery
