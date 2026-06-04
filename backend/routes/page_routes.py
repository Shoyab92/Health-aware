from flask import Blueprint

from backend.controllers import page_controller


page_bp = Blueprint("pages", __name__)

page_bp.add_url_rule("/", view_func=page_controller.root)
page_bp.add_url_rule("/login", view_func=page_controller.login_page)
page_bp.add_url_rule("/signup", view_func=page_controller.signup_page)
page_bp.add_url_rule("/home", view_func=page_controller.home_page)
page_bp.add_url_rule("/chatbot", view_func=page_controller.chatbot_page)
page_bp.add_url_rule("/doctors", view_func=page_controller.doctors_page)
page_bp.add_url_rule("/doctors/recommend", view_func=page_controller.doctors_recommend_page)
page_bp.add_url_rule("/doctors/<doctor_id>", view_func=page_controller.doctor_detail_page)
page_bp.add_url_rule("/analytics", view_func=page_controller.analytics_page)
page_bp.add_url_rule("/about", view_func=page_controller.about_page)
page_bp.add_url_rule("/know_more", view_func=page_controller.know_more_page)
page_bp.add_url_rule("/contact", view_func=page_controller.contact_page)
page_bp.add_url_rule("/admin", view_func=page_controller.admin_page)
page_bp.add_url_rule("/edit_disease", view_func=page_controller.admin_page)
page_bp.add_url_rule("/edit_disease/<disease_id>", view_func=page_controller.edit_disease_page)
page_bp.add_url_rule("/edit_doctor/<doctor_id>", view_func=page_controller.edit_doctor_page)
page_bp.add_url_rule("/logout", view_func=page_controller.logout)
