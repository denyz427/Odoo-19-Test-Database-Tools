# Test Database Shrink & Anonymise — "NUKE" (`dm_data_wipeout_nuke`)

| Item | Value |
|---|---|
| Technical name | `dm_data_wipeout_nuke` |
| Title shown in Apps | Wipe & Anonymize Test DB |
| Version | 1.3.0 |
| Depends on | `base` only (every other app is used only if installed; the code always checks first) |
| Type | Data module: 1 status model, a shared library action, a test-database guard action, 26 step actions (27 steps: the history step runs twice), 3 control actions, 1 form, 1 menu |
| Author / License | denyz427 / Odoo Proprietary License v1.0 (OPL-1), file `LICENSE` |

!> For **TEST databases only**. It permanently deletes data. The same test-database guard as `dm_reset_password_pin` cancels the import on any other database.

## Purpose
Turn a duplicate of the production database into a **small, anonymous test database**: delete all transactions and history, keep only **0.5 % of products** and **5 % of contacts** (plus everything still needed), replace personal data with dummy data, give the remaining products a **random stock of 0–100** per warehouse, make the uploader an administrator of all apps, and finally **uninstall itself**.

## Safety guard
Identical to `dm_reset_password_pin`: the database address (`web.base.url`) must contain `test` and the database must be neutralized (`database.is_neutralized`). Checked at every import (a failure cancels the whole import), when the menu opens, when Start / Continue is pressed, and **at the start of every step** (each step can be called through the API, so each one also refuses to run when the process has not been started with the button: `DM Data Wipeout has not started: …`).

## How to use
1. Import the module on the test database (the importing user is the "uploader"; their email, login and password are never changed).
2. Settings > **DM Data Wipeout (NUKE)** (menu under the Settings root, sequence 999, group `base.group_erp_manager`). A dialog, in Indonesian for users whose language is Indonesian and in English for everybody else, shows the database address and neutralized status ("may be processed." or "NOT a test database: the process is refused. Uninstall this module.") and a **preview with counts**: everything that will be deleted (messages, activities, postal letters, POS orders, Transaction Seal records, expenses, journal entries, Indonesian e-Faktur documents (when that localization is installed), payments, quotations/SO, RFQ/PO, transfers, stock moves, manufacturing and unbuild orders, repair orders, landed costs, blanket orders, Documents files, Sign requests, CRM leads, calendar events, tasks, planning shifts, survey answers, Knowledge articles, saved payment cards/tokens, ratings, loyalty cards, event registrations, applicants, eCommerce wishlists, timesheets and analytic entries without a journal entry, warehouse audit logs and scan results, user API keys); how many products and contacts are kept; what happens to users, employees, bank accounts and the company; how many automation rules will be paused; and a warning for any company with a **Hard Lock Date** (entries up to that date cannot be deleted by anyone).
3. Press the red button **Start Deleting Data** (confirmation: "PERMANENTLY DELETE data in this test database: all transactions and history, 99.5% of products, 95% of contacts, then anonymise personal data and uninstall this module. The process cannot be undone. Continue?").
4. Keep the tab open. Each round shows `Step X of 27: <step title> (N records so far). Keep this tab open.` If it stops, open the menu again and press **Continue**.
5. At the end: `DONE, the module has uninstalled itself. Reload the page (F5). Full notes: Settings > Technical > Database Structure > Logging (developer mode). Summary: …` (sticky), with the notes of every step.
6. If the module cannot uninstall itself because other modules are waiting to be installed, upgraded or removed (state "to install", "to upgrade" or "to remove"), the last notice says so and names them: `All steps are finished, but this module cannot uninstall itself yet because other module operations are pending: <modules>. Open Apps, gear menu > "Reset Updating States", then open the menu Settings > DM Data Wipeout (NUKE) again and press Continue.` Do that, then press **Continue** again.

