# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

An Odoo 18 site for "MadinahDev", built as two custom addons on top of stock Odoo (running in Docker). It is **not** an e-commerce shop despite the repo name — `website_sale` (the Shop app) is explicitly uninstalled by the install hook (`_remove_shop_module`) in favor of a single-page marketing/services site with a CRM contact form.

Root-level `LEARNINGS.md` indexes dated notes (`learned-*.md`, in French) written while building this project. Read the relevant one before touching theme assets, demo-data cleanup, or the theme/website split — they document non-obvious Odoo behavior discovered the hard way:
- `learned-odoo-theme-assets.md` — why `theme_*` modules need `theme.ir.asset` XML records (not a manifest `assets` key) plus `module._theme_load(website)`.
- `learned-odoo-architecture-madinahdev.md` — why theme and business logic are split into two modules.
- `learned-odoo-demo-cleanup.md` — how/why Odoo demo data is purged post-install.

## Everything lives under `odoo-shop/`

All Odoo code, config, and Docker setup is nested in `odoo-shop/` (repo root only holds docs/gitignore). Run all commands from `odoo-shop/`.

## Common commands

Stack is Docker Compose (Postgres 15 + `odoo:18.0` image). Requires an `.env` file in `odoo-shop/` (gitignored) defining `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST_PORT`, `ODOO_HTTP_PORT`, `ODOO_DB_HOST`, `ODOO_DB_USER`, `ODOO_DB_PASSWORD`.

```bash
cd odoo-shop
docker compose up -d                 # start db + odoo
docker compose restart odoo          # reload after code/asset changes

# Upgrade one or more modules against the dev database (odoo_learn), then restart
docker compose exec odoo odoo -d odoo_learn -u website_madinahdev,theme_smartit --stop-after-init \
  --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons
docker compose restart odoo

# Odoo shell for one-off scripts (e.g. re-running demo cleanup by hand)
docker compose exec odoo odoo shell -d odoo_learn \
  --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons
```

There is no test suite, linter, or build step in this repo — verification is done by upgrading the module and checking the running site (e.g. `curl -s http://localhost:8069/` and inspecting the served asset bundle, or checking `ir.asset`/`website.theme_id` in the Odoo shell).

Addons are bind-mounted (`./addons:/mnt/extra-addons`), so editing files under `odoo-shop/addons/` is immediately visible in the container — an addon **upgrade** (`-u`) is still required for XML/data/manifest changes; a plain restart is enough for pure Python changes picked up via autoreload in some cases, but when in doubt upgrade.

## Architecture: theme vs. website split

Two addons, deliberately kept separate — don't put business logic in the theme or visuals in the website module:

```
odoo-shop/addons/
├── theme_smartit/          VISUAL ONLY — depends: ["website"]
│   ├── static/src/{scss,js,img}/
│   ├── views/*.xml          QWeb templates (header, footer, homepage, services, contact, contact_thanks)
│   └── hooks.py             post_init_hook -> _apply_theme(env): sets website.theme_id and calls module._theme_load(website)
│
└── website_madinahdev/     BUSINESS LOGIC — application: True, depends: ["theme_smartit", "crm", "website_crm"]
    ├── views/contact_form.xml   inherits website.contactus, retargets the form to crm.lead (data-model_name)
    ├── views/website_menu.xml   overrides website.menu_contactus to point at in-page anchor /#contact
    ├── views/pages.xml
    ├── demo_cleanup.py          _cleanup_all_demo_data(env) — removes Odoo's sample CRM/sales/partner/product/user data
    ├── hooks.py                 post_init_hook orchestrates: install CRM -> demo cleanup -> apply theme -> resync theme views -> cleanup legacy records -> link pages -> cleanup menus -> single-page nav setup -> remove website_sale -> set branding
    └── migrations/<version>/post-migrate.py   one folder per version bump, each running a targeted fixup against existing databases
```

Key invariants:
- The install/module version in each `__manifest__.py` must be bumped whenever you want a `migrations/<version>/post-migrate.py` script to run on existing databases (standard Odoo migration mechanics — the folder name is matched against the version being upgraded to).
- The site is single-page: `/services` and `/contactus` as standalone pages are actively deleted by `_setup_single_page_navigation`, replaced by in-page anchors (`/#services`, `/#contact`). Don't reintroduce standalone routes for these without updating that hook.
- `theme_*` modules do not load assets via the manifest `assets` key — they must go through `theme.ir.asset` records in a `data/*.xml` file, included in `__manifest__.py`'s `data` list, and the website's `theme_id` must be set + `_theme_load()` called (done by `theme_smartit/hooks.py::_apply_theme`).

## Known gotcha: `odoo-shop/.gitignore` ignores all `data/` directories

`odoo-shop/.gitignore` has a bare `data/` rule intended for Docker runtime volumes (`./data/db`, `./data/odoo`), but it also matches any `addons/*/data/` folder. Both manifests reference `data/ir_asset.xml` (`theme_smartit`) and `data/website_rewrite.xml` (`website_madinahdev`) as data files, yet **neither `data/` folder currently exists in this checkout** — they are either missing or were never committed because of this ignore rule. If you create or restore these files, scope the gitignore rule (e.g. `/data/`, `odoo-shop/data/`) instead of the bare `data/`, or they will silently fail to commit again.

## Demo data cleanup (`website_madinahdev/demo_cleanup.py`)

`_cleanup_all_demo_data(env)` runs on every install and on the `1.1.0` migration. It removes Odoo's stock sample data (sale orders, demo CRM leads/activities, demo products/delivery carriers, demo users, demo partners, site visitors, calendar events) while explicitly preserving `base.main_partner`, `base.partner_admin`, `base.partner_root`, `base.public_partner`, and any CRM lead created for real through the website contact form (no demo xmlid). Never touch the `_KEEP_PARTNER_XMLIDS` list without understanding what it protects. Deletion order matters for FK constraints (sale orders before carriers/products; accounting entries reset to draft before unlink; `calendar_filters` rows deleted before their partner).
