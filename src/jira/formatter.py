"""
JIRA データフォーマッタモジュール
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from .utils import extract_text_content, format_time_tracking, safe_get, safe_get_nested


class JiraFormatter:
    """
    JIRA データフォーマッタクラス
    """

    @staticmethod
    def format_issue_data(issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        課題データをフォーマット

        Args:
            issue: 課題データ

        Returns:
            フォーマットされた課題データ
        """
        fields = issue.get("fields", {})
        
        # 説明の処理
        description = safe_get_nested(fields, ["description"])
        if description and isinstance(description, dict):
            description = extract_text_content(description)
        
        # コメントの処理
        comments = []
        comments_data = safe_get_nested(fields, ["comment", "comments"], [])
        for comment in comments_data:
            if comment.get("body") and isinstance(comment.get("body"), dict):
                comment_text = extract_text_content(comment.get("body"))
                author = safe_get_nested(comment, ["author", "displayName"], "Unknown")
                created = safe_get(comment, "created", "")
                comments.append({
                    "author": author,
                    "text": comment_text,
                    "created": created
                })
        
        # 課題リンクの処理
        issue_links = []
        links_data = safe_get(fields, "issuelinks", [])
        for link in links_data:
            link_type = safe_get_nested(link, ["type", "name"], "関連")
            inward = safe_get_nested(link, ["type", "inward"], "関連")
            outward = safe_get_nested(link, ["type", "outward"], "関連")
            
            if "inwardIssue" in link:
                linked_issue = link["inwardIssue"]
                direction = inward
            elif "outwardIssue" in link:
                linked_issue = link["outwardIssue"]
                direction = outward
            else:
                continue
            
            issue_links.append({
                "key": safe_get(linked_issue, "key", ""),
                "type": link_type,
                "direction": direction,
                "status": safe_get_nested(linked_issue, ["fields", "status", "name"], "Unknown"),
                "summary": safe_get_nested(linked_issue, ["fields", "summary"], "")
            })
        
        # 時間トラッキングの処理
        time_tracking = format_time_tracking(safe_get(fields, "timetracking", {}))
        
        return {
            "key": safe_get(issue, "key", ""),
            "summary": safe_get(fields, "summary", ""),
            "description": description,
            "issue_type": safe_get_nested(fields, ["issuetype", "name"], ""),
            "status": safe_get_nested(fields, ["status", "name"], ""),
            "priority": safe_get_nested(fields, ["priority", "name"], ""),
            "assignee": safe_get_nested(fields, ["assignee", "displayName"], "未割当"),
            "reporter": safe_get_nested(fields, ["reporter", "displayName"], ""),
            "created": safe_get(fields, "created", ""),
            "updated": safe_get(fields, "updated", ""),
            "due_date": safe_get(fields, "duedate"),
            "components": [c.get("name", "") for c in safe_get(fields, "components", [])],
            "labels": safe_get(fields, "labels", []),
            "time_tracking": time_tracking,
            "comments": comments,
            "issue_links": issue_links
        }

    @staticmethod
    def get_priority_display(priority: str) -> str:
        """
        優先度の表示用文字列を取得

        Args:
            priority: 優先度

        Returns:
            表示用の優先度
        """
        priority_map = {
            "Highest": "🔴 最高",
            "High": "🟠 高",
            "Medium": "🟡 中",
            "Low": "🟢 低",
            "Lowest": "⚪ 最低"
        }
        return priority_map.get(priority, priority)

    @staticmethod
    def get_due_date_display(due_date: str) -> str:
        """
        期限を表示用に変換

        Args:
            due_date: 期限

        Returns:
            表示用の期限
        """
        if due_date == "N/A" or due_date is None:
            return "-"
        
        try:
            due_date_obj = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            today = datetime.now(due_date_obj.tzinfo)
            days_until_due = (due_date_obj - today).days
            
            if days_until_due < 0:
                return f"🔴 {due_date_obj.strftime('%m/%d')} (超過)"
            elif days_until_due <= 3:
                return f"🟠 {due_date_obj.strftime('%m/%d')} (切迫)"
            elif days_until_due <= 7:
                return f"🟡 {due_date_obj.strftime('%m/%d')} (近)"
            else:
                return f"🟢 {due_date_obj.strftime('%m/%d')}"
        except Exception as e:
            print(f"[DEBUG] 期限表示変換エラー: {e}, 値: {due_date}")
            if due_date and isinstance(due_date, str):
                return due_date[:10] if len(due_date) > 10 else due_date
            return "-"

    @staticmethod
    def get_priority_level(priority: str) -> int:
        """
        優先度レベルを取得

        Args:
            priority: 優先度文字列

        Returns:
            優先度レベル（数値が小さいほど高い）
        """
        priority_map = {
            "Highest": 1,
            "High": 2,
            "Medium": 3,
            "Low": 4,
            "Lowest": 5
        }
        return priority_map.get(priority, 3)

    @staticmethod
    def get_status_level(status: str) -> int:
        """
        ステータスレベルを取得

        Args:
            status: ステータス文字列

        Returns:
            ステータスレベル（数値が小さいほど緊急）
        """
        status_map = {
            "To Do": 1,
            "未着手": 1,
            "In Progress": 2,
            "進行中": 2,
            "開発中": 2,
            "Review": 3,
            "レビュー中": 3,
            "Done": 4,
            "完了": 4,
            "解決済み": 4
        }
        return status_map.get(status, 2)

    @staticmethod
    def check_due_date(formatted_issue: Dict[str, Any]) -> str:
        """
        期限が近いかどうかをチェック

        Args:
            formatted_issue: フォーマットされた課題データ

        Returns:
            警告メッセージ（期限が近くない場合は空文字）
        """
        due_date = formatted_issue.get("due_date")
        if not due_date or due_date == "N/A":
            return ""
        
        try:
            due_date_obj = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            today = datetime.now(due_date_obj.tzinfo)
            days_until_due = (due_date_obj - today).days
            
            if days_until_due < 0:
                return "期限超過"
            elif days_until_due <= 3:
                return "期限切迫"
            elif days_until_due <= 7:
                return "期限近い"
            else:
                return ""
        except Exception:
            return ""

    @staticmethod
    def get_display_style(priority_level: int, status_level: int, due_date_warning: str = "") -> Dict[str, str]:
        """
        表示スタイルを取得

        Args:
            priority_level: 優先度レベル
            status_level: ステータスレベル
            due_date_warning: 期限警告

        Returns:
            表示スタイル
        """
        style = {}
        
        # 優先度に基づくスタイル
        if priority_level == 1:  # Highest
            style["priority_color"] = "red"
            style["priority_icon"] = "🔴"
        elif priority_level == 2:  # High
            style["priority_color"] = "orange"
            style["priority_icon"] = "🟠"
        elif priority_level == 3:  # Medium
            style["priority_color"] = "yellow"
            style["priority_icon"] = "🟡"
        elif priority_level == 4:  # Low
            style["priority_color"] = "green"
            style["priority_icon"] = "🟢"
        else:  # Lowest
            style["priority_color"] = "gray"
            style["priority_icon"] = "⚪"
        
        # ステータスに基づくスタイル
        if status_level == 1:  # To Do
            style["status_color"] = "blue"
            style["status_icon"] = "📋"
        elif status_level == 2:  # In Progress
            style["status_color"] = "purple"
            style["status_icon"] = "🔄"
        elif status_level == 3:  # Review
            style["status_color"] = "teal"
            style["status_icon"] = "👁️"
        else:  # Done
            style["status_color"] = "green"
            style["status_icon"] = "✅"
        
        # 期限警告に基づくスタイル
        if due_date_warning == "期限超過":
            style["due_date_color"] = "red"
            style["due_date_icon"] = "⚠️"
        elif due_date_warning == "期限切迫":
            style["due_date_color"] = "orange"
            style["due_date_icon"] = "⏰"
        elif due_date_warning == "期限近い":
            style["due_date_color"] = "yellow"
            style["due_date_icon"] = "📅"
        else:
            style["due_date_color"] = "green"
            style["due_date_icon"] = "✓"
        
        return style

    @staticmethod
    def sort_issues_by_priority(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        課題を優先度でソート

        Args:
            issues: 課題リスト

        Returns:
            ソートされた課題リスト
        """
        def sort_key(issue):
            formatted_issue = JiraFormatter.format_issue_data(issue)
            priority_level = JiraFormatter.get_priority_level(formatted_issue['priority'])
            status_level = JiraFormatter.get_status_level(formatted_issue['status'])
            
            # 優先度が高く、ステータスが未着手のものを最優先
            return (priority_level, status_level)
         
        return sorted(issues, key=sort_key)

    @staticmethod
    def get_urgent_issues(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        緊急課題を取得

        Args:
            issues: 課題リスト

        Returns:
            緊急課題リスト
        """
        urgent_issues = []
        for issue in issues:
            formatted_issue = JiraFormatter.format_issue_data(issue)
            priority_level = JiraFormatter.get_priority_level(formatted_issue['priority'])
            status_level = JiraFormatter.get_status_level(formatted_issue['status'])
            due_date_warning = JiraFormatter.check_due_date(formatted_issue)
            
            # 高優先度、未着手、期限切迫の課題を緊急として扱う
            if (priority_level <= 2 and status_level == 1) or due_date_warning:
                urgent_issues.append(issue)
        
        return urgent_issues[:5]  # 最大5件まで表示

    @staticmethod
    def group_issues_by_status(issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        課題をステータス別にグループ化

        Args:
            issues: 課題リスト

        Returns:
            ステータス別件数の辞書
        """
        status_counts = {}
        for issue in issues:
            formatted_issue = JiraFormatter.format_issue_data(issue)
            status = formatted_issue['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        return status_counts