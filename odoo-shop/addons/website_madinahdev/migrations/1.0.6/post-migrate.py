def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.demo_cleanup import _cleanup_all_demo_data

    _cleanup_all_demo_data(env)
