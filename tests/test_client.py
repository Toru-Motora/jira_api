"""
JIRA API クライアントのテスト
"""

import os
import sys
import unittest
import json
from unittest.mock import patch, MagicMock

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.jira.client import JiraAPIClient


class TestJiraAPIClient(unittest.TestCase):
    """
    JiraAPIClientのテストクラス
    """
    
    def setUp(self):
        """
        テスト前の準備
        """
        self.domain = "test.atlassian.net"
        self.email = "test@example.com"
        self.api_token = "test_token"
        self.client = JiraAPIClient(self.domain, self.email, self.api_token)
        
        # テスト用のサンプルデータ
        self.sample_data_path = os.path.join(os.path.dirname(__file__), 'sample_data.json')
        if os.path.exists(self.sample_data_path):
            with open(self.sample_data_path, 'r', encoding='utf-8') as f:
                self.sample_data = json.load(f)
        else:
            self.sample_data = {
                "issues": [],
                "total": 0
            }
    
    @patch('requests.get')
    def test_search_issues(self, mock_get):
        """
        search_issuesメソッドのテスト
        """
        # モックの設定
        mock_response = MagicMock()
        mock_response.json.return_value = self.sample_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # メソッドの実行
        result = self.client.search_issues("TEST")
        
        # 検証
        self.assertEqual(result, self.sample_data)
        mock_get.assert_called_once()
    
    @patch('requests.get')
    def test_search_issues_with_custom_jql(self, mock_get):
        """
        カスタムJQLを使用したsearch_issuesメソッドのテスト
        """
        # モックの設定
        mock_response = MagicMock()
        mock_response.json.return_value = self.sample_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # メソッドの実行
        custom_jql = 'project = "TEST" AND status = "To Do"'
        result = self.client.search_issues("TEST", custom_jql)
        
        # 検証
        self.assertEqual(result, self.sample_data)
        mock_get.assert_called_once()
        # JQLがカスタムJQLであることを確認
        self.assertEqual(mock_get.call_args[1]['params']['jql'], custom_jql)
    
    def test_save_markdown_to_file(self):
        """
        save_markdown_to_fileメソッドのテスト
        """
        # テスト用の一時ファイル名
        test_filename = "test_markdown_output.md"
        test_output_path = os.path.join("data", "output", test_filename)
        
        # ファイルが既に存在する場合は削除
        if os.path.exists(test_output_path):
            os.remove(test_output_path)
        
        # テスト用のサンプルデータ
        test_data = {
            "issues": [
                {
                    "key": "TEST-1",
                    "fields": {
                        "summary": "Test Issue",
                        "status": {"name": "To Do"},
                        "priority": {"name": "Medium"},
                        "assignee": {"displayName": "Test User"},
                        "updated": "2023-01-01T12:00:00.000Z"
                    }
                }
            ],
            "total": 1
        }
        
        # メソッドの実行
        with patch('src.jira.formatter.JiraFormatter.format_issue_data') as mock_format:
            mock_format.return_value = {
                "key": "TEST-1",
                "summary": "Test Issue",
                "status": "To Do",
                "priority": "Medium",
                "assignee": "Test User",
                "updated": "2023-01-01T12:00:00.000Z",
                "due_date": None,
                "issue_type": "Task",
                "description": "N/A"
            }
            
            result = self.client.save_markdown_to_file(test_data, test_filename)
        
        # 検証
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(test_output_path))
        
        # ファイルの内容を確認
        with open(test_output_path, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("# JIRA 課題一覧", content)
            self.assertIn("TEST-1", content)
        
        # テスト後のクリーンアップ
        if os.path.exists(test_output_path):
            os.remove(test_output_path)


if __name__ == '__main__':
    unittest.main()