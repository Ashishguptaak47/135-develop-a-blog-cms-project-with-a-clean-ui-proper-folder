from flask import Flask, render_template, request, redirect, url_for, flash, abort
import markdown
from database import (
    init_db, get_all_posts, get_categories, get_post_by_slug, 
    get_post_by_id, create_post, update_post, delete_post
)

app = Flask(__name__)
app.secret_key = "super-secret-cms-key"

# Initialize database
init_db()

@app.template_filter('render_markdown')
def render_markdown(text):
    if not text:
        return ""
    return markdown.markdown(text, extensions=['fenced_code', 'tables', 'nl2br'])

@app.route('/')
def index():
    category = request.args.get('category')
    posts = get_all_posts(published_only=True, category=category)
    categories = get_categories()
    return render_template('index.html', posts=posts, categories=categories, selected_category=category)

@app.route('/post/<slug>')
def post_detail(slug):
    post = get_post_by_slug(slug)
    if not post or (not post['published']):
        abort(404)
    return render_template('post.html', post=post)

@app.route('/admin')
def admin_dashboard():
    posts = get_all_posts(published_only=False)
    return render_template('admin.html', posts=posts)

@app.route('/admin/new', methods=['GET', 'POST'])
def new_post():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'General').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'
        
        if not title or not content:
            flash('Title and Content are required.', 'danger')
            return render_template('editor.html', title=title, category=category, content=content, published=published)
            
        create_post(title, category, content, published)
        flash('Post created successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('editor.html', is_edit=False)

@app.route('/admin/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    post = get_post_by_id(post_id)
    if not post:
        abort(404)
        
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', 'General').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'
        
        if not title or not content:
            flash('Title and Content are required.', 'danger')
            return render_template('editor.html', post=post, is_edit=True)
            
        update_post(post_id, title, category, content, published)
        flash('Post updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('editor.html', post=post, is_edit=True)

@app.route('/admin/delete/<int:post_id>', methods=['POST'])
def remove_post(post_id):
    delete_post(post_id)
    flash('Post deleted successfully.', 'info')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
