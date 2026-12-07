# blog/templatetags/blog_tags.py

from django import template
from blog.models import Post

register = template.Library()


@register.simple_tag
def random_posts(limit=5, exclude=None):
    return Post.objects.random(limit, exclude)


@register.simple_tag
def recent_posts(limit=5, exclude=None):
    return Post.objects.recent(limit, exclude)


@register.simple_tag
def search_posts(term, limit=5, exclude=None):
    return Post.objects.search(term, limit, exclude)


@register.simple_tag
def random_posts_by_author(author, limit=5, exclude=None):
    return Post.objects.random_by_author(author, limit, exclude)


@register.simple_tag
def recent_posts_by_author(author, limit=5, exclude=None):
    return Post.objects.recent_by_author(author, limit, exclude)


@register.simple_tag
def most_commented_posts(limit=5, exclude=None):
    return Post.objects.most_commented(limit, exclude)


@register.simple_tag
def most_viewed_posts(limit=5, exclude=None, days=None):
    return Post.objects.most_viewed(limit, exclude, days)


@register.simple_tag
def minus_viewed_posts(limit=5, exclude=None, days=None):
    return Post.objects.minus_viewed(limit, exclude, days)
