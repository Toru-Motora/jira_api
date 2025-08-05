"""
JIRA データフォーマッタのテスト
"""

import os
import sys
import unittest
from datetime import datetime, timedelta

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.jira.formatter import JiraFormatter


class TestJiraFormatter(unittest.TestCase):
    """
    JiraFormatterのテストクラス
    """
    
    def setUp(self):
        """
        テスト前の準備
        """
        self.formatter = JiraFormatter()
        
        # テスト用のサンプルデータ
        self.sample_issue = {
            "key": "TEST-1",
            "fields": {
                "summary": "Test Issue",
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "This is a test description"
                                }
                            ]
                        }
                    ]
                },
                "issuetype": {"name": "Task"},
                "status": {"name": "To Do"},
                "priority": {"name": "Medium"},
                "assignee": {"displayName": "Test User"},
                "reporter": {"displayName": "Reporter User"},
                "created": "2023-01-01T10:00:00.000Z",
                "updated": "2023-01-01T12:00:00.000Z",
                "duedate": "2023-01-10",
                "components": [{"name": "Component 1"}, {"name": "Component 2"}],
                "labels": ["label1", "label2"],
                "timetracking": {
                    "originalEstimate": "1d",
                    "remainingEstimate": "4h",
                    "timeSpent": "4h"
                },
                "comment": {
                    "comments": [
                        {
                            "author": {"displayName": "Commenter"},
                            "body": {
                                "type": "doc",
                                "version": 1,
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "This is a comment"
                                            }
                                        ]
                                    }
                                ]
                            },
                            "created": "2023-01-01T11:00:00.000Z"
                        }
                    ]
                },
                "issuelinks": [
                    {
                        "type": {
                            "name": "Relates",
                            "inward": "relates to",
                            "outward": "relates to"
                        },
                        "inwardIssue": {
                            "key": "TEST-2",
                            "fields": {
                                "status": {"name": "In Progress"},
                                "summary": "Related Issue"
                            }
                        }
                    }
                ]
            }
        }
    
    def test_format_issue_data(self):
        """
        format_issue_dataメソッドのテスト
        """
        result = self.formatter.format_issue_data(self.sample_issue)
        
        # 基本フィールドの検証
        self.assertEqual(result["key"], "TEST-1")
        self.assertEqual(result["summary"], "Test Issue")
        self.assertEqual(result["description"], "This is a test description")
        self.assertEqual(result["issue_type"], "Task")
        self.assertEqual(result["status"], "To Do")
        self.assertEqual(result["priority"], "Medium")
        self.assertEqual(result["assignee"], "Test User")
        self.assertEqual(result["reporter"], "Reporter User")
        self.assertEqual(result["created"], "2023-01-01T10:00:00.000Z")
        self.assertEqual(result["updated"], "2023-01-01T12:00:00.000Z")
        self.assertEqual(result["due_date"], "2023-01-10")
        
        # コンポーネントとラベルの検証
        self.assertEqual(result["components"], ["Component 1", "Component 2"])
        self.assertEqual(result["labels"], ["label1", "label2"])
        
        # 時間トラッキングの検証
        self.assertEqual(result["time_tracking"]["original_estimate"], "1d")
        self.assertEqual(result["time_tracking"]["remaining_estimate"], "4h")
        self.assertEqual(result["time_tracking"]["time_spent"], "4h")
        
        # コメントの検証
        self.assertEqual(len(result["comments"]), 1)
        self.assertEqual(result["comments"][0]["author"], "Commenter")
        self.assertEqual(result["comments"][0]["text"], "This is a comment")
        
        # 課題リンクの検証
        self.assertEqual(len(result["issue_links"]), 1)
        self.assertEqual(result["issue_links"][0]["key"], "TEST-2")
        self.assertEqual(result["issue_links"][0]["type"], "Relates")
        self.assertEqual(result["issue_links"][0]["status"], "In Progress")
    
    def test_get_priority_display(self):
        """
        get_priority_displayメソッドのテスト
        """
        self.assertEqual(self.formatter.get_priority_display("Highest"), "🔴 最高")
        self.assertEqual(self.formatter.get_priority_display("High"), "🟠 高")
        self.assertEqual(self.formatter.get_priority_display("Medium"), "🟡 中")
        self.assertEqual(self.formatter.get_priority_display("Low"), "🟢 低")
        self.assertEqual(self.formatter.get_priority_display("Lowest"), "⚪ 最低")
        self.assertEqual(self.formatter.get_priority_display("Unknown"), "Unknown")
    
    def test_get_due_date_display(self):
        """
        get_due_date_displayメソッドのテスト
        """
        # N/Aの場合
        self.assertEqual(self.formatter.get_due_date_display("N/A"), "-")
        self.assertEqual(self.formatter.get_due_date_display(None), "-")
        
        # 日付文字列の場合
        today = datetime.now().strftime("%Y-%m-%d")
        self.assertIn(datetime.now().strftime("%m/%d"), self.formatter.get_due_date_display(today))
        
        # 過去の日付
        past_date = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
        self.assertIn("超過", self.formatter.get_due_date_display(past_date))
        
        # 近い将来の日付
        near_future = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")
        self.assertIn("切迫", self.formatter.get_due_date_display(near_future))
        
        # 少し先の将来の日付
        mid_future = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d")
        self.assertIn("近", self.formatter.get_due_date_display(mid_future))
        
        # 遠い将来の日付
        far_future = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        self.assertNotIn("超過", self.formatter.get_due_date_display(far_future))
        self.assertNotIn("切迫", self.formatter.get_due_date_display(far_future))
        self.assertNotIn("近", self.formatter.get_due_date_display(far_future))
    
    def test_sort_issues_by_priority(self):
        """
        sort_issues_by_priorityメソッドのテスト
        """
        # テスト用の課題リスト
        issues = [
            {
                "key": "TEST-1",
                "fields": {"priority": {"name": "Medium"}, "status": {"name": "To Do"}}
            },
            {
                "key": "TEST-2",
                "fields": {"priority": {"name": "High"}, "status": {"name": "In Progress"}}
            },
            {
                "key": "TEST-3",
                "fields": {"priority": {"name": "Highest"}, "status": {"name": "To Do"}}
            }
        ]
        
        sorted_issues = self.formatter.sort_issues_by_priority(issues)
        
        # 優先度順にソートされていることを確認
        self.assertEqual(sorted_issues[0]["key"], "TEST-3")  # Highest
        self.assertEqual(sorted_issues[1]["key"], "TEST-2")  # High
        self.assertEqual(sorted_issues[2]["key"], "TEST-1")  # Medium


if __name__ == '__main__':
    unittest.main()