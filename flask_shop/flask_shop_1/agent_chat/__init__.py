"""Agent 聊天接口蓝图"""

from flask import Blueprint

agent_chat_bp = Blueprint('agent_chat', __name__, url_prefix='/agent')

from . import views
