from django.contrib.auth import logout
from django.shortcuts import redirect

class BlockedUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.user.is_blocked:
            logout(request)
            return redirect('blocked_user_page')  # Créez cette page pour informer l'utilisateur bloqué.
        return self.get_response(request)
