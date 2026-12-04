# blog/views/post_detail.py

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import render, get_object_or_404, redirect
from ..forms import CommentForm
from ..models import Post


def post_detail(request, id):
    post = get_object_or_404(
        Post.objects.select_related('user'),
        id=id,
        is_active=True,
    )

    form = None
    comments = None

    if post.allow_comments:

        if request.method == 'POST':
            if not request.user.is_authenticated:
                messages.error(request, 'Você precisa estar logado para comentar.')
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
        'page_title': post.title,   
    })