"""keep.md 한 줄마다, 유저가 보는 결과를 같은 방식으로 꺼내는 함수.

capture_expected.py가 원본에서 한 번 꺼내 tests/expected/에 저장하고,
test_features.py가 지금 판에서 다시 꺼내 그 값과 견준다. 두 곳이 같은 함수를 쓴다.
"""
import re

from django.core import mail

from .support import frozen_now, links_under, parse

CONTACT = '/contact-us/'
CONTACT_OK = {
    'subject': 'Hello bakery', 'your_name': 'Kim', 'your_email': 'kim@example.com',
    'purpose': 'Question', 'body': 'Do you sell rye bread?',
}


def _get(client, url):
    r = client.get(url)
    return r, parse(r)


def _submissions():
    from wagtail.contrib.forms.models import FormSubmission  # 2.16과 8.1이 같은 경로
    return FormSubmission.objects


# ── 메뉴 · 공통 ──────────────────────────────────────────────
def k01_home(client):
    r, p = _get(client, '/')
    return {'status': r.status_code, 'main': p.tokens['main']}


def k02_menu(client):
    r, p = _get(client, '/')
    menu = links_under(p.links['before'], '/', 1)
    return {'menu': menu, 'status': {href: client.get(href).status_code for _, href in menu}}


def k03_toggle(client):
    html = client.get('/').content.decode('utf-8')
    scripts = [s.rsplit('/', 1)[-1] for s in re.findall(r'<script[^>]+src="([^"]+)"', html)]
    return {
        'toggle_button': 'navbar-toggle' in html and 'data-toggle="collapse"' in html,
        'scripts': [s for s in scripts if 'jquery' in s or 'bootstrap' in s],
    }


def k04_footer(client):
    out = {}
    for url in ['/', '/blog/', '/breads/', '/locations/', '/gallery/', CONTACT, '/about/']:
        out[url] = parse(client.get(url)).tokens['after']
    return out


def k05_404(client):
    r, p = _get(client, '/no-such-page/')
    return {'status': r.status_code, 'main': p.tokens['main']}


# ── 블로그 ──────────────────────────────────────────────────
def _blog_posts(p):
    return [x for x in links_under(p.links['main'], '/blog/', 2) if x[1] != '/blog/tags/']


def k06_blog_order(client):
    r, p = _get(client, '/blog/')
    return {'status': r.status_code, 'posts': _blog_posts(p)}


def k07_blog_tags(client):
    _, p = _get(client, '/blog/')
    tags = links_under(p.links['main'], '/blog/tags/', 3)
    per_tag = {}
    for text, href in tags:
        r = client.get(href, follow=True)  # 태그 링크는 끝에 /가 없어 한 번 넘겨진다(301)
        per_tag[href] = {'status': r.status_code, 'hops': [c for _, c in r.redirect_chain],
                         'posts': _blog_posts(parse(r))}
    return {'tags': tags, 'per_tag': per_tag}


def k08_blog_unknown_tag(client):
    r = client.get('/blog/tags/no-such-tag/')
    return {'status': r.status_code, 'location': r.get('Location')}


# ── 빵 ──────────────────────────────────────────────────────
def k09_breads_list(client):
    r1, p1 = _get(client, '/breads/')
    r2, p2 = _get(client, '/breads/?page=2')
    return {'status': r1.status_code, 'main': p1.tokens['main'],
            'breads': links_under(p1.links['main'], '/breads/', 2),
            'page2_status': r2.status_code, 'page2_same_as_page1': p2.tokens['main'] == p1.tokens['main']}


def k10_bread_detail(client):
    r, p = _get(client, '/breads/anadama-bread/')
    return {'status': r.status_code, 'main': p.tokens['main']}


# ── 매장 ────────────────────────────────────────────────────
def k11_locations_list(client):
    r, p = _get(client, '/locations/')
    return {'status': r.status_code, 'locations': links_under(p.links['main'], '/locations/', 2)}


def k12_location_hours(client):
    out = {}
    _, p = _get(client, '/locations/')
    for _, href in links_under(p.links['main'], '/locations/', 2):
        t = parse(client.get(href)).tokens['main']
        start = t.index('Opening hours') if 'Opening hours' in t else 0
        end = t.index('Address') if 'Address' in t else len(t)
        out[href] = t[start:end]
    return out


