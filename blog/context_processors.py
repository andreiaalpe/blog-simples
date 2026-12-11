# blog\context_processors.py

from django.contrib.sites.models import Site
from django.conf import settings


def site_globals(request):
    site = Site.objects.get_current()
    return {
        'ownername': settings.OWNERNAME,
        'show_aside': True,
        'site_name': site.name,
        'site_domain': site.domain
    }
