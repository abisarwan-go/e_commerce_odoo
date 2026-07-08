def migrate(cr, version):
    from odoo import api, SUPERUSER_ID

    env = api.Environment(cr, SUPERUSER_ID, {})
    from odoo.addons.website_madinahdev.hooks import (
        _cleanup_legacy_records,
        _link_pages,
        _resync_theme_views,
    )

    _resync_theme_views(env)
    _cleanup_legacy_records(env)
    _link_pages(env)
