# blog/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from .models import User, Post, Contact, Comment


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'name', 'email')


class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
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
        # return User.all_objects.all()    # Apagados aparecem no Admin
        return User.objects.all()          # Apagados NÃO aparecem no Admin


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):

    list_display = ('title', 'user', 'created_at', 'is_active', 'allow_comments', 'is_deleted',)
    list_filter = ('is_active', 'allow_comments', 'is_deleted', 'created_at',)
    search_fields = ('title', 'summary', 'textbody', 'user__name',)
    ordering = ('-created_at',)

    def get_queryset(self, request):
        # return Post.all_objects.all()    # Apagados aparecem no Admin
        return Post.objects.all()          # Apagados NÃO aparecem no Admin


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'status', 'created_at', 'is_deleted')
    list_filter = ('status', 'is_deleted', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)
    list_editable = ('status',)
    date_hierarchy = 'created_at'

    def get_queryset(self, request):
        # return Contact.all_objects.all()    # Apagados aparecem no Admin
        return Contact.objects.all()          # Apagados NÃO aparecem no Admin


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):

    list_display = ('short_text', 'user', 'post', 'created_at', 'is_active', 'is_deleted',)
    list_filter = ('is_active', 'is_deleted', 'created_at',)
    search_fields = ('text', 'user__name', 'user__username', 'post__title',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    list_editable = ('is_active',)
    date_hierarchy = 'created_at'
    autocomplete_fields = ('user', 'post',)
    actions = ['hide', 'show']

    def get_queryset(self, request):
        # return Comment.all_objects.all()    # Apagados aparecem no Admin
        return Comment.objects.all()          # Apagados NÃO aparecem no Admin

    @admin.display(description='comentário')
    def short_text(self, obj):
        return obj.text[:60]

    @admin.action(description='Ocultar selecionados')
    def hide(self, request, queryset):
        queryset.update(is_active=False)

    @admin.action(description='Exibir selecionados')
    def show(self, request, queryset):
        queryset.update(is_active=True)

    # Soft delete nos botões "Excluir" do Admin (opcional, ver nota abaixo)
    def delete_model(self, request, obj):
        obj.is_deleted = True
        obj.save(update_fields=['is_deleted'])

    def delete_queryset(self, request, queryset):
        queryset.update(is_deleted=True)
