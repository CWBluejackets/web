# Notes about files on the server not in this repository

Main source of instructions: 
https://www.digitalocean.com/community/tutorials/how-to-set-up-django-with-postgres-nginx-and-gunicorn-on-ubuntu#step-3-creating-a-python-virtual-environment-for-your-project

## Files on `cwb.sheffield.ac.uk`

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

## TODO

- upload some test data
- fix the static content
