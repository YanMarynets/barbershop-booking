from django.urls import reverse_lazy
from django.views import generic

from users.forms import UserRegistrationForm


class RegisterView(generic.CreateView):
    form_class = UserRegistrationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("login")
