from utils import (esc, make_badge, make_chips, make_alert, make_page_title,
    make_page, html_response, redirect_to, not_found_page,
    method_not_allowed_page, render_template)
from forms import (parse_form_data, build_book_form, build_author_form,
    validate_date, validate_int, validate_float, validate_decimal)

store = None


def set_store(s):
    global store
    store = s


# 主页

def home_page(environ):
    books_count = esc(store.count('books'))
    authors_count = esc(store.count('authors'))
    tags_count = esc(store.count('tags'))

    body = render_template("home.html", {
        "page_title": make_page_title("Главная"),
        "books_count": books_count,
        "authors_count": authors_count,
        "tags_count": tags_count,
    })
    return html_response("200 OK", make_page("Главная", body, active="home"))


# 图书列表

def books_list_page(environ):
    books = store.get_books()

    rows_html = ''
    for b in books:
        if b['status'] == 'PUBLISHED':
            tone = 'ok'
        else:
            tone = 'warn'

        featured_html = ''
        if b['is_featured']:
            featured_html = make_badge('ИЗБР.', 'accent')

        published_html = ''
        if b['is_published']:
            published_html = make_badge('ОПУБЛ.', 'ok')

        author = store.get_author(b['author_id'])
        author_name = author['name'] if author else '—'

        tag_names = store.get_tag_names_for_book(b['id'])
        if tag_names:
            tags_html = make_chips(tag_names)
        else:
            tags_html = '<span class="muted">—</span>'

        thumb = ''
        if b.get('image_url'):
            thumb = '<img src="' + esc(b['image_url']) + '" alt="" style="width:40px;height:auto;border:1px solid #ccc;"> '

        row_link = thumb + '<a class="link" href="/books/' + str(b['id']) + '">' + esc(b['title']) + '</a>'
        edit_link = '<a class="btn" href="/books/' + str(b['id']) + '/edit">Ред.</a>'

        rows_html += '<tr>'
        rows_html += '<td class="td--title">' + row_link + '</td>'
        rows_html += '<td>' + esc(author_name) + '</td>'
        rows_html += '<td>' + make_badge(b['status'], tone) + ' ' + featured_html + ' ' + published_html + '</td>'
        rows_html += '<td class="td--num">' + esc(b['rating']) + '</td>'
        rows_html += '<td class="td--num">' + esc(b['price']) + '</td>'
        rows_html += '<td class="td--num">' + esc(b['pages']) + '</td>'
        rows_html += '<td class="td--num">' + esc(b['stock']) + '</td>'
        rows_html += '<td>' + esc(b['published_date'] or '') + '</td>'
        rows_html += '<td>' + tags_html + '</td>'
        rows_html += '<td>' + edit_link + '</td>'
        rows_html += '</tr>'

    empty_msg = ''
    if rows_html == '':
        empty_msg = ('<tr><td colspan="10" class="muted">Пока нет данных. '
            'Перейдите в <a class="link" href="/books/new">Добавить книгу</a>.</td></tr>')

    actions = '<a class="btn btn--primary" href="/books/new">Добавить книгу</a>'
    body = make_page_title('Каталог: книги', actions=actions)
    body += '\n' + render_template('book_list.html', {
        'page_title': '',
        'rows_html': rows_html,
        'empty_msg': empty_msg,
    })

    return html_response('200 OK', make_page('Каталог: книги', body, active='books'))


# 图书详情

def book_detail_page(environ, book_id):
    b = store.get_book(book_id)
    if b is None:
        return not_found_page()

    author = store.get_author(b['author_id'])
    author_name = author['name'] if author else '—'

    tag_names = store.get_tag_names_for_book(book_id)

    if b['status'] == 'PUBLISHED':
        tone = 'ok'
    else:
        tone = 'warn'
    status_html = make_badge(b['status'], tone)
    if b['is_featured']:
        status_html += ' ' + make_badge('ИЗБР.', 'accent')

    if tag_names:
        tags_display = make_chips(tag_names)
    else:
        tags_display = '<span class="muted">—</span>'

    desc = esc(b['description'] or '')
    if desc == '':
        desc = '<span class="muted">—</span>'

    header_actions = ('<a class="btn" href="/books/' + str(book_id) + '/edit">Редактировать</a> '
        + '<a class="btn" href="/books/new">Добавить ещё</a> '
        + '<a class="btn btn--danger" href="/books/' + str(book_id) + '/delete">Удалить</a>')

    body = make_page_title(esc(b['title']), actions=header_actions)
    image_html = ''
    if b.get('image_url'):
        image_html = '<img src="' + esc(b['image_url']) + '" alt="' + esc(b['title']) + '" style="max-width:200px;border:1px solid #ccc;">'

    body += '\n' + render_template('book_detail.html', {
        'page_title': '',
        'author_name': esc(author_name),
        'status_html': status_html,
        'published_date': esc(b['published_date'] or '—'),
        'pages': esc(b['pages']),
        'price': esc(b['price']),
        'stock': esc(b['stock']),
        'rating': esc(b['rating']),
        'tags_display': tags_display,
        'updated_at': esc(b['updated_at'] or '—'),
        'title': esc(b['title']),
        'description': desc,
        'image_html': image_html,
    })

    return html_response('200 OK', make_page(b['title'], body, active='books'))


