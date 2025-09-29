from abc import ABC, abstractmethod
import json
from typing import List, Dict, Any, Optional


class BoundedStat:
    """Дескриптор для валидации характеристик"""

    def __init__(self, min_val: int = 0, max_val: int = 100):
        self.min_val = min_val
        self.max_val = max_val

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        return instance.__dict__.get(self.name, 0)

    def __set__(self, instance, value):
        value = max(self.min_val, min(self.max_val, value))
        instance.__dict__[self.name] = value


class Human:
    """Базовый класс для всех персонажей"""
    hp = BoundedStat(0, 1000)
    mp = BoundedStat(0, 500)
    strength = BoundedStat(1, 100)
    agility = BoundedStat(1, 100)
    intellect = BoundedStat(1, 100)

    def __init__(self, name: str, level: int = 1):
        self.name = name
        self.level = level
        self._hp = 100
        self._mp = 50
        self._strength = 10
        self._agility = 10
        self._intellect = 10
        self.max_hp = 100
        self.max_mp = 50
        self.effects: List['Effect'] = []

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, damage: int):
        self.hp -= damage

    def heal(self, amount: int):
        self.hp += amount

    def __str__(self):
        return f"{self.name} (HP: {self.hp}/{self.max_hp}, MP: {self.mp}/{self.max_mp})"

    def __repr__(self):
        return f"{self.__class__.__name__}('{self.name}', level={self.level})"


class Character(Human, ABC):
    """Абстрактный класс персонажа"""

    def __init__(self, name: str, level: int = 1):
        super().__init__(name, level)
        self.skills_cooldown: Dict[str, int] = {}

    @abstractmethod
    def basic_attack(self, target: 'Human') -> str:
        pass

    @abstractmethod
    def use_skill(self, target: 'Human', skill_name: str) -> str:
        pass

    def update_cooldowns(self):
        """Обновление кулдаунов навыков"""
        for skill in list(self.skills_cooldown.keys()):
            self.skills_cooldown[skill] = max(0, self.skills_cooldown[skill] - 1)

    def can_use_skill(self, skill_name: str) -> bool:
        return self.skills_cooldown.get(skill_name, 0) == 0


class LoggerMixin:
    """Миксин для логирования"""

    def log(self, message: str):
        print(f"[LOG] {message}")


class CritMixin:
    """Миксин для критического урона"""

    def calculate_crit(self, base_damage: int, crit_chance: float = 0.1) -> tuple[int, bool]:
        import random
        is_critical = random.random() < crit_chance
        if is_critical:
            return int(base_damage * 1.5), True
        return base_damage, False


# Добавьте этот код в самый конец файла core/base.py

# ЯТестовый код для проверки работы классов
if __name__ == "__main__":
    print("=== ТЕСТИРОВАНИЕ БАЗОВЫХ КЛАССОВ ===")


    # Создаем тестового персонажа
    class TestCharacter(Character):
        def basic_attack(self, target):
            return f"{self.name} атакует {target.name}"

        def use_skill(self, target, skill_name):
            return f"{self.name} использует {skill_name} на {target.name}"


    # Тестируем Human
    human = Human("Тестовый человек", 5)
    print(f"Создан: {human}")
    print(f"Жив: {human.is_alive}")

    # Тестируем Character
    char1 = TestCharacter("Воин", 3)
    char2 = TestCharacter("Маг", 3)
    print(f"Персонаж 1: {char1}")
    print(f"Персонаж 2: {char2}")

    # Тестируем атаку
    print(char1.basic_attack(char2))
    print(char1.use_skill(char2, "Удар мечом"))

    print("=== ТЕСТ ЗАВЕРШЕН ===")