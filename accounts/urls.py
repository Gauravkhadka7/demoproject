from django.urls import path
from . views import login_view, register_view, logout_view, esewa_payment, payment_success, payment_failure

app_name = 'accounts'

urlpatterns = [
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("logout/", logout_view, name="logout"),
    path("payment/", esewa_payment, name="payment"),
    path("payment/success/", payment_success, name="payment_success"),
    path("payment/failure/", payment_failure, name="payment_failure"),
]