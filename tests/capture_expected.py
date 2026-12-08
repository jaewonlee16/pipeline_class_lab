"""기대값 만들기 — 원본(.venv · 태그 legacy-start)에서 한 번만 돌린다.

    .venv/bin/python manage.py test tests.capture_expected

이미 있는 기대값 파일은 덮어쓰지 않는다(지운 뒤에만 다시 만든다). 이름이 test*.py가 아니라
`manage.py test`가 저절로 부르지 않는다.
"""
import json
import os

from django.test import TestCase, override_settings

from . import observe
from .support import EXPECTED_DIR, MEDIA_ROOT, load_demo_data


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class CaptureExpected(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_demo_data()

    def test_capture(self):
        os.makedirs(EXPECTED_DIR, exist_ok=True)
        for fn in observe.ALL:
            path = os.path.join(EXPECTED_DIR, fn.__name__ + '.json')
            if os.path.exists(path):
                continue
            with self.subTest(fn.__name__):
                value = fn(self.client)
                with open(path, 'w') as f:
                    json.dump(value, f, ensure_ascii=False, indent=1, sort_keys=True)
                    f.write('\n')
