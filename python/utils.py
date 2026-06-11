import html as _html
import mimetypes
import os
from datetime import date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')


# 转义

def esc(value):
    if value is None:
        return ''
    return _html.escape(str(value), quote=True)


# HTML 零件

def make_badge(text, tone='neutral'):
    return '<span class="badge badge--' + esc(tone) + '">' + esc(text) + '</span>'


def make_chips(values):
    result = ''
    for v in values:
        result = result + '<span class="chip">' + esc(v) + '</span>'
    return '<div class="chips">' + result + '</div>'


def make_field_error(text):
    return '<div class="field__error">' + esc(text) + '</div>'


def make_alert(kind, text):
    return '<div class="alert alert--' + esc(kind) + '">' + esc(text) + '</div>'


def make_page_title(title, subtitle=None, actions=None):
    sub = ''
    if subtitle is not None:
        sub = '<p class="subtitle">' + esc(subtitle) + '</p>'
    act = ''
    if actions is not None:
        act = '<div class="page-actions">' + actions + '</div>'
    return ('<section class="page-head"><div class="page-head__title">'
        '<h1 class="h1">' + esc(title) + '</h1>' + sub
        + '</div>' + act + '</section>')


# 模板

def render_template(template_name, context=None):
    path = os.path.join(TEMPLATE_DIR, template_name)
    if not os.path.exists(path):
        return ''
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if context:
        for key, value in context.items():
            content = content.replace('{' + key + '}', str(value))
    return content


# 组装页面

def make_page(title, body, active='home'):
    nav_items = [
        ('home', '/', 'Главная'),
        ('books', '/books', 'Каталог: книги'),
        ('new', '/books/new', 'Добавить книгу'),
        ('authors', '/authors', 'Авторы'),
    ]

    nav = ''
    for key, href, label in nav_items:
        cls = ' is-active' if key == active else ''
        nav += ('<a class="nav__link' + cls + '" href="' + href + '">'
            + esc(label) + '</a>')

    icon = ('<svg class="icon" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="currentColor" d="M6 4a2 2 0 0 0-2 2v13a1 1 0 0 0 1.447.894C7.03 19.1 '
        '8.37 18.75 10 18.75h10a1 1 0 0 0 1-1V6a2 2 0 0 0-2-2H6Zm0 2h13v10.75H10c-1.6 '
        '0-2.94.28-4 .78V6Z"/>'
        '<path fill="currentColor" d="M7 7h10v2H7V7Zm0 4h10v2H7v-2Z"/></svg>')

    ctx = {
        'full_title': esc(title + ' · Каталог'),
        'icon_svg': icon,
        'nav_html': nav,
        'body': body,
        'today_str': esc(str(date.today())),
    }
    return render_template('base.html', ctx)


# 404 / 405

def not_found_page():
    body = render_template('not_found.html', {
        'page_title': make_page_title('Не найдено'),
        'alert_html': make_alert('danger', 'Страница не найдена.'),
    })
    return html_response('404 Not Found', make_page('Не найдено', body, active='home'))


def method_not_allowed_page():
    body = render_template('not_found.html', {
        'page_title': make_page_title('Метод не поддерживается'),
        'alert_html': make_alert('danger', 'Для этого адреса метод не поддерживается.'),
    })
    return html_response('405 Method Not Allowed',
        make_page('Метод не поддерживается', body, active='home'))


# WSGI 响应

def make_response(status, body, content_type='text/html; charset=utf-8',
        extra_headers=None):
    headers = [
        ('Content-Type', content_type),
        ('Content-Length', str(len(body)))
    ]
    if extra_headers is not None:
        headers.extend(extra_headers)
    return status, headers, [body]


def html_response(status, html_text, extra_headers=None):
    return make_response(status, html_text.encode('utf-8'), extra_headers=extra_headers)


def redirect_to(url):
    return make_response('303 See Other', b'',
        extra_headers=[('Location', url)])


# 静态文件

def serve_static_file(path):
    rel = path.replace('/static/', '', 1).lstrip('/')
    fp = os.path.normpath(os.path.join(STATIC_DIR, rel))
    if not fp.startswith(os.path.normpath(STATIC_DIR)):
        return None
    if not os.path.exists(fp) or not os.path.isfile(fp):
        return None
    ct, _ = mimetypes.guess_type(fp)
    if ct is None:
        ct = 'application/octet-stream'
    with open(fp, 'rb') as f:
        data = f.read()
    return make_response('200 OK', data, content_type=ct)


# 读取请求体

def read_request_body(environ):
    s = environ.get('CONTENT_LENGTH', '0')
    try:
        n = int(s)
    except ValueError:
        n = 0
    if n <= 0:
        return b''
    return environ['wsgi.input'].read(n)
