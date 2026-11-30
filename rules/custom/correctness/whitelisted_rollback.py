import frappe


@frappe.whitelist()
def create(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		return {"success": False}


@frappe.whitelist()
def create_with_savepoint(payload):
	frappe.db.savepoint("create")
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback(save_point="create")
		return {"success": False}


def not_an_endpoint():
	try:
		pass
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()


@frappe.whitelist()
def create_chained(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback(chain=True)
		return {"success": False}


@frappe.whitelist()
def create_or_report(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception as error:
		if payload.get("quiet"):
			# ruleid: frappe-whitelisted-full-rollback
			frappe.db.rollback()
		return {"success": False, "message": str(error)}


@frappe.whitelist()
def create_with_savepoint_chained(payload):
	frappe.db.savepoint("create")
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback(save_point="create", chain=True)
		return {"success": False}


@frappe.whitelist()
def start_afresh(payload):
	try:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		frappe.get_doc(payload).insert()
	except Exception:
		return {"success": False}


# A re-raised error reaches Frappe, which rolls the whole request back in any case.
@frappe.whitelist()
def create_or_raise(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		raise


@frappe.whitelist()
def create_or_raise_logged(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception as error:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		frappe.log_error("create failed")
		raise frappe.ValidationError("create failed") from error


@frappe.whitelist()
def create_raising_one_error(payload):
	try:
		frappe.get_doc(payload).insert()
	except frappe.DuplicateEntryError:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		return {"success": False}
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		raise


@frappe.whitelist()
def start_afresh_then_fail(payload):
	try:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		frappe.get_doc(payload).insert()
	except Exception:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		return {"success": False}


# frappe.throw raises, so the request is rolled back as for a re-raise (erpnext/setup/demo.py).
@frappe.whitelist()
def create_or_throw(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ok: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		frappe.log_error("create failed")
		frappe.throw("Could not create the document.", title="Create failed")


# The rule cannot tell this raise, made only sometimes, from one that always follows the rollback.
@frappe.whitelist()
def create_raising_sometimes(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# todoruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		if payload.get("strict"):
			raise
		return {"success": False}


# A throw made only sometimes has the same blind spot as the conditional raise above.
@frappe.whitelist()
def create_throwing_sometimes(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# todoruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		if payload.get("strict"):
			frappe.throw("Could not create the document.")
		return {"success": False}


@frappe.whitelist
def create_bare_decorator(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		return {"success": False}


# The shape of frappe/email/queue.py's unsubscribe: a try with an else or finally clause.
@frappe.whitelist()
def create_once(payload):
	try:
		frappe.get_doc(payload).insert()
	except frappe.DuplicateEntryError:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
	else:
		frappe.db.commit()


@frappe.whitelist()
def create_and_tidy(payload):
	try:
		frappe.get_doc(payload).insert()
	except Exception:
		# ruleid: frappe-whitelisted-full-rollback
		frappe.db.rollback()
		return {"success": False}
	finally:
		frappe.clear_cache()
