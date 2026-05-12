"""LLM 配置 — 复用项目中已有的 MiniMax 配置"""

import sys
from pathlib import Path

# 确保能导入项目根目录的模块
_project_root = Path(__file__).resolve().parent.parent.parent  # flask_shop/
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from agent_code.env_utils import MINIMAX_API_KEY, MINIMAX_GROUP_ID, MINIMAX_BASE_URL
from langchain_community.chat_models import MiniMaxChat


def get_llm(**kwargs):
    """获取 MiniMax LLM 实例

    如需切换为其他 LLM（OpenAI / Anthropic / 本地模型），
    只需替换此函数的实现，其余代码无需改动。
    """
    return MiniMaxChat(
        api_key=MINIMAX_API_KEY,
        group_id=MINIMAX_GROUP_ID,
        model=kwargs.pop("model", "MiniMax-M2.7"),
        base_url=MINIMAX_BASE_URL,
        timeout=kwargs.pop("timeout", 60),
        **kwargs,
    )
