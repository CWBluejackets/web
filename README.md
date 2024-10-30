# Web front-end and database interaction

## Django

- https://docs.djangoproject.com/en/5.1/

### faceted search

- https://simonwillison.net/2017/Oct/5/django-postgresql-faceted-search/
- https://www.enterprisedb.com/postgres-tutorials/how-implement-faceted-search-django-and-postgresql

### after modifying models

```
python manage.py makemigrations
python manage.py check
python manage.py migrate
```

## postgresql on server

- see https://djangocentral.com/using-postgresql-with-django/

```
sudo -i
sudo -u postgres psql
CREATE DATABASE cwb ;
CREATE USER cwb WITH ENCRYPTED PASSWORD '#####' ;
\q
```

## command for loading data

- https://stackoverflow.com/questions/16853649/how-to-execute-a-python-script-from-the-django-shell
- https://docs.djangoproject.com/en/dev/howto/custom-management-commands/
- `python manage.py load_csv -c CREDENTIALS_FILE 150_kickapoo.csv 151_karp.csv ...`

<<<<<<< HEAD
## Server configuration
=======
<<<<<<< Updated upstream
=======
## Server configuration (WIP)
>>>>>>> main

- https://nginx.org/en/docs/beginners_guide.html
- https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu
- https://realpython.com/django-nginx-gunicorn/


<<<<<<< HEAD
=======
>>>>>>> Stashed changes
>>>>>>> main