## What "Start" does
- Creates a random seed (from the current time) and picks the **random samples to keep**: `ceil(total × 5 / 1000)` (0.5 %, at least 1) of the active product templates, and `ceil(total × 50 / 1000)` (5 %) of the active contacts excluding company contacts and user contacts (those are always kept).
- **Pauses all active automation rules** (custom-module rules could refuse deletions or run during them); their IDs are saved and they are switched on again in step 23. The scheduled action "Automation Rules: check and execute" is recorded first, because Odoo switches it on whenever a rule's active state changes; it is set back to its recorded state in step 23 and again at the end.
- Saves the state and starts the first round.

## Work rounds
Like `dm_reset_password_pin`: each round is one browser request = one transaction of about **10 seconds**; it runs the steps in order, each step deleting or changing one small batch and returning "finished" or not; progress (current step, last processed ID, count, refused records) is stored in the status record, so an interrupted process can continue. Before every step up to step 22, rules that have become active again (created or activated by another module or user) are paused again. When all 27 steps are finished, the next round uninstalls the module. If Odoo refuses because a scheduled job is running, it waits 5 seconds and tries again; if it refuses because other modules are in the state "to install", "to upgrade" or "to remove", it shows the notice described in "How to use" and does not retry.

**Run log.** The status record is deleted when the module uninstalls, so the notes of every step, the records that were not deleted (model and IDs) and the process notes are also written to the server log (`ir.logging`, written through a separate connection). Afterwards they are in Settings > Technical > Database Structure > Logging (developer mode); the function name is "DM Data Wipeout: run / continue". The log rows stay until someone deletes them, and they contain logins and record IDs.

![Figure: the 27 steps in order|100](img/wipe_steps.png)

