# Nettoyage données demo Odoo

**Date** : 2026-07-08  
**Contexte** : La base `odoo_learn` contenait des données d'exemple Odoo (CRM, ventes, contacts, produits…) qui polluaient le back-office.

## Problème

Odoo installe souvent des **données de démo** même en dev :
- 40 pistes CRM (« Modern Open Space », « Quote for 12 Tables »…)
- 20 commandes de vente, 36 produits
- 34 contacts fictifs (Acme, Gemini Furniture…)
- Utilisateurs demo (Marc Demo, Joel Willis)
- Événements calendrier, visiteurs site

## Solution

Module `website_madinahdev/demo_cleanup.py` avec `_cleanup_all_demo_data(env)` :

1. Commandes de vente → annulation + suppression
2. Écritures comptables demo → brouillon + suppression
3. Pistes CRM demo
4. Produits demo (+ combos, transporteurs)
5. Utilisateurs demo → archivage + suppression
6. Contacts demo (Wood Corner, etc.)
7. Visiteurs site + événements calendrier

**Conservé** :
- Société MadinahDev
- Admin (Mitchell Admin)
- OdooBot + templates système
- Pistes CRM créées via le formulaire site (sans xmlid demo)

## Automatisation

- `post_init_hook` → nettoyage à chaque install
- Migration `1.1.0` → nettoyage sur bases existantes

## Relancer manuellement

```bash
docker compose exec odoo odoo shell -d odoo_learn \
  --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons <<'PY'
from odoo.addons.website_madinahdev.demo_cleanup import _cleanup_all_demo_data
_cleanup_all_demo_data(env)
env.cr.commit()
PY
```

## À retenir

- Ne jamais supprimer `base.main_partner`, `base.partner_admin`, `base.partner_root`
- Les écritures comptabilisées doivent repasser en brouillon avant suppression
- Supprimer les commandes **avant** les transporteurs/produits (contraintes FK)
- Supprimer `calendar_filters` avant les contacts liés
