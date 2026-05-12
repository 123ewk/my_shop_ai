from env_utils import MINIMAX_API_KEY, MINIMAX_GROUP_ID, MINIMAX_BASE_URL
from langchain_community.chat_models import MiniMaxChat


# 2. MiniMaxChat 正确初始化
minimax_llm = MiniMaxChat(
    api_key=MINIMAX_API_KEY,
    group_id=MINIMAX_GROUP_ID,
    model="MiniMax-M2.7",
    base_url=MINIMAX_BASE_URL,
    timeout=30
)