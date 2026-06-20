#!/usr/bin/python3
from flask import Flask, render_template, request, session, jsonify
from flask_pymongo import PyMongo
from flask_cors import CORS
import requests
import user
import book
import auth
import config
import json

app = Flask(__name__)
# supports_credentials so the browser sends the session cookie on API calls
CORS(app, supports_credentials=True)

app.secret_key = config.SECRET_KEY
app.config["MONGO_URI"] = config.MONGO_URI
mongo = PyMongo(app)


# Webpages section
# return toppage
@app.route('/')
def toppage():
    return render_template('index.html')


# return search page
@app.route('/search')
def search_page():
    return render_template('search.html')


# return camera page
@app.route('/camera')
def camera_page():
    return render_template('camera.html')


# API section
# return user information
@app.route('/api/v1/user/<username>')
def userdata(username):
    data = user.fetch_userdata_fromDB(username)
    return json.dumps(data)


# return user's reading status
@app.route('/api/v1/user/<username>/<isbn>')
def reading_status(username, isbn):
    data = user.fetch_readingstatus(username, isbn)
    return json.dumps(data)


# return book information
@app.route('/api/v1/book/<isbn>')
def bookinfo(isbn):
    data = book.fetch_bookinfo(isbn)
    return json.dumps(data)


# record reading status (for the logged-in user)
@app.route('/api/v1/record', methods=['POST'])
def record():
    username = session.get('username')
    if not username:
        return jsonify({"error": "login required"}), 401
    data = json.loads(request.data.decode('utf-8'))
    status = data['status']
    isbn = data['isbn']
    return user.update_userdata(username, status, isbn)


# Auth section
# register a new account
@app.route('/api/v1/auth/register', methods=['POST'])
def auth_register():
    data = request.get_json(force=True, silent=True) or {}
    result = auth.register_user(data.get('username'), data.get('password'))
    return jsonify(result), (200 if result['ok'] else 400)


# log in and start a session
@app.route('/api/v1/auth/login', methods=['POST'])
def auth_login():
    data = request.get_json(force=True, silent=True) or {}
    username = data.get('username')
    if auth.verify_user(username, data.get('password')):
        session['username'] = username
        return jsonify({"ok": True, "username": username})
    return jsonify({"ok": False, "error": "invalid credentials"}), 401


# end the session
@app.route('/api/v1/auth/logout', methods=['POST'])
def auth_logout():
    session.pop('username', None)
    return jsonify({"ok": True})


# return the currently logged-in user
@app.route('/api/v1/auth/me')
def auth_me():
    username = session.get('username')
    if username:
        return jsonify({"username": username})
    return jsonify({"username": None}), 401


# search ISBN from DB
@app.route('/api/v1/book/search')
def search_ISBN():
    query = request.args.get('title')
    data = json.dumps(book.search_ISBN(query))
    return data


# get data from NDL
@app.route('/api/v1/book/search/more')
def search_ISBN_more():
    query = request.args.get('title')
    data = json.dumps(book.get_ISBN_fromNDL(query))
    return data


if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=8080)
