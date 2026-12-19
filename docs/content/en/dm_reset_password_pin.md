# Reset Password on Test DB: All Passwords & Employee PINs (`dm_reset_password_pin`)

| Item | Value |
|---|---|
| Technical name | `dm_reset_password_pin` |
| Title shown in Apps | Reset Password on Test DB |
| Version | 1.1.2 |
| Depends on | `base` only (Employees `hr` and the password-length policy `auth_password_policy` are used only if installed) |
| Type | Data module: 1 status model, 5 server actions, 1 form, 1 menu |
| Author / License | denyz427 / Odoo Proprietary License v1.0 (OPL-1), file `LICENSE` |

!> For **TEST databases only**. On any other database the import is cancelled automatically.

## Purpose
After duplicating the production database into a test database, testers need to log in as different users. This tool gives **all users the same password** (default `a`), **clears the PIN of all employees** (attendance kiosk and POS cashier switch), and then **uninstalls itself**.

## Safety guard (test database check)
The check runs **at every import** (as a `<function>` that runs the guard action) and again when the menu is opened, when Change All / Continue is pressed, and at every work round. It passes only when **both** are true:
1. the database address (system parameter `web.base.url`, e.g. `https://company-testing.odoo.com`) contains the word `test` (not case-sensitive); and
2. the database is **neutralized** (system parameter `database.is_neutralized` is `1` or `true`; Odoo sets it on a duplicate made "For testing purposes"; a production database is never neutralized).

If the check fails at import, Odoo cancels the **whole import** (the module is not installed, nothing changes). The error text starts with `CANCELLED: DM Reset Passwords & PINs may only run on a TEST database.` and lists the address (must contain "test") and whether the database is neutralized (`yes`/`NO`), ending with "No password or PIN was changed. If this module is already installed in this database, uninstall it now." Note: Odoo updates `web.base.url` each time an administrator logs in through that address. System parameters are read by searching `ir.config_parameter` records, because `get_param` is not available from Odoo saas-19.1.

![Figure: flow of the password and PIN reset|62](img/password_flow.png)

## How to use
1. Import the module on the test database (as administrator).
2. Open **Settings > DM Reset Passwords & PINs** (menu under the Settings/Administration root, sequence 999, group Access Rights `base.group_erp_manager`). A dialog shows a preview:
   - how many users get the new password: all internal and portal users, active (count) and archived (count), **except you** (your login is shown: your password stays) and except Odoo's system users (OdooBot, Public user, Portal template);
   - how many employees get their PIN cleared;
   - a note that the module uninstalls itself and that the browser tab must stay open until the notification **DONE** appears.
3. Type the new password in **New Password** (pre-filled with `a` every time the menu is opened) and press the red button **Change All** (confirmation: "Change the password of ALL other users to the password above (yours stays), clear the PIN of all employees, then uninstall this module. Cannot be undone. Continue?").
4. The work runs in rounds driven by the browser; each round shows `Passwords of X of Y users changed. Keep this tab open.` If the tab was closed or the notifications stop, open the menu again: the dialog shows the progress and a **Continue** button.
5. At the end: `DONE: passwords of X users changed (your password is unchanged), PINs of Y employees cleared, the module has been uninstalled. Reload the page (F5).` (sticky success notification).

## Detailed rules
- **Users changed:** every `res.users` record, active and archived, internal and portal, except the user running the tool (Odoo Online refuses to change credentials of a user who signs in through Odoo.com, and this keeps the session alive) and the system users `base.user_root`, `base.public_user`, `base.template_portal_user_id`.
- **Password text:** leading/trailing spaces are removed; an empty password is refused (`Enter the new password first (default "a").`).
- **Minimum length policy:** if `auth_password_policy.minlength` (default 8) is longer than the new password, it is lowered to the password's length **inside the same transaction** just for the write, then restored. If the write fails, both are rolled back.
- **Rounds:** each round is one browser request = one database transaction of at most about **10 seconds**, handling users ordered by ID in batches of **5** (each password is hashed with PBKDF2 600,000 iterations, about 0.3 s per user); up to 100 candidates are fetched per round. The position (last user ID) and the count are saved after each round, so progress is never lost and the Online time limit is never hit. The notification of a round automatically starts the next round (`next` action of the notification).
- **Final round:** when no user is left, the `pin` of every employee (active and archived, all companies) that has a PIN is cleared (only if `hr.employee` with a `pin` field exists); then the module uninstalls itself (`button_immediate_uninstall`), which commits everything at once. If Odoo refuses to uninstall at that moment (a scheduled job or another module operation is running), Odoo rolls back that last round; the tool waits 3 seconds, shows `Waiting for Odoo to uninstall the module (...). Trying again...` and tries again. If the module is not in the "installed" state, an error asks to check the Apps menu.
- **Rights:** all actions run with a superuser environment internally (so multi-company rules do not hide users/employees), but only users of group `base.group_erp_manager` can start them.

