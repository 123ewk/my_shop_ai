"""ReAct Agent — 通过 LangChain bind_tools 原生工具调用 + 文本格式回退"""

import re
import sys
from io import StringIO
from typing import Optional

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from .llm_config import get_llm


# ═══════════════════════════════════════════════════════
#  工具定义（LangChain @tool 装饰器，用于 bind_tools）
# ═══════════════════════════════════════════════════════


@tool
def web_search(query: str) -> str:
    """搜索互联网获取最新信息。当用户问实时新闻、技术知识、概念解释、不确定的事实性问题时使用。"""
    from .web_skill import WebSearchSkill
    try:
        return WebSearchSkill().execute(query)
    except Exception as e:
        return f"搜索失败：{e}"


@tool
def fetch_url(url: str) -> str:
    """获取指定 URL 的网页正文内容。"""
    from .web_skill import WebSearchSkill
    try:
        return WebSearchSkill().execute(url)
    except Exception as e:
        return f"抓取失败：{e}"


@tool
def get_table_schema() -> str:
    """获取电商后台数据库的所有表结构信息（表名、字段名）。在写 SQL 之前先调用此工具了解表结构。"""
    from .db_utils import create_sql_database
    try:
        db = create_sql_database()
        raw = db.get_table_info()
        import re
        tables = {}
        current_table = None
        in_comment = False

        for line in raw.split("\n"):
            stripped = line.strip()

            # 跟踪 /* */ 注释块（示例数据）
            if stripped.startswith("/*"):
                in_comment = True
                continue
            if "*/" in stripped:
                in_comment = False
                continue
            if in_comment:
                continue

            # 跳过空行、数字开头的示例数据行
            if not stripped:
                continue
            if re.match(r"^\d+\s", stripped) or stripped.startswith("CONSTRAINT"):
                continue

            # 新表
            m = re.match(r"CREATE TABLE (\w+)", stripped)
            if m:
                current_table = m.group(1)
                tables[current_table] = []
                continue

            # 表结束或 PRIMARY KEY
            if stripped.startswith(")") or stripped.startswith("PRIMARY"):
                continue

            # 字段行：name TYPE ...
            if current_table and re.match(r"^\w+", stripped):
                col = stripped.split()[0].rstrip(",")
                if col.isidentifier():
                    tables[current_table].append(col)

        lines = [f"{tbl}: {', '.join(cols)}" for tbl, cols in tables.items()]
        return "Tables:\n" + "\n".join(lines)
    except Exception as e:
        return f"获取表结构失败：{e}"


@tool
def execute_sql(sql_query: str) -> str:
    """在 MySQL 数据库上执行 SQL 查询语句。可用于查询商品、订单、用户、分类等数据。
    支持 SQL 算术运算（COUNT、SUM、AVG、百分比计算），能用 SQL 算的尽量在 SQL 中完成。"""
    from .db_utils import create_sql_database
    try:
        db = create_sql_database()
        result = db.run(sql_query)
        return str(result) if result is not None else "查询完成，无返回数据。"
    except Exception as e:
        return f"SQL 执行出错：{e}"


@tool
def execute_python(code: str) -> str:
    """执行 Python 代码进行复杂数据分析（pandas、numpy、matplotlib）。
    支持通过 query_db() 函数从数据库获取数据。
    只有需要复杂分析时才使用此工具，简单统计应直接用 execute_sql 完成。"""
    from .db_utils import get_database_uri

    db_uri = get_database_uri()

    def _query_db(sql: str) -> str:
        from langchain_community.utilities import SQLDatabase
        return SQLDatabase.from_uri(db_uri).run(sql)

    local_vars: dict = {"query_db": _query_db}

    old_stdout = sys.stdout
    sys.stdout = StringIO()

    try:
        exec(code, local_vars)
        output = sys.stdout.getvalue()
        return f"执行结果：\n{output}" if output else "代码已执行（无文本输出）。"
    except Exception as e:
        return f"代码执行出错：{e}\n\n【代码】\n{code}"
    finally:
        sys.stdout = old_stdout


# ── 工具列表 ──────────────────────────────────────────

TOOLS = [
    web_search,
    fetch_url,
    get_table_schema,
    execute_sql,
    execute_python,
]

TOOL_MAP: dict[str, tool] = {t.name: t for t in TOOLS}

TOOLS_PROMPT = "\n\n".join(
    f"## {t.name}\n{t.description}"
    for t in TOOLS
)

SYSTEM_PROMPT = f"""你是电商后台系统的 AI 智能助手"小智"，可以帮助用户查询数据库、分析数据、搜索互联网信息。

## 你的能力
你拥有以下工具，可以根据需要自主选择使用：

{TOOLS_PROMPT}

## 核心规则
- 如果用户问的是事实性知识（技术特性、新闻、概念等），先用 web_search 搜索
- 如果用户问的是数据库中存储的数据，先 get_table_schema 了解结构，再 execute_sql 查询
- **能用 SQL 完成的统计计算（COUNT、SUM、AVG、百分比、排名等），直接在 SQL 里用表达式算完**
- 只有复杂分析（预测、聚类、数据预处理等）才用 execute_python
- **不要编造信息**，不确定的用 web_search 搜索
- 回答要详细、准确、有条理，用中文回答
"""


