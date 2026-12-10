import frappe
import redis


def bad_lpop_for_loop(queue):
    cache = frappe.cache
    items = []
    # ruleid: frappe-cache-lpop-buffered-to-list
    for _ in range(100):
        raw = cache.lpop(queue)
        if raw is None:
            break
        items.append(raw)
    return items


def bad_lpop_while_loop(queue):
    items = []
    # ruleid: frappe-cache-lpop-buffered-to-list
    while raw := frappe.cache.lpop(queue):
        items.append(raw)
    return items


def bad_lpop_direct_append(queue):
    items = []
    # ruleid: frappe-cache-lpop-buffered-to-list
    for _ in range(10):
        items.append(frappe.cache.lpop(queue))
    return items


def bad_lpop_listcomp(queue):
    # ruleid: frappe-cache-lpop-buffered-to-list
    return [frappe.cache.lpop(queue) for _ in range(10)]


def ok_lpop_generator(queue):
    cache = frappe.cache
    # ok: frappe-cache-lpop-buffered-to-list
    for _ in range(100):
        raw = cache.lpop(queue)
        if raw is None:
            return
        yield raw


def ok_lpop_immediate_process(queue, handle):
    cache = frappe.cache
    # ok: frappe-cache-lpop-buffered-to-list
    for _ in range(100):
        raw = cache.lpop(queue)
        if raw is None:
            break
        handle(raw)


def bad_deferred_insert_call(records):
    # ruleid: frappe-deferred-insert-usage
    frappe.deferred_insert("API Log", records)


def bad_deferred_insert_method(doc):
    # ruleid: frappe-deferred-insert-usage
    doc.deferred_insert()


def bad_deferred_insert_import():
    # ruleid: frappe-deferred-insert-usage
    from frappe.deferred_insert import save_to_db

    # ruleid: frappe-deferred-insert-usage
    return save_to_db


def ok_redis_list_flush(doc, queue, payload):
    # ok: frappe-deferred-insert-usage
    frappe.cache.rpush(queue, payload)
    # ok: frappe-deferred-insert-usage
    doc.db_insert(ignore_if_duplicate=True)


def bad_narrow_redis_connection_error(queue, payload):
    # ruleid: frappe-redis-narrow-connection-error
    try:
        frappe.cache.rpush(queue, payload)
    except redis.exceptions.ConnectionError:
        return False
    return True


def bad_narrow_redis_connection_error_tuple(queue, payload):
    # ruleid: frappe-redis-narrow-connection-error
    try:
        frappe.cache.rpush(queue, payload)
    except (redis.exceptions.ConnectionError, OSError) as err:
        return err
    return None


def ok_broad_redis_error(queue, payload):
    # ok: frappe-redis-narrow-connection-error
    try:
        frappe.cache.rpush(queue, payload)
    except redis.exceptions.RedisError:
        return False
    return True


def ok_stdlib_connection_error(fn):
    # ok: frappe-redis-narrow-connection-error
    try:
        fn()
    except ConnectionError:
        return False
    return True