## Screen
The dialog (form `view_replace_password_status_form`, opened as a pop-up, no create or delete) shows from top to bottom:
- the preview or progress text (field Summary, read-only, no label);
- **New Password**: required while no process runs, read-only while one runs;
- the buttons **Change All** (red, only while no process runs, with the confirmation below), **Continue** (main button, only while a process runs) and **Close** (closes the dialog).

## Server actions and shared library
| Technical name | Name | Model | Started by |
|---|---|---|---|
| `action_replace_password_inspect_db` | DM Reset Passwords & PINs: check test database | Module (`ir.module.module`) | The import (a `<function>` tag right after the record), and every other action through the library |
| `action_replace_password_library` | DM Reset Passwords & PINs: shared library | `x_dm_replace_password_status` | Every other action, at its start |
| `action_replace_password_open` | DM Reset Passwords & PINs | `x_dm_replace_password_status` | The menu |
| `action_replace_password_start` | DM Reset Passwords & PINs: start | `x_dm_replace_password_status` | The button Change All |
| `action_replace_password_execute` | DM Reset Passwords & PINs: run / continue | `x_dm_replace_password_status` | The button Continue, the action "start", and every notification that continues the work |

All five are limited to group `base.group_erp_manager`. The library returns:
- the constants `MODULE` = `dm_reset_password_pin` and `PASSWORD_DEFAULT` = `a`, and the superuser environment `env`;
- `status()`: the record `status_replace_password`;
- `inspect_db()`: runs the guard action;
- `user()`: the model `res.users` including archived users;
- `domain_user()`: all users except the current user and the system users `base.user_root`, `base.public_user` and `base.template_portal_user_id` (each only when it exists);
- `employee_with_pin()`: the employees (archived included, all companies) whose PIN is filled, or an empty list when `hr.employee` or its field `pin` does not exist;
- `notification(message, cont=True, kind='info', sticky=False)`: a `display_notification` client action with the title "DM Reset Passwords & PINs"; when `cont` is true, its `next` runs the action "run / continue" again.

## Messages
The texts below are the English ones. Users whose Odoo language is Indonesian see the same messages in Indonesian.

| When | Kind | Exact text |
|---|---|---|
| Not a test database (import, menu, buttons, every round) | Error | `CANCELLED: DM Reset Passwords & PINs may only run on a TEST database.`<br>`- Database address: <address, or (empty)> (must contain the word "test")`<br>`- Database neutralized (a "For testing purposes" duplicate): <yes or NO>`<br>`No password or PIN was changed. If this module is already installed in this database, uninstall it now.` |
| Dialog, no process running | Text in the dialog | `New password for <total> users: all internal and portal users, active (<n>) and archived (<n>), EXCEPT you (<your login>): your password is unchanged. Odoo system users (OdooBot, Public user, Portal template) are also not changed.`<br>`PINs cleared for <n> employees (attendance kiosk and POS cashier switch).`<br>`When done, this module uninstalls itself. The process runs step by step through the browser: keep this tab open until the DONE notification appears.` |
| Dialog, process running | Text in the dialog | `Running: passwords of <X> of <total> users changed. Press Continue when the progress notifications stop appearing.` |
| Change All pressed | Confirmation | `Change the password of ALL other users to the password above (yours stays), clear the PIN of all employees, then uninstall this module. Cannot be undone. Continue?` |
| Change All while New Password is empty (a server check behind the required field) | Error | `Enter the new password first (default "a").` |
| After each round | Notification of type info, continues by itself | `Passwords of <X> of <Y> users changed. Keep this tab open.` |
| Odoo refuses to uninstall for now | Notification of type warning, tries again | `Waiting for Odoo to uninstall the module (<Odoo's reason>). Trying again...` |
| Done | Notification of type success, stays until closed | `DONE: passwords of <X> users changed (your password is unchanged), PINs of <Y> employees cleared, the module has been uninstalled. Reload the page (F5).` |
| The module is not "installed" at the end | Error | `Module dm_reset_password_pin is not in the installed state, so it cannot be uninstalled automatically. Check the Apps menu.` |
| The run action is started while no process runs (a safety check) | Notification of type warning, stops | `The process has not started: open the menu Settings > DM Reset Passwords & PINs and press Change All.` |

