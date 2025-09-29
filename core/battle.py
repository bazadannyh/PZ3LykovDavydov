import random
import json
from typing import List, Dict, Any
from contextlib import contextmanager

from .base import Character, Human
from .boss import Boss
from .items import Inventory, HealthPotion, ManaPotion, AntidotePotion


class TurnOrder:
    """Итератор для определения порядка ходов"""

    def __init__(self, characters: List[Character]):
        self.characters = [c for c in characters if c.is_alive]
        # Сортируем по ловкости (в порядке убывания)
        self.characters.sort(key=lambda x: x.agility, reverse=True)
        self.current_index = 0

    def __iter__(self):
        return self

    def __next__(self) -> Character:
        if not self.characters:
            raise StopIteration

        # Пропускаем мертвых персонажей
        while (self.current_index < len(self.characters) and
               not self.characters[self.current_index].is_alive):
            self.current_index += 1

        if self.current_index >= len(self.characters):
            self.current_index = 0
            raise StopIteration

        character = self.characters[self.current_index]
        self.current_index += 1
        return character

    def reset(self):
        self.current_index = 0
        # Обновляем список живых персонажей
        self.characters = [c for c in self.characters if c.is_alive]
        self.characters.sort(key=lambda x: x.agility, reverse=True)


class BattleLogger:
    """Контекстный менеджер для логирования боя"""

    def __init__(self, filename: str = "battle_log.txt"):
        self.filename = filename
        self.log_entries = []

    def __enter__(self):
        self.log_entries.append("=== НАЧАЛО БОЯ ===")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.log_entries.append("=== КОНЕЦ БОЯ ===")
        with open(self.filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.log_entries))

    def log(self, message: str):
        self.log_entries.append(message)
        print(message)


