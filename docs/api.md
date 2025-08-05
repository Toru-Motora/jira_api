# JIRA API REST エンドポイント ドキュメント

このドキュメントでは、JIRA APIのREST エンドポイントの使用方法について説明します。

## 概要

このAPIは、JIRA REST APIを使用して課題を検索し、結果をJSON形式またはマークダウン形式で返すエンドポイントを提供します。

## エンドポイント

### ヘルスチェック

```
GET /api/health
```

サーバーの状態を確認するためのエンドポイントです。

**レスポンス例:**

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

### JIRA課題の取得

```
POST /api/jira/issues
```

JIRA課題を取得し、JSON形式で返すエンドポイントです。

**リクエストボディ:**

```json
{
  "credentials": {
    "domain": "your-domain.atlassian.net",
    "email": "your-email@example.com",
    "api_token": "your-api-token",
    "project_key": "PROJECT"
  },
  "query_params": {
    "custom_jql": "project = PROJECT ORDER BY priority DESC",
    "max_results": 50,
    "include_description": true,
    "include_comments": false,
    "output_format": "json"
  }
}
```

**パラメータの説明:**

- `credentials`: JIRA認証情報
  - `domain`: JIRAドメイン (例: 'your-domain.atlassian.net')
  - `email`: JIRAアカウントのメールアドレス
  - `api_token`: JIRA APIトークン
  - `project_key`: JIRAプロジェクトキー

- `query_params`: クエリパラメータ
  - `custom_jql`: カスタムJQLクエリ (オプション)
  - `max_results`: 最大結果数 (デフォルト: 50)
  - `include_description`: 説明を含めるかどうか (デフォルト: false)
  - `include_comments`: コメントを含めるかどうか (デフォルト: false)
  - `output_format`: 出力形式 ("json" または "markdown")

**レスポンス例:**

```json
{
  "total_count": 10,
  "displayed_count": 10,
  "issues": [
    {
      "key": "PROJECT-1",
      "summary": "サンプル課題",
      "issue_type": "タスク",
      "status": "進行中",
      "priority": "高",
      "assignee": "山田太郎",
      "updated": "2023-01-01T12:00:00.000Z",
      "due_date": "2023-01-10"
    }
  ],
  "status_summary": {
    "進行中": 5,
    "完了": 3,
    "未着手": 2
  }
}
```

### マークダウン形式での課題取得

```
POST /api/jira/markdown
```

JIRA課題をマークダウン形式で取得するエンドポイントです。

**リクエストボディ:**

```json
{
  "credentials": {
    "domain": "your-domain.atlassian.net",
    "email": "your-email@example.com",
    "api_token": "your-api-token",
    "project_key": "PROJECT"
  },
  "query_params": {
    "custom_jql": "project = PROJECT ORDER BY priority DESC",
    "max_results": 50
  }
}
```

**レスポンス:**

マークダウン形式のテキストが返されます。Content-Typeは `text/markdown` です。

```markdown
# JIRA 課題一覧

**総件数:** 10 | **表示件数:** 10

## ステータス別サマリー

- **進行中:** 5件
- **完了:** 3件
- **未着手:** 2件

## 課題一覧

| 優先度 | キー | 件名 | タイプ | ステータス | 担当者 | 更新日 | 期限 |
|--------|------|------|--------|------------|--------|--------|------|
| 🔴 最高 | PROJECT-1 | サンプル課題 | タスク | 進行中 | 山田太郎 | 2023-01-01 | 🟢 01/10 |

## 緊急課題

### PROJECT-1 - サンプル課題

- **ステータス:** 進行中
- **優先度:** 最高
- **担当者:** 山田太郎
- **説明:** これはサンプル課題の説明です。
```

## エラーレスポンス

エラーが発生した場合、以下の形式でレスポンスが返されます：

```json
{
  "error": "エラーメッセージ",
  "details": "詳細情報（オプション）"
}
```

## 使用例

### cURLを使用した例

```bash
curl -X POST http://localhost:5000/api/jira/issues \
  -H "Content-Type: application/json" \
  -d '{
    "credentials": {
      "domain": "your-domain.atlassian.net",
      "email": "your-email@example.com",
      "api_token": "your-api-token",
      "project_key": "PROJECT"
    },
    "query_params": {
      "max_results": 50,
      "output_format": "json"
    }
  }'
```

### JavaScriptを使用した例

```javascript
const fetchJiraIssues = async () => {
  const response = await fetch('http://localhost:5000/api/jira/issues', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      credentials: {
        domain: 'your-domain.atlassian.net',
        email: 'your-email@example.com',
        api_token: 'your-api-token',
        project_key: 'PROJECT',
      },
      query_params: {
        max_results: 50,
        output_format: 'json',
      },
    }),
  });
  
  const data = await response.json();
  console.log(data);
};

fetchJiraIssues();
```

## セキュリティに関する注意

- APIトークンは機密情報です。適切に保護してください。
- 本番環境では、HTTPS接続を使用してください。
- 認証情報をクライアント側に保存する場合は、適切な暗号化を行ってください。