def k13_location_status(client):
    out = {}
    # 2024-01-01은 월요일. 레이캬비크 월요일 영업 9시~18시.
    for label, hour in [('mon_10h', 10), ('mon_20h', 20), ('sun_10h', None)]:
        if hour is None:
            ctx = frozen_now(2024, 1, 7, 10)  # 일요일(Closed)
        else:
            ctx = frozen_now(2024, 1, 1, hour)
        with ctx:
            t = parse(client.get('/locations/reykjavik/')).tokens['main']
        out[label] = [x for x in t if 'location is currently' in x]
    return out


# ── 검색 ────────────────────────────────────────────────────
def k14_search(client):
    r, p = _get(client, '/search/?q=bread')
    t = p.tokens['main']
    i = next((n for n, x in enumerate(t) if x.startswith('You searched for')), -1)
    return {'status': r.status_code, 'header': t[:i + 1], 'results_sorted': sorted(t[i + 1:]),
            'result_links_sorted': sorted(links_under(p.links['main'], '/', 2))}


def k15_search_none(client):
    r, p = _get(client, '/search/?q=zzzz')
    return {'status': r.status_code, 'main': p.tokens['main']}


# ── 문의 ────────────────────────────────────────────────────
def k16_contact_thanks(client):
    r, p = _get(client, CONTACT)
    form = {'status': r.status_code, 'main': p.tokens['main']}
    r2 = client.post(CONTACT, CONTACT_OK)
    return {'form': form, 'after_post_status': r2.status_code, 'after_post_main': parse(r2).tokens['main']}


def k17_contact_saved(client):
    before = _submissions().count()
    mail.outbox = []
    client.post(CONTACT, CONTACT_OK)
    sub = _submissions().order_by('-pk').first()
    data = sub.get_data() if hasattr(sub, 'get_data') else {}
    data = {k: v for k, v in data.items() if k in CONTACT_OK}
    return {
        'saved': _submissions().count() - before,
        'saved_values': data,
        'mails': [{'to': m.to, 'subject': m.subject, 'body_lines': sorted(m.body.splitlines())}
                  for m in mail.outbox],
    }


def k18_contact_invalid(client):
    out = {}
    cases = {'missing_subject': dict(CONTACT_OK, subject=''),
             'unknown_purpose': dict(CONTACT_OK, purpose='Nope')}
    for name, data in cases.items():
        before = _submissions().count()
        mail.outbox = []
        r = client.post(CONTACT, data)
        out[name] = {'status': r.status_code, 'saved': _submissions().count() - before,
                     'mails': len(mail.outbox), 'main': parse(r).tokens['main']}
    return out


# ── 소개 · 갤러리 ────────────────────────────────────────────
def k19_about(client):
    r, p = _get(client, '/about/')
    return {'status': r.status_code, 'main': p.tokens['main']}


def k20_gallery(client):
    r, p = _get(client, '/gallery/')
    return {'status': r.status_code, 'images': p.images['main'], 'main': p.tokens['main']}


# ── 외부 연동 API ────────────────────────────────────────────
def _json(client, url):
    r = client.get(url)
    return {'status': r.status_code, 'json': r.json()}


def k21_api_pages(client):
    return {'first': _json(client, '/api/v2/pages/'), 'second': _json(client, '/api/v2/pages/?offset=20')}


def k22_api_filter(client):
    return {'breads': _json(client, '/api/v2/pages/?type=breads.BreadPage'),
            'limit_21': _json(client, '/api/v2/pages/?limit=21')}


def k23_api_images(client):
    a = _json(client, '/api/v2/images/')
    b = _json(client, '/api/v2/images/?offset=20')
    return {'status': a['status'], 'total_count': a['json']['meta']['total_count'],
            'titles': [x['title'] for x in a['json']['items'] + b['json']['items']]}


def k24_sitemap(client):
    r = client.get('/sitemap.xml')
    body = r.content.decode('utf-8')
    return {'status': r.status_code, 'locs': sorted(re.findall(r'<loc>([^<]+)</loc>', body))}


# ── 데이터 ──────────────────────────────────────────────────
def k25_data(client):
    try:
        from wagtail.models import Page
    except ImportError:
        from wagtail.core.models import Page
    from wagtail.images import get_image_model
    return {'pages': Page.objects.count(), 'images': get_image_model().objects.count()}


ALL = [k01_home, k02_menu, k03_toggle, k04_footer, k05_404, k06_blog_order, k07_blog_tags,
       k08_blog_unknown_tag, k09_breads_list, k10_bread_detail, k11_locations_list,
       k12_location_hours, k13_location_status, k14_search, k15_search_none, k16_contact_thanks,
       k17_contact_saved, k18_contact_invalid, k19_about, k20_gallery, k21_api_pages,
       k22_api_filter, k23_api_images, k24_sitemap, k25_data]
