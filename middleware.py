from django.shortcuts import redirect
from django.urls import reverse

class BloquearAdminNoSiteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        path = request.path

        # Se não estiver autenticado, deixa seguir
        if not user.is_authenticated:
            return self.get_response(request)

        # Se estiver no admin, deixa passar
        if path.startswith("/admin"):
            return self.get_response(request)

        # Se for usuário staff tentando acessar o site, manda para o admin
        if user.is_staff:
            return redirect("/admin/")

        return self.get_response(request)