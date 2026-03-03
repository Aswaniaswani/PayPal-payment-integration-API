from django.urls import path
from .views import create_payment, execute_payment, payment_cancel

urlpatterns = [
    path('paypal/create/', create_payment),
    path('paypal/execute/', execute_payment),
    path('paypal/cancel/', payment_cancel),
]