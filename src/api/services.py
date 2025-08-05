"""
API サービス
"""

import io
from typing import Dict, Any, Tuple, Optional

from ..jira.client import JiraAPIClient
from ..jira.formatter import JiraFormatter
from .models import JiraCredentials, JiraQueryParams, JiraResponse, MarkdownResponse


class JiraService:
    """
    JIRA サービスクラス
    """
    
    @staticmethod
    def get_jira_data(credentials: JiraCredentials, query_params: JiraQueryParams) -> Tuple[Dict[str, Any], Optional[str]]:
        """
        JIRA APIからデータを取得
        
        Args:
            credentials: JIRA認証情報
            query_params: クエリパラメータ
            
        Returns:
            (データ, エラーメッセージ)のタプル
        """
        try:
            # JIRAクライアントの作成
            client = JiraAPIClient(credentials.domain, credentials.email, credentials.api_token)
            
            # 課題検索の実行
            issues_data = client.search_issues(
                credentials.project_key, 
                query_params.custom_jql
            )
            
            if not issues_data or "issues" not in issues_data:
                return {}, "課題が見つかりませんでした。"
                
            return issues_data, None
            
        except Exception as e:
            return {}, f"JIRA APIエラー: {str(e)}"
    
    @staticmethod
    def generate_markdown(issues_data: Dict[str, Any]) -> str:
        """
        マークダウン形式でデータを生成
        
        Args:
            issues_data: JIRA課題データ
            
        Returns:
            マークダウン形式の文字列
        """
        # 出力をキャプチャするためのバッファ
        output_buffer = io.StringIO()
        
        issues = issues_data.get("issues", [])
        total = issues_data.get("total", 0)
        
        if not issues:
            return "課題が見つかりませんでした。"
        
        formatter = JiraFormatter()
        
        # ソートされた課題を取得
        sorted_issues = formatter.sort_issues_by_priority(issues)
        
        # ヘッダー
        output_buffer.write("# JIRA 課題一覧\n\n")
        output_buffer.write(f"**総件数:** {total} | **表示件数:** {len(issues)}\n\n")
        
        # ステータス別サマリー
        status_groups = formatter.group_issues_by_status(issues)
        output_buffer.write("## ステータス別サマリー\n\n")
        for status, count in status_groups.items():
            output_buffer.write(f"- **{status}:** {count}件\n")
        output_buffer.write("\n")
        
        # マークダウンテーブルヘッダー
        output_buffer.write("## 課題一覧\n\n")
        output_buffer.write("| 優先度 | キー | 件名 | タイプ | ステータス | 担当者 | 更新日 | 期限 |\n")
        output_buffer.write("|--------|------|------|--------|------------|--------|--------|------|\n")
        
        for issue in sorted_issues:
            formatted_issue = formatter.format_issue_data(issue)
            # 優先度の表示
            priority_display = formatter.get_priority_display(formatted_issue['priority'])
            # 期限の表示
            due_date_display = formatter.get_due_date_display(formatted_issue['due_date'])
            # 件名の短縮（長すぎる場合）
            summary = formatted_issue['summary']
            if summary and len(summary) > 50:
                summary = summary[:47] + "..."
            # マークダウンテーブル行
            updated_date = formatted_issue['updated']
            updated_short = updated_date[:10] if updated_date and len(updated_date) >= 10 else updated_date
            output_buffer.write(f"| {priority_display} | {formatted_issue['key']} | {summary} | {formatted_issue['issue_type']} | {formatted_issue['status']} | {formatted_issue['assignee']} | {updated_short} | {due_date_display} |\n")
        
        output_buffer.write("\n")
        
        # 緊急課題の詳細
        urgent_issues = formatter.get_urgent_issues(sorted_issues)
        if urgent_issues:
            output_buffer.write("## 緊急課題\n\n")
            for issue in urgent_issues:
                formatted_issue = formatter.format_issue_data(issue)
                output_buffer.write(f"### {formatted_issue['key']} - {formatted_issue['summary']}\n\n")
                output_buffer.write(f"- **ステータス:** {formatted_issue['status']}\n")
                output_buffer.write(f"- **優先度:** {formatted_issue['priority']}\n")
                output_buffer.write(f"- **担当者:** {formatted_issue['assignee']}\n")
                if formatted_issue['description'] != "N/A":
                    desc = formatted_issue['description'][:200]
                    if formatted_issue['description'] and len(formatted_issue['description']) > 200:
                        desc += "..."
                    output_buffer.write(f"- **説明:** {desc}\n")
                output_buffer.write("\n")
        
        # バッファから文字列を取得
        markdown_content = output_buffer.getvalue()
        output_buffer.close()
        
        return markdown_content
    
    @staticmethod
    def prepare_response(issues_data: Dict[str, Any], query_params: JiraQueryParams) -> Dict[str, Any]:
        """
        レスポンスを準備
        
        Args:
            issues_data: JIRA課題データ
            query_params: クエリパラメータ
            
        Returns:
            レスポンスデータ
        """
        formatter = JiraFormatter()
        issues = issues_data.get("issues", [])
        total = issues_data.get("total", 0)
        
        if query_params.output_format == "markdown":
            markdown_content = JiraService.generate_markdown(issues_data)
            return MarkdownResponse(
                markdown_content=markdown_content,
                total_count=total,
                displayed_count=len(issues)
            ).dict()
        else:
            # JSONレスポンスの準備
            formatted_issues = []
            for issue in issues:
                formatted_issue = formatter.format_issue_data(issue)
                issue_data = {
                    "key": formatted_issue["key"],
                    "summary": formatted_issue["summary"],
                    "issue_type": formatted_issue["issue_type"],
                    "status": formatted_issue["status"],
                    "priority": formatted_issue["priority"],
                    "assignee": formatted_issue["assignee"],
                    "updated": formatted_issue["updated"],
                    "due_date": formatted_issue["due_date"]
                }
                
                # オプションフィールドの追加
                if query_params.include_description:
                    issue_data["description"] = formatted_issue["description"]
                
                if query_params.include_comments:
                    issue_data["comments"] = formatted_issue["comments"]
                
                formatted_issues.append(issue_data)
            
            # ステータス別サマリー
            status_summary = formatter.group_issues_by_status(issues)
            
            return JiraResponse(
                total_count=total,
                displayed_count=len(issues),
                issues=formatted_issues,
                status_summary=status_summary
            ).dict()