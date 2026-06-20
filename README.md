# bookmanager

ISBN / 書名から書籍を検索し、読書ステータス（read / reading / unread / wish）を
記録する蔵書管理アプリ。書誌データは国立国会図書館（NDL）の OpenSearch API から取得する。

## 構成

- **Backend**: Python + Flask（`app.py`）
  - `book.py` … 書誌情報の取得・検索（NDL API + MongoDB キャッシュ）
  - `user.py` … 読書ステータスの記録・集計
- **Frontend**: Jinja2 テンプレート（`templates/`）+ バニラ JS（`static/js/`）
  - `index` … ISBN 検索とステータス記録
  - `search` … 書名検索
  - `camera` … バーコード（ISBN）スキャン（QuaggaJS）
- **DB**: MongoDB（database: `bookmeter`、collections: `book`, `status`）
- **API 仕様**: `api.yml`（OpenAPI 3.0）
- `camera.py` … pyzbar によるバーコード読み取りの単体スクリプト（実験用）

## セットアップ

```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

MongoDB をローカルで起動しておく（デフォルトで `mongodb://localhost:27017/bookmeter` に接続）。

接続先や secret_key を変えたい場合は `.env.example` を `.env` にコピーして編集する
（`MONGO_URI` / `SECRET_KEY` を環境変数でも指定可能。`.env` は gitignore 済み）。

## 起動

```sh
python3 app.py
```

`http://localhost:8080` で待ち受ける。

## API

| Method | Path | 説明 |
| --- | --- | --- |
| GET | `/api/v1/user/<username>` | 読了数の集計（read/reading/unread/wish） |
| GET | `/api/v1/user/<username>/<isbn>` | 特定書籍の読書ステータス |
| GET | `/api/v1/book/<isbn>` | 書誌情報（無ければ NDL から取得しキャッシュ） |
| GET | `/api/v1/book/search?title=` | DB 内の書名検索 |
| GET | `/api/v1/book/search/more?title=` | NDL からの追加検索 |
| POST | `/api/v1/record` | 読書ステータスの記録（ログイン必須・ユーザーはセッション） |
| POST | `/api/v1/auth/register` | アカウント登録 |
| POST | `/api/v1/auth/login` | ログイン（セッション開始） |
| POST | `/api/v1/auth/logout` | ログアウト |
| GET | `/api/v1/auth/me` | ログイン中のユーザー |

詳細は `api.yml` を参照。

## テスト

mongomock を使い、MongoDB を起動せずに API をテストできる。

```sh
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

## 既知の課題 / これからやること

- [ ] 依存を最新の Flask / PyMongo へ移行（現状は互換性のためバージョン固定。`Collection.insert()` や `JSON_AS_ASCII` が最新では非対応）
- [x] `username` のハードコード解消。アカウント登録 + セッションログイン（`auth.py`、パスワードは werkzeug でハッシュ化）
- [x] MongoDB 接続情報のハードコードを環境変数化（`config.py` + `.env`）
- [x] テスト基盤（pytest + mongomock）
- [x] カメラでスキャンした ISBN を検索フローへ連携（`/?isbn=` でトップへ受け渡し）
- [ ] カメラでスキャンした ISBN を検索フローへ連携する処理が未接続
