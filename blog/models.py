# blog\models.py

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import AbstractUser, UserManager as BaseUserManager
from django.templatetags.static import static
import uuid
from django.db.models import Q, Count
from datetime import timedelta


def profile_image_path(instance, filename):

    # Obtém a extensão original do arquivo
    extension = filename.rsplit('.', 1)[-1].lower()

    # Gera um nome único para a imagem
    filename = f'{uuid.uuid4().hex}.{extension}'

    return f'profiles/{filename}'


class UserManager(BaseUserManager):
    # Garante que 'User' apagado `is_deleted=True` nunca seja usado
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class User(AbstractUser):
    # Usuário personalizado

    # Remove os campos de 'name' originais
    first_name = None
    last_name = None

    # Substituímos pelo campo 'name'
    name = models.CharField('Nome', max_length=100)

    # Data de nascimento
    birth_date = models.DateField('Data de nascimento', null=True, blank=True)

    # Thumbnail
    image = models.ImageField(
        'Foto de perfil', upload_to=profile_image_path, null=True, blank=True)

    # Dados adicionais
    metadata = models.TextField('Informações', null=True, blank=True)

    # Soft delete
    is_deleted = models.BooleanField('Excluído', default=False)

    objects = UserManager()             # Por padrão, só 'User' não apagado
    # Permite acesso irrestrito, incluindo 'User' apagado
    all_objects = models.Manager()

    # Se não tem imagem de perfil, usa a imagem padrão
    # Use `user.image_url` para esse recurso
    @property
    def image_url(self):
        if self.image and hasattr(self.image, 'url'):
            return self.image.url
        return static('img/anonimous.jpg')

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

    def save(self, *args, **kwargs):

        # Recupera a imagem atualmente armazenada
        old_image = None

        if self.pk:
            old_image = User.all_objects.filter(
                pk=self.pk
            ).values_list('image', flat=True).first()

        # Salva o usuário e a nova imagem
        super().save(*args, **kwargs)

        # Remove a imagem anterior, caso tenha sido substituída
        if old_image and old_image != self.image.name:
            self.image.storage.delete(old_image)

    def __str__(self):
        return self.name


class PostQuerySet(models.QuerySet):
    """Consultas reutilizáveis para as <aside> do site."""

    def _prepare(self, exclude=None):
        # Somente posts ativos; select_related evita query extra ao mostrar o autor
        qs = self.filter(is_active=True).select_related('user')
        if exclude is not None:
            qs = qs.exclude(pk=getattr(exclude, 'pk', exclude))
        return qs

    # X posts aleatórios
    def random(self, limit=5, exclude=None):
        return self._prepare(exclude).order_by('?')[:limit]

    # X posts mais recentes
    def recent(self, limit=5, exclude=None):
        return self._prepare(exclude).order_by('-created_at')[:limit]

    # X posts que contenham a palavra/sentença (LIKE), mais recentes primeiro
    def search(self, term, limit=5, exclude=None):
        term = (term or '').strip()
        if not term:
            return self.none()
        return self._prepare(exclude).filter(
            Q(title__icontains=term)
            | Q(summary__icontains=term)
            | Q(textbody__icontains=term)
        ).order_by('-created_at')[:limit]

    # X posts aleatórios de um autor (instância de User ou id)
    def random_by_author(self, author, limit=5, exclude=None):
        return self._prepare(exclude).filter(user=author).order_by('?')[:limit]

    # X posts mais recentes de um autor
    def recent_by_author(self, author, limit=5, exclude=None):
        return self._prepare(exclude).filter(
            user=author
        ).order_by('-created_at')[:limit]

    # X posts mais comentados
    def most_commented(self, limit=5, exclude=None):
        return self._prepare(exclude).annotate(
            total_comments=Count(
                'comments',
                filter=Q(comments__is_deleted=False, comments__is_active=True)
            )
        ).filter(
            total_comments__gt=0
        ).order_by('-total_comments', '-created_at')[:limit]

    # X posts mais vistos
    def most_viewed(self, limit=5, exclude=None, days=None):
        qs = self._prepare(exclude)
        if days:
            # Opcional: só posts criados nos últimos X dias
            qs = qs.filter(created_at__gte=timezone.now() -
                           timedelta(days=days))
        return qs.order_by('-views', '-created_at')[:limit]

    # X posts menos vistos
    def minus_viewed(self, limit=5, exclude=None, days=None):
        qs = self._prepare(exclude)
        if days:
            # Opcional: só posts criados nos últimos X dias
            qs = qs.filter(created_at__gte=timezone.now() -
                           timedelta(days=days))
        return qs.order_by('views', '-created_at')[:limit]


class PostManager(models.Manager.from_queryset(PostQuerySet)):
    # Mantém o filtro padrão: não apagados, autor não apagado, não agendados
    def get_queryset(self):
        return super().get_queryset().filter(
            is_deleted=False,
            user__is_deleted=False,
            created_at__lte=timezone.now()
        )


class Post(models.Model):

    # Chave estrangeira para a entidade 'User' do Django
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Autor'
    )

    # Modela a entidade 'Post'
    title = models.CharField('Título', max_length=127)
    summary = models.CharField('Resumo', max_length=255)
    created_at = models.DateTimeField('Criado em', default=timezone.now)
    thumbnail = models.URLField('Miniatura (URL)')
    textbody = models.TextField('Texto do post')
    views = models.IntegerField('Visualizações', default=0)
    is_active = models.BooleanField('Ativo', default=True)
    is_deleted = models.BooleanField('Excluído', default=False)
    allow_comments = models.BooleanField('Permitir comentários', default=True)

    objects = PostManager()         # Por padrão, só posts não apagados
    # Permite acesso irrestrito, incluindo posts apagados
    all_objects = models.Manager()

    class Meta:
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'

    def __str__(self):
        return self.title


class ContactManager(models.Manager):
    # Oculta somente contatos com `is_deleted=True`
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Contact(models.Model):
    STATUS_CHOICES = [
        ('recebido', 'Recebido'),
        ('lido', 'Lido'),
        ('respondido', 'Respondido'),
        ('apagado', 'Apagado'),
    ]

    created_at = models.DateTimeField('Data de envio', auto_now_add=True)
    name = models.CharField('Nome', max_length=100)
    email = models.EmailField('E-mail')
    subject = models.CharField('Assunto', max_length=150)
    message = models.TextField('Mensagem')
    status = models.CharField('Status', max_length=10,
                              choices=STATUS_CHOICES, default='recebido')
    is_deleted = models.BooleanField('Apagado?', default=False)

    objects = ContactManager()        # padrão (Admin, views, etc.)
    all_objects = models.Manager()    # traz tudo, inclusive apagados

    class Meta:
        verbose_name = 'Contato'
        verbose_name_plural = 'Contatos'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.subject} ({self.name})'


class CommentManager(models.Manager):
    """Manager padrão: esconde comentários com is_deleted=True (inclusive no Admin)."""

    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Comment(models.Model):
    post = models.ForeignKey(
        'Post', on_delete=models.CASCADE, related_name='comments'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments'
    )
    text = models.TextField('comentário', max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField('ativo', default=True)
    is_deleted = models.BooleanField('apagado', default=False)

    objects = CommentManager()
    all_objects = models.Manager()

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'comentário'
        verbose_name_plural = 'comentários'

    def __str__(self):
        return f'{self.user} em "{self.post}" ({self.created_at:%d/%m/%Y})'
