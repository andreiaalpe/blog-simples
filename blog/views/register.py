# blog\views\register.py

from django.shortcuts import render, redirect
from django.contrib import messages
from blog.forms import RegisterForm


def register(request):

    # Impede o cadastro de usuários já autenticados
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(
        request.POST or None,
        request.FILES or None
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(
                request, 'Cadastro realizado com sucesso! Faça seu login.')
            return redirect('login')

    return render(
        request,
        'register.html',
        {
            'form': form,
            'page_title': 'Criar conta',
        }
    )
