from typing import Dict, Optional
from .base import BaseSkill


class SkillRegistry:
    """技能注册中心 — 管理所有可用技能"""

    def __init__(self):
        self._skills: Dict[str, BaseSkill] = {}

    def register(self, skill: BaseSkill) -> None:
        """注册一个技能"""
        self._skills[skill.name] = skill

    def get(self, name: str) -> Optional[BaseSkill]:
        """按名称获取技能"""
        return self._skills.get(name)

    def list_skills(self) -> Dict[str, str]:
        """列出所有技能名称和描述"""
        return {name: skill.description for name, skill in self._skills.items()}

    def get_all(self) -> list[BaseSkill]:
        """获取所有技能实例"""
        return list(self._skills.values())

    def unregister(self, name: str) -> None:
        """注销一个技能"""
        self._skills.pop(name, None)

    def __len__(self) -> int:
        return len(self._skills)
