from typing import cast

import frappe
from frappe.utils import cint, flt, render_template


@frappe.whitelist()
def impersonate_param(user: str):
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist(methods=["POST"])
def impersonate_form_dict():
    target = frappe.form_dict.get("user")
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(target)


@frappe.whitelist()
def impersonate_request_args():
    target = frappe.request.args.get("user")
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(username=target)


@frappe.whitelist()
def impersonate_request_json():
    payload = frappe.request.get_json()
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(payload["user"])


@frappe.whitelist()
def impersonate_with_only_for(user):
    frappe.only_for("System Manager")
    # ok: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_only_for_after(user):
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)
    frappe.only_for("System Manager")


@frappe.whitelist()
def impersonate_with_allowlist(user):
    if user not in ("service@example.com", "audit@example.com"):
        frappe.throw("Invalid user")
    # ok: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_with_caught_allowlist(user):
    try:
        if user not in ("service@example.com", "audit@example.com"):
            frappe.throw("Invalid user")
    except Exception:
        pass
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_hardcoded():
    # ok: frappe-taint-whitelisted-set-user
    frappe.set_user("Administrator")


def internal_set_user_helper(user):
    # ok: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_conditional_only_for(user, is_admin):
    if is_admin:
        frappe.only_for("System Manager")
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_overwritten_after_allowlist(user, replacement):
    if user not in ("service@example.com", "audit@example.com"):
        frappe.throw("Invalid user")
    user = replacement
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def impersonate_reassigned_hardcoded(user):
    user = "Administrator"
    # ok: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
async def impersonate_async(user):
    # ruleid: frappe-taint-whitelisted-set-user
    frappe.set_user(user)


@frappe.whitelist()
def sql_fstring_param(name):
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(f"SELECT name FROM `tabSales Order` WHERE name = '{name}'")


@frappe.whitelist()
def sql_percent_format_param(name):
    query = "SELECT name FROM `tabSales Order` WHERE name = '%s'" % name
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(query)


@frappe.whitelist()
def sql_dot_format_form_dict():
    customer = frappe.form_dict["customer"]
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql("SELECT name FROM `tabSales Order` WHERE customer = '{}'".format(customer))


@frappe.whitelist()
def sql_concat_request_form():
    status = frappe.request.form.get("status")
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql("SELECT name FROM `tabSales Order` WHERE status = '" + status + "'")


@frappe.whitelist()
def sql_keyword_query_arg(name):
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(query=f"SELECT name FROM `tabSales Order` WHERE name = '{name}'")


@frappe.whitelist()
def multisql_tainted(name):
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.multisql({"mariadb": f"SELECT name FROM `tabItem` WHERE name = '{name}'"})


