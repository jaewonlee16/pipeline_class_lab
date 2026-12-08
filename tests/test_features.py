"""기능 중심 테스트 — notes/keep.md 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다. 기대값(tests/expected/)은 2022년 원본(.venv ·
태그 legacy-start)이 실제로 낸 출력이고, 한 번 만든 뒤로 고치지 않는다. 원본의 버그로 보이는 동작도
그대로 지킨다(표시만 한다 — 아래 「원본 동작」 주석).
"""
from django.test import TestCase, override_settings

from . import observe
from .support import MEDIA_ROOT, expected, load_demo_data


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class KeepFeatures(TestCase):
    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        load_demo_data()

    def check(self, name):
        self.assertEqual(getattr(observe, name)(self.client), expected(name))

    # 홈 `/`을 열면 → 제목 「Welcome to the Wagtail Bakery!」와 빵 · 매장 · 블로그 소개 묶음이 보인다
    def test_k01_home(self):
        self.check('k01_home')

    # 위 메뉴를 누르면 → About · Breads · Locations · Blog · Gallery · Contact Us 여섯 화면으로 간다(모두 200)
    def test_k02_menu(self):
        self.check('k02_menu')

    # 창 폭을 좁히면 → 메뉴가 접히고, ☰ 단추를 누르면 메뉴가 펼쳐진다 — jQuery 1.12.4 + bootstrap.js 3.3.7
    def test_k03_toggle(self):
        self.check('k03_toggle')

    # 모든 화면 아래 → 「Copyright The Wagtail Bakery , 2019. All rights reserved.」와 빵 문구가 있는 바닥글이 보인다
    def test_k04_footer(self):
        self.check('k04_footer')

    # 없는 주소를 열면 → 404 화면이 보인다
    def test_k05_404(self):
        self.check('k05_404')

    # `/blog/`를 열면 → 글이 게시일 최신순으로 보인다
    def test_k06_blog_order(self):
        self.check('k06_blog_order')

    # 태그 단추를 누르면 → `/blog/tags/<태그>/`에 그 태그의 글만 남는다
    # 원본 동작: 태그 링크 주소 끝에 /가 없어 301로 한 번 넘겨진다.
    def test_k07_blog_tags(self):
        self.check('k07_blog_tags')

    # 없는 태그 주소를 열면 → `/blog/`로 돌아간다(302)
    def test_k08_blog_unknown_tag(self):
        self.check('k08_blog_unknown_tag')

    # `/breads/`를 열면 → 빵 목록이 보이고 빵마다 원산지(Origin)와 종류(Type)가 보인다. 빵 11개가 한 쪽에 다 보인다
    # 원본 동작: ?page=2(없는 쪽)는 오류 대신 마지막 쪽을 다시 보인다.
    def test_k09_breads_list(self):
        self.check('k09_breads_list')

    # 빵 상세를 열면 → 원산지와 종류가 보인다
    def test_k10_bread_detail(self):
        self.check('k10_bread_detail')

    # `/locations/`를 열면 → 매장 목록(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이 보인다
    def test_k11_locations_list(self):
        self.check('k11_locations_list')

    # 매장 상세를 열면 → 요일별 영업시간이 보인다
    def test_k12_location_hours(self):
        self.check('k12_location_hours')

    # 매장 상세를 열면 → 지금 시각에 따라 영업 중 · 영업 끝 문구가 보인다(시각 고정)
    def test_k13_location_status(self):
        self.check('k13_location_status')

    # `/search/?q=bread`로 검색하면 → 맞는 빵 · 블로그 글이 종류 머리말과 함께 나온다
    def test_k14_search(self):
        self.check('k14_search')

    # 맞는 것이 없으면(`?q=zzzz`) → 「No results found」가 보인다
    def test_k15_search_none(self):
        self.check('k15_search_none')

    # `/contact-us/`에서 다섯 칸을 채워 보내면 → 감사 화면이 뜬다
    def test_k16_contact_thanks(self):
        self.check('k16_contact_thanks')

    # 문의를 보내면 → 제출 기록이 하나 저장되고, us@example.com 으로 알림 메일이 한 통 나간다
    def test_k17_contact_saved(self):
        self.check('k17_contact_saved')

    # 필수 칸을 비우거나 purpose에 없는 값을 보내면 → 저장되지 않고 폼이 다시 보인다
    def test_k18_contact_invalid(self):
        self.check('k18_contact_invalid')

    # `/about/`을 열면 → 「About」 화면이 보인다
    def test_k19_about(self):
        self.check('k19_about')

    # `/gallery/`를 열면 → 이미지 11장이 보인다
    def test_k20_gallery(self):
        self.check('k20_gallery')

    # `/api/v2/pages/`를 열면 → total_count 30과 항목마다 id · meta · title이 그대로 있다
    def test_k21_api_pages(self):
        self.check('k21_api_pages')

    # 종류로 거르면 그 종류만 나오고, limit이 20을 넘으면 400과 메시지가 나온다
    def test_k22_api_filter(self):
        self.check('k22_api_filter')

    # `/api/v2/images/`를 열면 → total_count 37
    def test_k23_api_images(self):
        self.check('k23_api_images')

    # `/sitemap.xml`을 열면 → 사이트맵 XML이 나온다(200)
    def test_k24_sitemap(self):
        self.check('k24_sitemap')

    # 예제 데이터의 페이지 31개와 이미지 37개가 그대로다
    def test_k25_data(self):
        self.check('k25_data')
