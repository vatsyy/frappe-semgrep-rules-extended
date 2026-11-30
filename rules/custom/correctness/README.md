# Frappe correctness rules

These rules detect framework-adjacent language mistakes and flag concrete
reliability risks for review. Keep `ERROR` findings limited to patterns whose
semantics are wrong regardless of data volume.

## Modernisation checks

`modernisation.yml` adds four advisory rules, with no automatic fixes:

| Rule | Coverage and intended response |
| --- | --- |
| `frappe-synchronous-browser-request` | Explicit `async: false` in `frappe.call`, `$.ajax` and `jQuery.ajax`. Move to asynchronous completion and error handling; removing the flag alone can break dependent code. |
| `frappe-requests-without-timeout` | Direct Requests HTTP methods with no timeout or `timeout=None`. Set appropriate connect/read timeouts. Calls forwarding unknown `**kwargs` are excluded unless `None` is explicit; custom sessions and wrappers are outside scope. |
| `frappe-read-modify-write` | Adjacent three-argument `frappe.db.get_value` and `frappe.db.set_value` calls that add or subtract from the same record and field, including an intervening `+=` or `-=`. Review atomic updates or transaction locking while preserving document hooks. Reads using `for_update` are outside this narrow pattern. |
| `frappe-enqueue-after-write` | Adjacent explicit database write/delete and `frappe.enqueue`/`enqueue_doc` calls inside a function. Review whether the job depends on the write, and defer until commit if it does. Covers omitted commit policy in ordinary functions and explicit `False` in functions or controllers. The upstream rule retains controller coverage for omitted policy. |

The transaction checks intentionally do not follow intervening operations,
helper calls or arbitrary document methods. Their absence does not establish
concurrency safety. Locks acquired elsewhere and jobs unrelated to the preceding
write can make a finding intentional. Immediate execution, unknown forwarded
enqueue options and explicit commit policies other than `False` are excluded.
Deferring enqueue until commit does not guarantee delivery if enqueue itself
fails after the database commits.

Run `make test SEMGREP='uv tool run --from semgrep==1.174.0 semgrep'` from the
repository root. Same-basename Python and JavaScript fixtures exercise both
reported patterns and their safe or deliberately unsupported neighbours.

## Python 3.14 compatibility

`tests/test_python314_compatibility.py` scans a dedicated fixture through the
complete custom rule tree. It requires clean parsing and retained findings for
PEP 695 type aliases and generics, deferred forward-reference annotations, and
exception clauses without brackets. It also verifies a bounded Requests call
remains unreported.

Template strings have a separate expected-failure fixture because Semgrep CE
1.174.0 partially parses the `t"..."` prefix when the Requests timeout rule is
active in the same module. The compatibility test makes that interaction
visible without claiming complete rule coverage. Remove the expected-failure
marker only after a qualified engine parses the fixture without Scan Health
warnings; an unexpected pass deliberately fails the suite and prompts review.

## Full rollback in a whitelisted method

`frappe-whitelisted-full-rollback` (`whitelisted_rollback.yml`, `WARNING`,
`LOW`) reports a `frappe.db.rollback(...)` without `save_point` in an `except`
branch of a `@frappe.whitelist` function, when the branch does not go on to
`raise` or `frappe.throw`. Frappe commits a POST, PUT, PATCH or DELETE request
whose method returns (`sync_database`, `frappe/app.py:445-446`), so the
rollback is needed, but a full one also discards whatever the caller or a test
wrote earlier in the transaction. A savepoint undoes only the method's own
writes. An error that leaves the method is rolled back by Frappe in any case
(`frappe/app.py:156-159`), so those branches are skipped.

The ellipsis before `raise` or `frappe.throw` also reaches one nested in an
`if`, so a branch that raises only sometimes passes unreported (`todoruleid` in
the fixture). A rollback in a helper the endpoint calls, and endpoints
registered by other means than the decorator, are outside the pattern.

Measured on 2026-11-30 across the bench apps (africa_cement_factory, erpnext,
frappe, karam_accounts): five matches, the same five sites an AST walk over the
same source finds; the three branches that raise or throw were skipped, among
them `erpnext/setup/demo.py:26`. The rule also reports the two full rollbacks
that the Africa Cement Factory Sales Order endpoints made before they moved to
savepoints.

## Monkey patching after any import

`frappe-monkey-patching-any-import` (`monkey_patching.yml`, `WARNING`,
`MEDIUM`) corrects Frappe's `frappe-monkey-patching-not-allowed`, which stays
unchanged in `rules/upstream/frappe/`. The upstream rule matches an attribute
assignment only after `from X import Y`, so `import frappe` followed by
`frappe.log_error = ...` passes; it misses `as` aliases; and it reports the
import line, so one `# nosemgrep` there silences every later patch through that
name. This rule binds the root name from `import X`, `import X as Y`,
`from X import Y` and `from X import Y as Z`, and reports the assignment itself.
It is a `WARNING` where upstream says `ERROR`, because most patches it finds are
deliberate and the pattern is not wrong in every case.

Writes to attributes of Frappe's request-local proxies (`frappe.local`,
`flags`, `conf`, `form_dict`, `response`, `session`, `job`) are state, not
patches, and are not reported, whether the proxy is reached through `frappe.`
or imported by name; replacing a proxy itself (`frappe.flags = ...`) is
reported. Of `frappe.db`, only the data attributes the `Database` class declares
(`auto_commit_on_many_writes`, `MAX_WRITES_PER_TRANSACTION`,
`_disable_transaction_control`) are exempt, so `frappe.db.sql = ...` is
reported. Documents and locals are not imported names, but a local that reuses
an imported name (a document called `repost` after `import repost`) is taken for
the import. `setattr`, augmented assignment and tuple targets are outside the
pattern.

The upstream `**/test_*.py` exclusion is kept. Across the bench apps,
`test_*.py` files hold 810 attribute writes on names their imports bind, in 163
files. 747 are the state idioms above. Of the other 63 (21 files), every one
sits inside a test, a helper or the `before_tests` hook, none at import time,
58 replace a function, constant, cache or hook for the duration of a test, and
5 are documents that reuse an imported name. Reporting them would add review
work without finding a defect.

The two rules overlap on the `from X import Y` shape: the same patch is
reported by upstream on the import line and by this rule on the assignment. On
2026-11-30 that was 7 of this rule's 73 findings outside tests, against 13
upstream findings on 8 assignments; the eighth is `conf.developer_mode = 0`,
which this rule treats as state. The overlap is accepted because only the
assignment line can be judged and suppressed one patch at a time, and it ends
when the correction is accepted upstream. A `# nosemgrep:
frappe-monkey-patching-not-allowed` does not silence this rule; name both IDs.
