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


def bad_throw_citing_error_log(run_name):
    try:
        do_work()
    except Exception:
        # ruleid: frappe-log-error-rolled-back-on-throw
        error_log = frappe.log_error(
            title="OneDrive availability refresh failed",
            message=frappe.get_traceback(with_context=True),
            reference_doctype="OneDrive Backup Log",
            reference_name=run_name,
        )
        frappe.throw(f"Unable to refresh availability. Error Log reference: {error_log.name}")


def bad_bare_log_then_throw():
    # ruleid: frappe-log-error-rolled-back-on-throw
    frappe.log_error(title="Sync failed", message="boom")
    frappe.throw("Sync failed")


class BadController:
    def run(self):
        # ruleid: frappe-log-error-rolled-back-on-throw
        self.log_error(title="Job failed", message="boom")
        frappe.throw("Job failed")


def ok_commit_before_throw(run_name):
    # ok: frappe-log-error-rolled-back-on-throw
    error_log = frappe.log_error(
        title="OneDrive availability refresh failed",
        message=frappe.get_traceback(with_context=True),
        reference_doctype="OneDrive Backup Log",
        reference_name=run_name,
    )
    frappe.db.commit()
    frappe.throw(f"Unable to refresh availability. Error Log reference: {error_log.name}")


def ok_defer_insert_before_throw():
    # ok: frappe-log-error-rolled-back-on-throw
    frappe.log_error(title="Refresh failed", message="boom", defer_insert=True)
    frappe.throw("Failed")


def ok_msgprint_no_throw():
    # ok: frappe-log-error-rolled-back-on-throw
    error_log = frappe.log_error(title="OneDrive connection test failed", message="boom")
    frappe.msgprint(f"Connection failed. Details: Error Log {error_log.name}.")


def ok_separate_returned_branch(failed, invalid):
    if failed:
        # ok: frappe-log-error-rolled-back-on-throw
        frappe.log_error(title="Soft failure", message="boom")
        return None
    if invalid:
        frappe.throw("Invalid input")
    return True