# 添加图书

def book_new_page(environ):
    method = environ.get('REQUEST_METHOD', 'GET').upper()

    authors = store.get_authors()
    tags = store.get_tags()

    if method == 'GET':
        form_html = build_book_form({}, {}, authors, tags)
        return html_response('200 OK', make_page('Добавить книгу', form_html, active='new'))

    if method != 'POST':
        return method_not_allowed_page()

    # 解析表单
    raw_form = parse_form_data(environ)
    data = {}
    for key, values in raw_form.items():
        data[key] = values[0] if len(values) > 0 else ''
    data['tag_ids'] = ','.join(raw_form.get('tag_ids', []))

    errors = {}

    title = (data.get('title') or '').strip()
    if len(title) < 2:
        errors['title'] = 'Название минимум 2 символа'

    author_id, err = validate_int(data.get('author_id', ''), min_value=1)
    if err is not None:
        errors['author_id'] = 'Выберите автора'

    published_date, err = validate_date(data.get('published_date', ''), allow_empty=True)
    if err is not None:
        errors['published_date'] = err

    pages, err = validate_int(data.get('pages', ''), min_value=1, max_value=20000)
    if err is not None:
        errors['pages'] = err

    rating, err = validate_float(data.get('rating', ''), min_value=0.0, max_value=10.0)
    if err is not None:
        errors['rating'] = err

    price, err = validate_decimal(data.get('price', '0'), min_value=0.0, max_value=1000000.0)
    if err is not None:
        errors['price'] = err

    stock, err = validate_int(data.get('stock', '0'), min_value=0, max_value=1000000)
    if err is not None:
        errors['stock'] = err

    status = (data.get('status') or '').strip().upper()
    if status != 'DRAFT' and status != 'PUBLISHED':
        errors['status'] = 'Недопустимый статус'

    description = (data.get('description') or '').strip()

    if data.get('is_featured') == 'on':
        is_featured = 1
    else:
        is_featured = 0

    if data.get('is_published') == 'on':
        is_published = 1
    else:
        is_published = 0

    image_url = (data.get('image_url') or '').strip()

    selected_tag_ids = []
    for t in raw_form.get('tag_ids', []):
        t = t.strip()
        if t != '':
            selected_tag_ids.append(t)

    new_tags_str = (data.get('new_tags') or '').strip()

    if len(authors) == 0:
        errors['author_id'] = 'Пока нет авторов — сначала добавьте автора'

    if len(errors) > 0:
        form_html = build_book_form(data, errors, authors, tags)
        return html_response('200 OK', make_page('Добавить книгу', form_html, active='new'))

    # 检查作者是否存在
    if store.get_author(author_id) is None:
        errors['author_id'] = 'Автор не найден'
        form_html = build_book_form(data, errors, authors, tags)
        return html_response('200 OK', make_page('Добавить книгу', form_html, active='new'))

    # 保存
    book_id = store.create_book(author_id, title, description, published_date,
        pages, rating, price, stock, status, is_featured, is_published, image_url)

    # 标签
    tag_ids_set = set()
    for raw_id in selected_tag_ids:
        try:
            tag_ids_set.add(int(raw_id))
        except ValueError:
            pass

    if new_tags_str:
        for tag_name in new_tags_str.split(','):
            tag_name = tag_name.strip()
            if tag_name:
                tag_ids_set.add(store.get_or_create_tag(tag_name))

    store.set_book_tags(book_id, list(tag_ids_set))

    return redirect_to('/books/' + str(book_id))


# 编辑图书

