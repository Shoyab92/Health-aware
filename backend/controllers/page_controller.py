"""Server-rendered page handlers (Jinja templates)."""
from flask import g, redirect, render_template, session

from backend.middleware.auth import current_user, page_admin_required, page_login_required


def root():
    user = current_user()
    if user:
        return redirect("/admin" if user.get("role") == "admin" else "/home")
    return redirect("/login")


def login_page():
    if current_user():
        return redirect("/home")
    return render_template("login.html")


def signup_page():
    return render_template("signup.html")


@page_login_required
def home_page():
    user = g.current_user
    return render_template(
        "home.html",
        user_name=user.get("name", ""),
        user_email=user.get("email", ""),
        user_role=user.get("role", "user"),
    )


@page_login_required
def chatbot_page():
    user = g.current_user
    return render_template(
        "chatbot.html",
        user_name=user.get("name", ""),
        user_role=user.get("role", "user"),
    )


@page_login_required
def doctors_page():
    return render_template("doctors.html")


@page_login_required
def doctors_recommend_page():
    return render_template("doctors_recommend.html")


@page_login_required
def doctor_detail_page(doctor_id: str):
    return render_template("doctor_detail.html", doctor_id=doctor_id)


@page_login_required
def analytics_page():
    return render_template("analytics.html")


@page_login_required
def about_page():
    return render_template("about.html")


@page_login_required
def know_more_page():
    return render_template("know_more.html")


@page_login_required
def contact_page():
    return render_template("contact.html")


@page_admin_required
def admin_page():
    return render_template("admin.html")


@page_admin_required
def edit_disease_page(disease_id: str):
    return render_template("edit_disease.html", disease_id=disease_id)


@page_admin_required
def edit_doctor_page(doctor_id: str):
    return render_template("edit_doctor.html", doctor_id=doctor_id)


def logout():
    session.clear()
    return redirect("/login")
