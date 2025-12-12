# controllers/home_controller.py

from flask import Blueprint, render_template, request
import uuid

home_bp = Blueprint("home", __name__)

@home_bp.route("/")
def index():
    # Equivalente a: return View();
    # Renderiza templates/home/index.html
    return render_template("home/index.html")


@home_bp.route("/privacy")
def privacy():
    # Equivalente a: return View();
    # Renderiza templates/home/privacy.html
    return render_template("home/privacy.html")


@home_bp.route("/error")
def error():
    """
    Equivalente a:
        return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
    En Flask no tenemos eso por defecto, así que generamos un request_id simple.
    """
    request_id = str(uuid.uuid4())
    # Renderiza templates/home/error.html con una variable request_id
    return render_template("home/error.html", request_id=request_id)
