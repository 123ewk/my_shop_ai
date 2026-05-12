from abc import ABC, abstractmethod
from typing import Any


class BaseSkill(ABC):
    """技能基类 — 所有技能必须实现的接口"""

    @property
    @abstractmethod
    def name(self) -> str:
        """技能名称（唯一标识）"""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """技能描述（供 Agent 路由时参考）"""
        ...

    @abstractmethod
    def execute(self, input_text: str, **kwargs: Any) -> str:
        """执行技能

        Args:
            input_text: 用户输入文本
            **kwargs: 可选参数

        Returns:
            技能执行结果文本
        """
        ...
