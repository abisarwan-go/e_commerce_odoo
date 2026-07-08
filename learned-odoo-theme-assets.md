# Assets CSS/JS des thèmes Odoo 18

**Date** : 2026-07-08  
**Contexte** : Le site MadinahDev affichait le HTML custom (`smartit-hero`, etc.) mais sans style après le refactor.

## Problème

Les modules `theme_*` **n'utilisent pas** la clé `assets` du `__manifest__.py` comme un module classique.

Déclarer uniquement :

```python
"assets": {
    "web.assets_frontend": ["theme_smartit/static/src/scss/style.scss"],
}
```

… ne crée **aucun** `theme.ir.asset` ni `ir.asset` en base. Résultat : le bundle `web.assets_frontend.min.css` ne contient pas les classes `smartit-*`.

Symptômes :
- HTML avec classes custom présentes
- CSS bundle sans aucune règle du thème
- `website.theme_id` peut être `None`
- `ir.asset` count = 0 pour le thème

## Solution

1. Déclarer les assets en **XML** via le modèle `theme.ir.asset` :

```xml
<!-- addons/theme_smartit/data/ir_asset.xml -->
<record id="theme_smartit.style_scss" model="theme.ir.asset">
    <field name="key">theme_smartit.style_scss</field>
    <field name="name">MadinahDev Style SCSS</field>
    <field name="bundle">web.assets_frontend</field>
    <field name="path">theme_smartit/static/src/scss/style.scss</field>
</record>
```

2. Inclure le fichier dans `__manifest__.py` → `"data": ["data/ir_asset.xml", ...]`

3. Charger le thème sur le site :

```python
def _apply_theme(env):
    module = env["ir.module.module"].search([("name", "=", "theme_smartit")])
    website = env["website"].search([], limit=1)
    if module and website:
        if website.theme_id != module:
            website.theme_id = module
        module._theme_load(website)  # copie theme.ir.asset → ir.asset
```

4. Mettre à jour le module :

```bash
docker compose exec odoo odoo -d odoo_learn -u theme_smartit --stop-after-init \
  --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons
docker compose restart odoo
```

## À retenir

| Module classique | Module `theme_*` |
|------------------|-------------------|
| `assets` dans manifest → `ir.asset` | `theme.ir.asset` en XML |
| Chargement automatique | `_theme_load(website)` requis |
| — | `website.theme_id` doit pointer vers le module thème |

**Vérification rapide** :

```bash
curl -s http://localhost:8069/ | grep -oE '/web/assets/[^"]+web\.assets_frontend\.min\.css' | head -1
# puis grep smartit- dans ce fichier CSS
```

Ou en shell Odoo :

```python
env['ir.asset'].search([('key', 'like', 'theme_smartit%')])
env['website'].search([], limit=1).theme_id.name  # → theme_smartit
```

## Hooks Odoo 18

Les hooks utilisent `env` directement, plus `(cr, registry)` :

```python
def post_init_hook(env):
    _apply_theme(env)
```
