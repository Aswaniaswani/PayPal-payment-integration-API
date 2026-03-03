from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Payment
import paypalrestsdk

# PayPal configuration
paypalrestsdk.configure({
    "mode": settings.PAYPAL_MODE,  # sandbox or live
    "client_id": settings.PAYPAL_CLIENT_ID,
    "client_secret": settings.PAYPAL_CLIENT_SECRET,
})

# ---------------- CREATE PAYMENT ----------------
@api_view(['POST'])
def create_payment(request):
    amount = request.data.get('amount')
    currency = request.data.get('currency', 'USD')

    payment = paypalrestsdk.Payment({
        "intent": "sale",
        "payer": {
            "payment_method": "paypal"
        },
        "redirect_urls": {
            "return_url": request.build_absolute_uri('/api/paypal/execute/'),
            "cancel_url": request.build_absolute_uri('/api/paypal/cancel/')
        },
        "transactions": [{
            "item_list": {
                "items": [{
                    "name": "item",
                    "sku": "item",
                    "price": str(amount),
                    "currency": currency,
                    "quantity": 1
                }]
            },
            "amount": {
                "total": str(amount),
                "currency": currency
            },
            "description": "This is the payment transaction description."
        }]
    })

    if payment.create():
        # Save payment in DB
        Payment.objects.create(
            platform='PayPal',
            amount=amount,
            order_id=payment.id,
            payment_id=payment.id,
            status='Pending'
        )

        # Get approval URL
        for link in payment.links:
            if link.rel == "approval_url":
                return Response({
                    "approval_url": str(link.href)
                })

    return Response({
        "error": payment.error
    }, status=400)


# ---------------- EXECUTE PAYMENT ----------------
@api_view(['GET'])
def execute_payment(request):
    payment_id = request.GET.get('paymentId')
    payer_id = request.GET.get('PayerID')

    payment = paypalrestsdk.Payment.find(payment_id)

    if payment.execute({"payer_id": payer_id}):
        try:
            payment_record = Payment.objects.get(payment_id=payment_id)
            payment_record.status = 'Completed'
            payment_record.save()
        except Payment.DoesNotExist:
            pass

        return Response({
            "status": "Payment executed successfully"
        })

    return Response({
        "error": payment.error
    }, status=400)


# ---------------- CANCEL PAYMENT ----------------
@api_view(['GET'])
def payment_cancel(request):
    return Response({
        "status": "Payment cancelled"
    })
