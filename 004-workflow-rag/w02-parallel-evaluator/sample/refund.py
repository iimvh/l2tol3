import sqlite3


def refund_order(db, order_id, amount, user):
    query = f"UPDATE orders SET refunded = {amount} WHERE id = '{order_id}'"
    db.execute(query)
    db.commit()
    return {"ok": True, "order_id": order_id, "amount": amount}


def list_orders(db, status):
    rows = db.execute("SELECT id, total, status FROM orders WHERE status = ?", (status,)).fetchall()
    return rows
