from .base import Character, CritMixin, LoggerMixin
from .effects import DamageOverTimeEffect, ShieldEffect, SilenceEffect, RegenerationEffect
import random


class Warrior(Character, CritMixin, LoggerMixin):
    """Класс Воина"""

    def __init__(self, name: str, level: int = 1):
        super().__init__(name, level)
        self._strength = 20 + level * 2
        self._agility = 10 + level
        self._intellect = 5
        self.max_hp = 150 + level * 10
        self.hp = self.max_hp
        self.max_mp = 30 + level * 2
        self.mp = self.max_mp

        # Навыки воина
        self.skills = {
            "slash": {"mp_cost": 10, "cooldown": 0},
            "heavy_strike": {"mp_cost": 25, "cooldown": 2},
            "taunt": {"mp_cost": 15, "cooldown": 3}
        }

    def basic_attack(self, target: 'Human') -> str:
        damage = self.strength + random.randint(1, 5)
        damage, is_crit = self.calculate_crit(damage, 0.15)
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

        if skill_name == "slash":
            damage = int(self.strength * 1.5) + random.randint(3, 8)
            damage, is_crit = self.calculate_crit(damage, 0.2)
            target.take_damage(damage)
            result = f"{self.name} использует Slash на {target.name} и наносит {damage} урона"
            if is_crit:
                result += " (КРИТ!)"

        elif skill_name == "heavy_strike":
            damage = self.strength * 2 + random.randint(5, 12)
            target.take_damage(damage)
            # Шанс оглушения
            if random.random() < 0.3:
                stun_effect = SilenceEffect(duration=1)
                target.effects.append(stun_effect)
                result = f"{self.name} использует Heavy Strike на {target.name}, наносит {damage} урона и оглушает!"
            else:
                result = f"{self.name} использует Heavy Strike на {target.name} и наносит {damage} урона"

        elif skill_name == "taunt":
            # Увеличивает получаемый урон цели
            result = f"{self.name} провоцирует {target.name}, увеличивая получаемый им урон"
            # Здесь можно добавить эффект увеличения урона

        self.log(f"Использован навык {skill_name}")
        return result


class Mage(Character, CritMixin, LoggerMixin):
    """Класс Мага"""

    def __init__(self, name: str, level: int = 1):
        super().__init__(name, level)
        self._strength = 5
        self._agility = 8 + level
        self._intellect = 20 + level * 3
        self.max_hp = 80 + level * 5
        self.hp = self.max_hp
        self.max_mp = 100 + level * 8
        self.mp = self.max_mp

        self.skills = {
            "fireball": {"mp_cost": 20, "cooldown": 1},
            "frost_bolt": {"mp_cost": 15, "cooldown": 0},
            "arcane_shield": {"mp_cost": 30, "cooldown": 4}
        }

    def basic_attack(self, target: 'Human') -> str:
        damage = self.intellect // 3 + random.randint(2, 4)
        target.take_damage(damage)
        return f"{self.name} атакует {target.name} магией и наносит {damage} урона"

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

        if skill_name == "fireball":
            damage = self.intellect + random.randint(8, 15)
            damage, is_crit = self.calculate_crit(damage, 0.25)
            dot_effect = DamageOverTimeEffect("Ожог", 3, damage // 3, self)
            target.effects.append(dot_effect)
            target.take_damage(damage)
            result = f"{self.name} бросает Fireball в {target.name}, наносит {damage} урона и поджигает"

        elif skill_name == "frost_bolt":
            damage = int(self.intellect * 0.7) + random.randint(5, 10)
            target.take_damage(damage)
            # Шанс замедления
            if random.random() < 0.4:
                result = f"{self.name} использует Frost Bolt на {target.name}, наносит {damage} урона и замедляет"
            else:
                result = f"{self.name} использует Frost Bolt на {target.name} и наносит {damage} урона"

        elif skill_name == "arcane_shield":
            shield_amount = self.intellect * 2
            shield_effect = ShieldEffect("Магический щит", 3, shield_amount, self)
            self.effects.append(shield_effect)
            result = f"{self.name} создает магический щит на {shield_amount} HP"

        self.log(f"Использован навык {skill_name}")
        return result


class Healer(Character, LoggerMixin):
    """Класс Лекаря"""

    def __init__(self, name: str, level: int = 1):
        super().__init__(name, level)
        self._strength = 6
        self._agility = 12 + level
        self._intellect = 18 + level * 2
        self.max_hp = 90 + level * 6
        self.hp = self.max_hp
        self.max_mp = 80 + level * 6
        self.mp = self.max_mp

        self.skills = {
            "heal": {"mp_cost": 15, "cooldown": 1},
            "greater_heal": {"mp_cost": 30, "cooldown": 3},
            "renew": {"mp_cost": 20, "cooldown": 2}
        }

    def basic_attack(self, target: 'Human') -> str:
        damage = self.intellect // 4 + random.randint(1, 3)
        target.take_damage(damage)
        return f"{self.name} атакует {target.name} и наносит {damage} урона"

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

        if skill_name == "heal":
            heal_amount = self.intellect + random.randint(5, 10)
            target.heal(heal_amount)
            result = f"{self.name} исцеляет {target.name} на {heal_amount} HP"

        elif skill_name == "greater_heal":
            heal_amount = self.intellect * 2 + random.randint(10, 20)
            target.heal(heal_amount)
            result = f"{self.name} использует мощное исцеление на {target.name} на {heal_amount} HP"

        elif skill_name == "renew":
            heal_amount = self.intellect // 2
            regen_effect = RegenerationEffect("Обновление", 3, heal_amount, self)
            target.effects.append(regen_effect)
            result = f"{self.name} накладывает Renew на {target.name} (+{heal_amount} HP/ход)"

        self.log(f"Использован навык {skill_name}")
        return result
