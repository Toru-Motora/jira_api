#!/usr/bin/env python3
"""
JIRA API クライアント実行スクリプト
"""

import os
import sys
import traceback
from datetime import datetime
from dotenv import load_dotenv

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# .envファイルをロード
load_dotenv()

from src.jira.client import JiraAPIClient
from src.config import config


def main():
    """
    メイン関数
    """
    # 設定（環境変数から取得するか、直接設定）
    DOMAIN = os.getenv("JIRA_DOMAIN", config.domain)
    EMAIL = os.getenv("JIRA_EMAIL", config.email)
    API_TOKEN = os.getenv("JIRA_API_TOKEN", config.api_token)
    PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", config.project_key)
    
    # 認証情報が設定されていない場合の処理
    if not EMAIL or not API_TOKEN:
        print("JIRA認証情報が設定されていません。")
        print("環境変数を設定するか、以下の情報を入力してください:")
        
        if not EMAIL:
            EMAIL = input("JIRAメールアドレス: ")
        if not API_TOKEN:
            API_TOKEN = input("JIRA APIトークン: ")
    
    # プロジェクトキーの確認
    print(f"現在のプロジェクトキー: {PROJECT_KEY}")
    
    # カスタムJQLの確認
    custom_jql = None
    
    # 出力形式の確認
    output_format = "2"  # デフォルトでマークダウン表形式
    
    try:
        # JIRA APIクライアントの作成
        client = JiraAPIClient(DOMAIN, EMAIL, API_TOKEN)
        
        # 課題検索の実行
        print(f"\nプロジェクト '{PROJECT_KEY}' の課題を検索中...")
        issues_data = client.search_issues(PROJECT_KEY, custom_jql)
        
        if issues_data:
            # 出力形式に応じて表示
            if output_format == "2":
                print("[DEBUG] マークダウン表形式ルートに入りました")
                # マークダウン表形式で表示
                client.print_markdown_table(issues_data)
                
                # マークダウンファイルに保存
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                md_filename = f"jira_issues_{PROJECT_KEY}_{timestamp}.md"
                
                try:
                    # マークダウン出力をキャプチャしてファイルに保存
                    md_path = client.save_markdown_to_file(issues_data, md_filename)
                    if md_path:
                        print(f"\nマークダウンファイルを {md_path} に保存しました。")
                except Exception as e:
                    print(f"\nマークダウンファイル保存中にエラーが発生しました: {e}")
                    traceback.print_exc()
            else:
                print("[DEBUG] 通常表示ルートに入りました")
                # 通常表示
                client.print_formatted_issues(issues_data)
            
            # 結果をJSONファイルに保存
            json_path = client.save_json_to_file(issues_data, PROJECT_KEY)
            if json_path:
                print(f"\n結果を {json_path} に保存しました。")
        else:
            print("課題が見つかりませんでした。")
            
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()