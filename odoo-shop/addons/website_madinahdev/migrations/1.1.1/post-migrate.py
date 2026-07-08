def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.hooks import _link_pages, _resync_theme_views
    from odoo.addons.theme_smartit.hooks import _apply_theme

    _apply_theme(env)
    _resync_theme_views(env)
    _link_pages(env)
