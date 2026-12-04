# blog\context_processors.py

from django.contrib.sites.shortcuts import get_current_site          

# Todas as chaves declaradas aqui são contextos globais para todos os templates.

def site_globals(request):
    site = get_current_site(request)
    return {
        'ownername': 'Joca da Silva',   # Nome do proprietário(a) do site
        'show_aside': True,             # Se `False`, `<aside>` é ocultado
        'site_name': site.name,         # Nome do site
        'site_domain': site.domain,     # Domínio do site
    }