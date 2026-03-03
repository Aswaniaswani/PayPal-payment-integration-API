from django.db import models

class Payment(models.Model):
    PLATFORM_CHOICES = [
        ('Stripe', 'Stripe'),
        ('PayPal', 'PayPal'),
        ('Razorpay', 'Razorpay'),
        ('GooglePay', 'Google Pay'),
    ]

    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    order_id = models.CharField(max_length=100, unique=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.platform} - {self.order_id}"