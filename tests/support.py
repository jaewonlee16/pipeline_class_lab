"""기능 중심 테스트의 공용 도구.

원본(2022년 판)과 새 판 모두에서 같은 코드로 돈다. 확인은 유저가 보는 글 · 순서 · 링크로 하고,
HTML의 세부(태그 · 클래스)에는 기대지 않는다(메뉴 ☰ 단추만 예외 — 그 기능이 bootstrap 속성에 기댄다).
"""
import json
import os
import shutil
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core import serializers
from django.core.management import call_command

EXPECTED_DIR = os.path.join(os.path.dirname(__file__), 'expected')
FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')

# 테스트가 만드는 이미지 변환 파일이 실제 media 폴더에 쌓이지 않게 임시 폴더를 쓴다.
MEDIA_ROOT = tempfile.mkdtemp(prefix='bakery-test-media-')
shutil.copytree(os.path.join(FIXTURES_DIR, 'media'), MEDIA_ROOT, dirs_exist_ok=True)


def _load(Page, Site):
    Site.objects.filter(hostname='localhost').delete()
    Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
    with open(os.path.join(FIXTURES_DIR, 'bakerydemo.json')) as f:
        rows = json.load(f)
    known = []
    for row in rows:
        try:
            apps.get_model(row['model'])
        except LookupError:
            continue
        known.append(row)
    for obj in serializers.deserialize('json', json.dumps(known), ignorenonexistent=True):
        obj.save()
    call_command('update_index', verbosity=0)


def load_demo_data():
    """원본 서버와 같은 예제 데이터(load_initial_data의 fixture)를 테스트 DB에 넣는다.

    새 판에 없는 모델(예: 옛 검색어 기록)과 없는 칸은 건너뛴다 — 화면에 보이지 않는 데이터다.
    """
    try:
        from wagtail.models import Page, Site
    except ImportError:  # Wagtail 2.x
        from wagtail.core.models import Page, Site
    _load(Page, Site)


class _Tokens(HTMLParser):
    """보이는 글을 조각으로, 링크를 (글, 주소)로 모은다. <main> 안팎을 나눠 둔다."""

    SKIP = {'script', 'style', 'noscript', 'svg'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.part = 'before'
        self.tokens = {'before': [], 'main': [], 'after': []}
        self.links = {'before': [], 'main': [], 'after': []}
        self.images = {'before': 0, 'main': 0, 'after': 0}
        self.skip = 0
        self.href = None
        self.link_text = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag == 'main':
            self.part = 'main'
        elif tag == 'a':
            self.href = dict(attrs).get('href')
            self.link_text = []
        elif tag == 'img':
            self.images[self.part] += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag == 'main':
            self.part = 'after'
        elif tag == 'a' and self.href is not None:
            self.links[self.part].append((' '.join(self.link_text).strip(), self.href))
            self.href = None

    def handle_data(self, data):
        if self.skip:
            return
        text = ' '.join(data.split())
        if text:
            self.tokens[self.part].append(text)
            if self.href is not None:
                self.link_text.append(text)


def parse(response):
    p = _Tokens()
    p.feed(response.content.decode('utf-8'))
    return p


def links_under(links, prefix, depth):
    """prefix 아래 depth 단계 주소의 링크를 처음 나온 순서로(같은 주소는 한 번)."""
    seen, out = set(), []
    for text, href in links:
        if not href or not href.startswith(prefix) or '?' in href or '#' in href:
            continue
        parts = [x for x in href.split('/') if x]
        if len(parts) != depth or href in seen:
            continue
        seen.add(href)
        out.append([text, href])
    return out


def frozen_now(year, month, day, hour, minute=0):
    """매장 영업 상태를 계산하는 시각을 고정한다."""
    fixed = datetime(year, month, day, hour, minute)

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed if tz is None else fixed.replace(tzinfo=tz)

    return mock.patch('bakerydemo.locations.models.datetime', FrozenDateTime)


def expected(name):
    with open(os.path.join(EXPECTED_DIR, name + '.json')) as f:
        return json.load(f)
