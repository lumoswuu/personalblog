from django.contrib.gis.db.models import PointField
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


def _unique_slug(model, value: str, instance_pk=None) -> str:
    """为中文标题生成可用的唯一 slug，重复时追加 -2、-3。"""
    base = slugify(value, allow_unicode=True) or "item"
    candidate = base
    index = 2
    queryset = model.objects.all()
    if instance_pk:
        queryset = queryset.exclude(pk=instance_pk)
    while queryset.filter(slug=candidate).exists():
        candidate = f"{base}-{index}"
        index += 1
    return candidate


class Tag(models.Model):
    name = models.CharField("名称", max_length=50, unique=True)
    slug = models.SlugField("Slug", max_length=50, unique=True, allow_unicode=True, blank=True)

    class Meta:
        verbose_name = "标签"
        verbose_name_plural = "标签"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(Tag, self.name, self.pk)
        super().save(*args, **kwargs)


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "草稿"
        PUBLISHED = "published", "已发布"

    title = models.CharField("标题", max_length=200)
    slug = models.SlugField("Slug", max_length=200, unique=True, allow_unicode=True, blank=True)
    summary = models.CharField("摘要", max_length=300, blank=True)
    content = models.TextField("正文（Markdown）")
    cover_url = models.URLField("封面图 URL", blank=True)
    tags = models.ManyToManyField(Tag, verbose_name="标签", blank=True, related_name="posts")
    status = models.CharField(
        "状态", max_length=10, choices=Status.choices, default=Status.DRAFT
    )
    published_at = models.DateTimeField("发布时间", default=timezone.now)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = "文章"
        ordering = ["-published_at"]
        indexes = [models.Index(fields=["status", "-published_at"])]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(Post, self.title, self.pk)
        super().save(*args, **kwargs)


class Project(models.Model):
    title = models.CharField("项目名称", max_length=200)
    slug = models.SlugField("Slug", max_length=200, unique=True, allow_unicode=True, blank=True)
    summary = models.CharField("一句话简介", max_length=300, blank=True)
    description = models.TextField("详细介绍（Markdown）", blank=True)
    tech_stack = models.JSONField("技术栈", default=list, blank=True)
    repo_url = models.URLField("仓库地址", blank=True)
    demo_url = models.URLField("在线地址", blank=True)
    cover_url = models.URLField("封面图 URL", blank=True)
    # PostGIS 字段：存项目所在地或研究区中心点，GIS 岗可直接讲这个设计
    location = PointField("位置", null=True, blank=True, srid=4326)
    is_featured = models.BooleanField("首页推荐", default=False)
    sort_order = models.IntegerField("排序", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "项目"
        verbose_name_plural = "项目"
        ordering = ["sort_order", "-created_at"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slug(Project, self.title, self.pk)
        super().save(*args, **kwargs)
