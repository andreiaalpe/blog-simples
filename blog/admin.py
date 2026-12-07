# blog/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from .models import User, Post, Contact, Comment


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------

def in_group(user, *names):
    """True se for superusuário ou estiver em algum dos grupos informados."""
    return user.is_superuser or user.groups.filter(name__in=names).exists()


class OnlySuperuserDeleteMixin:
    """Só o superusuário apaga de verdade (hard delete).

    Mesmo que alguém marque 'delete' nas permissões de um grupo, não vale.
    Os demais usam o campo `is_deleted` ou a ação 'Marcar como excluído'.
    """

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.action(description='Marcar como excluído (soft delete)', permissions=['change'])
def soft_delete(modeladmin, request, queryset):
    updated = queryset.update(is_deleted=True)
    modeladmin.message_user(request, f'{updated} item(ns) marcado(s) como excluído(s).')


# ---------------------------------------------------------------------------
# Usuários
# ---------------------------------------------------------------------------

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'name', 'email')


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User


@admin.register(User)
class UserAdmin(OnlySuperuserDeleteMixin, BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = ('username', 'name', 'email', 'is_staff', 'is_active', 'is_deleted',)
    list_filter = ('is_staff', 'is_active', 'is_deleted',)
    search_fields = ('username', 'name', 'email')
    ordering = ('username',)
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informações pessoais', {'fields': ('name', 'email', 'birth_date', 'image', 'metadata')}),
        ('Permissões', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions',)}),
        ('Datas importantes', {'fields': ('last_login', 'date_joined')}),
        ('Exclusão', {'fields': ('is_deleted',)}),
    )
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('username', 'name', 'email', 'password1', 'password2'), }),
    )

    def get_queryset(self, request):
        if request.user.is_superuser:
            return User.all_objects.all()                  # Superusuário vê também os apagados
        # Demais: sem apagados e sem superusuários (evita mexer na conta de um superusuário)
        return User.objects.filter(is_superuser=False)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser:
            # Impede que um Administrador vire superusuário ou se dê permissões avulsas.
            # `is_staff` passa a ser calculado pelos grupos (ver save_related).
            readonly += ['is_staff', 'is_superuser', 'user_permissions']
        return readonly

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)   # grava os grupos
        user = form.instance
        if not user.is_superuser:
            # Está em algum grupo => acessa o Admin. Sem grupo => não acessa.
            should_be_staff = user.groups.exists()
            if user.is_staff != should_be_staff:
                user.is_staff = should_be_staff
                user.save(update_fields=['is_staff'])


# ---------------------------------------------------------------------------
# Posts
# ---------------------------------------------------------------------------

@admin.register(Post)
class PostAdmin(OnlySuperuserDeleteMixin, admin.ModelAdmin):

    list_display = ('title', 'user', 'created_at', 'is_active', 'allow_comments', 'is_deleted',)
    list_filter = ('is_active', 'allow_comments', 'is_deleted', 'created_at',)
    search_fields = ('title', 'summary', 'textbody', 'user__name',)
    ordering = ('-created_at',)
    actions = [soft_delete]

    def get_queryset(self, request):
        user = request.user
        # all_objects: o PostManager esconde posts agendados, o que impediria editá-los aqui
        qs = Post.all_objects.select_related('user')
        if user.is_superuser:
            return qs                                      # Superusuário vê tudo
        qs = qs.filter(is_deleted=False)                   # Apagados NÃO aparecem no Admin
        if not in_group(user, 'Administradores'):
            qs = qs.filter(user=user)                      # Autores: só os próprios posts
        return qs

    def get_exclude(self, request, obj=None):
        if not in_group(request.user, 'Administradores'):
            return ('user',)                               # Autor não escolhe outro autor
        return super().get_exclude(request, obj)

    def save_model(self, request, obj, form, change):
        if obj.user_id is None:                            # Novo post de um Autor
            obj.user = request.user
        super().save_model(request, obj, form, change)


# ---------------------------------------------------------------------------
# Contatos
# ---------------------------------------------------------------------------

@admin.register(Contact)
class ContactAdmin(OnlySuperuserDeleteMixin, admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'status', 'created_at', 'is_deleted')
    list_filter = ('status', 'is_deleted', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)
    list_editable = ('status',)
    date_hierarchy = 'created_at'
    actions = [soft_delete]

    def get_queryset(self, request):
        if request.user.is_superuser:
            return Contact.all_objects.all()               # Superusuário vê também os apagados
        return Contact.objects.all()                       # Apagados NÃO aparecem no Admin


# ---------------------------------------------------------------------------
# Comentários
# ---------------------------------------------------------------------------

@admin.register(Comment)
class CommentAdmin(OnlySuperuserDeleteMixin, admin.ModelAdmin):

    list_display = ('short_text', 'user', 'post', 'created_at', 'is_active', 'is_deleted',)
    list_filter = ('is_active', 'is_deleted', 'created_at',)
    search_fields = ('text', 'user__name', 'user__username', 'post__title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    list_editable = ('is_active',)
    date_hierarchy = 'created_at'
    autocomplete_fields = ('user', 'post',)
    actions = ['hide', 'show', soft_delete]

    def get_queryset(self, request):
        if request.user.is_superuser:
            return Comment.all_objects.all()               # Superusuário vê também os apagados
        return Comment.objects.all()                       # Apagados NÃO aparecem no Admin

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if obj is not None:                                # Editando: post e autor ficam travados
            readonly += ['post', 'user']
        return readonly

    @admin.display(description='comentário')
    def short_text(self, obj):
        return obj.text[:60]

    @admin.action(description='Ocultar selecionados', permissions=['change'])
    def hide(self, request, queryset):
        queryset.update(is_active=False)

    @admin.action(description='Exibir selecionados', permissions=['change'])
    def show(self, request, queryset):
        queryset.update(is_active=True)