# Multi Shop

An online shop built with Django. I wrote this project while following a training course, to practise building a real web application. It is a learning project and is **not ready for production**.

The interface and admin panel use the Persian locale.

## Features

- Custom user model with the phone number as the username
- Log in with phone or email and a password
- Phone sign-up with a one-time code that expires after 2 minutes (printed to the terminal in development)
- Product detail pages with colours, sizes and extra information
- Session-based shopping cart
- Orders and one discount code per order, visible only to their owner
- Saving delivery addresses
- Admin panel for users, products, orders and discount codes

## Tech stack

Python · Django 6.0 · SQLite · Bootstrap 4

## Getting started

### 1. Requirements

[Python](https://www.python.org/downloads/) 3.12 or 3.13, and [Git](https://git-scm.com/).

### 2. Download the project

```bash
git clone https://github.com/mostafaestaji85/multi-shop.git
cd multi-shop
```

### 3. Create and activate a virtual environment

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate
```

### 4. Install the dependencies

```bash
pip install -r requirements.txt
```

### 5. Prepare the database

```bash
python manage.py migrate           # create the tables
python manage.py seed_demo         # add 8 sample products (optional)
python manage.py createsuperuser   # create an admin account
```

`createsuperuser` asks for a phone number and a password.

### 6. Run the server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. Press `Ctrl+C` to stop the server.

## Pages

All addresses start with `http://127.0.0.1:8000`.

| Page | Address | Login required | What it does |
|---|---|:---:|---|
| Home | `/` | No | Shows the latest products |
| Product details | `/products/detail/<id>` | No | Choose size, colour and quantity |
| Shopping cart | `/cart/detail/` | No | View and remove items, start checkout |
| Order | `/cart/order/<id>` | Yes | Apply a discount code, choose an address |
| Add address | `/account/add/address/` | Yes | Save a delivery address |
| Password login | `/account/login/` | No | Log in with phone or email |
| Phone sign-up / login | `/account/otplogin/` | No | Request a one-time code |
| Enter code | `/account/checkotp/` | No | Opens after requesting a code |
| Admin panel | `/admin/` | Admin | Manage users, products, orders and codes |

## Try the shopping flow

1. Run `seed_demo`, then open the home page.
2. Sign up at `/account/otplogin/` with a number such as `09123456789`.
3. Copy the one-time code from the terminal and enter it.
4. Open a product, choose a size and colour, and add it to the cart.
5. In the cart, press **Proceed To Checkout**.
6. Enter the discount code `WELCOME10`.
7. Add an address, then press **Pay**. The address is saved; online payment is not implemented.

## Project structure

```
account/     Users, login, one-time codes and addresses
cart/        Cart, orders and discount codes
home/        Home page
product/     Products, colours and sizes
multi_shop/  Settings and URLs
templates/   Shared layout
static/      CSS, JavaScript and images
```

## Tests

```bash
python manage.py test
```

## Configuration

The defaults are for local development. Before deploying, set these environment variables: `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS`. A real deployment also needs a web server for static and media files.

## Known limitations

- Online payment is not implemented
- SMS sending is not connected, so one-time codes only appear in the terminal
- Password login attempts are not rate-limited

## Credits

- Built while following a Django training course
- Front-end template by [HTML Codex](https://htmlcodex.com)

## AI assistance

This README was written with the help of AI.

## Contact

**Mostafa Estaji**

- GitHub: [mostafaestaji85](https://github.com/mostafaestaji85)
- Email: [mostafa.estaji.85@gmail.com](mailto:mostafa.estaji.85@gmail.com)
- Telegram: [@MostafaEstaji](https://t.me/MostafaEstaji)
# multi-shop
# multi-shop
