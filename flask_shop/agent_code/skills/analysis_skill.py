"""数据分析技能 — 使用 LangChain PythonREPL + pandas 进行数据分析"""

from .base import BaseSkill
from .llm_config import get_llm
from .db_utils import get_database_uri


class AnalysisSkill(BaseSkill):
    """对已有数据（或从数据库查到的数据）进行 pandas 数据分析"""

    @property
    def name(self) -> str:
        return "data_analysis"

    @property
    def description(self) -> str:
        return (
            "数据分析和可视化。用 pandas 对数据进行统计、聚合、绘图等操作。"
            "输入应为分析需求，例如「计算各分类的商品数量占比」「分析价格分布」。"
        )

    def execute(self, input_text: str, **kwargs) -> str:
        try:
            from langchain_experimental.tools import PythonAstREPLTool
        except ImportError:
            return (
                "需要安装 langchain-experimental 才能使用此技能："
                "pip install langchain-experimental"
            )

        llm = get_llm(temperature=0)
        db_uri = get_database_uri()

        # 预置常用库 — 在 PythonREPL 中可用
        initial_setup = f"""
import pandas as pd
import numpy as np
import json

# 数据库查询辅助 — 可直接调用
def query_db(sql):
    '''执行 SQL 并返回结果'''
    from langchain_community.utilities import SQLDatabase
    db = SQLDatabase.from_uri({db_uri!r})
    return db.run(sql)

print("pandas {{}} 已就绪".format(pd.__version__))
print("可用：query_db() 查询数据库")
"""

        repl = PythonAstREPLTool(
            llm=llm,
            python_repl_mode="python",
        )

        # 执行初始化
        repl.run(initial_setup)

        # 用 LLM 生成分析代码
        from langchain_core.prompts import ChatPromptTemplate

        code_prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "你是一个数据分析专家。根据用户需求生成 Python 代码（只用 pandas + numpy）。\n"
                "规则：\n"
                "1. 只返回代码，不要额外解释\n"
                "2. 用 print() 输出结果\n"
                "3. 可以通过 query_db('SQL') 从 MySQL 获取数据\n"
                "4. 代码必须能直接运行\n"
                "5. 结果用中文展示",
            ),
            ("human", "{input}"),
        ])

        code_result = (code_prompt | llm).invoke({"input": input_text})
        code = code_result.content.strip()
        code = code.removeprefix("```python").removeprefix("```py").removeprefix("```").removesuffix("```").strip()

        try:
            result = repl.run(code)
        except Exception:
            # 尝试修复常见错误后重试一次
            try:
                result = repl.run(code)
            except Exception as e:
                return f"【代码执行出错】\n{code}\n\n错误信息：{e}"

        return f"【生成的代码】\n{code}\n\n【分析结果】\n{result}"