class Battle:
    """Основной класс боя"""

    current_battle = None

    def __init__(self, party: List[Character], boss: Boss, seed: int = None):
        self.party = party
        self.boss = boss
        self.round = 0
        self.is_active = True

        # Инициализация инвентаря для каждого персонажа
        for character in self.party:
            character.inventory = Inventory()
            # Даем каждому по несколько предметов
            character.inventory.add_item(HealthPotion())
            character.inventory.add_item(ManaPotion())
            character.inventory.add_item(AntidotePotion())

        # Установка seed для повторяемости
        if seed is not None:
            random.seed(seed)

        Battle.current_battle = self

    def apply_effects(self, character: Human) -> List[str]:
        """Применяет эффекты к персонажу и возвращает сообщения"""
        messages = []
        effects_to_remove = []

        for effect in character.effects:
            message = effect.apply_effect(character)
            messages.append(message)

            if effect.tick():
                effects_to_remove.append(effect)

        # Удаляем завершившиеся эффекты
        for effect in effects_to_remove:
            character.effects.remove(effect)
            messages.append(f"Эффект {effect.name} закончился")

        return messages

    def party_turn(self, character: Character) -> str:
        """Ход персонажа пати"""
        print(f"\n--- Ход {character.name} ---")
        print(f"HP: {character.hp}/{character.max_hp}, MP: {character.mp}/{character.max_mp}")

        # Применяем эффекты
        effect_messages = self.apply_effects(character)
        for msg in effect_messages:
            print(msg)

        if not character.is_alive:
            return f"{character.name} мёртв и не может действовать"

        # Обновляем кулдауны
        character.update_cooldowns()

        # Выбор действия
        while True:
            print("\nВыберите действие:")
            print("1. Базовая атака")
            print("2. Использовать навык")
            print("3. Использовать предмет")
            print("4. Пропустить ход")

            try:
                choice = int(input("Ваш выбор: "))
            except ValueError:
                print("Неверный ввод!")
                continue

            if choice == 1:
                target = self.choose_target("Выберите цель для атаки:")
                return character.basic_attack(target)

            elif choice == 2:
                return self.use_skill_menu(character)

            elif choice == 3:
                return self.use_item_menu(character)

            elif choice == 4:
                return f"{character.name} пропускает ход"

            else:
                print("Неверный выбор!")

    def use_skill_menu(self, character: Character) -> str:
        """Меню использования навыков"""
        print("\nДоступные навыки:")
        skills = list(character.skills.keys())
        for i, skill_name in enumerate(skills, 1):
            skill = character.skills[skill_name]
            cooldown = character.skills_cooldown.get(skill_name, 0)
            status = "✓" if character.can_use_skill(skill_name) else f"⏳ ({cooldown})"
            print(f"{i}. {skill_name} (MP: {skill['mp_cost']}) [{status}]")

        try:
            skill_choice = int(input("Выберите навык: ")) - 1
            if 0 <= skill_choice < len(skills):
                skill_name = skills[skill_choice]
                if character.can_use_skill(skill_name):
                    target = self.choose_target("Выберите цель:")
                    return character.use_skill(target, skill_name)
                else:
                    return f"Навык {skill_name} на перезарядке!"
            else:
                return "Неверный выбор навыка!"
        except ValueError:
            return "Неверный ввод!"

    def use_item_menu(self, character: Character) -> str:
        """Меню использования предметов"""
        if not character.inventory.items:
            return "Инвентарь пуст!"

        print("\nИнвентарь:")
        print(character.inventory)

        try:
            item_choice = int(input("Выберите предмет: "))
            if character.__class__.__name__ == "Healer":
                # Лекарь может лечить других
                target_choice = input("Использовать на себя? (y/n): ").lower()
                if target_choice == 'n':
                    target = self.choose_target("Выберите цель:")
                    return character.inventory.use_item(item_choice, character, target)

            return character.inventory.use_item(item_choice, character)
        except (ValueError, IndexError):
            return "Неверный выбор предмета!"

    def choose_target(self, prompt: str) -> Human:
        """Выбор цели для атаки/лечения"""
        print(f"\n{prompt}")
        targets = [self.boss] + self.party
        alive_targets = [t for t in targets if t.is_alive]

        for i, target in enumerate(alive_targets, 1):
            print(f"{i}. {target.name} (HP: {target.hp}/{target.max_hp})")

        while True:
            try:
                choice = int(input("Выберите цель: ")) - 1
                if 0 <= choice < len(alive_targets):
                    return alive_targets[choice]
                print("Неверный выбор!")
            except ValueError:
                print("Неверный ввод!")

    def boss_turn(self) -> str:
        """Ход босса"""
        print(f"\n--- Ход {self.boss.name} ---")
        print(f"HP: {self.boss.hp}/{self.boss.max_hp}")

        # Применяем эффекты к боссу
        effect_messages = self.apply_effects(self.boss)
        for msg in effect_messages:
            print(msg)

        if not self.boss.is_alive:
            return f"{self.boss.name} повержен!"

        # Босс выбирает действие автоматически
        self.boss.update_cooldowns()
        return self.boss.choose_action(self.party)

    def check_victory(self) -> bool:
        """Проверка условий победы/поражения"""
        if not self.boss.is_alive:
            print("\n🎉 ПОБЕДА! Босс повержен!")
            return True

        if all(not char.is_alive for char in self.party):
            print("\n💀 ПОРАЖЕНИЕ! Все персонажи мертвы!")
            return True

        return False

    def start(self):
        """Запуск основного цикла боя"""
        with BattleLogger() as logger:
            logger.log(f"Начало боя: {[char.name for char in self.party]} vs {self.boss.name}")

            while self.is_active:
                self.round += 1
                print(f"\n{'=' * 50}")
                print(f"РАУНД {self.round}")
                print(f"{'=' * 50}")

                # Ходы всех участников
                turn_order = TurnOrder(self.party + [self.boss])

                for character in turn_order:
                    if not self.is_active:
                        break

                    if character.is_alive:
                        if character == self.boss:
                            action_result = self.boss_turn()
                        else:
                            action_result = self.party_turn(character)

                        logger.log(action_result)
                        print(f"\n{action_result}")

                        # Проверяем условия окончания боя после каждого хода
                        if self.check_victory():
                            self.is_active = False
                            break

                # Сбрасываем порядок ходов для следующего раунда
                turn_order.reset()

    def to_dict(self) -> Dict[str, Any]:
        """Сериализация состояния боя в словарь"""
        return {
            "round": self.round,
            "party": [
                {
                    "name": char.name,
                    "class": char.__class__.__name__,
                    "level": char.level,
                    "hp": char.hp,
                    "max_hp": char.max_hp,
                    "mp": char.mp,
                    "max_mp": char.max_mp,
                    "strength": char.strength,
                    "agility": char.agility,
                    "intellect": char.intellect
                }
                for char in self.party
            ],
            "boss": {
                "name": self.boss.name,
                "level": self.boss.level,
                "hp": self.boss.hp,
                "max_hp": self.boss.max_hp,
                "mp": self.boss.mp,
                "max_mp": self.boss.max_mp
            }
        }

    def save_state(self, filename: str = "battle_save.json"):
        """Сохранение состояния боя в JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load_state(cls, filename: str = "battle_save.json"):
        """Загрузка состояния боя из JSON"""
        # Эта функция требует дополнительной реализации для восстановления объектов
        pass
