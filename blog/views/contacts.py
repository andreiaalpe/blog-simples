# blog/views/contacts.py

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from ..forms import ContactForm
import logging

logger = logging.getLogger(__name__)


def contacts(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save()  # salva no banco

            try:
                send_mail(
                    subject=f'[Contato do Blog] {contact.subject}',
                    message=(
                        f'Nome: {contact.name}\n'
                        f'E-mail: {contact.email}\n'
                        f'Data: {contact.created_at:%d/%m/%Y %H:%M}\n\n'
                        f'{contact.message}'
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                )
            except Exception:

                # A mensagem já está salva no banco; só o e-mail falhou, então, gera log
                logger.exception(
                    'Falha ao enviar e-mail de contato (id=%s)', contact.pk)

            messages.success(
                request, 'Mensagem enviada com sucesso! Obrigado pelo contato.')

            # padrão PRG: evita reenvio ao atualizar a página
            return redirect('contacts')

    else:

        initial = {}
        if request.user.is_authenticated:
            initial = {
                'name': request.user.name or request.user.username,
                'email': request.user.email,
            }
        form = ContactForm(initial=initial)

    return render(
        request,
        'contacts.html',
        {
            'form': form,
            'page_title': 'Faça Contato'
        }
    )
