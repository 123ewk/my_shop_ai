import os
from pathlib import Path
from dotenv import load_dotenv

# 从 env_utils.py 所在目录加载 .env 文件
load_dotenv(dotenv_path=Path(__file__).resolve().parent / '.env')

MINIMAX_API_KEY = os.getenv('MINIMAX_API_KEY')
MINIMAX_GROUP_ID = os.getenv('MINIMAX_GROUP_ID')
MINIMAX_BASE_URL = os.getenv('MINIMAX_BASE_URL')