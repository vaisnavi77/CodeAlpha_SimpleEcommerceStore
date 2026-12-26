# Pop Market - Django e-commerce starter

Features: product listing (search, category filter, sorting), product details,
session-based shopping cart, checkout and order processing (stock is reduced
inside a database transaction), user registration/login/logout, order history,
and Django admin for managing products and orders.

## 1. Install (run in a terminal)

Check you have Python 3.10+:

    python --version        # on some systems: python3 --version

Create a virtual environment and install Django:

    cd popmarket
    python -m venv venv

    # activate it
    venv\Scripts\activate           # Windows
    source venv/bin/activate        # macOS / Linux

    pip install -r requirements.txt

## 2. Create the database

SQLite is the default. Nothing to install: Django creates `db.sqlite3` for you.

    python manage.py makemigrations store
    python manage.py migrate
    python manage.py seed               # adds 16 sample products
    python manage.py createsuperuser    # admin login for /admin/

## 3. Run

    python manage.py runserver

Open http://127.0.0.1:8000/ (store) and http://127.0.0.1:8000/admin/ (admin).

## Using PostgreSQL or MySQL instead

Open `config/settings.py`, comment out the SQLite block and uncomment one of the others.

PostgreSQL:

    pip install psycopg2-binary
    # in psql:  CREATE DATABASE popmarket;

MySQL:

    pip install mysqlclient
    # in mysql: CREATE DATABASE popmarket CHARACTER SET utf8mb4;

Update USER / PASSWORD / HOST / PORT, then run `python manage.py migrate` and
`python manage.py seed` again.

## Project layout

    config/        settings, root urls
    store/         models, views, cart, forms, admin, seed command
    templates/     base.html + store pages + login/register
    static/        css/style.css, js/main.js

## Adding products

Use the admin (/admin/ > Products). Paste an image URL in "Image url" for a real
photo; leave it empty to show the emoji on a coloured background.
