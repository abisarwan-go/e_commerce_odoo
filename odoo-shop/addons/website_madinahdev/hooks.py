from .demo_cleanup import _cleanup_all_demo_data, _cleanup_crm_demo_data


def _apply_theme_visual(env):
    from odoo.addons.theme_smartit.hooks import _apply_theme

    _apply_theme(env)


def _install_crm(env):
    for module_name in ("crm", "website_crm"):
        module = env["ir.module.module"].search(
            [("name", "=", module_name), ("state", "!=", "installed")]
        )
        if module:
            module.button_immediate_install()


def _link_pages(env):
    env["website.page"].search([("url", "=", "/services")]).unlink()

    thanks_view = env["ir.ui.view"].search(
        [("key", "=", "theme_smartit.madinahdev_contact_thanks")], limit=1
    )
    thanks_page = env.ref("website.contactus_thanks", raise_if_not_found=False)
    if thanks_page and thanks_view:
        thanks_page.write({
            "name": "Thanks (Contact us)",
            "view_id": thanks_view.id,
        })


def _cleanup_menus(env):
    env["website.menu"].search([("url", "in", ["/shop", "/shop/cart"])]).unlink()


def _setup_single_page_navigation(env):
    env["website.page"].search([
        ("url", "in", ["/legacy-services", "/services", "/contactus"]),
    ]).unlink()

    menus = env["website.menu"].search([
        "|",
        ("name", "in", ["Services", "Contact", "Contactez-nous"]),
        ("url", "in", ["/legacy-services", "/services", "/contactus"]),
    ])
    for menu in menus:
        normalized_name = (menu.name or "").strip().lower()
        if normalized_name == "services" or menu.url in ("/legacy-services", "/services"):
            menu.url = "/#services"
            menu.page_id = False
        elif normalized_name in ("contact", "contactez-nous") or menu.url == "/contactus":
            menu.url = "/#contact"
            menu.page_id = False


def _remove_shop_module(env):
    shop = env["ir.module.module"].search(
        [("name", "=", "website_sale"), ("state", "=", "installed")]
    )
    if shop:
        shop.button_immediate_uninstall()


def _setup_branding(env):
    env.company.write({
        "name": "MadinahDev",
        "phone": False,
        "email": "abisarwansec@gmail.com",
    })
    website = env["website"].search([], limit=1)
    if website:
        website.name = "MadinahDev"


def _cleanup_legacy_records(env):
    for xmlid in (
        "theme_smartit.page_services",
        "theme_smartit.menu_services",
        "theme_smartit.redirect_shop_to_services",
    ):
        record = env.ref(xmlid, raise_if_not_found=False)
        if record:
            record.unlink()


def _resync_theme_views(env):
    """Force website theme views to match templates after theme refactor."""
    website = env["website"].search([], limit=1)
    if not website:
        return
    for template in env["theme.ir.ui.view"].search([("key", "like", "theme_smartit.%")]):
        rec_data = template._convert_to_base_model(website)
        if not rec_data or "arch" not in rec_data:
            continue
        for copy in template.copy_ids.filtered(lambda v: v.website_id == website):
            copy.with_context(no_save_prev=True).write({
                "arch": rec_data["arch"],
                "arch_updated": False,
            })


def post_init_hook(env):
    _install_crm(env)
    _cleanup_all_demo_data(env)
    _apply_theme_visual(env)
    _resync_theme_views(env)
    _cleanup_legacy_records(env)
    _link_pages(env)
    _cleanup_menus(env)
    _setup_single_page_navigation(env)
    _remove_shop_module(env)
    _setup_branding(env)


def uninstall_hook(env):
    rewrite = env.ref(
        "website_madinahdev.redirect_shop_to_services",
        raise_if_not_found=False,
    )
    if rewrite:
        rewrite.unlink()
