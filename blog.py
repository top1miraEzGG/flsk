import sqlite3

from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)
from werkzeug.exceptions import abort

from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint('blog', __name__)

@bp.route('/')
def index():
    db = get_db()
    posts = db.execute(
        'SELECT p.id, title, body, created, author_id, username,'
        ' GROUP_CONCAT(t.name, \',\') AS tags'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' LEFT JOIN post_tags pt ON pt.post_id = p.id'
        ' LEFT JOIN tags t ON t.id = pt.tag_id'
        ' GROUP BY p.id'
        ' ORDER BY created DESC'
    ).fetchall()
    return render_template('blog/index.html', posts=posts)

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    db = get_db()
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        tag_ids = request.form.getlist('tags')
        error = None

        if not title:
            error = 'Заголовок обязателен.'

        if error is not None:
            flash(error, 'error')
        else:
            try:
                cur = db.execute(
                    'INSERT INTO post (title, body, author_id)'
                    ' VALUES (?, ?, ?)',
                    (title, body, g.user['id'])
                )
                post_id = cur.lastrowid
                for tag_id in tag_ids:
                    # вставится только если такой тег есть в таблице tags
                    db.execute(
                        'INSERT OR IGNORE INTO post_tags (post_id, tag_id)'
                        ' SELECT ?, id FROM tags WHERE id = ?',
                        (post_id, tag_id)
                    )
                db.commit()
            except sqlite3.Error:
                db.rollback()
                flash('Не удалось сохранить пост', 'error')
                return redirect(url_for('blog.create'))
            return redirect(url_for('blog.index'))

    tags = db.execute('SELECT id, name FROM tags ORDER BY name').fetchall()
    return render_template('blog/create.html', tags=tags)

def get_post(id, check_author=True):
    post = get_db().execute(
        'SELECT p.id, title, body, created, author_id, username'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' WHERE p.id = ?',
        (id,)
    ).fetchone()

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post['author_id'] != g.user['id']:
        abort(403)

    return post

@bp.route('/<int:id>/update', methods=('GET', 'POST'))
@login_required
def update(id):
    post = get_post(id)

    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        error = None

        if not title:
            error = 'Заголовок обязателен.'

        if error is not None:
            flash(error, 'error')
        else:
            db = get_db()
            db.execute(
                'UPDATE post SET title = ?, body = ?'
                ' WHERE id = ?',
                (title, body, id)
            )
            db.commit()
            return redirect(url_for('blog.index'))

    return render_template('blog/update.html', post=post)

@bp.route('/<int:id>/delete', methods=('POST',))
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    db.execute('DELETE FROM post_tags WHERE post_id = ?', (id,))
    db.execute('DELETE FROM post WHERE id = ?', (id,))
    db.commit()
    return redirect(url_for('blog.index'))