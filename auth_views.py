from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy

class InspetecLoginView(LoginView):
    template_name = "registration/login.html"

    def get_success_url(self):
        return reverse_lazy("home")
