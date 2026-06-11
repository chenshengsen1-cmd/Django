import re


def build_routes(views_module):
    return [
        ("GET",  r"^/$",                                    views_module.home_page),
        ("GET",  r"^/books$",                               views_module.books_list_page),
        ("GET",  r"^/books/new$",                           views_module.book_new_page),
        ("POST", r"^/books/new$",                           views_module.book_new_page),
        ("GET",  r"^/books/(?P<book_id>\d+)$",              views_module.book_detail_page),
        ("GET",  r"^/books/(?P<book_id>\d+)/edit$",         views_module.book_edit_page),
        ("POST", r"^/books/(?P<book_id>\d+)/edit$",         views_module.book_edit_page),
        ("GET",  r"^/books/(?P<book_id>\d+)/delete$",       views_module.book_delete_page),
        ("POST", r"^/books/(?P<book_id>\d+)/delete$",       views_module.book_delete_page),
        ("GET",  r"^/authors$",                             views_module.authors_list_page),
        ("GET",  r"^/authors/new$",                         views_module.author_new_page),
        ("POST", r"^/authors/new$",                         views_module.author_new_page),
        ("GET",  r"^/authors/(?P<author_id>\d+)/edit$",     views_module.author_edit_page),
        ("POST", r"^/authors/(?P<author_id>\d+)/edit$",     views_module.author_edit_page),
    ]


def resolve(routes, method, path):
    for r_method, pattern, handler in routes:
        if r_method != method:
            continue
        m = re.match(pattern, path)
        if m is None:
            continue
        kwargs = {}
        for k, v in m.groupdict().items():
            kwargs[k] = int(v) if v.isdigit() else v
        return handler, kwargs
    return None, None


def get_allowed_methods(routes, path):
    methods = set()
    for r_method, pattern, _ in routes:
        if re.match(pattern, path):
            methods.add(r_method)
    return methods
