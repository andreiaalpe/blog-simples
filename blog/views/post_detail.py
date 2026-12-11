# blog/views/post_detail.py

import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.db.models import F
from django.shortcuts import render, get_object_or_404, redirect
from ..forms import CommentForm
from ..models import Post


# Intervalo mínimo entre duas contagens de visualização do mesmo post em segundos
VIEW_INTERVAL = settings.VIEW_INTERVAL * 60


def register_view(request, post):
    """
    Incrementa Post.views no máximo uma vez a cada VIEW_INTERVAL
    para o mesmo visitante (controlado pela sessão).    
    """

    now = time.time()

    # Chaves da sessão são sempre strings (JSON), por isso str(post.id)
    viewed = request.session.get('viewed_posts', {})
    last_view = viewed.get(str(post.id), 0)

    if now - last_view < VIEW_INTERVAL:
        return

    # Incremento atômico direto no banco
    Post.objects.filter(pk=post.pk).update(views=F('views') + 1)

    viewed[str(post.id)] = now

    # Limpa registros expirados para a sessão não crescer indefinidamente
    viewed = {k: v for k, v in viewed.items() if now - v < VIEW_INTERVAL}

    # Reatribui o dicionário para o Django perceber a alteração
    request.session['viewed_posts'] = viewed


def post_detail(request, id):
    post = get_object_or_404(
        Post.objects.select_related('user'),
        id=id,
        is_active=True,
    )

    # Conta a visita apenas em acessos de leitura (não no envio de comentário)
    if request.method == 'GET':
        register_view(request, post)

    form = None
    comments = None

    if post.allow_comments:

        if request.method == 'POST':
            if not request.user.is_authenticated:
                messages.error(
                    request, 'Você precisa estar logado para comentar.')
                return redirect_to_login(request.path)

            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.post = post
                comment.user = request.user
                comment.save()
                messages.success(request, 'Comentário publicado!')
                return redirect(f'{request.path}#comments')
        else:
            form = CommentForm()

        comments = post.comments.filter(is_active=True).select_related('user')

    elif request.method == 'POST':
        messages.error(request, 'Os comentários estão desativados neste post.')
        return redirect(request.path)

    return render(request, 'post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form,
        'page_title': post.title
    })
