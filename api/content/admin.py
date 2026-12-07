from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin

from .models import Post, Project, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "published_at", "updated_at"]
    list_filter = ["status", "tags"]
    search_fields = ["title", "summary", "content"]
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ["tags"]
    date_hierarchy = "published_at"
    fieldsets = [
        (None, {"fields": ["title", "slug", "summary", "cover_url"]}),
        ("正文", {"fields": ["content"]}),
        ("发布", {"fields": ["status", "published_at", "tags"]}),
    ]


@admin.register(Project)
class ProjectAdmin(GISModelAdmin):
    list_display = ["title", "is_featured", "sort_order", "created_at"]
    list_filter = ["is_featured"]
    search_fields = ["title", "summary", "description"]
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = [
        (None, {"fields": ["title", "slug", "summary", "cover_url"]}),
        ("详情", {"fields": ["description", "tech_stack"]}),
        ("链接", {"fields": ["repo_url", "demo_url"]}),
        ("展示", {"fields": ["location", "is_featured", "sort_order"]}),
    ]
