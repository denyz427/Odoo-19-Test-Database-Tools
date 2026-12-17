# Odoo 19 Test Database Tools

Two modules for **Odoo 19** that prepare a **copy** of a database for testing. Both change or delete data on
purpose, which is why they are kept apart from the author's other modules.

> **Danger: test databases only.** Never import these modules on a production database. Each one checks first that
> the database address contains the word "test" **and** that Odoo has neutralized the database (Odoo does that on a
> duplicate made "For testing purposes"). On any other database the whole import is cancelled and nothing changes.
> The check is a safety net, not a licence to be careless: make sure you are on the copy, and read the module's
> chapter in `docs/` first. What the modules delete or overwrite cannot be brought back.

| Module | Name in Apps | What it does |
|---|---|---|
| `dm_reset_password_pin` | Test DB Password Reset | Gives every user the same password (default `a`, except the person running it) and clears every employee PIN, so testers can sign in as anyone. Then it uninstalls itself. |
| `dm_data_wipeout_nuke` | Wipe & Anonymize Test DB | Turns a copy of a real database into a small, anonymous test database: deletes all transactions and history, keeps a small sample of products (0.5 %) and contacts (5 %) plus what they still need, replaces personal data with dummy data, gives the remaining products a random stock, makes the person who imported it an administrator, then uninstalls itself. |

### The problems they solve

- **A test copy that is too big and too personal.** A copy of a real database used for testing, training or support
  holds every transaction and the real personal data of customers, suppliers and employees: it is large, slow to
  copy and should not be handed to others as it is. Clearing it by hand is slow, because Odoo does not let posted
  journal entries or done transfers simply be deleted. `dm_data_wipeout_nuke` does it in one run.
- **Signing in as other users.** Testers must sign in as different users to check their screens and rights, but do
  not know those users' passwords, and the real passwords and employee PINs still work on the copy. Changing them
  one user at a time takes long. `dm_reset_password_pin` does it for everyone at once.

Both are **importable data modules**: they contain no Python files (only XML and CSV; their logic is Odoo server
actions stored as data), so they can be imported on **Odoo Online** (SaaS) as well as on a self-hosted Odoo. Neither
depends on another custom module, and both depend on `base` only: every other app is used only when it is installed.

The same author also publishes *Odoo 19 Free Modules*, *Odoo 19 Paid Modules* (sold on the Odoo Apps store) and
the printer app *DmPOS*, each in its own repository. This repository's commit history was taken over from the
author's earlier combined repository: older commit messages can describe files that are not here.

---

## Contents

| Folder | What it is |
|---|---|
| `dm_reset_password_pin/`, `dm_data_wipeout_nuke/` | The two modules (one folder per module) |
| `docs/content/en/` | One chapter per module: what it does step by step, what it adds, what it deletes |
| `docs/diagrams/` | Sources of the two diagrams |
| `docs/tools/` | Scripts that draw the diagrams and the store pictures |

---

## Using a module

1. **Make the test copy.** Duplicate the production database "For testing purposes" and give the copy an address
   that contains "test" (for example `company-test`).
2. **Make a zip of the module folder.** The zip must contain the folder itself. In PowerShell, from this
   repository's folder:

   ```powershell
   Compress-Archive -Path dm_reset_password_pin -DestinationPath dm_reset_password_pin.zip
   ```

3. In the **test copy**: turn on developer mode, go to **Apps > Import Module**, choose the zip and press
   **Import**. On a self-hosted Odoo this needs the **Base Import Module** app (`base_import_module`).
4. Open the module's menu and follow its dialog:
   - `dm_reset_password_pin`: **Settings > DM Reset Passwords & PINs**, button **Change All**;
   - `dm_data_wipeout_nuke`: **Settings > DM Data Wipeout (NUKE)**. The dialog first shows a preview with counts of
     everything that will be deleted.
5. When the work is done the module uninstalls itself.

The modules are in English. Users whose language is Indonesian see their screens in Bahasa Indonesia
(`i18n/id.po`).

---

## Odoo Apps store

Both module folders carry what the Odoo Apps store reads: a short name, a summary, a category, an icon and a cover
picture, and the description page `static/description/index.html`. They have no price, so the store lists them as
free. The support address in both manifests is `denyz427support@gmail.com`.

- **Pictures:** `python docs/tools/store_images.py covers` redraws both covers (`icons` instead of `covers` also
  redraws the icons; needs the Python package `playwright` and Microsoft Edge). The cover text is in `COVER_TEXT`
  of that script.
- **Repository:** register it in your vendor account on apps.odoo.com with the branch, for example
  `ssh://git@github.com/<owner>/<repository>.git#19.0`. Push to the same branch later to update the listing.
- **Branches:** the store reads the branch named after the Odoo version, so this repository's branch is **`19.0`**.
  For a later Odoo version, add a branch with that version's name (for example `20.0`) next to it.

---

## License

**Odoo Proprietary License v1.0 (OPL-1)**: see the files [`LICENSE`](LICENSE) and [`COPYRIGHT`](COPYRIGHT). In short:
you may use and change these modules only with a licence from the author, typically obtained through Odoo Apps.
You may not publish, share, sublicense or sell them, changed or not. This summary is not the licence: the `LICENSE`
file is what counts.

Each module's `__manifest__.py` says `OPL-1`.

Author: denyz427.
