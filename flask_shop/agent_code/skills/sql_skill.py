"""SQL 数据库查询技能 — 使用 LangChain SQL Agent 实现自然语言查库"""

from .base import BaseSkill
from .llm_config import get_llm
from .db_utils import create_sql_database
from langchain_classic.agents.agent_types import AgentType


class SQLSkill(BaseSkill):
    """通过自然语言查询 MySQL 数据库"""

    @property
    def name(self) -> str:
        return "sql_query"

    @property
    def description(self) -> str:
        return (
            "查询 MySQL 数据库（电商后台），包括商品、订单、用户、分类等表。"
            "输入应为自然语言问题，例如「上月销量前十的商品是什么」「有多少个待支付订单」。"
        )

    def execute(self, input_text: str, **kwargs) -> str:
        from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
        from langchain_community.agent_toolkits.sql.base import create_sql_agent

        llm = get_llm(temperature=0)
        db = create_sql_database()
        toolkit = SQLDatabaseToolkit(db=db, llm=llm)

        try:
            agent_executor = create_sql_agent(
                llm=llm,
                toolkit=toolkit,
                agent_type=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
                verbose=kwargs.get("verbose", False),
                include_table_in_prompt=True,
            )
            return agent_executor.run(input_text)
        except Exception as e:
            return self._fallback_query(input_text, db, llm, str(e))

    def _fallback_query(self, input_text: str, db, llm, error: str = "") -> str:
        """降级方案 — LLM 生成 SQL → 执行 → 返回结果"""
        from langchain_core.prompts import ChatPromptTemplate

        table_info = db.get_table_info()

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "你是一个 MySQL 专家。根据下面的表结构，将用户问题翻译成 SQL 语句。"
                "只返回 SQL 代码，不要额外解释。\n\n表结构：\n{table_info}",
            ),
            ("human", "{input}"),
        ])

        sql = (prompt | llm).invoke(
            {"table_info": table_info, "input": input_text}
        ).content

        # 提取 SQL（去掉可能的 markdown 代码块标记）
        for token in ("```sql", "```mysql", "```"):
            sql = sql.replace(token, "")
        sql = sql.strip()

        try:
            result = db.run(sql)
            return f"【生成的 SQL】\n{sql}\n\n【查询结果】\n{result}"
        except Exception as ex:
            return f"【生成的 SQL】\n{sql}\n\n【执行出错】\n{ex}"