In the dialog texts, "New password", "PINs cleared", "Running:" and "Continue" are bold.

## Known limits
- The work runs only while the browser tab stays open, because each round is started by the notification of the previous round. Nothing is lost when it stops: open the menu again and press Continue.
- The typed password is stored as plain text in the status record (field New Password) until the module uninstalls itself. Users of the Access Rights group can read it during that time.
- Your own password and those of the system users are never changed.
- PINs are cleared only when the Employees app is installed (`hr.employee` with the field `pin`); otherwise the dialog shows 0 employees.
- The guard reads `web.base.url`. A test database opened through an address without "test" is refused until an administrator logs in through an address with "test".
- Passwords and PINs are not restored after uninstall.

## How to test after rebuilding
1. Import the module on a database whose address has no "test", or that is not neutralized: the import is cancelled with the message "CANCELLED: …" and the module is not installed.
2. Import it on a neutralized test database whose address contains "test" and open Settings > DM Reset Passwords & PINs: the dialog opens. Its counts match the users list (internal and portal, active and archived) minus you and the three system users. New Password shows `a`.
3. Check that the system parameter `auth_password_policy.minlength` is 8. Press Change All and confirm: notifications "Passwords of X of Y users changed…" follow each other until "DONE: …". After F5 the menu is gone, the module is no longer installed and the parameter is 8 again.
4. Log in as another user (internal or portal) with password `a`: it works. Your own password still works. The PIN of every employee is empty.
5. On a database with more than about 30 other users, import the module again, start the process and close the tab after the first progress notification. Open the menu again: the dialog says "Running: passwords of X of …" and shows Continue. Press it: the count continues from X instead of starting at 0.

## Data added to the database (removed again at uninstall)
Model `x_dm_replace_password_status` ("DM Reset Passwords & PINs: Status"), one record `status_replace_password` (in `noupdate` data, so a re-import does not reset a running process):

| Field | Label | Type | Meaning |
|---|---|---|---|
| `x_name` | Name | Text | Name of the single record. |
| `x_password` | New Password | Text | The password typed; reset to `a` each time the menu is opened (when not running). |
| `x_running` | Running | Boolean | Set by Change All; while set, the dialog shows Continue instead. |
| `x_position` | Position | Integer | ID of the last processed user (0 = not started). |
| `x_amount` | Passwords Changed | Integer | Number of users already changed (for the progress message). |
| `x_summary` | Summary | HTML | Preview / status text built each time the menu is opened. |

Access: group `base.group_erp_manager` read + write (no create, no delete). Server actions: guard ("check test database"), shared library ("shared library"), open ("DM Reset Passwords & PINs"), start ("start"), run/continue ("run / continue"). Form `view_replace_password_status_form` (dialog, no create/delete) and menu `menu_replace_password`.

Passwords and PINs already changed do **not** come back after uninstall.

## Notes for rebuilding
- Odoo 19's `safe_eval` refuses closures, so the shared library is written as a server action that returns a dictionary of plain functions and constants; the other actions call it with `env.ref(...).run()`.
- Uses `button_immediate_uninstall`, `ir.config_parameter` records, `res.users.password`, `hr.employee.pin`.
