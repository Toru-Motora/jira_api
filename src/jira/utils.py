"""
JIRA API ユーティリティモジュール
"""

import os
from typing import Dict, Any, Optional
from datetime import datetime


def ensure_directory_exists(file_path: str) -> None:
    """
    ファイルパスのディレクトリが存在することを確認し、存在しない場合は作成します

    Args:
        file_path: ファイルパス
    """
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)


def get_timestamp_str() -> str:
    """
    現在のタイムスタンプを文字列形式で取得

    Returns:
        タイムスタンプ文字列（YYYYMMdd_HHMMSS形式）
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_output_file_path(base_name: str, project_key: str, extension: str) -> str:
    """
    出力ファイルのパスを生成

    Args:
        base_name: ベース名
        project_key: プロジェクトキー
        extension: 拡張子（.jsonなど、ドットを含む）

    Returns:
        出力ファイルパス
    """
    timestamp = get_timestamp_str()
    filename = f"{base_name}_{project_key}_{timestamp}{extension}"
    return os.path.join("data", "output", filename)


def extract_text_content(content_obj: Dict[str, Any]) -> str:
    """
    JIRA APIから返されるコンテンツオブジェクトからテキストを抽出

    Args:
        content_obj: コンテンツオブジェクト

    Returns:
        抽出されたテキスト
    """
    if not content_obj:
        return "N/A"
    
    result = []
    
    def extract_text_recursive(obj):
        if isinstance(obj, dict):
            if obj.get("type") == "text":
                result.append(obj.get("text", ""))
            for value in obj.values():
                extract_text_recursive(value)
        elif isinstance(obj, list):
            for item in obj:
                extract_text_recursive(item)
    
    extract_text_recursive(content_obj)
    return "".join(result)


def format_time_tracking(time_tracking: Dict[str, Any]) -> Dict[str, str]:
    """
    時間トラッキング情報をフォーマット

    Args:
        time_tracking: 時間トラッキング情報

    Returns:
        フォーマットされた時間トラッキング情報
    """
    if not time_tracking:
        return {
            "original_estimate": "N/A",
            "remaining_estimate": "N/A",
            "time_spent": "N/A"
        }
    
    return {
        "original_estimate": time_tracking.get("originalEstimate", "N/A"),
        "remaining_estimate": time_tracking.get("remainingEstimate", "N/A"),
        "time_spent": time_tracking.get("timeSpent", "N/A")
    }


def safe_get(obj, key, default="N/A"):
    """
    辞書から安全に値を取得

    Args:
        obj: 辞書
        key: キー
        default: デフォルト値

    Returns:
        取得した値またはデフォルト値
    """
    return obj.get(key, default) if obj else default


def safe_get_nested(obj, keys, default="N/A"):
    """
    ネストされた辞書から安全に値を取得

    Args:
        obj: 辞書
        keys: キーのリスト
        default: デフォルト値

    Returns:
        取得した値またはデフォルト値
    """
    current = obj
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current if current is not None else default