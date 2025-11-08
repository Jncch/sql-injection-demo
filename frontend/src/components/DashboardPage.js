import React from 'react';
import './DashboardPage.css';

function DashboardPage({ loginData, onLogout }) {
  return (
    <div className="dashboard-container">
      <div className="dashboard-box">
        <div className="dashboard-header">
          <h1>ダッシュボード</h1>
          <button onClick={onLogout} className="logout-button">
            ログアウト
          </button>
        </div>

        <div className="dashboard-content">
          <div className="success-message">
            ✓ ログインに成功しました
          </div>

          <div className="section">
            <h2>実行されたSQLクエリ</h2>
            <div className="sql-query">
              <pre>{loginData.query}</pre>
            </div>
          </div>

          <div className="section">
            <h2>クエリ結果</h2>
            <div className="result-info">
              <p><strong>取得されたユーザー数:</strong> {loginData.result_count}</p>
            </div>

            {loginData.users && loginData.users.length > 0 && (
              <div className="users-table-container">
                <table className="users-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>ユーザー名</th>
                      <th>パスワード</th>
                      <th>メール</th>
                      <th>役割</th>
                    </tr>
                  </thead>
                  <tbody>
                    {loginData.users.map((user) => (
                      <tr key={user.id}>
                        <td>{user.id}</td>
                        <td>{user.username}</td>
                        <td>{user.password}</td>
                        <td>{user.email}</td>
                        <td>
                          <span className={`role-badge ${user.role}`}>
                            {user.role}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="section warning-section">
            <h2>⚠️ 脆弱性の説明</h2>
            <div className="warning-content">
              <p>
                このアプリケーションは<strong>SQLインジェクション</strong>の脆弱性を持っています。
              </p>
              <p>
                攻撃例: ユーザー名に <code>' OR '1'='1' -- -</code> を入力することで、
                パスワードの検証をバイパスし、データベース内の全ユーザー情報にアクセスできます。
              </p>
              <h3>攻撃が成功する理由:</h3>
              <ul>
                <li>入力値がSQLクエリに直接連結されている</li>
                <li>入力のサニタイズやバリデーションが行われていない</li>
                <li>プリペアドステートメントが使用されていない</li>
              </ul>
              <h3>対策方法:</h3>
              <ul>
                <li>プリペアドステートメント（パラメータ化クエリ）を使用する</li>
                <li>ORMを使用してSQLクエリを抽象化する</li>
                <li>入力値の厳格なバリデーションを実施する</li>
                <li>最小権限の原則に従ったデータベースアクセス権限を設定する</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DashboardPage;
