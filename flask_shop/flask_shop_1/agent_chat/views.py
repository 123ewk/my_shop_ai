"""Agent 聊天视图 — 异步 + SSE 流式"""

import asyncio
import json
import traceback
import queue
import threading

from flask import request, jsonify, current_app, Response

from . import agent_chat_bp

# ── 全局 Agent 单例（懒加载） ────────────────────────────
_agent = None


def _get_agent():
    global _agent
    if _agent is not None:
        return _agent

    try:
        from agent_code.skills.main import build_agent
        _agent = build_agent()
        return _agent
    except Exception as e:
        current_app.logger.error(f"Agent 初始化失败: {e}\n{traceback.format_exc()}")
        raise


@agent_chat_bp.route('/chat/', methods=['POST'])
async def agent_chat():
    """Agent 对话接口（非流式）

    POST /agent/chat/
    Body: {"question": "用户的问题"}
    """
    data = request.get_json(force=True, silent=True)
    if not data or not data.get('question'):
        return jsonify({'msg': '请输入您的问题', 'status': 400}), 400

    question = data['question'].strip()
    if not question:
        return jsonify({'msg': '问题不能为空', 'status': 400}), 400

    try:
        agent = _get_agent()
        answer = await asyncio.to_thread(agent.run, question)
        return jsonify({'msg': '成功', 'status': 200, 'data': {'answer': answer}})
    except Exception as e:
        current_app.logger.error(
            f"Agent 执行出错: {e}\n{traceback.format_exc()}"
        )
        return jsonify({'msg': f'处理失败: {str(e)}', 'status': 500}), 500


@agent_chat_bp.route('/chat/stream/', methods=['POST'])
def agent_chat_stream():
    """Agent 对话接口（SSE 流式 — 边想边输出）

    POST /agent/chat/stream/
    Body: {"question": "用户的问题"}
    Response: text/event-stream

    事件类型：
      thinking  — 实时思考文本（token 级）
      tool_start — 工具调用开始
      tool_result — 工具结果
      done  — 完成
    """
    data = request.get_json(force=True, silent=True)
    if not data or not data.get('question'):
        return jsonify({'msg': '请输入您的问题', 'status': 400}), 400

    question = data['question'].strip()
    if not question:
        return jsonify({'msg': '问题不能为空', 'status': 400}), 400

    def generate():
        try:
            agent = _get_agent()
            for event in agent.run_stream(question):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        except Exception as e:
            current_app.logger.error(
                f"Agent 流式执行出错: {e}\n{traceback.format_exc()}"
            )
            yield f"data: {json.dumps({'type': 'thinking', 'content': f'处理失败: {str(e)}'}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive',
        },
    )
