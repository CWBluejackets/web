# Web front-end and database interaction

## After modifying models

```
python manage.py makemigrations
python manage.py check
python manage.py migrate
```

## Put static files in the right place for nginx and give it access

```
python manage.py collectstatic
chmod a+rx /home/sa_li1af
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

- `python manage.py load_csv 150_kickapoo_0030.csv 150_kickapoo_0031.csv ...`

## Clearing the database

### Just emptying the database

`python3 manage.py clear_database`

(This will prompt `Are you sure?`.)

### Clearing the database and migrations out to start over completely

https://simpleisbetterthancomplex.com/tutorial/2016/07/26/how-to-reset-migrations.html "Scenario 1"
https://www.techiediaries.com/resetting-django-migrations/

Remove existing migrations files:
```
find . -path "*/migrations/*.py" -not -name "__init__.py"
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc"
find . -path "*/migrations/*.pyc"  -delete
```
Drop the relevant database and create it again.
```
sudo -i
sudo -u postgres psql
DROP DATABASE cwb;
CREATE DATABASE cwb WITH OWNER cwb;
```

Migrate again (in the shell using the venv:
```
source cwbweb/bin/activate
cd bluejackets-web
python manage.py makemigrations 
python manage.py check
python manage.py migrate
```

Checking results (in the postgres console)
```
sudo -i
sudo -u postgres psql
\l        # list databases
\c cwb    # connect to database
\dt       # list tables
```
