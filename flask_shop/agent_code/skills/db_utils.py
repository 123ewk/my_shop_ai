"""数据库连接工具 — 复用项目 Config 中的 MySQL 连接信息"""

import sys
from pathlib import Path

# 确保能导入项目根目录的模块
_project_root = Path(__file__).resolve().parent.parent.parent  # flask_shop/
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from Config import Config


def get_database_uri() -> str:
    """获取项目配置的 MySQL 连接 URI"""
    return Config.SQLALCHEMY_DATABASE_URI


def create_sql_database(**kwargs):
    """创建 LangChain SQLDatabase 实例

    使用 langchain_community 的 SQLDatabase 封装，
    提供表信息、schema 探测等功能，供 SQL Agent 使用。
    """
    from langchain_community.utilities import SQLDatabase

    return SQLDatabase.from_uri(
        get_database_uri(),
        **kwargs,
    )
