# coding: utf-8

import pytest 
from flask import url_for
from datetime import datetime
from conduit.profile.serializers import profile_schema 


@pytest.fixture
def auth_token(testapp, user):
    """
    Fixture para fazer login e retornar um token de autenticação.
    Remove a duplicação do bloco de login.
    """
    user = user.get()
    resp = testapp.post_json(url_for('user.login_user'), {'user': {
        'email': user.email,
        'password': 'myprecious'
    }})
    return str(resp.json['user']['token'])


@pytest.fixture
def new_article(testapp, auth_token):
    """
    Fixture para criar um novo artigo (usando o token) e
    retornar a resposta da criação.
    """
    resp = testapp.post_json(url_for('articles.make_article'), {
        "article": {
            "title": "How to train your dragon",
            "description": "Ever wonder how?",
            "body": "You have to believe",
            "tagList": ["reactjs", "angularjs", "dragons"]
        }
    }, headers={
        'Authorization': 'Token {}'.format(auth_token)
    })
    return resp



class TestArticleViews:

    def test_get_articles_by_author(self, testapp, user, auth_token):
        user = user.get()
        for _ in range(2):
            testapp.post_json(url_for('articles.make_article'), {
                "article": {
                    "title": "How to train your dragon {}".format(_),
                    "description": "Ever wonder how?",
                    "body": "You have to believe",
                    "tagList": ["reactjs", "angularjs", "dragons"]
                }
            }, headers={
                'Authorization': 'Token {}'.format(auth_token)
            })

        resp = testapp.get(url_for('articles.get_articles', author=user.username))
        assert len(resp.json['articles']) == 2

    def test_favorite_an_article(self, testapp, auth_token, new_article):
        resp = testapp.post(url_for('articles.favorite_an_article',
                                     slug=new_article.json['article']['slug']),
                             headers={
                                 'Authorization': 'Token {}'.format(auth_token)
                             }
                           )
        assert resp.json['article']['favorited']

    def test_get_articles_by_favoriter(self, testapp, user, auth_token):
        user = user.get()
        for _ in range(2):
            testapp.post_json(url_for('articles.make_article'), {
                "article": {
                    "title": "How to train your dragon {}".format(_),
                    "description": "Ever wonder how?",
                    "body": "You have to believe",
                    "tagList": ["reactjs", "angularjs", "dragons"]
                }
            }, headers={
                'Authorization': 'Token {}'.format(auth_token)
            })

        resp = testapp.get(url_for('articles.get_articles', author=user.username))
        assert len(resp.json['articles']) == 2

    def test_make_article(self, user, new_article):
        user = user.get()
        assert new_article.json['article']['author']['email'] == user.email
        assert new_article.json['article']['body'] == 'You have to believe'

    def test_make_comment_correct_schema(self, testapp, user, auth_token, new_article):
        user = user.get()
        slug = new_article.json['article']['slug']
        
        # make a comment
        resp = testapp.post_json(url_for('articles.make_comment_on_article', slug=slug), {
            "comment": {
                "createdAt": datetime.now().isoformat(),
                "body": "You have to believe",
            }
        }, headers={
            'Authorization': 'Token {}'.format(auth_token)
        })

        # check
        authorp = resp.json['comment']['author']
        del authorp['following']
        assert profile_schema.dump(user)['profile'] == authorp