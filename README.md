# Web front-end and database interaction

## After modifying models

```
python manage.py makemigrations
python manage.py check
python manage.py migrate
```

## postgresql on server (done already)

```
sudo -i
sudo -u postgres psql
CREATE DATABASE cwb ;
CREATE USER cwb WITH ENCRYPTED PASSWORD '#####' ;
\q
```

## command for loading data

- `python manage.py load_csv -c CREDENTIALS_FILE 150_kickapoo.csv 151_karp.csv ...`

## Clearing database and migrations to start over

https://medium.com/@mustahibmajgaonkar/how-to-reset-django-migrations-6787b2a1e723 "Scenario 1"

Remove existing migrations files:
```
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc"  -delete
```
Drop the relevant database.

Migrate again:
```
python manage.py makemigrations 
python manage.py migrate
```
