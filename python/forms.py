from urllib.parse import parse_qs
from datetime import date
from utils import esc, make_field_error, make_alert, make_page_title, render_template


# 解析请求

def parse_form_data(environ):
    from utils import read_request_body
    body = read_request_body(environ)
    ct = (environ.get('CONTENT_TYPE') or '').split(';')[0].strip().lower()
    if ct == 'application/x-www-form-urlencoded':
        body_str = body.decode('utf-8')
        parsed = parse_qs(body_str, keep_blank_values=True)
        result = {}
        for key, values in parsed.items():
            result[key] = list(values)
        return result
    return {}


# 校验

def validate_date(value, allow_empty=True):
    val = value.strip()
    if val == '':
        if allow_empty:
            return (None, None)
        return (None, 'Дата не может быть пустой')
    try:
        date.fromisoformat(val)
    except ValueError:
        return (None, 'Формат даты должен быть YYYY-MM-DD')
    return (val, None)


def validate_int(value, min_value=None, max_value=None):
    val = value.strip()
    try:
        num = int(val)
    except ValueError:
        return (None, 'Введите целое число')
    if min_value is not None and num < min_value:
        return (None, 'Должно быть >= ' + str(min_value))
    if max_value is not None and num > max_value:
        return (None, 'Должно быть <= ' + str(max_value))
    return (num, None)


def validate_float(value, min_value=None, max_value=None):
    val = value.strip()
    try:
        num = float(val)
    except ValueError:
        return (None, 'Введите число')
    if min_value is not None and num < min_value:
        return (None, 'Должно быть >= ' + str(min_value))
    if max_value is not None and num > max_value:
        return (None, 'Должно быть <= ' + str(max_value))
    return (num, None)


def validate_decimal(value, min_value=None, max_value=None):
    val = value.strip()
    try:
        num = float(val)
    except ValueError:
        return (None, 'Введите число')
    if min_value is not None and num < min_value:
        return (None, 'Должно быть >= ' + str(min_value))
    if max_value is not None and num > max_value:
        return (None, 'Должно быть <= ' + str(max_value))
    return (round(num, 2), None)


# 图书表单

def build_book_form(data, errors, authors, tags):
    # 作者下拉
    author_options = ''
    for a in authors:
        sel = 'selected' if str(a['id']) == (data.get('author_id') or '') else ''
        author_options += ('<option value="' + str(a['id']) + '" ' + sel + '>'
            + esc(a['name']) + '</option>')

    # 标签复选框
    if isinstance(data.get('tag_ids'), str):
        selected_set = set(data.get('tag_ids', '').split(','))
    else:
        selected_set = set()

    tag_checkboxes = ''
    for t in tags:
        chk = 'checked' if str(t['id']) in selected_set else ''
        tag_checkboxes += ('<label class="check"><input type="checkbox" name="tag_ids" '
            'value="' + str(t['id']) + '" ' + chk + '><span>'
            + esc(t['name']) + '</span></label>')

    no_tags_msg = ''
    if tag_checkboxes == '':
        no_tags_msg = '<div class="checks"><span class="muted">Пока нет тегов</span></div>'

    if len(authors) == 0:
        top_alert = make_alert('warn',
            'Пока нет авторов. Сначала добавьте автора на странице "Авторы", затем добавляйте книги.')
    else:
        top_alert = ''

    title_val = data.get('title', '')
    desc_val = data.get('description', '')
    date_val = data.get('published_date', '')
    pages_val = data.get('pages', '')
    rating_val = data.get('rating', '')
    price_val = data.get('price', '')
    stock_val = data.get('stock', '')
    image_url_val = data.get('image_url', '')
    new_tags_val = data.get('new_tags', '')

    if (data.get('status', 'PUBLISHED')).upper() == 'PUBLISHED':
        pub_sel = 'selected'
        draft_sel = ''
    else:
        pub_sel = ''
        draft_sel = 'selected'

    feat_chk = 'checked' if data.get('is_featured') in ('on', '1', 'true') else ''
    publ_chk = 'checked' if data.get('is_published') in ('on', '1', 'true') else ''

    title_err = make_field_error(errors['title']) if 'title' in errors else ''
    author_err = make_field_error(errors['author_id']) if 'author_id' in errors else ''
    date_err = make_field_error(errors['published_date']) if 'published_date' in errors else ''
    pages_err = make_field_error(errors['pages']) if 'pages' in errors else ''
    rating_err = make_field_error(errors['rating']) if 'rating' in errors else ''
    price_err = make_field_error(errors['price']) if 'price' in errors else ''
    stock_err = make_field_error(errors['stock']) if 'stock' in errors else ''
    status_err = make_field_error(errors['status']) if 'status' in errors else ''

    action = data.get('_action_url', '/books/new')
    if action == '/books/new':
        page_label = 'Добавить книгу'
    else:
        page_label = 'Редактировать книгу'

    ctx = {
        'page_title': make_page_title(page_label),
        'top_alert': top_alert,
        'action_url': action,
        'title_val': esc(title_val),
        'desc_val': esc(desc_val),
        'author_options': author_options,
        'date_val': esc(date_val),
        'pages_val': esc(pages_val),
        'rating_val': esc(rating_val),
        'price_val': esc(price_val),
        'stock_val': esc(stock_val),
        'status_selected_pub': pub_sel,
        'status_selected_draft': draft_sel,
        'featured_checked': feat_chk,
        'published_checked': publ_chk,
        'tag_checkboxes': tag_checkboxes,
        'no_tags_msg': no_tags_msg,
        'new_tags_val': esc(new_tags_val),
        'image_url_val': esc(image_url_val),
        'title_error': title_err,
        'author_error': author_err,
        'date_error': date_err,
        'pages_error': pages_err,
        'rating_error': rating_err,
        'price_error': price_err,
        'stock_error': stock_err,
        'status_error': status_err,
    }
    return render_template('book_form.html', ctx)


# 作者表单

def build_author_form(data, errors):
    chk = 'checked' if data.get('is_active', 'on') in ('on', '1', 'true') else ''

    name_val = data.get('name', '')
    date_val = data.get('birth_date', '')
    rep_val = data.get('reputation', '0')

    name_err = make_field_error(errors['name']) if 'name' in errors else ''
    date_err = make_field_error(errors['birth_date']) if 'birth_date' in errors else ''
    rep_err = make_field_error(errors['reputation']) if 'reputation' in errors else ''

    action = data.get('_action_url', '/authors/new')
    if action == '/authors/new':
        page_label = 'Добавить автора'
    else:
        page_label = 'Редактировать автора'

    ctx = {
        'page_title': make_page_title(page_label),
        'action_url': action,
        'name_val': esc(name_val),
        'date_val': esc(date_val),
        'rep_val': esc(rep_val),
        'checked_attr': chk,
        'name_error': name_err,
        'date_error': date_err,
        'rep_error': rep_err,
    }
    return render_template('author_form.html', ctx)
