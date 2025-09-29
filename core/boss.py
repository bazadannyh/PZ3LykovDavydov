from .base import Character, CritMixin
from .effects import DamageOverTimeEffect, SilenceEffect
from abc import ABC, abstractmethod
import random


class BossStrategy(ABC):
    """Абстрактная стратегия поведения босса"""

    @abstractmethod
    def choose_action(self, boss: 'Boss', targets: list) -> str:
        pass


class AggressiveStrategy(BossStrategy):
    """Агрессивная стратегия - фокусируется на уроне"""

    def choose_action(self, boss: 'Boss', targets: list) -> str:
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return f"{boss.name} не находит целей для атаки"

        target = random.choice(alive_targets)

        # 70% шанс на сильную атаку, 30% на AoE
        if random.random() < 0.7:
            return boss.use_skill(target, "cleave")
        else:
            return boss.use_skill(None, "earthquake")


class DefensiveStrategy(BossStrategy):
    """Защитная стратегия - самолечение и щиты"""

    def choose_action(self, boss: 'Boss', targets: list) -> str:
        # Если HP меньше 50%, пытается исцелиться
        if boss.hp < boss.max_hp * 0.5 and random.random() < 0.6:
            return boss.use_skill(boss, "dark_heal")
        else:
            # Иначе атакует случайную цель
            alive_targets = [t for t in targets if t.is_alive]
            if alive_targets:
                target = random.choice(alive_targets)
                return boss.use_skill(target, "shadow_bolt")
            return f"{boss.name} не находит целей для атаки"


class CunningStrategy(BossStrategy):
    """Хитрая стратегия - контроль и DoT"""

    def choose_action(self, boss: 'Boss', targets: list) -> str:
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return f"{boss.name} не находит целей для атаки"

        target = random.choice(alive_targets)

        # Предпочитает накладывать DoT на цели с большим HP
        if target.hp > target.max_hp * 0.7 and random.random() < 0.6:
            return boss.use_skill(target, "curse")
        else:
            return boss.use_skill(target, "mind_blast")


class Boss(Character, CritMixin):
    """Класс Босса с меняющимися стратегиями"""

    def __init__(self, name: str, level: int = 10):
        super().__init__(name, level)
        self._strength = 25 + level * 3
        self._agility = 15 + level
        self._intellect = 20 + level * 2
        self.max_hp = 500 + level * 50
        self.hp = self.max_hp
        self.max_mp = 200 + level * 20
        self.mp = self.max_mp

        self.strategies = {
            "aggressive": AggressiveStrategy(),
            "defensive": DefensiveStrategy(),
            "cunning": CunningStrategy()
        }
        self.current_strategy = self.strategies["aggressive"]

        self.skills = {
            "cleave": {"mp_cost": 20, "cooldown": 1},
            "earthquake": {"mp_cost": 50, "cooldown": 3},
            "dark_heal": {"mp_cost": 40, "cooldown": 4},
            "shadow_bolt": {"mp_cost": 15, "cooldown": 0},
            "curse": {"mp_cost": 25, "cooldown": 2},
            "mind_blast": {"mp_cost": 20, "cooldown": 1}
        }

    def basic_attack(self, target: 'Human') -> str:
        damage = self.strength + random.randint(5, 10)
        damage, is_crit = self.calculate_crit(damage, 0.2)
        target.take_damage(damage)

        result = f"{self.name} атакует {target.name} и наносит {damage} урона"
        if is_crit:
            result += " (КРИТ!)"
        return result

    def use_skill(self, target: 'Human', skill_name: str) -> str:
        if not self.can_use_skill(skill_name):
            return f"Навык {skill_name} на перезарядке!"

        skill = self.skills.get(skill_name)
        if not skill:
            return f"Неизвестный навык: {skill_name}"

        if self.mp < skill["mp_cost"]:
            return f"Недостаточно MP для использования {skill_name}"

        self.mp -= skill["mp_cost"]
        self.skills_cooldown[skill_name] = skill["cooldown"]

        if skill_name == "cleave":
            damage = int(self.strength * 1.8) + random.randint(10, 20)
            if target:
                target.take_damage(damage)
                return f"{self.name} использует Cleave на {target.name} и наносит {damage} урона"

        elif skill_name == "earthquake":
            # AoE атака по всем целям
            result = f"{self.name} вызывает Earthquake!\n"
            from .battle import Battle
            if Battle.current_battle:
                for character in Battle.current_battle.party:
                    if character.is_alive:
                        damage = self.strength + random.randint(5, 15)
                        character.take_damage(damage)
                        result += f"  {character.name} получает {damage} урона\n"
            return result.strip()

        elif skill_name == "dark_heal":
            heal_amount = self.intellect * 2
            self.heal(heal_amount)
            return f"{self.name} исцеляет себя на {heal_amount} HP"

        elif skill_name == "shadow_bolt":
            damage = self.intellect + random.randint(8, 12)
            if target:
                target.take_damage(damage)
                return f"{self.name} бросает Shadow Bolt в {target.name} и наносит {damage} урона"

        elif skill_name == "curse":
            if target:
                dot_effect = DamageOverTimeEffect("Проклятие", 3, self.intellect // 2, self)
                target.effects.append(dot_effect)
                return f"{self.name} накладывает проклятие на {target.name}"

        elif skill_name == "mind_blast":
            damage = int(self.intellect * 1.5) + random.randint(10, 15)
            if target:
                target.take_damage(damage)
                if random.random() < 0.3:
                    silence_effect = SilenceEffect("Оглушение", 1, self)
                    target.effects.append(silence_effect)
                    return f"{self.name} использует Mind Blast на {target.name}, наносит {damage} урона и оглушает!"
                return f"{self.name} использует Mind Blast на {target.name} и наносит {damage} урона"

        return f"{self.name} использует {skill_name}"

    def update_strategy(self):
        """Обновляет стратегию в зависимости от HP"""
        hp_percent = self.hp / self.max_hp

        if hp_percent > 0.7:
            self.current_strategy = self.strategies["aggressive"]
        elif hp_percent > 0.3:
            self.current_strategy = self.strategies["cunning"]
        else:
            self.current_strategy = self.strategies["defensive"]

    def choose_action(self, targets: list) -> str:
        """Выбирает действие согласно текущей стратегии"""
        self.update_strategy()
        self.update_cooldowns()
        return self.current_strategy.choose_action(self, targets)