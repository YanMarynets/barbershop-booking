from django.contrib.auth import get_user_model
from django.db import transaction

from users.models import ClientProfile


class UserService:
    User = get_user_model()

    def create_client(
        self, username, email, password, first_name, last_name, phone_number
    ):
        with transaction.atomic():
            user = self.User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
            )
            ClientProfile.objects.create(user=user)
            return user
