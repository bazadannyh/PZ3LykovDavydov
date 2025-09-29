from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base import Human


class Effect(ABC):
    """Абстрактный класс эффекта"""

    def __init__(self, name: str, duration: int, source: 'Human' = None):
        self.name = name
        self.duration = duration
        self.source = source

    @abstractmethod
    def apply_effect(self, target: 'Human') -> str:
        pass

    def tick(self) -> bool:
        """Уменьшает длительность и возвращает True если эффект закончился"""
        self.duration -= 1
        return self.duration <= 0

    def __str__(self):
        return f"{self.name} ({self.duration} ходов)"


class DamageOverTimeEffect(Effect):
    """Эффект периодического урона"""

    def __init__(self, name: str, duration: int, damage_per_tick: int, source: 'Human' = None):
        super().__init__(name, duration, source)
        self.damage_per_tick = damage_per_tick

    def apply_effect(self, target: 'Human') -> str:
        target.take_damage(self.damage_per_tick)
        return f"{target.name} получает {self.damage_per_tick} урона от {self.name}"


class ShieldEffect(Effect):
    """Эффект щита"""

    def __init__(self, name: str, duration: int, shield_amount: int, source: 'Human' = None):
        super().__init__(name, duration, source)
        self.shield_amount = shield_amount
        self.remaining_shield = shield_amount

    def apply_effect(self, target: 'Human') -> str:
        return f"{target.name} защищен щитом {self.name} ({self.remaining_shield}/{self.shield_amount})"

    def absorb_damage(self, damage: int) -> int:
        """Поглощает урон и возвращает оставшийся урон"""
        if self.remaining_shield >= damage:
            self.remaining_shield -= damage
            return 0
        else:
            remaining_damage = damage - self.remaining_shield
            self.remaining_shield = 0
            return remaining_damage


class SilenceEffect(Effect):
    """Эффект немоты (блокировка навыков)"""

    def apply_effect(self, target: 'Human') -> str:
        return f"{target.name} оглушен и не может использовать навыки"


class RegenerationEffect(Effect):
    """Эффект регенерации"""

    def __init__(self, name: str, duration: int, heal_per_tick: int, source: 'Human' = None):
        super().__init__(name, duration, source)
        self.heal_per_tick = heal_per_tick

    def apply_effect(self, target: 'Human') -> str:
        target.heal(self.heal_per_tick)
        return f"{target.name} восстанавливает {self.heal_per_tick} HP от {self.name}"