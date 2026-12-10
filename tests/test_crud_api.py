import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from posts.models import Comment, Group, Post

pytestmark = pytest.mark.django_db


@pytest.fixture
def data():
    user = get_user_model().objects.create_user('author', password='pass12345')
    other = get_user_model().objects.create_user('other', password='pass12345')
    group = Group.objects.create(title='Group', slug='group', description='Text')
    post = Post.objects.create(author=user, text='Post', group=group)
    comment = Comment.objects.create(author=user, post=post, text='Comment')
    return user, other, group, post, comment


def client_for(user):
    client = APIClient()
    response = client.post('/api/v1/api-token-auth/', {
        'username': user.username, 'password': 'pass12345'
    }, format='json')
    assert response.status_code == 200
    client.credentials(HTTP_AUTHORIZATION='Token ' + response.data['token'])
    return client


def test_guest(data):
    _, _, group, post, comment = data
    for url in ('posts/', f'posts/{post.pk}/', 'groups/',
                f'groups/{group.pk}/', f'posts/{post.pk}/comments/',
                f'posts/{post.pk}/comments/{comment.pk}/'):
        assert APIClient().get('/api/v1/' + url).status_code == 401


def test_posts(data):
    user, other, group, post, _ = data
    client = client_for(user)
    url = '/api/v1/posts/'
    result = client.post(url, {'text': 'New', 'group': group.pk,
                               'author': other.username}, format='json')
    assert result.status_code == 201
    assert result.data['author'] == user.username
    detail = f'{url}{result.data["id"]}/'
    assert client.get(url).status_code == 200
    assert client.get(detail).status_code == 200
    assert client.put(detail, {'text': 'Changed'}, format='json').status_code == 200
    assert client.patch(detail, {'text': 'Patched'}, format='json').data['text'] == 'Patched'
    foreign = client_for(other)
    assert foreign.get(detail).status_code == 200
    for method in (foreign.put, foreign.patch, foreign.delete):
        assert method(detail, {'text': 'Denied'}, format='json').status_code == 403
    assert client.delete(detail).status_code == 204
    assert client.get(detail).status_code == 404
    assert client.post(url, {}, format='json').status_code == 400


def test_groups(data):
    user, _, group, _, _ = data
    client = client_for(user)
    url = '/api/v1/groups/'
    detail = f'{url}{group.pk}/'
    assert client.get(url).status_code == 200
    assert client.get(detail).data['slug'] == group.slug
    assert client.post(url, {}, format='json').status_code == 405
    assert client.patch(detail, {}, format='json').status_code == 405
    assert client.delete(detail).status_code == 405


def test_comments(data):
    user, other, _, post, _ = data
    client = client_for(user)
    another = Post.objects.create(author=user, text='Another')
    url = f'/api/v1/posts/{post.pk}/comments/'
    result = client.post(url, {'text': 'New', 'post': another.pk,
                               'author': other.username}, format='json')
    assert result.status_code == 201
    assert result.data['post'] == post.pk
    assert result.data['author'] == user.username
    detail = f'{url}{result.data["id"]}/'
    assert client.get(url).status_code == 200
    assert client.get(detail).status_code == 200
    assert client.put(detail, {'text': 'Changed'}, format='json').status_code == 200
    assert client.patch(detail, {'text': 'Patched'}, format='json').data['text'] == 'Patched'
    foreign = client_for(other)
    assert foreign.get(detail).status_code == 200
    for method in (foreign.put, foreign.patch, foreign.delete):
        assert method(detail, {'text': 'Denied'}, format='json').status_code == 403
    wrong = f'/api/v1/posts/{another.pk}/comments/{result.data["id"]}/'
    assert client.get(wrong).status_code == 404
    missing = f'/api/v1/posts/{another.pk + 999}/comments/'
    assert client.get(missing).status_code == 404
    assert client.post(missing, {'text': 'New'}, format='json').status_code == 404
    assert client.delete(detail).status_code == 204