## The steps in detail
| # | Step | What exactly happens |
|---|---|---|
| 1 | Accounting lock dates | `fiscalyear_lock_date`, `tax_lock_date`, `sale_lock_date`, `purchase_lock_date` emptied for all companies. A Hard Lock Date cannot be removed: noted in the log. |
| 2 | Wizard data | All records of transient (dialog) models deleted, model by model in batches of 500, because they can block contacts/documents. Odoo never cleans the dialogs created by imported modules, so these can be numerous. |
| 3 | History | Scheduled activities, scheduled messages, SMS queue, postal letters (Snailmail), then **all** `mail.message` (chatter, notes, tracking, outgoing emails, Discuss) in batches of 1000 with the attachments posted on them (attachments still used by other records are kept). Run again as step 25. |
| 4 | POS | When `dm_transaction_seal` is installed, its records first (checks, sale records), then `pos.order` (batches of 200), `pos.session` (50), then its number gaps and registered POS devices. |
| 5 | Expenses | `hr.expense` (200). |
| 6 | Exchange / cash-basis entries | Exchange-difference entries and cash-basis tax entries deleted **before** other entries, otherwise Odoo would create new reversal entries when reconciliations are removed. |
| 7 | Payments | Per batch of 200: the payment's journal entry first, then the payment (required by Odoo); then batch payments, online payment transactions and saved payment tokens. |
| 8 | Journal entries | All `account.move` (invoices, bills, credit notes, entries, bank statement lines; batches of 100), then Indonesian e-Faktur documents (Coretax) when that localization is installed, then bank statements. |
| 9 / 10 | Sales / Purchase | All quotations and Sales Orders; all RFQs and Purchase Orders. |
| 11 | Stock | Move lines, moves, transfers, scraps, batch transfers and quants (lines first, because done transfers cannot be cancelled). |
| 12 | Manufacturing, repairs, landed costs, blanket orders | When the app is installed: unbuild orders, manufacturing orders (with their work orders), repair orders, landed costs and blanket orders (Purchase Agreements; Purchase Templates are kept). Done manufacturing orders and landed costs are first set to Cancelled by a direct write, because Odoo refuses to delete them otherwise (acceptable on a test database only). Runs after the journal and stock steps, so their entries and stock moves are already gone. |
| 13 | Documents & Sign | All Documents files (folders kept) and Sign requests (templates kept), if installed. |
| 14 | Content | CRM leads and opportunities, calendar events and recurrences (incl. Appointment bookings), Project tasks/To-do, Planning shifts, survey answers, Knowledge articles, ratings, customer loyalty cards (coupons, gift cards, eWallets), event registrations, applicants, eCommerce wishlists, analytic lines without a journal item (timesheets, manual analytic entries), and the warehouse audit log `x_dw_wh_audit` and scan results `x_dw_wh_candidate`. Records created by installed Odoo apps (with the XML ID of an installed module) are kept; records with an `__import__`, `__export__` or self-made XML ID prefix count as normal data. Configuration (CRM teams and stages, projects, stages, survey templates, loyalty programs, events, job positions…) stays. |
| 15 | Products | First call: keep list = the random 0.5 % + products created by apps (e.g. expense categories, POS tips/down payment) + products picked directly (by ID) in the Choices per Field of `dm_access_control` + products **still referenced** by remaining data (see "protection" below), repeated until nothing new is found. Next calls: delete the Bills of Materials of the products that are not kept, then the other templates (archived included) in batches of 200; lots/serials and value history of their variants first. Last call: stale rows of the `dm_access_control` "products in documents" index are deleted. |
| 16 | Contacts | Same method; always kept: company contacts, user contacts, app contacts and contacts picked directly in the Choices per Field of `dm_access_control`; protected: employee contacts, warehouse addresses, contacts used by other apps/custom modules. |
| 17 | Chatter attachments | Files attached directly to remaining records' chatter (not field images such as photos/logos, not files used elsewhere), except for Knowledge, Sign templates, Documents, products, surveys, appointment types, spreadsheet dashboards, POS settings, email templates and views. |
| 18 | Anonymise contacts | All remaining contacts except company contacts and Odoo system users, in groups of 300 by ID: **name words shuffled** between contacts of the same kind (company/person), word count kept; street, street2, city, ZIP **each shuffled separately**; phone/mobile: first 4 digits (5 when starting with "+") and format kept, the rest random; email = `contact<id>@example.com` (except the uploader); Tax ID = a dummy (see "Dummy values" below) when the contact had one, empty when not; the PKP tick of the Indonesian localization (`l10n_id_pkp`) is kept when that field exists; emptied: company registry, job position, website, notes, photo, and the Indonesian localization fields NIK, TKU and buyer document number when they exist. **Internal reference (`ref`) is NOT changed** (it holds the customer codes made by `dm_customer_supplier`, used by its reports). |
| 19 | Bank accounts | Every `res.partner.bank`: number = `9999` + ID padded to 8 digits (unique), holder name emptied. |
| 20 | Users | All users except Odoo system users: name = dummy name, signature = dummy name. Except the uploader and the user running the process: email and login = `user<id>@example.com`, password `0` (the minimum password length is lowered temporarily in the same transaction); for these users 2FA secret is cleared, passkeys and API keys deleted, Odoo.com (OAuth) link removed, and login device logs (IP address, city, browser) deleted, so the real owners cannot log in with old credentials. The system option "Enforce two-factor authentication" (`auth_totp.policy`) is switched off, because otherwise users with password `0` would be asked for a code sent by email, which is off on a test database. When Odoo or another module refuses a change for one user, it is written in the notes and the step goes on (for a refused login change only the name and signature are replaced and the old login stays). |
| 21 | Employees | Name and legal name = the dummy name of their user, or a dummy name of their own (also for their work contact); work mobile digits randomised (prefix kept); emptied: photo, private phone/email, birthday, place/country of birth, emergency contact/phone, work permit/visa numbers and expiry dates, copies of the ID card, driving licence and work permit, private car plate, PIN, education; on all contract versions (`hr.version`): ID/SSN/passport numbers and their expiry dates, private address, spouse name and birth date, additional notes and departure description emptied, salary = **5,000,000** for everybody. |
| 22 | Company | Name kept; VAT, street, city, ZIP and phone = the dummy values below; emptied: email, website, registry, logo, report header/footer, company details, custom report background, invoice terms, social links; company contact NIK/TKU/document number emptied when the Indonesian localization fields exist. **POS:** receipt header of every POS = company name + the tax label and dummy Tax ID + dummy address + phone, receipt footer emptied; the `dm_receipt` logo settings (`x_dm_receipt_small_settings`, `x_dm_receipt_big_settings`) set to "no logo". **Letterheads** of `dm_invoice_do_format` on every warehouse for the 8 documents (so, do, inv, rinv, int, po, bill, rbill): text = name, tax label with dummy Tax ID and dummy address/phone (max 3 lines), marked as edited, logos removed; the **footer** of each of the 8 documents on every warehouse is emptied, except that module's default footer text (for example the non-return note on invoices). |
| 23 | Automation rules | The rules paused by Start (and those paused again before the steps) are switched on again, and the scheduled action "Automation Rules: check and execute" is set back to its state at Start. This comes **before** the random stock, so that other modules record the new stock too. |
| 24 | Random stock | Each remaining storable product gets a random quantity **0–100** in the main stock location of each warehouse of its company, applied as a normal inventory adjustment (as OdooBot). Lot-tracked: one lot `TEST-<warehouse code>`; serial-tracked: one serial per unit `TEST-<code>-001…`; `TEST-` lots that already exist for the product are reused. Up to 50 products per call, serial-tracked products one per call. If a rule of another module refuses a batch, it is retried product by product and refused products are skipped and noted. After the last product, the maintenance action of `dm_access_control` that completes the product warehouse lists is run once. |
| 25 | History again | Messages created during the process (e.g. security emails) are swept. |
| 26 | Uploader = administrator | The uploader gets the highest role of every app privilege (the group that implies all others of the same privilege) and Settings; all restricting groups of `dm_access_control` (its groups and menu profiles `x_dac_profile`) are removed from them and their `x_dac_*` restriction fields emptied (except the technical fields that module computes itself). If a rule of another module refuses the change, it is noted (set the roles by hand in Settings > Users) and the process still finishes. |
| 27 | Manual check list | Read only: writes how many Sign templates and email templates exist and the **names** of system parameters that look like integration secrets (name contains key/token/secret/password/passwd/api and the value is ≥ 12 characters and not a number/True/False) so they can be checked by hand. |