@frappe.whitelist()
def sql_parameterised_tuple(name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql("SELECT name FROM `tabSales Order` WHERE name = %s", (name,))


@frappe.whitelist()
def sql_parameterised_dict(name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql("SELECT name FROM `tabSales Order` WHERE name = %(name)s", {"name": name})


@frappe.whitelist()
def sql_parameterised_keyword_reversed(name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(values=(name,), query="SELECT name FROM `tabSales Order` WHERE name = %s")


@frappe.whitelist()
def sql_static_where_clauses(company, status=None):
    conditions = ["company = %(company)s"]
    if status:
        conditions.append("status = %(status)s")
    where_clause = " AND ".join(conditions)
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(
        f"SELECT name FROM `tabSales Order` WHERE {where_clause}",
        {"company": company, "status": status},
    )


@frappe.whitelist()
def sql_sanitised_numeric_and_escape(limit, rate, name):
    safe_limit = cint(limit)
    safe_rate = flt(rate)
    safe_name = frappe.db.escape(name)
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(
        f"SELECT name FROM `tabSales Order` WHERE name = {safe_name} AND grand_total > {safe_rate} LIMIT {safe_limit}"
    )


@frappe.whitelist()
def sql_sanitised_allowlist_and_mapping(order_by, direction):
    if direction not in ("ASC", "DESC"):
        frappe.throw("Invalid direction")
    columns = {"date": "transaction_date", "total": "grand_total"}
    column = columns[order_by]
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(f"SELECT name FROM `tabSales Order` ORDER BY {column} {direction}")


def internal_sql_helper(table_clause, name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(f"SELECT name FROM `tabSales Order` WHERE {table_clause} = '{name}'")


@frappe.whitelist()
def sql_raw_query_param(raw_query):
    # ruleid: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql(raw_query)


@frappe.whitelist()
def sql_parameterised_scalar_value(name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.sql("SELECT name FROM `tabSales Order` WHERE name = %s", name)


@frappe.whitelist()
def multisql_parameterised_keyword_reversed(name):
    # ok: frappe-taint-whitelisted-sql-injection
    return frappe.db.multisql(
        values=(name,),
        sql_dict={"mariadb": "SELECT name FROM `tabItem` WHERE name = %s"},
    )


@frappe.whitelist()
def unguarded_set_value(name, status):
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def unguarded_set_single_value():
    value = frappe.form_dict.get("value")
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_single_value("Portal Settings", "default_role", value)


@frappe.whitelist()
def unguarded_db_delete(name):
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.delete("Sales Order", {"name": name})


@frappe.whitelist()
def unguarded_doc_db_set(name, note):
    doc = frappe.get_doc("Sales Order", name)
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    doc.db_set("remarks", note)


@frappe.whitelist()
def unguarded_doc_db_set_tainted_doc_only(name):
    doc = frappe.get_doc("Sales Order", name)
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    doc.db_set("status", "Closed")


@frappe.whitelist()
def guarded_set_value_only_for(name, status):
    frappe.only_for("System Manager")
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def guarded_set_value_has_permission(name, status):
    frappe.has_permission("Sales Order", "write", doc=name, throw=True)
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def guarded_db_delete_has_permission_if_throw(name):
    if not frappe.has_permission("Sales Order", "delete"):
        frappe.throw("Not permitted")
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.delete("Sales Order", {"name": name})


@frappe.whitelist()
def guarded_doc_db_set_check_permission(name, note):
    doc = frappe.get_doc("Sales Order", name)
    doc.check_permission("write")
    # ok: frappe-taint-whitelisted-db-write-bypass
    doc.db_set("remarks", note)


@frappe.whitelist()
def unrelated_doctype_set_value(name, status):
    frappe.has_permission("Customer", "write", throw=True)
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def unrelated_doc_check_permission_db_set(parent_name, name, note):
    parent = frappe.get_doc("Customer", parent_name)
    parent.check_permission("write")
    doc = frappe.get_doc("Sales Order", name)
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    doc.db_set("remarks", note)


@frappe.whitelist()
def ignored_has_permission_set_value(name, status):
    frappe.has_permission("Sales Order", "write")
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def late_permission_check_db_delete(name):
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.delete("Sales Order", {"name": name})
    frappe.only_for("System Manager")


def internal_db_write_helper(doc, name, status):
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_single_value("Portal Settings", "default_role", status)
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.delete("Sales Order", {"name": name})
    # ok: frappe-taint-whitelisted-db-write-bypass
    doc.db_set("status", status)


class SampleController:
    @frappe.whitelist()
    def approve_unguarded(self, reason):
        # ruleid: frappe-taint-whitelisted-db-write-bypass
        self.db_set("approval_reason", reason)

    @frappe.whitelist()
    def approve_guarded(self, reason):
        self.check_permission("write")
        # ok: frappe-taint-whitelisted-db-write-bypass
        self.db_set("approval_reason", reason)

    def internal_mark(self, reason):
        # ok: frappe-taint-whitelisted-db-write-bypass
        self.db_set("approval_reason", reason)


@frappe.whitelist()
def guarded_set_value_via_doc_check_permission(name, status):
    doc = frappe.get_doc("Sales Order", name)
    doc.check_permission("write")
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def guarded_set_value_keyword_dt_reversed(name, status):
    frappe.has_permission("Sales Order", "write", throw=True)
    # ok: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value(dn=name, dt="Sales Order", field="status", val=status)


@frappe.whitelist()
def conditional_permission_set_value(name, status, check):
    if check:
        frappe.has_permission("Sales Order", "write", throw=True)
    # ruleid: frappe-taint-whitelisted-db-write-bypass
    frappe.db.set_value("Sales Order", name, "status", status)


@frappe.whitelist()
def eval_param(expr):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return eval(expr)


@frappe.whitelist()
def exec_form_dict():
    code = frappe.form_dict.get("code")
    # ruleid: frappe-taint-whitelisted-template-or-eval
    exec(code)


@frappe.whitelist()
def safe_eval_param(expr):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return frappe.safe_eval(expr)


@frappe.whitelist()
def render_tainted_template(template_text):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template(template_text, {"company": "ACF"})


@frappe.whitelist()
def render_fstring_template(heading):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return render_template(f"<h1>{heading}</h1>", {})


@frappe.whitelist()
def render_hardcoded_template_tainted_context(customer_name):
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template("templates/emails/order.html", {"customer": customer_name})


@frappe.whitelist()
def safe_eval_hardcoded_code_tainted_locals(amount):
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.safe_eval("amount * 2", eval_locals={"amount": amount})


@frappe.whitelist()
def render_allowlisted_template(template_path, customer_name):
    if template_path not in ("templates/a.html", "templates/b.html"):
        frappe.throw("Invalid template")
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template(template_path, {"customer": customer_name})


def internal_template_and_eval_helper(expr, template_text):
    # ok: frappe-taint-whitelisted-template-or-eval
    eval(expr)
    # ok: frappe-taint-whitelisted-template-or-eval
    exec(expr)
    # ok: frappe-taint-whitelisted-template-or-eval
    frappe.safe_eval(expr)
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template(template_text, {})


@frappe.whitelist()
def render_keyword_reversed_safe(customer_name):
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template(context={"customer": customer_name}, template="templates/order.html")


@frappe.whitelist()
def render_keyword_tainted(template_text):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return frappe.render_template(context={}, template=template_text)


@frappe.whitelist()
def safe_eval_keyword_reversed_safe(amount):
    # ok: frappe-taint-whitelisted-template-or-eval
    return frappe.safe_eval(eval_locals={"amount": amount}, code="amount * 2")


@frappe.whitelist()
def safe_eval_keyword_tainted(expr):
    # ruleid: frappe-taint-whitelisted-template-or-eval
    return frappe.safe_eval(code=expr)


@frappe.whitelist()
def select_list_to_get_doc_direct_loop():
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_assigned_var():
    names = frappe.db.get_list("Sales Order", pluck="name")
    for name in names:
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_rows_to_get_cached_doc():
    rows = frappe.get_list("Sales Order", fields=["name"])
    for row in rows:
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_cached_doc("Sales Order", row.name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_dict_row_to_get_doc():
    rows = frappe.get_list("Sales Order", fields=["name"])
    for row in rows:
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", row["name"])
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_with_has_permission_read():
    frappe.has_permission("Sales Order", "read", throw=True)
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_with_keyword_ptype_read():
    frappe.has_permission("Sales Order", ptype="read", throw=True)
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_with_only_for():
    frappe.only_for("System Manager")
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_with_check_permission_read():
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        doc.check_permission("read")
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_with_cast_and_check_permission_read():
    names = frappe.get_list("Sales Order", pluck="name")
    for name in names:
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        order = cast("SalesOrder", frappe.get_doc("Sales Order", name))
        order.check_permission("read")
        _ = order.grand_total


@frappe.whitelist()
def select_list_to_get_doc_select_perm_insufficient():
    frappe.has_permission("Sales Order", "select", throw=True)
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_unrelated_doctype_perm():
    frappe.has_permission("Customer", "read", throw=True)
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_to_get_doc_check_select_only():
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        doc.check_permission("select")
        _ = doc.grand_total


def internal_select_list_to_get_doc_helper():
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_comprehension_to_get_doc():
    return [
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        frappe.get_doc("Sales Order", name)
        for name in frappe.get_list("Sales Order", pluck="name")
    ]


@frappe.whitelist()
def select_list_indexed_to_get_doc():
    names = frappe.get_list("Sales Order", pluck="name", limit=1)
    # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
    return frappe.get_doc("Sales Order", names[0])


@frappe.whitelist()
def select_list_row_get_to_get_doc():
    for row in frappe.get_list("Sales Order", fields=["name"]):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", row.get("name"))
        _ = doc.grand_total


@frappe.whitelist()
def select_list_default_check_permission_is_read():
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        doc.check_permission()
        _ = doc.grand_total


@frappe.whitelist()
def select_list_if_not_has_permission_read_throw():
    if not frappe.has_permission("Sales Order", "read"):
        frappe.throw("Not permitted")
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ok: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_ignored_has_permission_read():
    frappe.has_permission("Sales Order", "read")
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_conditional_has_permission_read(check):
    if check:
        frappe.has_permission("Sales Order", "read", throw=True)
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total


@frappe.whitelist()
def select_list_check_permission_on_unrelated_doc():
    other = frappe.get_doc("Customer", "CUST-001")
    other.check_permission("read")
    for name in frappe.get_list("Sales Order", pluck="name"):
        # ruleid: frappe-taint-whitelisted-select-list-to-get-doc
        doc = frappe.get_doc("Sales Order", name)
        _ = doc.grand_total
