import random
import time

from flask import Flask, g, jsonify, render_template, request, Response
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Gauge, Histogram,
                               generate_latest)

app = Flask(__name__)

# ---------- Prometheus metrics ----------
REQUESTS = Counter("app_http_requests_total", "Total HTTP requests",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("app_http_request_duration_seconds", "Request latency in seconds",
                    ["endpoint"], buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5))
IN_PROGRESS = Gauge("app_requests_in_progress", "Requests currently being processed")
TASKS = Gauge("app_tasks_total", "Number of tasks stored in the app")

tasks = []
next_id = 1
TASKS.set(0)


@app.before_request
def start_timer():
    g.start = time.time()
    if request.path != "/metrics":
        IN_PROGRESS.inc()
        g.counted = True


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        REQUESTS.labels(request.method, endpoint, response.status_code).inc()
        LATENCY.labels(endpoint).observe(time.time() - g.start)
    return response


@app.teardown_request
def end_request(exc):
    if getattr(g, "counted", False):
        IN_PROGRESS.dec()


# ---------- Pages and API ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    return jsonify(tasks)


@app.route("/api/tasks", methods=["POST"])
def add_task():
    global next_id
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify(error="text is required"), 400
    task = {"id": next_id, "text": text}
    next_id += 1
    tasks.append(task)
    TASKS.set(len(tasks))
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    TASKS.set(len(tasks))
    return jsonify(deleted=task_id)


@app.route("/api/slow")
def slow():
    time.sleep(random.uniform(0.6, 1.5))
    return jsonify(message="slow response")


@app.route("/api/error")
def error():
    return jsonify(error="simulated server error"), 500


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
