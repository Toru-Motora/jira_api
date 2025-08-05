"""
JIRA API クライアントモジュール
"""

import os
import json
import requests
import traceback
from typing import Dict, Any, Optional, List
from datetime import datetime

from ..config import config
from .formatter import JiraFormatter
from .utils import ensure_directory_exists, get_output_file_path


class JiraAPIClient:
    """
    JIRA API クライアントクラス
    """

    def __init__(self, domain: str, email: str, api_token: str):
        """
        初期化

        Args:
            domain: JIRAドメイン
            email: JIRAメールアドレス
            api_token: JIRA APIトークン
        """
        self.domain = domain
        self.email = email
        self.api_token = api_token
        self.base_url = f"https://{domain}/rest/api/3"
        self.formatter = JiraFormatter()

    def search_issues(self, project_key: str, jql: Optional[str] = None) -> Dict[str, Any]:
        """
        課題を検索

        Args:
            project_key: プロジェクトキー
            jql: カスタムJQLクエリ（オプション）

        Returns:
            検索結果
        """
        # JQLクエリの構築
        if jql:
            query = jql
        else:
            query = f'project = "{project_key}" ORDER BY priority DESC, status ASC, updated DESC'
        
        # リクエストパラメータ
        params = {
            "jql": query,
            "maxResults": 50,
            "fields": "summary,description,issuetype,status,priority,assignee,reporter,created,updated,duedate,components,labels,timetracking,comment,issuelinks"
        }
        
        # リクエスト送信
        url = f"{self.base_url}/search"
        auth = (self.email, self.api_token)
        
        try:
            # SSL証明書の検証設定を環境変数から取得
            verify_ssl = os.getenv("VERIFY_SSL", "True").lower() in ("true", "1", "yes")
            ssl_cert_path = os.getenv("SSL_CERT_PATH")
            
            # SSL証明書の検証設定
            verify = ssl_cert_path if ssl_cert_path else verify_ssl
            
            response = requests.get(url, auth=auth, params=params, timeout=30, verify=verify)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"APIリクエストエラー: {e}")
            return {}

    def print_formatted_issues(self, issues_data: Dict[str, Any]) -> None:
        """
        フォーマットされた課題を表示

        Args:
            issues_data: 課題データ
        """
        issues = issues_data.get("issues", [])
        total = issues_data.get("total", 0)
        
        if not issues:
            print("課題が見つかりませんでした。")
            return
        
        # ソートされた課題を取得
        sorted_issues = self.formatter.sort_issues_by_priority(issues)
        
        print("\n===== JIRA 課題一覧 =====")
        print(f"総件数: {total} | 表示件数: {len(issues)}")
        
        # ステータス別サマリー
        status_groups = self.formatter.group_issues_by_status(issues)
        print("\n----- ステータス別サマリー -----")
        for status, count in status_groups.items():
            print(f"* {status}: {count}件")
        
        # 課題一覧
        print("\n----- 課題一覧 -----")
        for idx, issue in enumerate(sorted_issues, 1):
            formatted_issue = self.formatter.format_issue_data(issue)
            priority_level = self.formatter.get_priority_level(formatted_issue['priority'])
            status_level = self.formatter.get_status_level(formatted_issue['status'])
            due_date_warning = self.formatter.check_due_date(formatted_issue)
            style = self.formatter.get_display_style(priority_level, status_level, due_date_warning)
            
            print(f"\n{idx}. {style['priority_icon']} {formatted_issue['key']} - {formatted_issue['summary']}")
            print(f"   タイプ: {formatted_issue['issue_type']}")
            print(f"   {style['status_icon']} ステータス: {formatted_issue['status']}")
            print(f"   優先度: {self.formatter.get_priority_display(formatted_issue['priority'])}")
            print(f"   担当者: {formatted_issue['assignee']}")
            
            # 期限の表示
            due_date = formatted_issue['due_date']
            if due_date and due_date != "N/A":
                due_date_display = self.formatter.get_due_date_display(due_date)
                print(f"   {style['due_date_icon']} 期限: {due_date_display}")
            
            # 更新日の表示
            updated = formatted_issue['updated']
            if updated:
                updated_short = updated[:10] if len(updated) >= 10 else updated
                print(f"   更新日: {updated_short}")
        
        # 緊急課題の詳細
        urgent_issues = self.formatter.get_urgent_issues(sorted_issues)
        if urgent_issues:
            print("\n----- 緊急課題 -----")
            for issue in urgent_issues:
                formatted_issue = self.formatter.format_issue_data(issue)
                print(f"\n⚠️ {formatted_issue['key']} - {formatted_issue['summary']}")
                print(f"   ステータス: {formatted_issue['status']}")
                print(f"   優先度: {formatted_issue['priority']}")
                print(f"   担当者: {formatted_issue['assignee']}")
                if formatted_issue['description'] != "N/A":
                    desc = formatted_issue['description'][:100]
                    if formatted_issue['description'] and len(formatted_issue['description']) > 100:
                        desc += "..."
                    print(f"   説明: {desc}")

    def print_markdown_table(self, issues_data: Dict[str, Any]) -> None:
        """
        マークダウン表形式で課題を表示

        Args:
            issues_data: 課題データ
        """
        issues = issues_data.get("issues", [])
        total = issues_data.get("total", 0)
        
        if not issues:
            print("課題が見つかりませんでした。")
            return
        
        # ソートされた課題を取得
        sorted_issues = self.formatter.sort_issues_by_priority(issues)
        
        print("# JIRA 課題一覧\n")
        print(f"**総件数:** {total} | **表示件数:** {len(issues)}\n")
        
        # ステータス別サマリー
        status_groups = self.formatter.group_issues_by_status(issues)
        print("## ステータス別サマリー\n")
        for status, count in status_groups.items():
            print(f"- **{status}:** {count}件")
        print()
        
        # マークダウンテーブルヘッダー
        print("## 課題一覧\n")
        print("| 優先度 | キー | 件名 | タイプ | ステータス | 担当者 | 更新日 | 期限 |")
        print("|--------|------|------|--------|------------|--------|--------|------|")
        
        for issue in sorted_issues:
            formatted_issue = self.formatter.format_issue_data(issue)
            # 優先度の表示
            priority_display = self.formatter.get_priority_display(formatted_issue['priority'])
            # 期限の表示
            due_date_display = self.formatter.get_due_date_display(formatted_issue['due_date'])
            # 件名の短縮（長すぎる場合）
            summary = formatted_issue['summary']
            if summary and len(summary) > 50:
                summary = summary[:47] + "..."
            # マークダウンテーブル行
            updated_date = formatted_issue['updated']
            updated_short = updated_date[:10] if updated_date and len(updated_date) >= 10 else updated_date
            print(f"| {priority_display} | {formatted_issue['key']} | {summary} | {formatted_issue['issue_type']} | {formatted_issue['status']} | {formatted_issue['assignee']} | {updated_short} | {due_date_display} |")
        
        print()
        
        # 緊急課題の詳細
        urgent_issues = self.formatter.get_urgent_issues(sorted_issues)
        if urgent_issues:
            print("## 緊急課題\n")
            for issue in urgent_issues:
                formatted_issue = self.formatter.format_issue_data(issue)
                print(f"### {formatted_issue['key']} - {formatted_issue['summary']}\n")
                print(f"- **ステータス:** {formatted_issue['status']}")
                print(f"- **優先度:** {formatted_issue['priority']}")
                print(f"- **担当者:** {formatted_issue['assignee']}")
                if formatted_issue['description'] != "N/A":
                    desc = formatted_issue['description'][:200]
                    if formatted_issue['description'] and len(formatted_issue['description']) > 200:
                        desc += "..."
                    print(f"- **説明:** {desc}")
                print()

    def save_markdown_to_file(self, issues_data: Dict[str, Any], filename: str) -> None:
        """
        マークダウン形式でファイルに保存

        Args:
            issues_data: 課題データ
            filename: 保存するファイル名
        """
        issues = issues_data.get("issues", [])
        total = issues_data.get("total", 0)
        
        if not issues:
            print("[DEBUG] 課題がありません。ファイル出力をスキップします。")
            return
        
        # ソートされた課題を取得
        sorted_issues = self.formatter.sort_issues_by_priority(issues)
        
        # 出力先ディレクトリを確保
        output_path = os.path.join("data", "output", filename)
        ensure_directory_exists(output_path)
        
        # ファイル書き込み
        try:
            print(f"[DEBUG] ファイル書き込み開始: {output_path}")
            with open(output_path, 'w', encoding='utf-8') as f:
                # ヘッダー
                f.write("# JIRA 課題一覧\n\n")
                f.write(f"**総件数:** {total} | **表示件数:** {len(issues)}\n\n")
                
                # ステータス別サマリー
                status_groups = self.formatter.group_issues_by_status(issues)
                f.write("## ステータス別サマリー\n\n")
                for status, count in status_groups.items():
                    f.write(f"- **{status}:** {count}件\n")
                f.write("\n")
                
                # マークダウンテーブルヘッダー
                f.write("## 課題一覧\n\n")
                f.write("| 優先度 | キー | 件名 | タイプ | ステータス | 担当者 | 更新日 | 期限 |\n")
                f.write("|--------|------|------|--------|------------|--------|--------|------|\n")
            
                for issue in sorted_issues:
                    formatted_issue = self.formatter.format_issue_data(issue)
                    # 優先度の表示
                    priority_display = self.formatter.get_priority_display(formatted_issue['priority'])
                    # 期限の表示
                    due_date_display = self.formatter.get_due_date_display(formatted_issue['due_date'])
                    # 件名の短縮（長すぎる場合）
                    summary = formatted_issue['summary']
                    if summary and len(summary) > 50:
                        summary = summary[:47] + "..."
                    # マークダウンテーブル行
                    updated_date = formatted_issue['updated']
                    updated_short = updated_date[:10] if updated_date and len(updated_date) >= 10 else updated_date
                    f.write(f"| {priority_display} | {formatted_issue['key']} | {summary} | {formatted_issue['issue_type']} | {formatted_issue['status']} | {formatted_issue['assignee']} | {updated_short} | {due_date_display} |\n")

                f.write("\n")
                
                # 緊急課題の詳細
                urgent_issues = self.formatter.get_urgent_issues(sorted_issues)
                if urgent_issues:
                    f.write("## 緊急課題\n\n")
                    for issue in urgent_issues:
                        formatted_issue = self.formatter.format_issue_data(issue)
                        f.write(f"### {formatted_issue['key']} - {formatted_issue['summary']}\n\n")
                        f.write(f"- **ステータス:** {formatted_issue['status']}\n")
                        f.write(f"- **優先度:** {formatted_issue['priority']}\n")
                        f.write(f"- **担当者:** {formatted_issue['assignee']}\n")
                        if formatted_issue['description'] != "N/A":
                            desc = formatted_issue['description'][:200]
                            if formatted_issue['description'] and len(formatted_issue['description']) > 200:
                                desc += "..."
                            f.write(f"- **説明:** {desc}\n")
                        f.write("\n")
            print(f"[DEBUG] ファイル書き込み完了")
            return output_path
        except Exception as e:
            print(f"[ERROR] ファイル書き込み中にエラーが発生: {e}")
            traceback.print_exc()
            return None

    def save_json_to_file(self, issues_data: Dict[str, Any], project_key: str) -> str:
        """
        JSON形式でファイルに保存

        Args:
            issues_data: 課題データ
            project_key: プロジェクトキー

        Returns:
            保存したファイルのパス
        """
        # 出力ファイルパスの生成
        output_path = get_output_file_path("jira_issues", project_key, ".json")
        ensure_directory_exists(output_path)
        
        # JSONファイル書き込み
        try:
            print(f"[DEBUG] JSONファイル書き込み開始: {output_path}")
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(issues_data, f, ensure_ascii=False, indent=2)
            return output_path
        except Exception as e:
            print(f"[ERROR] JSONファイル保存中にエラーが発生: {e}")
            traceback.print_exc()
            return ""