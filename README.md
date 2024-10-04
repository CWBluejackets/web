# web
Web front-end and database interaction

## notes

### Django and REST

- https://docs.djangoproject.com/en/5.1/
- https://www.django-rest-framework.org/tutorial/quickstart/
- https://blog.logrocket.com/django-rest-framework-create-api/

### faceted search

- https://simonwillison.net/2017/Oct/5/django-postgresql-faceted-search/
- https://www.enterprisedb.com/postgres-tutorials/how-implement-faceted-search-django-and-postgresql

### after modifying models

```
python manage.py makemigrations
python manage.py check
python manage.py migrate
```

## TOOD

- run on server `python manage.py createsuperuser`
- change from sqlite to PostgreSQL 

### postgresql on server

- see https://djangocentral.com/using-postgresql-with-django/

```
sudo -i
sudo -u postgres psql
CREATE DATABASE cwb ;
CREATE USER cwb WITH ENCRYPTED PASSWORD '#####' ;
\q
```