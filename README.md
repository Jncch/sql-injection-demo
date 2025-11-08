# SQL Injection デモアプリケーション

このプロジェクトは、**教育目的のSQL Injectionデモアプリケーション**です。
セキュリティの重要性を学ぶために、意図的に脆弱性を持つアプリケーションとして設計されています。

**警告**: このアプリケーションは実際の本番環境では絶対に使用しないでください。

## 📋 プロジェクト構成

```
sql-injection-demo/
├── backend/                 # Pythonバックエンド（Flask）
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py              # メインアプリケーション
├── frontend/               # Reactフロントエンド
│   ├── Dockerfile
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js
│       ├── App.css
│       ├── index.js
│       ├── index.css
│       └── components/
│           ├── LoginPage.js
│           ├── LoginPage.css
│           ├── DashboardPage.js
│           └── DashboardPage.css
├── docker-compose.yml
└── README.md
```

## 🛠️ 技術スタック

### バックエンド
- **言語**: Python 3.11
- **フレームワーク**: Flask 3.0.0
- **データベース**: SQLite3
- **ポート**: 8000

### フロントエンド
- **言語**: JavaScript
- **フレームワーク**: React 18.2.0
- **ポート**: 3000

### インフラ
- **コンテナ化**: Docker & Docker Compose

## 🚀 セットアップと起動手順

### 前提条件
- Docker Desktop がインストールされていること
- Docker Compose が利用可能であること

### 1. プロジェクトのクローン/配置

プロジェクトディレクトリに移動します：
```bash
cd sql-injection-demo
```

### 2. Docker環境の起動

以下のコマンドでフロントエンドとバックエンドのコンテナを起動します：

```bash
docker-compose up --build
```

初回起動時は依存関係のインストールに数分かかる場合があります。

### 3. アプリケーションへのアクセス

起動が完了したら、以下のURLにアクセスします：

- **フロントエンド**: http://localhost:3000
- **バックエンドAPI**: http://localhost:8000

## 検証手順

### 正常なログイン

データベースには以下のユーザーが登録されています：

| ユーザー名 | パスワード | 役割 |
|-----------|-----------|------|
| admin | admin123 | admin |
| john_doe | password123 | user |
| alice | alice2023 | user |
| bob | bobsecure | user |
| secret_user | topsecret | admin |

**手順**:
1. ログイン画面で `admin` / `admin123` を入力
2. 「ログイン」ボタンをクリック
3. ダッシュボードが表示され、実行されたSQLクエリと結果を確認

### SQL Injection攻撃のデモ

**攻撃シナリオ**: パスワード認証をバイパスして、データベース内の全ユーザー情報を取得

**手順**:

1. ログイン画面で以下を入力：
   - **ユーザー名**: `' OR '1'='1' -- -`
   - **パスワード**: （任意の文字列）

2. 「ログイン」ボタンをクリック

3. ダッシュボードで以下を確認：
   - **実行されたSQLクエリ**: SQL Injectionが成功した形跡
   - **取得されたユーザー数**: 5名（全ユーザー）
   - **ユーザーテーブル**: すべてのユーザーのID、ユーザー名、パスワード、メール、役割が表示される

### 攻撃が成功する理由

バックエンドのコード（`backend/app.py`）で、以下のように脆弱なSQLクエリが構築されています：

```python
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
```

入力値 `' OR '1'='1' -- -` が挿入されると、クエリは以下のようになります：

```sql
SELECT * FROM users WHERE username = '' OR '1'='1' -- -' AND password = 'anything'
```

- `''` で最初の文字列を閉じる
- `OR '1'='1'` で条件を常に真にする
- `-- -` でそれ以降をコメントアウトし、パスワードチェックを無効化

結果として、全ユーザーが取得されます。

## 脆弱性の対策

### 問題点
1. **直接的な文字列連結**: ユーザー入力がSQLクエリに直接埋め込まれている
2. **入力検証の欠如**: サニタイゼーションやバリデーションが実施されていない
3. **プリペアドステートメントの不使用**: SQLインジェクションを防ぐ基本的な対策がない

### 推奨される対策

#### 1. プリペアドステートメント（パラメータ化クエリ）の使用

**安全なコード例（Python/SQLite）**:
```python
cursor.execute(
    "SELECT * FROM users WHERE username = ? AND password = ?",
    (username, password)
)
```

#### 2. ORMの使用

**SQLAlchemy の例**:
```python
user = User.query.filter_by(username=username, password=password).first()
```

#### 3. 入力検証

```python
import re

def validate_username(username):
    # 英数字とアンダースコアのみ許可
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        raise ValueError("Invalid username format")
    return username
```

#### 4. 最小権限の原則

- データベースユーザーに必要最小限の権限のみを付与
- 読み取り専用アカウントを使用する場合は、書き込み権限を与えない

## その他の攻撃パターン

以下の攻撃パターンも試すことができます：

### パターン1: UNION攻撃
```
' UNION SELECT id, username, password, email, role FROM users -- -
```

### パターン2: コメント利用
```
admin' -- -
```

### パターン3: 常に真の条件
```
' OR 1=1 -- -
```

## 学習リソース

- [OWASP SQL Injection](https://owasp.org/www-community/attacks/SQL_Injection)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [PortSwigger SQL Injection](https://portswigger.net/web-security/sql-injection)

## 停止方法

コンテナを停止するには：

```bash
docker-compose down
```

データベースも含めて完全に削除する場合：

```bash
docker-compose down -v
```

## 免責事項

このアプリケーションは教育目的のみで提供されています。実際のシステムに対して、許可なくSQLインジェクション攻撃を行うことは違法です。このデモアプリケーションを使用することで生じたいかなる損害についても、作成者は責任を負いません。

## ライセンス

このプロジェクトは教育目的で提供されています。

---

**作成日**: 2025年11月7日
