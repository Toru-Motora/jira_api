"""
JIRA API REST エンドポイント
"""

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Dict, Any
from dotenv import load_dotenv

from .models import JiraCredentials, JiraQueryParams, ErrorResponse
from .services import JiraService

# .envファイルをロード
load_dotenv()


# Flaskアプリケーションの作成
app = Flask(__name__)
CORS(app)  # CORS対応


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    ヘルスチェックエンドポイント
    """
    return jsonify({
        "status": "ok",
        "version": "1.0.0"
    })


@app.route('/api/jira/issues', methods=['POST'])
def get_jira_issues():
    """
    JIRA課題を取得するエンドポイント
    """
    try:
        # リクエストデータの検証
        request_data = request.get_json()
        if not request_data:
            return jsonify(ErrorResponse(error="リクエストデータが必要です").dict()), 400
        
        # 認証情報の検証
        try:
            credentials = JiraCredentials(**request_data.get("credentials", {}))
        except Exception as e:
            return jsonify(ErrorResponse(
                error="認証情報が無効です", 
                details=str(e)
            ).dict()), 400
        
        # クエリパラメータの検証
        try:
            query_params = JiraQueryParams(**request_data.get("query_params", {}))
        except Exception as e:
            return jsonify(ErrorResponse(
                error="クエリパラメータが無効です", 
                details=str(e)
            ).dict()), 400
        
        # JIRA APIからデータを取得
        issues_data, error = JiraService.get_jira_data(credentials, query_params)
        if error:
            return jsonify(ErrorResponse(error=error).dict()), 400
        
        # レスポンスの準備
        response_data = JiraService.prepare_response(issues_data, query_params)
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify(ErrorResponse(
            error="内部サーバーエラー", 
            details=str(e)
        ).dict()), 500


@app.route('/api/jira/markdown', methods=['POST'])
def get_jira_markdown():
    """
    JIRA課題をマークダウン形式で取得するエンドポイント
    """
    try:
        # リクエストデータの検証
        request_data = request.get_json()
        if not request_data:
            return jsonify(ErrorResponse(error="リクエストデータが必要です").dict()), 400
        
        # 認証情報の検証
        try:
            credentials = JiraCredentials(**request_data.get("credentials", {}))
        except Exception as e:
            return jsonify(ErrorResponse(
                error="認証情報が無効です", 
                details=str(e)
            ).dict()), 400
        
        # クエリパラメータの検証（マークダウン形式を強制）
        query_params_data = request_data.get("query_params", {})
        query_params_data["output_format"] = "markdown"
        
        try:
            query_params = JiraQueryParams(**query_params_data)
        except Exception as e:
            return jsonify(ErrorResponse(
                error="クエリパラメータが無効です", 
                details=str(e)
            ).dict()), 400
        
        # JIRA APIからデータを取得
        issues_data, error = JiraService.get_jira_data(credentials, query_params)
        if error:
            return jsonify(ErrorResponse(error=error).dict()), 400
        
        # マークダウン形式のレスポンスを生成
        markdown_content = JiraService.generate_markdown(issues_data)

        print(f"[DEBUG] markdown_content: {markdown_content}")
        
        # Content-Typeを指定してマークダウンを返す
        response = app.response_class(
            response=markdown_content,
            status=200,
            mimetype='text/markdown'
        )
        return response
        
    except Exception as e:
        return jsonify(ErrorResponse(
            error="内部サーバーエラー", 
            details=str(e)
        ).dict()), 500


def create_app(config: Dict[str, Any] = None):
    """
    アプリケーションファクトリ関数
    
    Args:
        config: 設定辞書
        
    Returns:
        Flaskアプリケーション
    """
    if config:
        app.config.update(config)
    return app


if __name__ == '__main__':
    # 環境変数からポート番号を取得（デフォルトは5000）
    port = int(os.environ.get("PORT", 5000))
    
    # デバッグモードで実行
    app.run(host='0.0.0.0', port=port, debug=True)