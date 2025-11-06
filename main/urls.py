from django.urls import path
from . import views

app_name = "main"

urlpatterns = [
    path('', views.post_list, name="post_list"),
    path('post/create/', views.post_create, name='post_create'),
    path('post/<int:post_id>/edit/', views.post_edit, name='post_edit'),
    path('post/<int:post_id>/delete/', views.post_delete, name='post_delete'),
    path('<slug:category_slug>', views.post_list, name="post_list_by_category"),
    path('<int:id>/<slug:slug>', views.post_detail, name="post_detail"),
]