def book_edit_page(environ, book_id):
    method = environ.get('REQUEST_METHOD', 'GET').upper()

    book = store.get_book(book_id)
    if book is None:
        return not_found_page()

    authors = store.get_authors()
    tags = store.get_tags()
    existing_tags = store.get_tags_for_book(book_id)
    existing_tag_ids = [str(t['id']) for t in existing_tags]

    if method == 'GET':
        # 预填数据
        data = {
            'title': book['title'],
            'description': book['description'] or '',
            'author_id': str(book['author_id']),
            'published_date': book['published_date'] or '',
            'pages': str(book['pages']),
            'rating': str(book['rating']),
            'price': str(book['price']),
            'stock': str(book['stock']),
            'status': book['status'],
            'is_featured': 'on' if book['is_featured'] else '',
            'is_published': 'on' if book['is_published'] else '',
            'tag_ids': ','.join(existing_tag_ids),
            '_action_url': '/books/' + str(book_id) + '/edit',
            'image_url': book.get('image_url', ''),
        }
        form_html = build_book_form(data, {}, authors, tags)
        return html_response('200 OK', make_page('Редактировать книгу', form_html, active='books'))

    if method != 'POST':
        return method_not_allowed_page()

    raw_form = parse_form_data(environ)
    data = {}
    for key, values in raw_form.items():
        data[key] = values[0] if len(values) > 0 else ''
    data['tag_ids'] = ','.join(raw_form.get('tag_ids', []))
    data['_action_url'] = '/books/' + str(book_id) + '/edit'

    errors = {}

    title = (data.get('title') or '').strip()
    if len(title) < 2:
        errors['title'] = 'Название минимум 2 символа'

    author_id, err = validate_int(data.get('author_id', ''), min_value=1)
    if err is not None:
        errors['author_id'] = 'Выберите автора'

    published_date, err = validate_date(data.get('published_date', ''), allow_empty=True)
    if err is not None:
        errors['published_date'] = err

    pages, err = validate_int(data.get('pages', ''), min_value=1, max_value=20000)
    if err is not None:
        errors['pages'] = err

    rating, err = validate_float(data.get('rating', ''), min_value=0.0, max_value=10.0)
    if err is not None:
        errors['rating'] = err

    price, err = validate_decimal(data.get('price', '0'), min_value=0.0, max_value=1000000.0)
    if err is not None:
        errors['price'] = err

    stock, err = validate_int(data.get('stock', '0'), min_value=0, max_value=1000000)
    if err is not None:
        errors['stock'] = err

    status = (data.get('status') or '').strip().upper()
    if status != 'DRAFT' and status != 'PUBLISHED':
        errors['status'] = 'Недопустимый статус'

    description = (data.get('description') or '').strip()

    if data.get('is_featured') == 'on':
        is_featured = 1
    else:
        is_featured = 0

    if data.get('is_published') == 'on':
        is_published = 1
    else:
        is_published = 0

    image_url = (data.get('image_url') or '').strip()

    selected_tag_ids = []
    for t in raw_form.get('tag_ids', []):
        t = t.strip()
        if t != '':
            selected_tag_ids.append(t)

    new_tags_str = (data.get('new_tags') or '').strip()

    if len(errors) > 0:
        form_html = build_book_form(data, errors, authors, tags)
        return html_response('200 OK', make_page('Редактировать книгу', form_html, active='books'))

    if store.get_author(author_id) is None:
        errors['author_id'] = 'Автор не найден'
        form_html = build_book_form(data, errors, authors, tags)
        return html_response('200 OK', make_page('Редактировать книгу', form_html, active='books'))

    store.update_book(book_id, author_id, title, description, published_date,
        pages, rating, price, stock, status, is_featured, is_published, image_url)

    # 更新标签
    tag_ids_set = set()
    for raw_id in selected_tag_ids:
        try:
            tag_ids_set.add(int(raw_id))
        except ValueError:
            pass

    if new_tags_str:
        for tag_name in new_tags_str.split(','):
            tag_name = tag_name.strip()
            if tag_name:
                tag_ids_set.add(store.get_or_create_tag(tag_name))

    store.set_book_tags(book_id, list(tag_ids_set))

    return redirect_to('/books/' + str(book_id))


# 删除图书

def book_delete_page(environ, book_id):
    book = store.get_book(book_id)
    if book is None:
        return not_found_page()

    method = environ.get('REQUEST_METHOD', 'GET').upper()

    if method == 'GET':
        body = make_page_title('Подтверждение удаления', 'Это действие необратимо.')
        body += '\n' + render_template('book_delete.html', {
            'page_title': '',
            'title': esc(book['title']),
            'book_id': str(book_id),
        })
        return html_response('200 OK', make_page('Подтверждение удаления', body, active='books'))

    if method != 'POST':
        return method_not_allowed_page()

    store.delete_book(book_id)
    return redirect_to('/books')


