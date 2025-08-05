#!/usr/bin/env python3
"""
JIRA API クライアントのサンプル実行スクリプト
"""

import os
import sys
import json
from datetime import datetime

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.jira.client import JiraAPIClient
from src.config import config


def run_sample():
    """
    サンプル実行関数
    """
    print("=== JIRA API クライアント サンプル実行 ===")
    
    # 設定の表示
    config.print_config()
    
    # 認証情報の確認
    if not config.validate_credentials():
        print("\n認証情報が設定されていません。")
        print("環境変数を設定するか、以下の情報を入力してください:")
        
        email = input("JIRAメールアドレス: " + config.email)
        api_token = input("JIRA APIトークン: " + config.api_token)
        
        config.set_credentials(email, api_token)
    
    # プロジェクトキーの確認
    print(f"\n現在のプロジェクトキー: {config.project_key}")
    change_key = input("プロジェクトキーを変更しますか？ (y/N): ").lower()
    if change_key == 'y':
        new_key = input("新しいプロジェクトキー: ")
        config.set_project_key(new_key)
    
    try:
        # JIRA APIクライアントの作成
        client = JiraAPIClient(config.domain, config.email, config.api_token)
        
        # 課題検索の実行
        print(f"\nプロジェクト '{config.project_key}' の課題を検索中...")
        issues_data = client.search_issues(config.project_key)
        
        if issues_data and issues_data.get("issues"):
            # 結果の表示
            client.print_formatted_issues(issues_data)
            
            # 結果をJSONファイルに保存
            json_path = client.save_json_to_file(issues_data, config.project_key)
            if json_path:
                print(f"\n結果を {json_path} に保存しました。")
            
            # 検索URLの表示
            search_url = config.get_search_url()
            print(f"\n検索URL: {search_url}")
            
        else:
            print("課題が見つかりませんでした。")
            print("プロジェクトキーやアクセス権限を確認してください。")
            
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        print("認証情報やネットワーク接続を確認してください。")


if __name__ == "__main__":
    run_sample()