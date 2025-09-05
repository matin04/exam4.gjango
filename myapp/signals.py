from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import User, Profile

@receiver(post_save, sender=User)
def create_profile_and_send_email(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        send_mail(
            subject="Добро пожаловать!",
            message=f"Привет, {instance.username}! Ваш аккаунт успешно создан.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email],
            fail_silently=True,
        )

@receiver(post_save, sender=Profile)
def profile_updated_email(sender, instance, created, **kwargs):
    if not created:  
        send_mail(
            subject="Ваш профиль обновлён",
            message=f"{instance.user.username}, ваш профиль был обновлён.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.user.email],
            fail_silently=True,
        )

