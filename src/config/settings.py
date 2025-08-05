"""
JIRA API設定モジュール
"""

import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# .envファイルをロード
# プロジェクトルートの.envファイルを探す
env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class JiraConfig:
    """
    JIRA API設定クラス
    """
    
    def __init__(self):
        # デフォルト設定
        self.domain = "your-domain.atlassian.net"
        self.email = ""
        self.api_token = ""
        self.project_key = "PROJECT"
        
        # 環境変数から設定を読み込み
        self._load_from_env()
    
    def _load_from_env(self):
        """
        環境変数から設定を読み込み
        """
        self.domain = os.getenv("JIRA_DOMAIN", self.domain)
        self.email = os.getenv("JIRA_EMAIL", self.email)
        self.api_token = os.getenv("JIRA_API_TOKEN", self.api_token)
        self.project_key = os.getenv("JIRA_PROJECT_KEY", self.project_key)
    
    def set_project_key(self, project_key: str):
        """
        プロジェクトキーを設定
        
        Args:
            project_key: プロジェクトキー
        """
        self.project_key = project_key
    
    def set_credentials(self, email: str, api_token: str):
        """
        認証情報を設定
        
        Args:
            email: JIRAメールアドレス
            api_token: JIRA APIトークン
        """
        self.email = email
        self.api_token = api_token
    
    def set_domain(self, domain: str):
        """
        ドメインを設定
        
        Args:
            domain: JIRAドメイン
        """
        self.domain = domain
    
    def get_search_url(self, project_key: Optional[str] = None) -> str:
        """
        検索URLを取得
        
        Args:
            project_key: プロジェクトキー（オプション）
        
        Returns:
            検索URL
        """
        key = project_key or self.project_key
        return f"https://{self.domain}/rest/api/3/search?jql=project=%22{key}%22"
    
    def validate_credentials(self) -> bool:
        """
        認証情報が設定されているかチェック
        
        Returns:
            認証情報が設定されている場合True
        """
        return bool(self.email and self.api_token)
    
    def print_config(self):
        """
        現在の設定を表示
        """
        print("=== JIRA設定 ===")
        print(f"ドメイン: {self.domain}")
        print(f"プロジェクトキー: {self.project_key}")
        print(f"メールアドレス: {self.email if self.email else '未設定'}")
        print(f"APIトークン: {'設定済み' if self.api_token else '未設定'}")
        print("=" * 20)


# グローバル設定インスタンス
config = JiraConfig()