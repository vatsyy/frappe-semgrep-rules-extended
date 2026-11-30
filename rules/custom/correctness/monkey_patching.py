import erpnext.controllers.taxes_and_totals as taxes
import frappe
import frappe.utils
import pypika
from frappe import conf, flags, permissions
from frappe import local as request_local
from frappe.model.document import Document as BaseDocument
from frappe.permissions import has_permission
from frappe.utils import cint

# A plain import: Frappe's upstream rule matches only names bound by `from X import Y`.
# ruleid: frappe-monkey-patching-any-import
frappe.log_error = print

# ruleid: frappe-monkey-patching-any-import
frappe.utils.now = lambda: "2026-01-01 00:00:00"

# ruleid: frappe-monkey-patching-any-import
taxes.get_itemised_tax = lambda *args: {}

# ruleid: frappe-monkey-patching-any-import
pypika.queries.Selectable.__getattr__ = lambda table, name: name

# A from-import: reported on the assignment, where upstream reports the import line.
# ruleid: frappe-monkey-patching-any-import
permissions.has_permission = lambda *args, **kwargs: True

# ruleid: frappe-monkey-patching-any-import
has_permission.xyz = lambda: True

# ruleid: frappe-monkey-patching-any-import
BaseDocument.run_method = lambda self, method, *args, **kwargs: None


def patch_inside_a_function(fake):
	# ruleid: frappe-monkey-patching-any-import
	frappe.sendmail = fake


def patch_with_a_local_import():
	import erpnext

	# ruleid: frappe-monkey-patching-any-import
	erpnext.get_default_company = lambda: "Test Company"


def patch_the_database_connection(counting_sql, noop):
	# ruleid: frappe-monkey-patching-any-import
	frappe.db.sql = counting_sql
	# ruleid: frappe-monkey-patching-any-import
	frappe.db.commit = noop


def replace_request_state(fake):
	# Replacing a request-local proxy itself is a patch; writing its attributes is not.
	# ruleid: frappe-monkey-patching-any-import
	frappe.flags = fake
	# ruleid: frappe-monkey-patching-any-import
	frappe.local = fake


def request_state(doc, settings):
	# Frappe's request-local proxies (frappe/__init__.py) hold state, not behaviour.
	# ok: frappe-monkey-patching-any-import
	frappe.flags.in_import = True
	# ok: frappe-monkey-patching-any-import
	frappe.flags.currency_precision.rounding = 2
	# ok: frappe-monkey-patching-any-import
	frappe.local.response_headers = {}
	# ok: frappe-monkey-patching-any-import
	frappe.local.flags.ignore_permissions = True
	# ok: frappe-monkey-patching-any-import
	frappe.conf.developer_mode = 0
	# ok: frappe-monkey-patching-any-import
	frappe.form_dict.limit = 20
	# ok: frappe-monkey-patching-any-import
	frappe.response.filename = "report.csv"
	# ok: frappe-monkey-patching-any-import
	frappe.session.user = "Administrator"
	# ok: frappe-monkey-patching-any-import
	frappe.job.after_job = None
	# The same proxies imported by name (frappe/modules/patch_handler.py imports conf).
	# ok: frappe-monkey-patching-any-import
	conf.developer_mode = 0
	# ok: frappe-monkey-patching-any-import
	flags.in_patch = True
	# ok: frappe-monkey-patching-any-import
	request_local.session.data.csrf_token = "token"
	# Data attributes of the request's Database connection (frappe/database/database.py).
	# ok: frappe-monkey-patching-any-import
	frappe.db.auto_commit_on_many_writes = 1
	# ok: frappe-monkey-patching-any-import
	frappe.db.MAX_WRITES_PER_TRANSACTION = 4
	# ok: frappe-monkey-patching-any-import
	frappe.db._disable_transaction_control = 1
	# Documents and locals are not imported names.
	# ok: frappe-monkey-patching-any-import
	doc.status = "Closed"
	# ok: frappe-monkey-patching-any-import
	settings.default_company = "Test Company"
	# ok: frappe-monkey-patching-any-import
	frappe.local.response["type"] = "download"


def rebind_an_imported_name(value):
	# Semgrep resolves a from-imported name to its dotted path (frappe.utils.cint), so a plain
	# rebinding would look like an attribute write on frappe without the rule's own check.
	# ok: frappe-monkey-patching-any-import
	cint = int(value)
	return cint


class Controller(BaseDocument):
	def validate(self):
		# ok: frappe-monkey-patching-any-import
		self.status = "Draft"
