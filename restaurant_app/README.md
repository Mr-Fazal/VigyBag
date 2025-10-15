## Restaurant Web App (Flask + SQLite)

A simple restaurant website built with Python Flask, featuring account sign up/login, menu browsing by category, cart, checkout, and order history. Data is stored in SQLite by default.

### Features
- Authentication: register, login, logout (hashed passwords)
- Menu: categories, descriptions, prices, images (optional)
- Cart: add, update quantity, remove
- Checkout: creates an order and clears the cart
- Orders: view past orders with items and totals
- Account: see your name and email
- UI: Bootstrap 5 layout and responsive components

### Tech Stack
- Flask, Jinja2, Flask-Login, SQLAlchemy
- SQLite (default) or any SQL database via `DATABASE_URL`

### Project Structure
```
restaurant_app/
├── run.py                  # Start the dev server
├── wsgi.py                 # WSGI entry (prod hosting)
├── requirements.txt
├── .vscode/launch.json     # VS Code run configs
├── restaurant/
│   ├── __init__.py         # App factory, DB init, blueprints
│   ├── models.py           # SQLAlchemy models
│   ├── auth.py             # Register/Login/Logout
│   ├── main.py             # Menu, Cart, Checkout, Orders, Account
│   ├── seed.py             # Seed menu items
│   ├── templates/
│   │   ├── base.html
│   │   ├── menu.html
│   │   ├── cart.html
│   │   ├── orders.html
│   │   ├── account.html
│   │   └── auth/
│   │       ├── login.html
│   │       └── register.html
│   └── static/
│       └── css/styles.css
└── .gitignore
```

### Run locally in VS Code (simple steps)
1) Install Python 3.10 or newer.

2) Open VS Code and install the "Python" extension by Microsoft.

3) Open this folder: File → Open Folder… → select `restaurant_app`.

4) Create and select a virtual environment:
- Windows (powershell):
  ```powershell
  py -m venv .venv
  .venv\Scripts\Activate.ps1
  ```
- macOS/Linux:
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

5) Install dependencies:
```bash
pip install -r requirements.txt
```

6) Seed the database with sample menu items:
- VS Code: Run and Debug → select "Seed Database" → Run
- Or Terminal:
```bash
python -m restaurant.seed
```

7) Start the app:
- VS Code: Run and Debug → select "Run Restaurant App" → Run
- Or Terminal:
```bash
python run.py
```

8) Open `http://localhost:5000` in your browser.

### Default configuration
- Secret key: uses `SECRET_KEY` env var if set, otherwise a dev default.
- Database URL: `DATABASE_URL` env var if set, otherwise `sqlite:///restaurant.db` in the project root.

To use PostgreSQL/MySQL instead of SQLite, set `DATABASE_URL` before running, for example:
```bash
export DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/restaurant
export SECRET_KEY=some-long-random-string
python run.py
```
(Use `set` on Windows cmd or `$env:VAR="value"` in PowerShell.)

### Common tasks
- Reset database: delete `restaurant.db`, then re-run the seed step.
- Add menu items: edit `restaurant/seed.py` or create through admin flow you add later.

### Notes
- This is a demo app; for production, run behind a real server (e.g., `gunicorn wsgi:app`) and use a managed SQL database.
