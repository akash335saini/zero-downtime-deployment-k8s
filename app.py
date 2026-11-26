import os
import platform
import time
from datetime import datetime, timezone
import psutil
from flask import Flask, jsonify, render_template

app = Flask(__name__)

# Application Metadata (can be overridden via environment variables in CI/CD)
APP_VERSION = os.getenv("APP_VERSION", "1.0")
GIT_COMMIT = os.getenv("GIT_COMMIT", "a8f92c1")
APP_ENV = os.getenv("APP_ENV", "production")
START_TIME = time.time()


@app.route("/")
def index():
    """Renders the service status dashboard."""
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    """1. Health check endpoint for load balancers / orchestrators."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": round(time.time() - START_TIME, 2)
    }), 200


@app.route("/api/version", methods=["GET"])
def version():
    """2. Build and release version metadata."""
    return jsonify({
        "service": "core-api-gateway",
        "version": APP_VERSION,
        "git_commit": GIT_COMMIT,
        "python_version": platform.python_version()
    }), 200


@app.route("/api/environment", methods=["GET"])
def environment():
    """3. Runtime and host environment details."""
    return jsonify({
        "environment": APP_ENV,
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "architecture": platform.machine(),
        "port": int(os.getenv("PORT", 5000))
    }), 200


@app.route("/api/metrics", methods=["GET"])
def metrics():
    """4. System resource telemetry (CPU, Memory, Disk)."""
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return jsonify({
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "memory": {
            "total_mb": round(memory.total / (1024 * 1024), 2),
            "used_mb": round(memory.used / (1024 * 1024), 2),
            "percent": memory.percent
        },
        "disk_percent": disk.percent
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
