"""
API リクエスト/レスポンスモデル
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class JiraCredentials(BaseModel):
    """
    JIRA認証情報モデル
    """
    domain: str = Field(..., description="JIRAドメイン (例: 'your-domain.atlassian.net')")
    email: str = Field(..., description="JIRAアカウントのメールアドレス")
    api_token: str = Field(..., description="JIRA APIトークン")
    project_key: str = Field(..., description="JIRAプロジェクトキー")


class JiraQueryParams(BaseModel):
    """
    JIRA検索クエリパラメータモデル
    """
    custom_jql: Optional[str] = Field(None, description="カスタムJQLクエリ (オプション)")
    max_results: int = Field(50, description="最大結果数", ge=1, le=100)
    include_description: bool = Field(False, description="説明を含める")
    include_comments: bool = Field(False, description="コメントを含める")
    output_format: str = Field("markdown", description="出力形式 (markdown または json)")


class ErrorResponse(BaseModel):
    """
    エラーレスポンスモデル
    """
    error: str = Field(..., description="エラーメッセージ")
    details: Optional[str] = Field(None, description="詳細情報")


class JiraIssue(BaseModel):
    """
    JIRA課題モデル
    """
    key: str
    summary: str
    issue_type: str
    status: str
    priority: str
    assignee: str
    updated: str
    due_date: Optional[str] = None
    description: Optional[str] = None


class JiraResponse(BaseModel):
    """
    JIRA APIレスポンスモデル
    """
    total_count: int
    displayed_count: int
    issues: List[JiraIssue]
    status_summary: Dict[str, int]


class MarkdownResponse(BaseModel):
    """
    マークダウンレスポンスモデル
    """
    markdown_content: str
    total_count: int
    displayed_count: int