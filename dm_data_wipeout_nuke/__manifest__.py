{
    "name": "Wipe & Anonymize Test DB",
    "version": "1.2.1",
    "images": ["static/description/cover.png"],
    "summary": "TEST databases only: deletes transactions, keeps a small sample of products and contacts, anonymizes personal data, then uninstalls itself",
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
