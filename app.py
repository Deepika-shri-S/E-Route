
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for
)

from config import Config

from backend.database import (
    initialize_database,
    get_dashboard_stats,
    get_recent_orders
)

from backend.auth import (
    verify_admin,
    verify_agent
)

from backend.admin import (
    create_order,
    get_all_orders,
    get_unassigned_orders,
    get_all_agents,
    assign_order,
    get_monitor_data,
    get_report_data
)

from backend.agent import (
    get_agent_deliveries,
    get_agent_history,
    get_agent_stats,
    update_delivery_status
)

from backend.route_service import optimize_delivery_route


# =====================================
# APPLICATION CONFIGURATION
# =====================================

app = Flask(__name__)
app.config.from_object(Config)


# =====================================
# AUTHENTICATION CHECKS
# =====================================

def admin_required():
    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


def agent_required():
    return (
        "user_id" in session
        and session.get("role") == "agent"
    )


# =====================================
# HOME / LOGIN
# =====================================

@app.route("/")
def home():

    if "user_id" in session:

        if session.get("role") == "admin":
            return redirect(url_for("admin_dashboard"))

        elif session.get("role") == "agent":
            return redirect(url_for("agent_dashboard"))

    return render_template("login.html")


# =====================================
# LOGIN API
# =====================================

@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    password = data.get("password", "")
    role = data.get("role", "")

    if not username or not password or role not in ["admin", "agent"]:
        return jsonify({
            "success": False,
            "message": "Please enter valid login details."
        }), 400

    if role == "admin":
        user = verify_admin(username, password)
    else:
        user = verify_agent(username, password)

    if user is None:
        return jsonify({
            "success": False,
            "message": "Invalid username or password."
        }), 401

    session.clear()

    if role == "admin":
        session["user_id"] = user["admin_id"]
    else:
        session["user_id"] = user["agent_id"]

    session["role"] = role
    session["name"] = user["full_name"]

    return jsonify({
        "success": True,
        "message": "Login successful!",
        "redirect": (
            "/admin/dashboard"
            if role == "admin"
            else "/agent/dashboard"
        )
    })


# =====================================
# ADMIN DASHBOARD
# =====================================

@app.route("/admin/dashboard")
def admin_dashboard():

    if not admin_required():
        return redirect(url_for("home"))

    stats = get_dashboard_stats()
    recent_orders = get_recent_orders()

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_orders=recent_orders,
        admin_name=session.get("name", "Administrator")
    )


# =====================================
# ADMIN - MANAGE ORDERS
# =====================================

@app.route("/admin/orders")
def admin_orders():

    if not admin_required():
        return redirect(url_for("home"))

    return render_template(
        "admin/orders.html",
        orders=get_all_orders(),
        agents=get_all_agents(),
        admin_name=session.get("name", "Administrator")
    )


# =====================================
# ADMIN - CREATE ORDER API
# =====================================

@app.route("/api/admin/orders", methods=["POST"])
def add_order():

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    data = request.get_json(silent=True) or {}

    customer_name = data.get("customer_name", "").strip()
    customer_phone = data.get("customer_phone", "").strip()
    delivery_address = data.get("delivery_address", "").strip()

    try:
        order_amount = float(data.get("order_amount", 0))

        if not customer_name or not delivery_address:
            raise ValueError()

        if order_amount < 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Please enter valid order details."
        }), 400

    success, message = create_order(
        customer_name,
        customer_phone,
        delivery_address,
        order_amount
    )

    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 500

    return jsonify({
        "success": True,
        "message": message
    }), 201


# =====================================
# ADMIN - ASSIGN ORDERS PAGE
# =====================================

@app.route("/admin/assign-orders")
def admin_assign_orders():

    if not admin_required():
        return redirect(url_for("home"))

    return render_template(
        "admin/assign_orders.html",
        orders=get_unassigned_orders(),
        agents=get_all_agents(),
        admin_name=session.get("name", "Administrator")
    )


# =====================================
# ADMIN - ASSIGN ORDER API
# =====================================