# ── 文本格式回退解析 ─────────────────────────────────

def _infer_tool(input_text: str) -> Optional[str]:
    text = input_text.lower()
    if any(k in text for k in ("表结构", "字段", "数据库结构", "schema", "有哪些表")):
        return "get_table_schema"
    if any(k in text for k in ("select", "sql", "查询", "查询数据", "商品", "订单", "用户")):
        return "execute_sql"
    if any(k in text for k in ("搜索", "新闻", "最新", "什么是", "多少")):
        return "web_search"
    if text.startswith(("http://", "https://")):
        return "fetch_url"
    return None


def _parse_text_action(content: str):
    """从 LLM 输出的纯文本中解析 Action: / Action Input: 格式"""
    m = re.search(
        r"Action\s*:\s*(\w+)\s*\n\s*Action Input\s*:\s*(.*)",
        content,
        re.DOTALL,
    )
    if m:
        return m.group(1).strip(), m.group(2).strip()

    m = re.search(
        r"(?:^|\n)\s*Action\s*\n\s*Action Input\s*:?\s*(.*)",
        content,
        re.DOTALL,
    )
    if m:
        raw_input = m.group(1).strip()
        inferred = _infer_tool(raw_input)
        if inferred:
            return inferred, raw_input

    return None


# ═══════════════════════════════════════════════════════
#  Agent
# ═══════════════════════════════════════════════════════

