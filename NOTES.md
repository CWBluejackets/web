# Notes

## Django documentation

- https://docs.djangoproject.com/en/5.1/

### faceted search

- https://simonwillison.net/2017/Oct/5/django-postgresql-faceted-search/
- https://www.enterprisedb.com/postgres-tutorials/how-implement-faceted-search-django-and-postgresql

### with postgresql

- https://djangocentral.com/using-postgresql-with-django/

### custom `manage.py` commands

- https://stackoverflow.com/questions/16853649/how-to-execute-a-python-script-from-the-django-shell
- https://docs.djangoproject.com/en/dev/howto/custom-management-commands/

## Server configuration

- https://nginx.org/en/docs/beginners_guide.html
- https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu
- https://realpython.com/django-nginx-gunicorn/

### SSL if applicable

- https://nginx.org/en/docs/http/configuring_https_servers.html

## phase 1 workflow IDs

- 21955 Names
- 21969 Ratings
- 21986 Where Born
- 21987 Occupation
- 22014 Age
- 22015 Where Enlisted
- 22016 Date of Enlistment
- 22031 Ship's Number
- 22038 Term of Enlistment
- 22044 Eyes, Hair & Complexion
- 22045 Height

## postgresql

- List databases:
  `sudo -u postgres psql --list`

## favicon generation

https://askubuntu.com/questions/867567/convert-jpg-or-png-to-ico-using-terminal-and-back

`convert cwb-hat.jpg -define icon:auto-resize=256,64,48,32,16 favicon.ico`
