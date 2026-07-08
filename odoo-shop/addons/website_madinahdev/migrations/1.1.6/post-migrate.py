def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.hooks import _setup_single_page_navigation

    _setup_single_page_navigation(env)