class Agent:
    """ReAct Agent — 使用 bind_tools 原生工具调用 + 文本格式回退"""

    def __init__(self):
        self._llm = get_llm(temperature=0, max_tokens=16384)
        self._llm_with_tools = self._llm.bind_tools(TOOLS)

    @staticmethod
    def _trim_history(messages: list, max_tokens: int = 48000) -> list:
        """用 tiktoken 精确计算 token 数，裁剪消息历史"""
        try:
            import tiktoken
            enc = tiktoken.get_encoding("cl100k_base")
        except Exception:
            # tiktoken 不可用时回退到字符估算
            return Agent._trim_history_by_chars(messages)

        def _count(msg) -> int:
            content = msg.content
            if isinstance(content, str):
                return len(enc.encode(content))
            if isinstance(content, list):
                return sum(len(enc.encode(part.get("text", ""))) for part in content)
            return 0

        total = sum(_count(m) for m in messages)
        if total <= max_tokens:
            return messages

        # 保留 system prompt + 最新消息，从旧到新裁剪中间
        trimmed = [messages[0]]
        remaining = max_tokens - _count(messages[0]) - _count(messages[-1])
        for m in messages[1:-1]:
            n = _count(m)
            if remaining - n > 0:
                trimmed.append(m)
                remaining -= n
            else:
                break
        trimmed.append(messages[-1])
        return trimmed

    @staticmethod
    def _trim_history_by_chars(messages: list, max_chars: int = 24000) -> list:
        """字符数估算的回退裁剪"""
        total = sum(len(str(m.content or "")) for m in messages)
        if total <= max_chars:
            return messages
        trimmed = [messages[0]]
        remaining = max_chars - len(str(messages[0].content or "")) - len(str(messages[-1].content or ""))
        for m in messages[1:-1]:
            clen = len(str(m.content or ""))
            if remaining - clen > 0:
                trimmed.append(m)
                remaining -= clen
            else:
                break
        trimmed.append(messages[-1])
        return trimmed

    def _invoke(self, messages: list, verbose: bool = False):
        """调用 LLM，优先用 bind_tools，失败时降级到纯文本"""
        messages = self._trim_history(messages)
        try:
            return self._llm_with_tools.invoke(messages), True
        except Exception as e1:
            if verbose:
                import traceback
                print(f"  [fallback] bind_tools failed: {e1}")
                traceback.print_exc()
            try:
                return self._llm.invoke(messages), False
            except Exception as e2:
                # 两边都失败，抛出更详细的异常
                raise RuntimeError(
                    f"bind_tools 和 plain LLM 均失败。"
                    f"bind_tools: {e1}. plain: {e2}"
                ) from e2

    def run(
        self,
        user_input: str,
        verbose: bool = False,
        max_iterations: int = 15,
    ) -> str:
        messages: list = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_input),
        ]

        for step in range(max_iterations):
            try:
                response, has_tools = self._invoke(messages)
            except Exception as e:
                return f"与 LLM 通信时出错：{e}"

            content = response.content or ""
            if verbose:
                print(f"\n[Step {step + 1}] content={content[:150]}...")

            # ── 分支 1: 原生 tool_calls ──────────────
            if response.tool_calls:
                # 只保留 content 部分，tool_calls 会干扰后续请求
                messages.append(AIMessage(content=content))
                for tc in response.tool_calls:
                    tool_name = tc["name"]
                    tool_args = tc.get("args", {})
                    if verbose:
                        print(f"  → 原生调用: {tool_name}({tool_args})")

                    tool_func = TOOL_MAP.get(tool_name)
                    if not tool_func:
                        result = f"未知工具：{tool_name}"
                    else:
                        try:
                            result = tool_func.invoke(tool_args)
                        except Exception as e:
                            result = f"工具异常：{e}"

                    if verbose:
                        preview = str(result)[:200]
                        print(f"  → 结果: {preview}")

                    # 截断超长结果，防止超出模型上下文
                    truncated = str(result)
                    if len(truncated) > 3000:
                        truncated = truncated[:3000] + f"\n... (已截断，总长 {len(str(result))})"

                    messages.append(HumanMessage(
                        content=f"工具 {tool_name} 返回的结果：\n{truncated}"
                    ))
                continue  # 继续下一轮

            # ── 分支 2: Final Answer（支持多种格式） ──
            if "Final Answer" in content and not response.tool_calls:
                # 提取 "Final Answer" 之后的内容，去掉冒号/空格/标记符号
                idx = content.index("Final Answer") + len("Final Answer")
                answer = content[idx:]
                answer = re.sub(r"^[\s:：\n\t#*✅❌📊📈\-_]*", "", answer).strip()
                return answer if answer else content

            # ── 分支 3: Action 文本格式回退 ──────────
            action_match = _parse_text_action(content)
            if action_match:
                tool_name, tool_input = action_match
                tool_func = TOOL_MAP.get(tool_name)
                if not tool_func:
                    result = f"未知工具：{tool_name}"
                else:
                    if verbose:
                        print(f"  → 文本调用: {tool_name}")
                    try:
                        result = tool_func.invoke({tool_func.args[0].name: tool_input})
                    except Exception as e:
                        result = f"工具异常：{e}"

                # 截断超长结果
                truncated = str(result)
                if len(truncated) > 3000:
                    truncated = truncated[:3000] + f"\n... (已截断)"

                messages.append(AIMessage(content=content))
                messages.append(HumanMessage(
                    content=f"工具 {tool_name} 返回的结果：\n{truncated}\n\n"
                    "请根据结果继续推理，然后给出 Final Answer。"
                ))
                continue

            # ── 分支 4: 无匹配，引导 ─────────────────
            if content:
                messages.append(AIMessage(content=content))
                messages.append(HumanMessage(
                    content="请使用工具获取信息或给出 Final Answer。"
                ))
            else:
                messages.append(HumanMessage(content="请继续处理用户的问题。"))

        return "处理超时，请简化你的问题。"

    def run_stream(
        self,
        user_input: str,
        max_iterations: int = 15,
    ):
        """流式 ReAct Agent — 边想边输出，每步 yield 事件到调用方

        事件类型：
          {"type": "thinking", "content": "..."}   — 实时 token 流
          {"type": "tool_start", "tool": "...", "args": "..."}  — 工具调用开始
          {"type": "tool_result", "tool": "...", "summary": "..."}  — 工具结果
          {"type": "done"}  — 完成
        """
        messages: list = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_input),
        ]

        for _step in range(max_iterations):
            # ── 流式调用纯文本 LLM（不用 bind_tools，因 MiniMax 不支持流式+工具调用） ──
            full_content = ""
            try:
                for chunk in self._llm.stream(messages):
                    if chunk.content:
                        full_content += chunk.content
                        yield {"type": "thinking", "content": chunk.content}
            except Exception:
                # 降级到非流式
                try:
                    response = self._llm.invoke(messages)
                    full_content = response.content or ""
                    yield {"type": "thinking", "content": full_content}
                except Exception as e:
                    yield {"type": "thinking", "content": f"与 LLM 通信出错：{e}"}
                    yield {"type": "done"}
                    return

            content = full_content.strip()

            # ── 分支 1: Final Answer（流式中检测） ──
            if "Final Answer" in content and not _parse_text_action(content):
                # 答案已通过 thinking 事件流式输出完毕，只需标记完成
                yield {"type": "done"}
                return

            # ── 分支 2: Action 文本格式 ──────
            action_match = _parse_text_action(content)
            if action_match:
                tool_name, tool_input = action_match
                yield {"type": "tool_start", "tool": tool_name, "args": tool_input[:120]}

                tool_func = TOOL_MAP.get(tool_name)
                if not tool_func:
                    result = f"未知工具：{tool_name}"
                else:
                    try:
                        # 用工具定义中第一个参数名传递输入
                        param_name = tool_func.args[0].name if tool_func.args else "input"
                        result = tool_func.invoke({param_name: tool_input})
                    except Exception as e:
                        result = f"工具异常：{e}"

                summary = str(result)[:200] + ("..." if len(str(result)) > 200 else "")
                yield {"type": "tool_result", "tool": tool_name, "summary": summary}

                messages.append(AIMessage(content=content))
                messages.append(HumanMessage(
                    content=f"工具 {tool_name} 返回的结果：\n{result}\n\n"
                    "请根据结果继续推理，然后给出 Final Answer。"
                ))
                continue

            # ── 分支 3: 无匹配，引导 ─────────
            messages.append(AIMessage(content=content))
            messages.append(HumanMessage(
                content="请给出下一步行动（Action + Action Input）或直接回答（Final Answer）。"
            ))

        yield {"type": "done"}