@app.route("/api/admin/assign-order", methods=["POST"])
def admin_assign_order():

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin login required."
        }), 401

    data = request.get_json(silent=True) or {}

    try:
        order_id = int(data.get("order_id"))
        agent_id = int(data.get("agent_id"))

        if order_id <= 0 or agent_id <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Please select a valid order and agent."
        }), 400

    success, message = assign_order(order_id, agent_id)

    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 400

    return jsonify({
        "success": True,
        "message": message
    })


# =====================================
# ADMIN - MONITOR DELIVERIES
# =====================================

@app.route("/admin/monitor")
def admin_monitor():

    if not admin_required():
        return redirect(url_for("home"))

    return render_template(
        "admin/monitor.html",
        deliveries=get_monitor_data(),
        admin_name=session.get("name", "Administrator")
    )


# =====================================
# ADMIN - REPORTS
# =====================================

@app.route("/admin/reports")
def admin_reports():

    if not admin_required():
        return redirect(url_for("home"))

    report = get_report_data()

    return render_template(
        "admin/reports.html",
        stats=report["order_stats"],
        agent_reports=report["agent_stats"],
        admin_name=session.get("name", "Administrator")
    )


# =====================================
# AGENT DASHBOARD
# =====================================

@app.route("/agent/dashboard")
def agent_dashboard():

    if not agent_required():
        return redirect(url_for("home"))

    agent_id = session["user_id"]
    stats = get_agent_stats(agent_id)

    return render_template(
        "agent/dashboard.html",
        stats=stats,
        agent_name=session.get("name", "Delivery Agent")
    )


# =====================================
# AGENT - MY DELIVERIES
# =====================================

@app.route("/agent/deliveries")
def agent_deliveries():

    if not agent_required():
        return redirect(url_for("home"))

    agent_id = session["user_id"]

    return render_template(
        "agent/deliveries.html",
        deliveries=get_agent_deliveries(agent_id),
        agent_name=session.get("name", "Delivery Agent")
    )


# =====================================
# AGENT - UPDATE DELIVERY STATUS API
# =====================================

@app.route("/api/agent/update-status", methods=["POST"])
def agent_update_status():

    if not agent_required():
        return jsonify({
            "success": False,
            "message": "Agent login required."
        }), 401

    data = request.get_json(silent=True) or {}

    try:
        order_id = int(data.get("order_id"))

        if order_id <= 0:
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Invalid order ID."
        }), 400

    new_status = data.get("status", "").strip()
    remarks = data.get("remarks", "").strip() or None

    allowed_statuses = [
        "In Progress",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid delivery status."
        }), 400

    success, message = update_delivery_status(
        session["user_id"],
        order_id,
        new_status,
        remarks
    )

    if not success:
        return jsonify({
            "success": False,
            "message": message
        }), 400

    return jsonify({
        "success": True,
        "message": message
    })


# =====================================
# AGENT - OPTIMIZE ROUTE PAGE
# =====================================

@app.route("/agent/optimize-route")
def agent_optimize_route():

    if not agent_required():
        return redirect(url_for("home"))

    return render_template(
        "agent/optimize_route.html",
        agent_name=session.get("name", "Delivery Agent")
    )


# =====================================
# AGENT - OPTIMIZE ROUTE API
# =====================================

@app.route("/api/agent/optimize-route", methods=["POST"])
def agent_optimize_route_api():

    if not agent_required():
        return jsonify({
            "success": False,
            "message": "Agent login required."
        }), 401

    result = optimize_delivery_route(session["user_id"])

    if not result.get("success"):
        return jsonify(result), 400

    return jsonify(result)


# =====================================
# AGENT - DELIVERY HISTORY
# =====================================

@app.route("/agent/history")
def agent_history():

    if not agent_required():
        return redirect(url_for("home"))

    agent_id = session["user_id"]

    return render_template(
        "agent/history.html",
        history=get_agent_history(agent_id),
        agent_name=session.get("name", "Delivery Agent")
    )


# =====================================
# LOGOUT
# =====================================

@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("home"))


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    initialize_database()

    print("E-Route database initialized successfully!")
    print("E-Route server is starting...")

    app.run(debug=True)
