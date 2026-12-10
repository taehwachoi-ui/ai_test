"""3층 구조: 콘텐츠 모델, 페이지 트리, 편집 규칙, API 응답 형태."""
import json

import pytest

pytestmark = [pytest.mark.structure, pytest.mark.django_db]


def test_page_tree(snapshot):
    from wagtail.core.models import Page

    tree = [
        f"{'  ' * (p.depth - 1)}{p.slug} [{type(p).__name__}] live={p.live}"
        for p in Page.objects.order_by("path").specific()
    ]
    assert tree == snapshot


def test_parent_child_rules(snapshot):
    """어떤 페이지 아래에 어떤 페이지를 만들 수 있는가 (subpage_types / parent_page_types)."""
    from wagtail.core.models import get_page_models

    rules = {
        model.__name__: sorted(m.__name__ for m in model.clean_subpage_models())
        for model in get_page_models()
        if model.__module__.startswith("bakerydemo.")
    }
    assert rules == snapshot


def test_content_counts(snapshot):
    from django.apps import apps

    labels = [
        "base.People", "base.FooterText", "breads.BreadPage", "breads.Country",
        "breads.BreadIngredient", "breads.BreadType", "blog.BlogPage",
        "locations.LocationPage", "wagtailimages.Image",
    ]
    assert {label: apps.get_model(label).objects.count() for label in labels} == snapshot


def test_create_and_publish_blog_post(client):
    """편집자 흐름: 새 글 작성(StreamField 포함) → 발행 → 공개 URL 에서 보임 → 목록에 노출."""
    from bakerydemo.blog.models import BlogIndexPage, BlogPage

    index = BlogIndexPage.objects.get()
    post = BlogPage(
        title="Harness Post",
        slug="harness-post",
        introduction="Harness intro",
        body=json.dumps([
            {"type": "heading_block", "value": {"heading_text": "Harness Heading", "size": "h2"}},
            {"type": "paragraph_block", "value": "<p>Harness paragraph</p>"},
        ]),
    )
    index.add_child(instance=post)
    post.save_revision().publish()

    page = client.get("/blog/harness-post/").content.decode("utf-8")
    assert "Harness Heading" in page
    assert "Harness paragraph" in page
    assert "/blog/harness-post/" in client.get("/blog/").content.decode("utf-8")


def test_unpublish_hides_page(client):
    from bakerydemo.breads.models import BreadPage

    bread = BreadPage.objects.get(slug="anpan")
    bread.unpublish()
    assert client.get("/breads/anpan/").status_code == 404


def test_api_page_detail_shape(client, snapshot):
    listing = client.get("/api/v2/pages/?type=breads.BreadPage&slug=anpan").json()
    assert listing["meta"]["total_count"] == 1
    detail = client.get(listing["items"][0]["meta"]["detail_url"].split("testserver", 1)[-1]).json()
    assert sorted(detail.keys()) == snapshot(name="fields")
    assert sorted(detail["meta"].keys()) == snapshot(name="meta")
