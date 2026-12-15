FROM python:3.12

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt --no-cache-dir

COPY . .

CMD python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn foodgram_backend.wsgi:application --bind 0.0.0.0:8000