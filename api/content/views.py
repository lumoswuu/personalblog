from django.db.models import Q
from rest_framework import generics

from .models import Post, Project, Tag
from .serializers import (
    PostDetailSerializer,
    PostListSerializer,
    ProjectSerializer,
    TagSerializer,
)


class PostListView(generics.ListAPIView):
    """已发布文章列表，支持 ?tag= 与 ?q= 过滤。"""

    serializer_class = PostListSerializer

    def get_queryset(self):
        queryset = (
            Post.objects.filter(status=Post.Status.PUBLISHED)
            .prefetch_related("tags")
        )
        tag = self.request.query_params.get("tag")
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        keyword = self.request.query_params.get("q")
        if keyword:
            queryset = queryset.filter(
                Q(title__icontains=keyword) | Q(summary__icontains=keyword)
            )
        return queryset.distinct()


class PostDetailView(generics.RetrieveAPIView):
    serializer_class = PostDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return Post.objects.filter(status=Post.Status.PUBLISHED).prefetch_related("tags")


class ProjectListView(generics.ListAPIView):
    """项目列表，支持 ?featured=1 只取首页推荐。"""

    serializer_class = ProjectSerializer

    def get_queryset(self):
        queryset = Project.objects.all()
        if self.request.query_params.get("featured") in {"1", "true", "yes"}:
            queryset = queryset.filter(is_featured=True)
        return queryset


class TagListView(generics.ListAPIView):
    serializer_class = TagSerializer
    queryset = Tag.objects.all()
    pagination_class = None
