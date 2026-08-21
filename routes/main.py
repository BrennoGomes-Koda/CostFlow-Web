from flask import Blueprint, render_template

from routes.auth import login_required
from services.dashboard_service import DashboardService

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
@login_required
def home():
    dashboard = DashboardService.get_dashboard()
    return render_template("home.html", dashboard=dashboard)
