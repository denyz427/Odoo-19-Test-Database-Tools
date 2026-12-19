{
    "name": "Reset Password on Test DB",
    "version": "1.1.2",
    "images": ["static/description/cover.png"],
    "summary": "Test database password reset: give all other users one password, clear every employee PIN, then uninstall itself. Neutralized test databases only",
    "description": """
For TEST databases only (the database address contains "test" and the database has been neutralized);
on any other database the import of this module is cancelled.

Menu Settings > DM Reset Passwords & PINs: type the new password (default "a"), press Change All.
- Every user (internal & portal, active & archived) gets that password, EXCEPT the user who runs
  this module (Odoo Online refuses to change the password of a user who signs in through Odoo.com) and Odoo's
  system users (OdooBot, Public user, Portal template).
- Every employee PIN (attendance kiosk & POS cashier switch) is cleared.
- The module uninstalls itself and then shows a DONE notification.

Adds to the database: one status model x_dm_replace_password_status (holds the typed password
during the process), its access rights, server actions, one form and one menu. All of it is removed when the
module is uninstalled. Passwords and PINs that were changed are NOT restored.
""",
    "category": "Administration",
    # hr and auth_password_policy are used only when installed (checked in the code), so they are not dependencies.
    "depends": ["base"],
    # The test database guard loads first: when it fails, the whole import is cancelled.
    "data": [
        "data/replace_password_guard.xml",
        "data/replace_password_status_model.xml",
        "security/ir.model.access.csv",
        "data/replace_password_status_data.xml",
        "data/replace_password_library.xml",
        "data/replace_password_actions.xml",
        "views/replace_password_views.xml",
    ],
    "installable": True,
    "author": "denyz427",
    "license": "OPL-1",
    "support": "denyz427support@gmail.com",
}
