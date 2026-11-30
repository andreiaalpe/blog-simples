# core\urls.py

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LogoutView
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

# Já vai sumir
from django.contrib.sites.models import Site

urlpatterns = [
    # Painel administrativo
    path('admin/', admin.site.urls),

    # Adiciona as URLS de 'blog' ao projeto
    path('', include('blog.urls')),

    # Logout / Sair da conta
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),

    # Fluxo da recuperação da senha
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='password/reset.html',
            email_template_name='password/reset_email.html',
            subject_template_name='password/reset_subject.txt'
        ),
        name='password_reset'
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password/reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'password-reset/confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='password/reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password/reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]

# URL da imagem do usuário, servida pelo Django, em desenvolvimento.
# Em produção, a imagem é servida pelo provedor.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
