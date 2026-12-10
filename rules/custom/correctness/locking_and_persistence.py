import contextlib
from contextlib import suppress

import frappe
from erpnext.accounts.doctype.pricing_rule.utils import (
    apply_pricing_rule_on_transaction,
)


def bad_get_singles_dict_for_update():
    # ruleid: frappe-get-singles-for-update
    return frappe.db.get_singles_dict("Portal Settings", for_update=True)


def bad_get_single_value_for_update():
    # ruleid: frappe-get-singles-for-update
    return frappe.db.get_single_value("Portal Settings", "last_run", for_update=True)


def bad_get_single_for_update():
    # ruleid: frappe-get-singles-for-update
    return frappe.get_single("Portal Settings", for_update=True)


def bad_sql_tab_singles_for_update():
    # ruleid: frappe-get-singles-for-update
    return frappe.db.sql(
        "SELECT value FROM `tabSingles` WHERE doctype=%s FOR UPDATE",
        ("Portal Settings",),
    )


def bad_qb_tab_singles_for_update():
    singles = frappe.qb.Table("tabSingles")
    # ruleid: frappe-get-singles-for-update
    return frappe.qb.from_(singles).select(singles.value).for_update().run()


def ok_get_singles_dict():
    # ok: frappe-get-singles-for-update
    return frappe.db.get_singles_dict("Portal Settings")


def ok_get_value_for_update(name):
    # ok: frappe-get-singles-for-update
    return frappe.db.get_value("Sales Order", name, "status", for_update=True)


def bad_unguarded_release_lock(lock_name):
    # ruleid: frappe-release-lock-unguarded
    frappe.db.sql("SELECT RELEASE_LOCK(%s)", (lock_name,))


def bad_unguarded_release_lock_in_finally(lock_name):
    try:
        do_work()
    except ValueError:
        pass
    finally:
        # ruleid: frappe-release-lock-unguarded
        frappe.db.sql("SELECT RELEASE_LOCK(%s)", (lock_name,))


def ok_guarded_release_lock_suppress(lock_name):
    with contextlib.suppress(Exception):
        # ok: frappe-release-lock-unguarded
        frappe.db.sql("SELECT RELEASE_LOCK(%s)", (lock_name,))


def ok_guarded_release_lock_imported_suppress(lock_name):
    with suppress(Exception):
        # ok: frappe-release-lock-unguarded
        frappe.db.sql("SELECT RELEASE_LOCK(%s)", (lock_name,))


def ok_guarded_release_lock_try(lock_name):
    try:
        # ok: frappe-release-lock-unguarded
        frappe.db.sql("SELECT RELEASE_LOCK(%s)", (lock_name,))
    except Exception:
        pass


def ok_get_lock(lock_name):
    # ok: frappe-release-lock-unguarded
    return frappe.db.sql("SELECT GET_LOCK(%s, 0)", (lock_name,))


def bad_set_user_and_timestamp(doc):
    # ruleid: frappe-set-user-and-timestamp-outside-save
    doc.set_user_and_timestamp()
    doc.db_update()


class CustomDocument:
    def save(self):
        # ok: frappe-set-user-and-timestamp-outside-save
        self.set_user_and_timestamp()


def bad_pricing_rule_without_doc_before_save(order):
    scratch = frappe.get_doc(order.as_dict())
    # ruleid: frappe-erpnext-pricing-rule-without-doc-before-save
    apply_pricing_rule_on_transaction(scratch)
    return scratch


def ok_pricing_rule_with_doc_before_save(order):
    scratch = frappe.get_doc(order.as_dict())
    scratch._doc_before_save = order
    scratch.calculate_taxes_and_totals()
    # ok: frappe-erpnext-pricing-rule-without-doc-before-save
    apply_pricing_rule_on_transaction(scratch)
    return scratch
