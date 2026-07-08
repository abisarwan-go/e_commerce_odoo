# Architecture MadinahDev — thème vs site

**Date** : 2026-07-08  
**Contexte** : Séparation visuel / métier pour un site vitrine Odoo 18 propre et maintenable.

## Problème

Tout était mélangé dans `theme_smartit` : CRM, menus, redirects, branding, plus le visuel. Un thème Odoo ne doit pas porter la logique métier.

## Solution

Deux modules distincts :

```
addons/
├── theme_smartit/          → VISUEL
│   ├── SCSS, JS, logo, templates QWeb
│   ├── data/ir_asset.xml   → assets thème
│   └── depends: ["website"]
│
└── website_madinahdev/     → MÉTIER
    ├── CRM (formulaire → crm.lead)
    ├── Menus, pages (/services)
    ├── Redirect /shop → /services
    ├── Branding société
    └── depends: ["theme_smartit", "crm", "website_crm"]
```

**Module à installer dans Odoo Apps** : `MadinahDev Website` (`website_madinahdev`), pas seulement le thème.

## À retenir

- **Thème** = apparence uniquement (templates, assets, styles)
- **Website app** = configuration fonctionnelle (CRM, menus, pages, hooks)
- Le formulaire contact CRM vit dans `website_madinahdev/views/contact_form.xml` (priority 50)
- Les vues thème en base peuvent devenir **stale** après refactor → migration ou `_resync_theme_views` + `_theme_load`
- Odoo 18 : `post_init_hook(env)` et `uninstall_hook(env)`

## Commandes de déploiement

```bash
cd odoo-shop
docker compose exec odoo odoo -d odoo_learn -u website_madinahdev,theme_smartit --stop-after-init \
  --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons
docker compose restart odoo
```