**Dummy values** depend on the language of the user who runs the process. Everybody except users whose language is Indonesian: Tax ID `0000000000` with the label "Tax ID", street `1 Example Street`, city `Example City`, phone `000-000-0000`, and names made of 20 made-up first names (Alba, Brin, Cori, Dalo, Elin, Fenn, Gavi, Hale, Iven, Jora, Kell, Lumi, Mira, Nolo, Orla, Pema, Quin, Rilo, Sanu, Tavi) × 15 made-up last names (Testerson, Sampleton, Exampleby, Dummington, Mockley, Placeholder, Fakeman, Demoworth, Samplewood, Testfield, Examplesmith, Dummyfield, Mockford, Trialson, Sandboxley) = 300 combinations. Users whose language is Indonesian: Tax ID `9999999999999999` with the label "NPWP" (16 digits not starting with 0 pass Odoo 19's NPWP check), an Indonesian-style dummy address and phone, and 34 common Indonesian first names × 30 family names = 1,020 combinations (lists in `data/wipeout_library.xml`). ZIP is `00000` for both. Name index = (ID × 211) mod total; above the total a number is appended. **Random numbers** use a 64-bit linear congruential generator (safe_eval has no random module) and Fisher–Yates shuffling.

**Protection rule (`shielded`):** a product/contact/attachment is kept when a remaining record still refers to it through a restrict, set-null or many2many reference; a many2one cascade reference (also from a custom `x_` field or model) means the data belongs to the deleted record and goes with it, so it does not protect. Models without a table (SQL report views) are not read. Some references are ignored on purpose (contact tags, product tags/attributes, optional/alternative/accessory product links, eCommerce categories, stock alert subscriptions, vendor price rows, routes, lots, value history, Discuss call sessions, main chatter attachment); the Bills of Materials of products that will be deleted are also ignored, so their components are not kept because of them.

**Refused records:** when Odoo refuses to delete a batch, records are retried one by one, each attempt in its own savepoint; refused ones are remembered per model (`x_rejected`) and skipped, and the reason is written in the notes and the log. A temporary database conflict (serialization failure, deadlock, locked row) is not treated as a refusal: the round fails and Odoo retries it.

**Deletion contexts:** transactions are deleted with `_force_unlink`, `force_delete`, tracking off (bypasses "cannot delete a posted/confirmed document" checks — acceptable only on a test database); master data and anonymisation use tracking off and `no_vat_validation`, keeping Odoo's normal checks.

## Step codes, progress titles and action names
Each step is its own server action (XML ID `action_wipeout_step_<code>`, name "DM Data Wipeout: …"). The round action `action_wipeout_execute` runs them in this order and shows the title in `Step X of 27: <title>`. Steps 3 and 25 run the same action (`message`).

| # | Code | Title in the progress message | Action name (after "DM Data Wipeout: ") |
|---|---|---|---|
| 1 | `lock_date` | Accounting lock dates cleared | clear accounting lock dates |
| 2 | `wizard` | Temporary wizard data deleted | delete temporary wizard data |
| 3 | `message` | Chatter history, notes, activities, postal letters & Discuss deleted | delete history (chatter, notes, activities, Discuss) |
| 4 | `pos` | POS orders & sessions, DM Transaction Seal records deleted | delete POS transactions & DM Transaction Seal records |
| 5 | `expense` | Expenses deleted | delete Expenses |
| 6 | `journal_delta` | Exchange difference & cash basis entries deleted | delete exchange difference & cash basis entries |
| 7 | `payment` | Customer & vendor payments (with their entries) deleted | delete customer & vendor payments |
| 8 | `journal` | Other journal entries, country-specific tax documents & bank statements deleted ("e-Faktur documents" instead when the Indonesian e-Faktur app is installed) | delete all journal entries (invoices, bills, entries, bank statements) |
| 9 | `sales` | Quotations & sales orders deleted | delete quotations & sales orders |
| 10 | `purchase` | RFQs & purchase orders deleted | delete RFQs & purchase orders |
| 11 | `stock` | Transfers, stock moves & stock quantities deleted | delete deliveries, receipts, internal transfers & stock |
| 12 | `manufacturing` | Manufacturing orders, repairs, landed costs & blanket orders deleted | delete manufacturing orders, repairs, landed costs & blanket orders |
| 13 | `document` | Documents files & Sign requests deleted | delete Documents files & Sign requests |
| 14 | `media` | CRM leads, calendar events, tasks & To-dos, shifts, survey answers, Knowledge articles, loyalty cards, event registrations, applicants, wishlists & timesheets deleted | delete CRM, Calendar, Tasks, Planning, Surveys, Knowledge, Events & Recruitment content |
| 15 | `product` | Products deleted (0.5% kept + those still in use) | keep 0.5% of products |
| 16 | `contact` | Contacts deleted (5% kept + those still in use) | keep 5% of contacts |
| 17 | `attachment` | Files in the chatter attachment box deleted | delete files in the chatter attachment box |
| 18 | `rand_contact` | Remaining contacts anonymised | anonymise all remaining contacts |
| 19 | `acct_bank` | Bank account numbers replaced with dummies | dummy bank account numbers |
| 20 | `user` | Users replaced with dummies | dummy user names, emails, logins & passwords |
| 21 | `employee` | Employees replaced with dummies | dummy employee names & delete personal data |
| 22 | `company` | Company data, receipt headers & document letterheads replaced with dummies | dummy company data, POS receipt headers & document letterheads |
| 23 | `restore` | Automation rules re-enabled | re-enable automation rules |
| 24 | `stock_rand` | Random stock 0-100 filled per warehouse | random stock 0-100 per warehouse |
| 25 | `message` | History created during the process swept | (same action as step 3) |
| 26 | `admin` | Uploader made administrator | make the uploader administrator of all apps |
| 27 | `listing_inspect` | Manual check list built | list of items to check manually |

Other actions:
- `action_wipeout_library` "shared library": the shared helpers (guard, batches, protection rule, dummy names, random numbers, notices), loaded by every step.
- `action_wipeout_inspect_db` "check test database": the guard. It is run at every import, so a wrong database cancels the import.
- `action_wipeout_start` "start", `action_wipeout_execute` "run / continue", and `action_wipeout_open` "DM Data Wipeout (NUKE)" (the menu action that opens the dialog).

In step 22, the letterhead fields written on each warehouse are `x_dm_letterhead_<doc>` (text), `x_dm_letterhead_<doc>_change` = true, `x_dm_logo_<doc>` = empty and `x_dm_logo_<doc>_source` = `none`, for each of the 8 document codes. This is done only when the warehouse has the field `x_dm_letterhead_so`.

## Messages
| When | Exact text |
|---|---|
| Import, menu or button on a database that is not a test database | `CANCELLED: DM Data Wipeout (NUKE) may only run on a TEST database.` followed by `- Database address: <address> (must contain the word "test")`, `- Database neutralized (a "For testing purposes" duplicate): yes / NO` and `No data was changed. If this module is already installed in this database, uninstall it now.` (an empty address is shown as "(empty)") |
| A step called through the API before Start | `DM Data Wipeout has not started: open the menu Settings > DM Data Wipeout (NUKE) and press Start.` |
| Continue pressed before Start (yellow notice) | `The process has not started: open the menu Settings > DM Data Wipeout (NUKE) and press Start.` |
| Confirmation of Start Deleting Data, progress and end | See "How to use" above |

## How to test after rebuilding
1. Import the module on a database whose address does not contain "test": the import is cancelled with the "CANCELLED…" message and nothing changes.
2. Duplicate the production database with "For testing purposes" (neutralized) at an address that contains "test", and import the module there. The dialog shows "may be processed." and the preview counts.
3. Call one step action through the API before pressing Start: "DM Data Wipeout has not started…".
4. Press Start Deleting Data and keep the tab open: the progress message counts up from step 1 to 27. Close the tab in the middle, open the menu again and press Continue: it continues from the same step.
5. At the end, the module is uninstalled and the summary is shown. Check that: no POS orders, invoices, payments, sales or purchase orders, transfers or chatter messages remain; about 0.5 % of the products and 5 % of the contacts remain (plus those still used); contact names are shuffled and emails are `contact<id>@example.com`; other users log in only as `user<id>@example.com` with password `0`; the uploader can still log in with their own login and sees every app as administrator; products have stock between 0 and 100; automation rules are active again.

## Data added to the database (removed at uninstall)
Model `x_dm_wipeout_status` ("DM Data Wipeout: Status"), one record (noupdate): `x_name`, `x_running` (Running), `x_stage` (Current Step, 0-based), `x_position` (Position in Step, last ID), `x_amount` (Processed in This Step), `x_seed` (Random Seed), `x_save_product` (kept product IDs), `x_save_contact` (kept contact IDs), `x_rejected` (refused per model), `x_automation` (paused rule IDs), `x_cron_active` (whether the scheduled action "Automation Rules: check and execute" was active at Start), `x_memo` (notes), `x_summary` (HTML preview), `x_start` (start time). Access: `base.group_erp_manager` read only (all writes are done by the actions with superuser rights).

## Notes for rebuilding / Odoo updates
- The order of the steps matters (history first; documents before products/contacts; exchange entries before other entries; payments with their entries before other entries).
- Every model or field is checked for existence before use, so the module works whatever apps are installed. Field names that may change: lock-date fields, `hard_lock_date`, `totp_secret`, `auth.passkey.key`, `hr.version`, OAuth fields, `auth_totp.policy`, `res.device.log`, Indonesian localization partner fields (`l10n_id_nik`, `l10n_id_tku`, `l10n_id_buyer_document_number`, `l10n_id_pkp`).
