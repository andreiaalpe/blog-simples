# blog/management/commands/setup_groups.py

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

APP = 'blog'

# Nenhum grupo recebe 'delete': só o superusuário apaga de verdade.
GROUPS = {
    'Administradores': {
        'user':    ['add', 'change', 'view'],
        'post':    ['add', 'change', 'view'],
        'comment': ['add', 'change', 'view'],
        'contact': ['add', 'change', 'view'],
    },
    'Autores': {
        'post': ['add', 'change', 'view'],
    },
    'Moderadores': {
        'comment': ['change', 'view'],
    },
}


class Command(BaseCommand):
    help = 'Cria/atualiza os grupos e suas permissões (sem delete).'

    def handle(self, *args, **options):
        for group_name, models in GROUPS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            codenames = [
                f'{action}_{model}'
                for model, actions in models.items()
                for action in actions
            ]
            perms = Permission.objects.filter(
                content_type__app_label=APP,
                codename__in=codenames,
            )
            if perms.count() != len(codenames):
                self.stderr.write(self.style.WARNING(
                    f'{group_name}: faltam permissões. Rodou o migrate?'
                ))
            group.permissions.set(perms)   # substitui o que estava marcado antes
            self.stdout.write(self.style.SUCCESS(
                f'{group_name}: {perms.count()} permissões'
            ))