def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.hooks import _cleanup_crm_demo_data

    _cleanup_crm_demo_data(env)