# 作者列表

def authors_list_page(environ):
    authors = store.get_authors()

    rows_parts = []
    for a in authors:
        if a['is_active']:
            active_badge = make_badge('ACTIVE', 'ok')
        else:
            active_badge = make_badge('INACTIVE', 'neutral')
        book_count = store.count_books_by_author(a['id'])
        edit_link = '<a class="btn" href="/authors/' + str(a['id']) + '/edit">Ред.</a>'

        row_html = '<tr>'
        row_html += '<td class="td--title">' + esc(a['name']) + '</td>'
        row_html += '<td>' + esc(a['birth_date'] or '') + '</td>'
        row_html += '<td>' + active_badge + '</td>'
        row_html += '<td class="td--num">' + esc(a['reputation']) + '</td>'
        row_html += '<td class="td--num">' + esc(book_count) + '</td>'
        row_html += '<td>' + esc(a['updated_at'] or '') + '</td>'
        row_html += '<td>' + edit_link + '</td>'
        row_html += '</tr>'
        rows_parts.append(row_html)

    actions = '<a class="btn btn--primary" href="/authors/new">Добавить автора</a>'
    body = make_page_title('Авторы', actions=actions)
    body += '\n' + render_template('author_list.html', {
        'page_title': '',
        'rows_html': '\n'.join(rows_parts),
    })

    return html_response('200 OK', make_page('Авторы', body, active='authors'))


# 添加作者

def author_new_page(environ):
    method = environ.get('REQUEST_METHOD', 'GET').upper()

    if method == 'GET':
        form_html = build_author_form({}, {})
        return html_response('200 OK', make_page('Добавить автора', form_html, active='authors'))

    if method != 'POST':
        return method_not_allowed_page()

    raw_form = parse_form_data(environ)
    data = {}
    for key, values in raw_form.items():
        data[key] = values[0] if len(values) > 0 else ''

    errors = {}

    name = (data.get('name') or '').strip()
    if len(name) < 2:
        errors['name'] = 'Имя минимум 2 символа'

    birth_date, err = validate_date(data.get('birth_date', ''), allow_empty=True)
    if err is not None:
        errors['birth_date'] = err

    reputation, err = validate_int(data.get('reputation', '0'), min_value=0, max_value=100000)
    if err is not None:
        errors['reputation'] = err

    if data.get('is_active') == 'on':
        is_active = 1
    else:
        is_active = 0

    if len(errors) > 0:
        form_html = build_author_form(data, errors)
        return html_response('200 OK', make_page('Добавить автора', form_html, active='authors'))

    store.create_author(name, birth_date, is_active, reputation)
    return redirect_to('/authors')


# 编辑作者

def author_edit_page(environ, author_id):
    method = environ.get('REQUEST_METHOD', 'GET').upper()

    author = store.get_author(author_id)
    if author is None:
        return not_found_page()

    if method == 'GET':
        data = {
            'name': author['name'],
            'birth_date': author['birth_date'] or '',
            'reputation': str(author['reputation']),
            'is_active': 'on' if author['is_active'] else '',
            '_action_url': '/authors/' + str(author_id) + '/edit',
        }
        form_html = build_author_form(data, {})
        return html_response('200 OK', make_page('Редактировать автора', form_html, active='authors'))

    if method != 'POST':
        return method_not_allowed_page()

    raw_form = parse_form_data(environ)
    data = {}
    for key, values in raw_form.items():
        data[key] = values[0] if len(values) > 0 else ''

    errors = {}

    name = (data.get('name') or '').strip()
    if len(name) < 2:
        errors['name'] = 'Имя минимум 2 символа'

    birth_date, err = validate_date(data.get('birth_date', ''), allow_empty=True)
    if err is not None:
        errors['birth_date'] = err

    reputation, err = validate_int(data.get('reputation', '0'), min_value=0, max_value=100000)
    if err is not None:
        errors['reputation'] = err

    if data.get('is_active') == 'on':
        is_active = 1
    else:
        is_active = 0

    if len(errors) > 0:
        form_html = build_author_form(data, errors)
        return html_response('200 OK', make_page('Редактировать автора', form_html, active='authors'))

    store.update_author(author_id, name, birth_date, is_active, reputation)
    return redirect_to('/authors')
