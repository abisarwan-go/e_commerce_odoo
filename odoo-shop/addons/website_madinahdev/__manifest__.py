{
    "name": "MadinahDev Website",
    "version": "1.1.6",
    "summary": "Configuration site vitrine MadinahDev — CRM, menus, pages",
    "category": "Website",
    "depends": [
        "theme_smartit",
        "crm",
        "website_crm",
    ],
    "data": [
        "data/website_rewrite.xml",
        "views/website_menu.xml",
        "views/pages.xml",
        "views/contact_form.xml",
    ],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
}
