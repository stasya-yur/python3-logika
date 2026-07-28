from flask import Flask, redirect, url_for, request, render_template, abort, session
from settings import *
from db_scripts import *
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)


@app.route('/')
@app.route('/index')
def index():
    user = get_user()
    posts = get_last_posts(4)
    return render_template('index.html', user=user, posts=posts)


@app.route('/about')
def about():
    user = get_user()

    return render_template('about.html', user=user)

@app.route('/user/edit', methods=['POST', 'GET'])
def user_edit():
    if 'AUTH' not in session:
        abort(403)

    # Перетворюємо sqlite3.Row на нормальний словник Python
    old_user = dict(get_user())
    user = old_user.copy()  # Тепер .copy() працює!

    errors = []

    if request.method == 'POST':
        user['name'] = request.form.get('name', '')
        user['login'] = request.form.get('login', '')
        user['description_short'] = request.form.get('description_short', '')
        user['description'] = request.form.get('description', '')

        if not user['name']:
            errors.append("Поле Ім'я не може бути порожнім!")

        if not user['login']:
            errors.append('Поле Логін не може бути порожнім!')

        if not user['description_short']:
            errors.append('Поле Короткий опис не може бути порожнім!')

        if not user['description']:
            errors.append('Поле Опис не може бути порожнім!')

        # Зміна пароля
        new_password = request.form.get('password', '')
        password_confirm = request.form.get('password_confirm', '')

        if new_password != '':
            if new_password != password_confirm:
                errors.append('Пароль і підтвердження паролю не співпадають!')
            elif len(new_password) < 8:
                errors.append('Пароль має бути не менше 8 символів!')
            else:
                user['password'] = generate_password_hash(new_password)
        else:
            user['password'] = old_user['password']

        # Картинка (використовуємо звичайний доступ за ключем або .get)
        if 'image' in request.files and request.files['image'].filename != '':
            image = request.files['image']
            image.save(f"{PATH_UPLOADS}{image.filename}")
            user['image'] = image.filename
        else:
            # Оскільки old_user тепер dict, тут можна і old_user.get('image'), і old_user['image']
            user['image'] = old_user['image']

        if not errors:
            user['id'] = old_user['user_id']
            update_user(user)
            return redirect(url_for('index'))

    return render_template('user_edit.html', user=user, errors=errors)


@app.route('/auth', methods=['POST', 'GET'])
def auth():
    if 'AUTH' in session:
        return redirect(url_for('index'))

    errors = []
    user = get_user()
    if request.method == 'POST':

        if request.form['login'] == '':
            errors.append('Поле Логін не може бути порожнім!')

        if user['login'] != request.form['login']:
            errors.append('Логін не вірний!')

        if request.form['password'] == '':
            errors.append('Поле Пароль не може бути порожнім!')
        else:
            if not check_password_hash(user['password'], request.form['password']):
            #if user['password'] != request.form['password']:
                errors.append('Пароль невірний!')

        if not errors:
            session['AUTH'] = True
            # session['user'] = user['login']
            # session['image'] = user['image']

            return redirect(url_for('index'))

    return render_template('auth.html', errors=errors)


@app.route('/out')
def out():
    if 'AUTH' in session:
        session.clear()

    return redirect(url_for('auth'))

@app.route('/post/category/<category_name>', methods=['POST', 'GET'])
def post_category(category_name):
    category = get_category_by_name(category_name)
    if not category:
        abort(404)

    errors = []
    if request.method == 'POST':
        title = request.form['title'].strip()
        if title == '':
            errors.append('Заголовок не може бути порожнім!')
        elif len(title) > 100:
            errors.append('Заголовок повинен містити не більше 100 символів!')

        # Помилок немає - зберігаємо пост
        if len(errors) == 0:
            filename = None

            # Перевіряємо чи є файл у запиті і чи він не порожній
            if 'image' in request.files and request.files['image'].filename != '':
                image = request.files['image']
                image.save(f"{PATH_UPLOADS}{image.filename}")
                filename = image.filename

            add_post(category['category_id'], request.form['post'], request.form['title'], filename)

    posts = get_posts(category['category_id'])

    return render_template('post_category.html', category=category, posts=posts, errors=errors)

@app.route('/post/view/<post_id>')
def post_view(post_id):
    post = get_post(post_id)

    if not post:
        abort(404)

    category = get_category(post['category_id'])

    return render_template('post_view.html', category=category, post=post)


@app.route('/post/delete/<post_id>/<category_name>')
def delete_post(post_id, category_name):
    del_post(post_id)

    return redirect(f'/post/category/{category_name}')


app.config['SECRET_KEY'] = SECRET_KEY

if __name__ == '__main__':
    app.run(debug=True)