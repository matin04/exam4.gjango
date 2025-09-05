from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import User

@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    if created and instance.is_active:  # факат баъди верификатсия
        send_mail(
            "Хуш омадед!",
            f"Салом {instance.username}, шумо муваффақона сабти ном шудед 🎉",
            settings.EMAIL_HOST_USER,
            [instance.email],
            fail_silently=True,
        )

