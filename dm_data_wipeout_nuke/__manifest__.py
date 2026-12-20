{
    "name": "Wipe & Anonymize Test DB",
    "version": "1.4.0",
    "images": ["static/description/cover.png"],
    "summary": "Wipe transactions on a neutralized test database, keep a small sample of products and contacts, anonymize personal data, then uninstall itself. Permanent",
    "category": "Administration",
    # Other apps are only used in server action code after an existence check: they must not be forced to install.
    "depends": ["base"],
    # The test database guard loads first: if it fails, the whole import is cancelled.
    "data": [
        "data/wipeout_guard.xml",
        "data/wipeout_status_model.xml",
        "security/ir.model.access.csv",
        "data/wipeout_status_data.xml",
        "data/wipeout_library.xml",
        "data/wipeout_steps.xml",
        "data/wipeout_actions.xml",
        "views/wipeout_views.xml",
    ],
    "installable": True,
    "author": "denyz427",
    "license": "OPL-1",
    "support": "denyz427support@gmail.com",
}
