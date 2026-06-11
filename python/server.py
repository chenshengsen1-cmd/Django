import traceback
from wsgiref.simple_server import make_server

from models import DataStore
from utils import (serve_static_file, not_found_page, method_not_allowed_page,
    make_page, make_alert, html_response, esc)
from views import set_store
from urls import build_routes, resolve, get_allowed_methods

# 初始化数据库
store = DataStore()
set_store(store)

import views
routes = build_routes(views)


# WSGI 入口

def application(environ, start_response):
    try:
        path = environ.get('PATH_INFO', '/')

        # 静态文件
        if path.startswith('/static/'):
            result = serve_static_file(path)
            if result is not None:
                status, headers, body = result
                start_response(status, headers)
                return body
            status, headers, body = not_found_page()
            start_response(status, headers)
            return body

        method = (environ.get('REQUEST_METHOD') or 'GET').upper()
        handler, kwargs = resolve(routes, method, path)

        if handler is not None:
            if kwargs:
                status, headers, body = handler(environ, **kwargs)
            else:
                status, headers, body = handler(environ)
            start_response(status, headers)
            return body

        # 405
        allowed = get_allowed_methods(routes, path)
        if allowed:
            status, headers, body = method_not_allowed_page()
            headers.append(('Allow', ', '.join(sorted(allowed))))
            start_response(status, headers)
            return body

        # 404
        status, headers, body = not_found_page()
        start_response(status, headers)
        return body

    except Exception:
        tb = traceback.format_exc()
        body = make_page('Ошибка сервера',
            make_alert('danger', 'Произошла необработанная ошибка.')
            + "<pre class='code'>" + esc(tb) + "</pre>",
            active='home')
        status, headers, body_bytes = html_response('500 Internal Server Error', body)
        start_response(status, headers)
        return body_bytes


if __name__ == '__main__':
    print('Сервер запущен: http://127.0.0.1:8000')
    srv = make_server('127.0.0.1', 8000, application)
    srv.serve_forever()
