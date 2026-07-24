# SauceDemo E2E Tests (Playwright + Python + pytest)

![Tests](https://github.com/pranav2258/saucedemo-tests/actions/workflows/tests.yml/badge.svg)

Automated UI test suite for [saucedemo.com](https://www.saucedemo.com), a
public QA practice site, covering the core e-commerce flow: **login → add
to cart → checkout → confirm order**. Built to demonstrate end-to-end test
automation with Playwright and pytest, including negative-path testing and
automatic screenshot capture on failure. Tests run automatically on every
push via GitHub Actions (see badge above).

## Setup (~2 minutes)

```bash
pip install -r requirements.txt
playwright install          # downloads browser binaries (chromium/firefox/webkit)
```

## Run all tests

```bash
pytest
```

Run headed (watch the browser):
```bash
pytest --headed
```

Run a single test:
```bash
pytest tests/test_saucedemo.py::test_happy_path_login_add_to_cart_checkout
```

Run in a specific browser:
```bash
pytest --browser firefox
pytest --browser webkit
```

## What's included

| Test | Type | What it checks |
|---|---|---|
| `test_happy_path_login_add_to_cart_checkout` | Happy path | Full flow: login → add item → cart → checkout form → finish → order confirmed |
| `test_login_with_wrong_password_shows_error` | Negative | Wrong password is rejected with the correct error message, user stays on login page |
| `test_checkout_with_empty_cart` | Negative / edge case | Documents saucedemo's actual (lax) behavior when checking out with 0 items — flip the assertion if the site later adds validation |

## Screenshots on failure

Handled automatically via `pytest-playwright`'s built-in
`--screenshot=only-on-failure` flag (set in `pytest.ini`). Failure
screenshots are written to `screenshots/`.

## Project structure

```
saucedemo-tests/
├── requirements.txt
├── pytest.ini
├── conftest.py            # shared fixtures (login_page, logged_in_page)
├── tests/
│   └── test_saucedemo.py  # the 3 tests
└── screenshots/           # created automatically on failures
```

## Test accounts used

saucedemo.com's standard test credentials:
- `standard_user` / `secret_sauce` — valid login (used for happy path & empty-cart test)
- Wrong password test uses an intentionally invalid password

Other accounts you could add tests for later: `locked_out_user`,
`problem_user`, `performance_glitch_user` (all use password `secret_sauce`).
