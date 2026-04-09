from django.shortcuts import render, redirect
from .models import Article

# Create your views here.
def index(request):
    articles = Article.objects.all()
    context = {
        'articles': articles
    }
    return render(request, 'index.html', context)

def create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        Article.objects.create(title=title, content=content)
        return redirect('articles:home')
    return render(request, 'create.html')

def delete(request, slug):
    article = Article.objects.get(slug=slug)
    article.delete()
    return redirect('articles:home')
   

def detail(request, slug):
    article = Article.objects.get(slug=slug)
    context = {
        'article': article
    }
    return render(request, 'detail.html', context)

def update(request, slug):
    article = Article.objects.get(slug=slug)
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        article.title = title
        article.content = content
        article.save()
        return redirect('articles:home')
    context = {
        'article': article
    }
    return render(request, 'update.html', context)

def payment_success(request):
    return render(request, 'success.html')

def payment_failure(request):
    return render(request, 'failure.html')