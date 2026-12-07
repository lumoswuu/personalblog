import markdown as md
from rest_framework import serializers

from .models import Post, Project, Tag


def render_markdown(text: str) -> str:
    return md.markdown(
        text or "",
        extensions=["fenced_code", "tables", "sane_lists", "toc"],
        output_format="html5",
    )


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["name", "slug"]


class PostListSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Post
        fields = ["id", "title", "slug", "summary", "cover_url", "tags", "published_at"]


class PostDetailSerializer(PostListSerializer):
    content_html = serializers.SerializerMethodField()

    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ["content", "content_html", "updated_at"]

    def get_content_html(self, obj: Post) -> str:
        return render_markdown(obj.content)


class ProjectSerializer(serializers.ModelSerializer):
    location = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "description",
            "tech_stack",
            "repo_url",
            "demo_url",
            "cover_url",
            "location",
            "is_featured",
        ]

    def get_location(self, obj: Project):
        if not obj.location:
            return None
        return {"lng": obj.location.x, "lat": obj.location.y}
