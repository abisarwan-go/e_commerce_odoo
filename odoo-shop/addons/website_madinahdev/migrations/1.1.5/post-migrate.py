def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.hooks import _setup_single_page_navigation
    from odoo.addons.theme_smartit.hooks import _apply_theme

    _apply_theme(env)
    _setup_single_page_navigation(env)
