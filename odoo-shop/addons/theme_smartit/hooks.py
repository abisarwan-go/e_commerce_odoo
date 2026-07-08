def _apply_theme(env):
    module = env["ir.module.module"].search([("name", "=", "theme_smartit")])
    website = env["website"].search([], limit=1)
    if module and website:
        if website.theme_id != module:
            website.theme_id = module
        module._theme_load(website)


def post_init_hook(env):
    _apply_theme(env)
