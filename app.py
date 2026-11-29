from datetime import datetime, date
from flask import Flask, render_template, request, jsonify
from database import init_db, add_transaction, get_dashboard, get_customer_ledger, get_transactions, reverse_transaction
from voice_parser import parse_utterance

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ledger")
def ledger_page():
    return render_template("ledger.html")


@app.route("/summary")
def summary_page():
    return render_template("summary.html")


@app.get("/api/dashboard")
def dashboard_api():
    return jsonify(get_dashboard())


@app.get("/api/transactions")
def transactions_api():
    return jsonify({"transactions": get_transactions()})


@app.get("/api/ledger/<path:customer_name>")
def customer_ledger_api(customer_name):
    return jsonify(get_customer_ledger(customer_name))


@app.post("/api/parse")
def parse_api():
    payload = request.get_json(silent=True) or {}
    text = (payload.get("text") or "").strip()
    if not text:
        return jsonify({"ok": False, "error": "Please speak or enter a transaction."}), 400
    parsed = parse_utterance(text)
    return jsonify(parsed)


@app.post("/api/transactions")
def create_transaction_api():
    payload = request.get_json(silent=True) or {}
    required = ["customer", "amount", "type"]
    missing = [field for field in required if payload.get(field) in (None, "")]
    if missing:
        return jsonify({"ok": False, "error": "Missing: " + ", ".join(missing)}), 400

    try:
        amount = round(float(payload["amount"]), 2)
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Amount must be a number."}), 400

    if amount <= 0:
        return jsonify({"ok": False, "error": "Amount must be greater than zero."}), 400

    tx_type = payload["type"]
    if tx_type not in {"credit", "cash", "payment", "expense"}:
        return jsonify({"ok": False, "error": "Unsupported transaction type."}), 400

    customer = str(payload["customer"]).strip()
    if tx_type == "expense" and not customer:
        customer = "Shop Expense"
    if not customer:
        return jsonify({"ok": False, "error": "Customer or description is required."}), 400

    result = add_transaction(
        customer=customer,
        item=str(payload.get("item", "")).strip(),
        quantity=payload.get("quantity"),
        amount=amount,
        tx_type=tx_type,
        note=str(payload.get("note", "")).strip(),
    )
    return jsonify({"ok": True, **result})


@app.post("/api/transactions/<int:transaction_id>/undo")
def undo_transaction_api(transaction_id):
    result = reverse_transaction(transaction_id)
    if not result["ok"]:
        return jsonify(result), 404
    return jsonify(result)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "application": "HisabSaathi"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
