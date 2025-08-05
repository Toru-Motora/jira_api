#!/usr/bin/env python3
"""
JIRA API REST サーバー実行スクリプト
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# モジュールのインポートパスを設定
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# .envファイルをロード
load_dotenv()

from src.api.app import create_app


def main():
    """
    メイン関数
    """
    # コマンドライン引数の解析
    parser = argparse.ArgumentParser(description='JIRA API REST サーバー')
    parser.add_argument('--host', default=os.getenv('API_HOST', '0.0.0.0'), 
                        help='ホスト (デフォルト: 環境変数API_HOSTまたは0.0.0.0)')
    parser.add_argument('--port', type=int, default=int(os.getenv('API_PORT', '5000')), 
                        help='ポート番号 (デフォルト: 環境変数API_PORTまたは5000)')
    parser.add_argument('--debug', action='store_true', 
                        help='デバッグモードで実行 (環境変数API_DEBUGでも設定可能)')
    args = parser.parse_args()
    
    # 環境変数からデバッグモードを設定（コマンドライン引数が優先）
    if not args.debug and os.getenv('API_DEBUG', '').lower() in ('true', '1', 'yes'):
        args.debug = True
    
    # アプリケーションの作成
    app = create_app()
    
    print(f"JIRA API REST サーバーを起動しています...")
    print(f"ホスト: {args.host}")
    print(f"ポート: {args.port}")
    print(f"デバッグモード: {'有効' if args.debug else '無効'}")
    print("Ctrl+Cで停止します")
    
    # サーバーの実行
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == '__main__':
    main()