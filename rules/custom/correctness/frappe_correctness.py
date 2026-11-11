from dataclasses import dataclass, field

import frappe
from frappe.qb import DocType


def malformed_placeholders(values):
    # ruleid: frappe-malformed-sql-placeholder-list
    return ", ".join(["%s" * len(values)])


def valid_placeholders(values):
    # ok: frappe-malformed-sql-placeholder-list
    return ", ".join(["%s"] * len(values))


def submitted_ledger_rows(account):
    # ruleid: frappe-gl-entry-read-without-is-cancelled
    return frappe.get_all("GL Entry", filters={"account": account, "docstatus": 1}, pluck="name")


def submitted_ledger_rows_positional(account):
    # ruleid: frappe-gl-entry-read-without-is-cancelled
    return frappe.db.get_list("GL Entry", {"docstatus": 1, "account": account}, pluck="name")


def submitted_ledger_rows_from_variable(account_currency):
    filters = {"docstatus": 1, "account_currency": account_currency}
    # ruleid: frappe-gl-entry-read-without-is-cancelled
    return frappe.db.get_all("GL Entry", filters=filters, fields=["name", "account"])


def live_ledger_rows(account):
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.get_all(
        "GL Entry", filters={"account": account, "docstatus": 1, "is_cancelled": 0}, pluck="name"
    )


def live_ledger_rows_from_variable(account_currency):
    filters = {"docstatus": 1, "is_cancelled": 0, "account_currency": account_currency}
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.db.get_all("GL Entry", filters=filters, fields=["name", "account"])


def live_ledger_rows_with_late_flag(account):
    filters = {"docstatus": 1, "account": account}
    filters["is_cancelled"] = 0
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.get_all("GL Entry", filters=filters, pluck="name")


def ledger_rows_by_cancellation(account):
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.get_all("GL Entry", filters={"account": account, "is_cancelled": 0}, pluck="name")


def submitted_journal_entries(company):
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.get_all("Journal Entry", filters={"company": company, "docstatus": 1}, pluck="name")


def submitted_ledger_value(voucher_no):
    # ok: frappe-gl-entry-read-without-is-cancelled
    return frappe.db.get_value("GL Entry", {"voucher_no": voucher_no, "docstatus": 1}, "name")


_FIELDS = ("name", "status")


def standing_on(journal):
    match = frappe.qb.DocType("Letter Match")
    return (
        frappe.qb.from_(match)
        # ruleid: frappe-qb-selectable-field
        .select(*(match.field(name) for name in _FIELDS))
        .where(match.journal == journal)
        .run()
    )


def payments(per):
    ple = frappe.qb.DocType("Payment Ledger Entry")
    return frappe.qb.from_(ple).select(
        # ruleid: frappe-qb-selectable-field
        ple.field(per).as_("voucher"),
    )


def cells(column, names):
    row = DocType("Letter Change Log Row")
    # ruleid: frappe-qb-selectable-field
    return frappe.qb.from_(row).where(row.field(column).isin(list(names)))


def inline(column):
    # ruleid: frappe-qb-selectable-field
    return frappe.qb.DocType("GL Entry").field(column)


def indexed(per):
    ple = frappe.qb.DocType("Payment Ledger Entry")
    # ok: frappe-qb-selectable-field
    return frappe.qb.from_(ple).select(ple[per].as_("voucher"), getattr(ple, per))


@dataclass
class Plan:
    # ok: frappe-qb-selectable-field
    rows: list = field(default_factory=list)


def form(doc):
    meta = frappe.get_meta(doc.doctype)
    # ok: frappe-qb-selectable-field
    return meta.get_field("status")
