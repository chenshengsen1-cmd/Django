import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data.json")


class DataStore:

    def __init__(self, path=None):
        self.path = path or DATA_PATH
        self.data = None
        self._load()

    # 文件读写

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        else:
            self.data = {
                'authors': [],
                'author_profiles': [],
                'books': [],
                'tags': [],
                'book_tags': [],
            }
            self._save()
            self._seed()

    def _save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _next_id_for(self, entity):
        items = self.data.get(entity, [])
        if not items:
            return 1
        return max(item['id'] for item in items) + 1

    def now(self):
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # 初始数据

    def _seed(self):
        now = self.now()
        author_id = self._next_id_for('authors')
        self.data['authors'].append({
            'id': author_id,
            'name': 'Лев Толстой',
            'birth_date': '1828-09-09',
            'is_active': 1,
            'reputation': 10,
            'created_at': now,
            'updated_at': now,
        })
        self.data['author_profiles'].append({
            'id': self._next_id_for('author_profiles'),
            'author_id': author_id,
            'website': 'https://ru.wikipedia.org/wiki/Толстой,_Лев_Николаевич',
            'bio': 'Русский писатель, автор романа «Война и мир».',
            'preferred_genre': 'FANTASY',
        })
        tags = ['Классика', 'Фантастика', 'Детектив', 'История', 'Новинка']
        for tag_name in tags:
            self.data['tags'].append({
                'id': self._next_id_for('tags'),
                'name': tag_name,
            })

        # 加一本种子书
        book_id = self._next_id_for('books')
        self.data['books'].append({
            'id': book_id,
            'author_id': author_id,
            'title': 'Война и мир',
            'description': 'Роман-эпопея, описывающий русское общество в эпоху войн против Наполеона в 1805–1812 годах.',
            'published_date': '1869-01-01',
            'pages': 1225,
            'rating': 9.5,
            'price': 450.00,
            'stock': 15,
            'status': 'PUBLISHED',
            'is_featured': 1,
            'is_published': 1,
            'image_url': 'https://covers.openlibrary.org/b/id/8234031-L.jpg',
            'created_at': now,
            'updated_at': now,
        })
        # 关联标签
        self.data['book_tags'].append({'book_id': book_id, 'tag_id': 1})
        self.data['book_tags'].append({'book_id': book_id, 'tag_id': 4})

        self._save()

    # 作者相关

    def get_authors(self):
        return sorted(self.data['authors'], key=lambda a: a['name'])

    def get_author(self, author_id):
        for a in self.data['authors']:
            if a['id'] == author_id:
                return a
        return None

    def create_author(self, name, birth_date, is_active, reputation):
        now = self.now()
        author = {
            'id': self._next_id_for('authors'),
            'name': name,
            'birth_date': birth_date,
            'is_active': is_active,
            'reputation': reputation,
            'created_at': now,
            'updated_at': now,
        }
        self.data['authors'].append(author)
        # 顺便建个空 profile
        self.data['author_profiles'].append({
            'id': self._next_id_for('author_profiles'),
            'author_id': author['id'],
            'website': '',
            'bio': '',
            'preferred_genre': 'FANTASY',
        })
        self._save()
        return author['id']

    def update_author(self, author_id, name, birth_date, is_active, reputation):
        for a in self.data['authors']:
            if a['id'] == author_id:
                a['name'] = name
                a['birth_date'] = birth_date
                a['is_active'] = is_active
                a['reputation'] = reputation
                a['updated_at'] = self.now()
                self._save()
                return True
        return False

    def count_books_by_author(self, author_id):
        count = 0
        for b in self.data['books']:
            if b['author_id'] == author_id:
                count += 1
        return count

    # 图书相关

    def get_books(self):
        return sorted(self.data['books'], key=lambda b: b.get('created_at', ''), reverse=True)

    def get_book(self, book_id):
        for b in self.data['books']:
            if b['id'] == book_id:
                return b
        return None

    def create_book(self, author_id, title, description, published_date,
                    pages, rating, price, stock, status, is_featured, is_published,
                    image_url=''):
        now = self.now()
        book = {
            'id': self._next_id_for('books'),
            'author_id': author_id,
            'title': title,
            'description': description,
            'published_date': published_date,
            'pages': pages,
            'rating': rating,
            'price': price,
            'stock': stock,
            'status': status,
            'is_featured': is_featured,
            'is_published': is_published,
            'image_url': image_url,
            'created_at': now,
            'updated_at': now,
        }
        self.data['books'].append(book)
        self._save()
        return book['id']

    def update_book(self, book_id, author_id, title, description, published_date,
                    pages, rating, price, stock, status, is_featured, is_published,
                    image_url=''):
        for b in self.data['books']:
            if b['id'] == book_id:
                b['author_id'] = author_id
                b['title'] = title
                b['description'] = description
                b['published_date'] = published_date
                b['pages'] = pages
                b['rating'] = rating
                b['price'] = price
                b['stock'] = stock
                b['status'] = status
                b['is_featured'] = is_featured
                b['is_published'] = is_published
                if image_url:
                    b['image_url'] = image_url
                b['updated_at'] = self.now()
                self._save()
                return True
        return False

    def delete_book(self, book_id):
        # 删书 + 清关联标签
        self.data['books'] = [b for b in self.data['books'] if b['id'] != book_id]
        self.data['book_tags'] = [bt for bt in self.data['book_tags'] if bt['book_id'] != book_id]
        self._save()

    # 标签相关

    def get_tags(self):
        return sorted(self.data['tags'], key=lambda t: t['name'])

    def get_or_create_tag(self, name):
        for t in self.data['tags']:
            if t['name'].lower() == name.lower():
                return t['id']
        tag = {'id': self._next_id_for('tags'), 'name': name}
        self.data['tags'].append(tag)
        self._save()
        return tag['id']

    def get_tags_for_book(self, book_id):
        ids = [bt['tag_id'] for bt in self.data['book_tags'] if bt['book_id'] == book_id]
        result = []
        for t in self.data['tags']:
            if t['id'] in ids:
                result.append(t)
        return result

    def get_tag_names_for_book(self, book_id):
        tags = self.get_tags_for_book(book_id)
        return [t['name'] for t in tags]

    def set_book_tags(self, book_id, tag_ids):
        self.data['book_tags'] = [bt for bt in self.data['book_tags'] if bt['book_id'] != book_id]
        for tid in tag_ids:
            self.data['book_tags'].append({'book_id': book_id, 'tag_id': tid})
        self._save()

    # 统计

    def count(self, entity):
        return len(self.data.get(entity, []))
