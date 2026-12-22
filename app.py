import os
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from database import init_db, save_message, get_recent_messages, clear_chat, get_faqs, get_all_faq_records, save_faq_record, delete_faq_record
from chatbot import find_best_answer
app = Flask(__name__)
app.secret_key = os.environ.get("KEC_SECRET_KEY")
ADMIN_PASSWORD = os.environ.get("KEC_ADMIN_PASSWORD")

if not app.secret_key or not ADMIN_PASSWORD:
    raise RuntimeError(
        "Set KEC_SECRET_KEY and KEC_ADMIN_PASSWORD environment variables."
    )
def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapped
init_db()
@app.route("/")
@app.route("/assistant")
def assistant():
    return render_template("assistant.html", page="assistant")

@app.route("/dashboard")
@app.route("/about")
def retired_pages():
    return redirect(url_for("assistant"))

@app.route("/knowledge")
def knowledge():
    return render_template("knowledge.html", page="knowledge")
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        if request.form.get("password", "") == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin_dashboard"))
        error = "Incorrect password. Please try again."
    return render_template("admin_login.html", error=error, page="admin")

@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin.html", page="admin", records=get_all_faq_records())

@app.route("/api/admin/faqs", methods=["POST"])
@admin_required
def admin_save_faq():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    answer = (data.get("answer") or "").strip()
    category = (data.get("category") or "General").strip()
    source_url = (data.get("source_url") or "").strip()
    faq_id = data.get("id")
    if not question or not answer:
        return jsonify({"error": "Question and answer are required."}), 400
    if len(question) > 500 or len(answer) > 5000 or len(category) > 80:
        return jsonify({"error": "Please shorten one or more fields."}), 400
    if source_url and not source_url.startswith(("https://", "http://")):
        return jsonify({"error": "Source URL must begin with http:// or https://"}), 400
    save_faq_record(question, answer, category, source_url, faq_id)
    return jsonify({"status": "saved"})

@app.route("/api/admin/faqs/<int:faq_id>", methods=["DELETE"])
@admin_required
def admin_delete_faq(faq_id):
    delete_faq_record(faq_id)
    return jsonify({"status": "deleted"})

@app.route("/api/health")
def health(): return jsonify({"status":"ok","message":"KEC Connect is running"})
@app.route("/api/chat", methods=["POST"])
def chat():
    data=request.get_json(silent=True) or {}; q=(data.get("message") or "").strip()
    if not q: return jsonify({"error":"Please enter a question."}),400
    if len(q)>1000: return jsonify({"error":"Please keep your question under 1000 characters."}),400
    answer,source=find_best_answer(q,get_faqs()); save_message("user",q); save_message("assistant",answer)
    return jsonify({"answer":answer,"source":source})
@app.route("/api/history")
def history(): return jsonify(get_recent_messages(50))
@app.route("/api/clear", methods=["POST"])
def clear(): clear_chat(); return jsonify({"status":"cleared"})
@app.route("/api/faqs")
def faqs(): return jsonify(get_faqs())
if __name__ == "__main__": app.run(host="127.0.0.1", port=5000, debug=False)
