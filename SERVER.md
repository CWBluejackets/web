# Notes about files on the server not in this repository

## TODO

- some CSS
- `favicon.ico`

## Files created and modified on `cwb.sheffield.ac.uk`

Main source of instructions: 
https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu#step-3-creating-a-python-virtual-environment-for-your-project

- python virtual environment:
    ```shell
    cd
    # create ~/cwbweb
    python3 -m venv cwbweb
    source cwbweb/bin/activate
    # into this repository
    cd bluejackets-web
    pip install -r requirements.txt
    ```
- `/etc/systemd/system/gunicorn.socket` created with sudoedit
- `/etc/systemd/system/gunicorn.service` created with sudoedit
- `/etc/nginx/sites-available/cwb` created with sudoedit and then
  ```shell
  cd /etc/nginx/sites-enabled
  sudo ln -s /etc/nginx/sites-available/cwb
  ```

## Database credentials file:

- Location: `/home/sa_li1af/.cwb_django.json`
- Set in `bluejackets-web/cwbweb/settings.py`
- Contents:
```json
  {
   "postgresql": {
    "USER": "cwb",
    "PASSWORD": "<PASSWORD>"
   }
  }
```

## Updating the website with changes in the repository (Django project)
```shell
# -A forwards ssh-agent to remote host
ssh -A cwb
cd bluejackets-web
git pull
# must restart gunicorn (wsgi server) to make updates show 
sudo service gunicon restart
sudo service nginx restart
```

## Updating changes to static files on the website
```shell
ssh -A cwb
cd bluejackets-web
git pull
source ../cwbweb/bin/activate
python manage.py collectstatic
```
and maybe restart gunicorn and nginx as above

