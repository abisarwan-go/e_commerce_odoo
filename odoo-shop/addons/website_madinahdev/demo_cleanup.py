_KEEP_PARTNER_XMLIDS = (
    "base.main_partner",
    "base.partner_admin",
    "base.partner_root",
    "base.public_partner",
    "base.default_user_res_partner",
    "base.template_portal_user_id_res_partner",
)


def _unlink_demo_by_xmlid(env, module, model):
    imd = env["ir.model.data"].sudo()
    demo = imd.search([("module", "=", module), ("model", "=", model)])
    if not demo:
        return 0
    records = env[model].browse(demo.mapped("res_id")).exists()
    count = len(records)
    if not records:
        demo.unlink()
        return 0
    if model == "account.move":
        records.filtered(lambda move: move.state != "draft").button_draft()
    records.unlink()
    demo.unlink()
    return count


def _cleanup_sale_orders(env):
    if "sale.order" not in env:
        return 0
    orders = env["sale.order"].search([])
    if not orders:
        return 0
    orders.with_context(disable_cancel_warning=True).action_cancel()
    count = len(orders)
    orders.unlink()
    env["ir.model.data"].sudo().search([("model", "=", "sale.order")]).unlink()
    return count


def _cleanup_delivery_carriers(env):
    if "delivery.carrier" not in env:
        return 0
    env.cr.execute("DELETE FROM delivery_price_rule")
    env.cr.execute("DELETE FROM delivery_carrier_country_rel")
    env.cr.execute("DELETE FROM delivery_carrier_state_rel")
    env.cr.execute("DELETE FROM delivery_zip_prefix_rel")
    count = env.cr.rowcount if False else env["delivery.carrier"].search_count([])
    env.cr.execute("DELETE FROM delivery_carrier")
    env["ir.model.data"].sudo().search([
        ("model", "in", ["delivery.carrier", "delivery.price.rule"]),
    ]).unlink()
    if "product.template" in env:
        delivery_products = env["product.template"].search([
            ("default_code", "like", "Delivery_%"),
        ])
        delivery_products.unlink()
    return count


def _cleanup_demo_products(env):
    _cleanup_delivery_carriers(env)
    if "product.combo.item" in env:
        env["product.combo.item"].search([]).unlink()
    if "product.combo" in env:
        env["product.combo"].search([]).unlink()
    removed = 0
    for module in ("product", "sale"):
        removed += _unlink_demo_by_xmlid(env, module, "product.template")
    return removed


def _cleanup_demo_users(env):
    imd = env["ir.model.data"].sudo()
    demo_users = imd.search([
        ("module", "=", "base"),
        ("model", "=", "res.users"),
        ("name", "in", ["user_demo", "demo_user0"]),
    ])
    users = env["res.users"].browse(demo_users.mapped("res_id")).exists()
    if users:
        users.action_archive()
        users.unlink()
    demo_users.unlink()
    return len(users)


def _cleanup_demo_partners(env):
    imd = env["ir.model.data"].sudo()
    keep_names = {xmlid.split(".", 1)[1] for xmlid in _KEEP_PARTNER_XMLIDS}
    demo = imd.search([
        ("module", "=", "base"),
        ("model", "=", "res.partner"),
        ("name", "not in", list(keep_names)),
    ]).filtered(lambda row: row.name.startswith((
        "partner_demo",
        "res_partner_",
    )))
    if not demo:
        return 0
    partners = env["res.partner"].browse(demo.mapped("res_id")).exists()
    if partners:
        env.cr.execute(
            "DELETE FROM calendar_filters WHERE partner_id = ANY(%s)",
            [partners.ids],
        )
    removed = 0
    for partner in partners:
        try:
            with env.cr.savepoint():
                partner.unlink()
            removed += 1
        except Exception:
            with env.cr.savepoint():
                partner.active = False
    demo.unlink()
    return removed


def _cleanup_all_demo_data(env):
    """Remove Odoo sample/demo business data; keep MadinahDev config and real CRM leads."""
    removed = {}

    removed["sale.order"] = _cleanup_sale_orders(env)
    removed["sale.mail.activity"] = _unlink_demo_by_xmlid(env, "sale", "mail.activity")
    removed["account.payment"] = _unlink_demo_by_xmlid(env, "account", "account.payment")
    removed["account.bank.statement.line"] = _unlink_demo_by_xmlid(
        env, "account", "account.bank.statement.line",
    )
    removed["account.move"] = _unlink_demo_by_xmlid(env, "account", "account.move")
    removed["crm.mail.activity"] = _unlink_demo_by_xmlid(env, "crm", "mail.activity")
    removed["crm.lead"] = _unlink_demo_by_xmlid(env, "crm", "crm.lead")
    removed["product.demo_templates"] = _cleanup_demo_products(env)
    removed["base.res.users"] = _cleanup_demo_users(env)
    removed["base.res.partner"] = _cleanup_demo_partners(env)

    visitors = env["website.visitor"].search([])
    removed["website.visitor"] = len(visitors)
    visitors.unlink()

    if "calendar.event" in env:
        events = env["calendar.event"].search([])
        removed["calendar.event"] = len(events)
        events.unlink()

    return removed


def _cleanup_crm_demo_data(env):
    """Backward-compatible alias used by older migrations."""
    _unlink_demo_by_xmlid(env, "crm", "mail.activity")
    _unlink_demo_by_xmlid(env, "crm", "crm.lead")
