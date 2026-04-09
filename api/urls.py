from django.urls import path
from.views import *
app_name = 'api'

urlpatterns = [
    path('',index,name='home'),
    path('create/',create,name='create'),
    path('delete/slug:slug/',delete,name='delete'),
    path('detail/slug:slug/',detail,name='detail'), 
]
