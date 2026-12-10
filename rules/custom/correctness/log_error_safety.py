import contextlib
from contextlib import suppress

import frappe


def bad_positional_two():
    # ruleid: frappe-log-error-positional-args
    frappe.log_error(frappe.get_traceback(), "Item Details API Error")


def bad_positional_with_kwarg():
    # ruleid: frappe-log-error-positional-args
    frappe.log_error(frappe.get_traceback(), "Sales Order Error", defer_insert=True)


def ok_keyword_args():
    # ok: frappe-log-error-positional-args
    frappe.log_error(title="Item Details API Error", message=frappe.get_traceback())


def ok_title_only_kwarg():
    # ok: frappe-log-error-positional-args
    frappe.log_error(title="Item Details API Error")


def ok_single_positional_with_kwarg():
    # ok: frappe-log-error-positional-args
    frappe.log_error("Row not written", defer_insert=True)


def bad_unwrapped_defer_in_except():
    try:
        do_work()
    except Exception:
        # ruleid: frappe-log-error-unwrapped-defer-in-except
        frappe.log_error(title="Failure", defer_insert=True)


def bad_unwrapped_defer_in_except_finally():
    try:
        do_work()
    except ValueError:
        # ruleid: frappe-log-error-unwrapped-defer-in-except
        frappe.log_error("Failure", defer_insert=True)
    finally:
        cleanup()


def ok_defer_wrapped_in_suppress():
    try:
        do_work()
    except Exception:
        with contextlib.suppress(Exception):
            # ok: frappe-log-error-unwrapped-defer-in-except
            frappe.log_error(title="Failure", defer_insert=True)


def ok_defer_wrapped_in_imported_suppress():
    try:
        do_work()
    except Exception:
        with suppress(Exception):
            # ok: frappe-log-error-unwrapped-defer-in-except
            frappe.log_error("Failure", defer_insert=True)


def ok_defer_wrapped_in_nested_try():
    try:
        do_work()
    except Exception:
        try:
            # ok: frappe-log-error-unwrapped-defer-in-except
            frappe.log_error(title="Failure", defer_insert=True)
        except Exception:
            pass


def ok_defer_outside_except():
    # ok: frappe-log-error-unwrapped-defer-in-except
    frappe.log_error(title="Informational", defer_insert=True)


def ok_non_deferred_in_except():
    try:
        do_work()
    except Exception:
        # ok: frappe-log-error-unwrapped-defer-in-except
        frappe.log_error(title="Failure")
