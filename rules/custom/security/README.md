# Frappe security rules

These rules identify explicit framework permission bypasses at remote-call
boundaries. Findings require authorisation review; they are not vulnerability
verdicts without confirming the surrounding access checks and data flow.

The shell rule checks interpolation operands, including f-strings and positional
or keyword `.format` arguments. Quoted arguments and simple local assignments
used in string concatenation have regression coverage; mixed unquoted arguments
and unsafe reassignments must still warn. This does not prove that an entire
shell command is safe or model arbitrary quoting wrappers.

The file-path rule recognises a narrow allowlist guard: membership in a tuple
of simple string literals, with `frappe.throw(...)` as the sole rejected-branch
statement. It does not treat a guard inside `try`/`except` as sanitisation, since
the exception may be caught. Dynamic allowlists, logging without termination,
and replacement paths after validation remain findings. Other validation forms
may still require manual review.

## Trust-boundary taint rules

`frappe_taint.yml` enforces external HTTP and `@frappe.whitelist` trust
boundaries with `mode: taint`. Internal helpers that take ordinary Python
arguments stay silent.

- `frappe-taint-whitelisted-set-user` flags caller-controlled input reaching
  `frappe.set_user`. It recognises a preceding `frappe.only_for(...)` call or a
  fixed literal tuple allowlist guard terminating in `frappe.throw(...)`.
- `frappe-taint-whitelisted-sql-injection` flags caller-controlled input
  flowing into the query argument of `frappe.db.sql` or `frappe.db.multisql`.
  Parameterised queries that pass caller input through the second argument or
  `values=` stay silent. It treats `cint`, `flt`, `int`, `float`,
  `frappe.db.escape`, fixed tuple allowlist guards, and static dictionary
  lookups as sanitisers.
- `frappe-taint-whitelisted-db-write-bypass` flags caller-controlled input
  reaching `frappe.db.set_value`, `frappe.db.set_single_value`,
  `frappe.db.delete`, or `doc.db_set` inside `@frappe.whitelist` without a
  preceding `frappe.only_for(...)`, matching `frappe.has_permission(..., throw=True)`,
  `if not frappe.has_permission(...): frappe.throw(...)`, or `doc.check_permission(...)`.
- `frappe-taint-whitelisted-template-or-eval` flags caller-controlled input
  reaching `eval`, `exec`, `frappe.safe_eval`, or the template argument of
  `frappe.render_template` and `render_template`. Hardcoded template paths with
  a tainted context dictionary and hardcoded `safe_eval` code with tainted
  `eval_locals` stay silent.
- `frappe-taint-whitelisted-select-list-to-get-doc` flags whitelisted endpoints
  that load a document via `frappe.get_doc` or `frappe.get_cached_doc` using
  rows or names returned by `frappe.get_list` or `frappe.db.get_list`. Because
  `get_list` checks only `select` permission, `get_doc` checks none, and
  `frappe.only_for(...)` checks only a role rather than DocType read access, the
  rule requires a matching `"read"` `frappe.has_permission(..., throw=True)`
  check or `doc.check_permission("read")` on the loaded document.

These taint rules are intra-procedural. Caller input passed through an
intermediate Python helper without reading `frappe.form_dict` or
`frappe.request` inside that helper is not traced across function boundaries.
