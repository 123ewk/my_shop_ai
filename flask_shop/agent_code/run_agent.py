"""Agent 入口脚本 — 从 flask_shop 根目录运行"""
"""
使用方式：
  cd flask_shop/
  python agent_code/run_agent.py
"""

import sys
from pathlib import Path

# 确保 flask_shop/ 在 Python 路径中
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from agent_code.skills.main import main

if __name__ == "__main__":
    main()
