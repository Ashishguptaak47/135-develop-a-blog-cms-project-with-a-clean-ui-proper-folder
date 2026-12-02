import os
import pytest

# Configure test environment variable before importing database
os.environ["BLOG_DB"] = "test_blog.db"

from main import app
import database

@pytest.fixture
def client():
    # Reset test database
    if os.path.exists("test_blog.db"):
        os.remove("test_blog.db")
        
    database.init_db()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
        
    if os.path.exists("test_blog.db"):
        os.remove("test_blog.db")

def test_homepage(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b"DevBlog CMS" in rv.data

def test_create_and_view_post(client):
    # Create a draft/published post
    response = client.post('/admin/new', data={
        'title': 'Test Blog Post',
        'category': 'Testing',
        'content': 'This is a **markdown** body.',
        'published': 'on'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Post created successfully!" in response.data
    
    # View post on home page
    rv = client.get('/')
    assert b"Test Blog Post" in rv.data
    
    # View individual post detail page
    post_rv = client.get('/post/test-blog-post')
    assert post_rv.status_code == 200
    assert b"<strong>markdown</strong>" in post_rv.data

def test_edit_post(client):
    # Create initial post
    database.create_post("Original Title", "General", "Original Content", True)
    post = database.get_post_by_slug("original-title")
    
    # Edit post
    response = client.post(f'/admin/edit/{post["id"]}', data={
        'title': 'Updated Title',
        'category': 'General',
        'content': 'Updated Content',
        'published': 'on'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Post updated successfully!" in response.data
    
    updated_post = database.get_post_by_id(post['id'])
    assert updated_post['title'] == 'Updated Title'

def test_delete_post(client):
    database.create_post("To Delete", "General", "Body", True)
    post = database.get_post_by_slug("to-delete")
    
    rv = client.post(f'/admin/delete/{post["id"]}', follow_redirects=True)
    assert rv.status_code == 200
    assert b"Post deleted successfully." in rv.data
    
    deleted_post = database.get_post_by_id(post['id'])
    assert deleted_post is None
