from django.db.models import Q

from django.shortcuts import render

from ..models import Post



def search(request):

    q = request.GET.get('q', '').strip()

    posts = Post.objects.none()


    if q:

        posts = (

            Post.objects

            .filter(

                Q(title__icontains=q) |

                Q(summary__icontains=q) |

                Q(textbody__icontains=q),

                is_active=True,

            )

            .order_by('-created_at')

        )


    return render(request, 'search.html', {

        'q': q,

        'posts': posts,

        'page_title': 'Resultados da Pesquisa',

    })