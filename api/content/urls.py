from django.urls import path

from . import views

urlpatterns = [
    path("posts/", views.PostListView.as_view(), name="post-list"),
    path("posts/<str:slug>/", views.PostDetailView.as_view(), name="post-detail"),
    path("projects/", views.ProjectListView.as_view(), name="project-list"),
    path("tags/", views.TagListView.as_view(), name="tag-list"),
]
