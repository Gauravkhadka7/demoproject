from django.core.management.base import BaseCommand
from django.utils.text import slugify
from home.models import Article


class Command(BaseCommand):
    help = 'Fix articles with empty or invalid slugs'

    def handle(self, *args, **options):
        articles_fixed = 0
        articles_deleted = 0

        # Fix articles with empty slugs
        empty_slug_articles = Article.objects.filter(slug='')
        for article in empty_slug_articles:
            if article.title.strip():
                # Generate slug from title
                slug = slugify(article.title)
                base_slug = slug
                counter = 1
                while Article.objects.filter(slug=slug).exclude(id=article.id).exists():
                    slug = f"{base_slug}-{counter}"
                    counter += 1
                article.slug = slug
                article.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Fixed article "{article.title}" with slug "{article.slug}"')
                )
                articles_fixed += 1
            else:
                # Delete articles with no title
                article.delete()
                self.stdout.write(
                    self.style.WARNING(f'Deleted article with ID {article.id} (no title)')
                )
                articles_deleted += 1

        # Check for any other invalid slugs
        invalid_slug_articles = Article.objects.exclude(slug__regex=r'^[a-zA-Z0-9_-]+$')
        for article in invalid_slug_articles:
            slug = slugify(article.title or f"article-{article.id}")
            base_slug = slug
            counter = 1
            while Article.objects.filter(slug=slug).exclude(id=article.id).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            old_slug = article.slug
            article.slug = slug
            article.save()
            self.stdout.write(
                self.style.SUCCESS(f'Fixed invalid slug "{old_slug}" to "{article.slug}" for article "{article.title}"')
            )
            articles_fixed += 1

        self.stdout.write(
            self.style.SUCCESS(f'Command completed: {articles_fixed} articles fixed, {articles_deleted} articles deleted')
        )