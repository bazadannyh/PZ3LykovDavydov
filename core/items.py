from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .base import Human


class Item(ABC):
    """Абстрактный класс предмета"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    def use(self, user: 'Human', target: 'Human' = None) -> str:
        pass

    def __str__(self):
        return f"{self.name}: {self.description}"


class HealthPotion(Item):
    """Зелье здоровья"""

    def __init__(self):
        super().__init__("Зелье здоровья", "Восстанавливает 50 HP")

    def use(self, user: 'Human', target: 'Human' = None) -> str:
        actual_target = target or user
        heal_amount = 50
        actual_target.heal(heal_amount)
        return f"{user.name} использует {self.name} на {actual_target.name} и восстанавливает {heal_amount} HP"


class ManaPotion(Item):
    """Зелье маны"""

    def __init__(self):
        super().__init__("Зелье маны", "Восстанавливает 30 MP")

    def use(self, user: 'Human', target: 'Human' = None) -> str:
        actual_target = target or user
        restore_amount = 30
        actual_target.mp += restore_amount
        if actual_target.mp > actual_target.max_mp:
            actual_target.mp = actual_target.max_mp
        return f"{user.name} использует {self.name} на {actual_target.name} и восстанавливает {restore_amount} MP"


class AntidotePotion(Item):
    """Антидот"""

    def __init__(self):
        super().__init__("Антидот", "Снимает все негативные эффекты")

    def use(self, user: 'Human', target: 'Human' = None) -> str:
        actual_target = target or user
        # Удаляем все негативные эффекты
        removed_effects = []
        for effect in actual_target.effects[:]:
            if isinstance(effect, (DamageOverTimeEffect, SilenceEffect)):
                actual_target.effects.remove(effect)
                removed_effects.append(effect.name)

        if removed_effects:
            return f"{user.name} использует {self.name} на {actual_target.name} и снимает эффекты: {', '.join(removed_effects)}"
        else:
            return f"{user.name} использует {self.name} на {actual_target.name}, но не находит негативных эффектов"


class Inventory:
    """Инвентарь персонажа"""

    def __init__(self):
        self.items: List[Item] = []

    def add_item(self, item: Item):
        self.items.append(item)

    def remove_item(self, item: Item):
        if item in self.items:
            self.items.remove(item)

    def use_item(self, item_index: int, user: 'Human', target: 'Human' = None) -> str:
        if 0 <= item_index < len(self.items):
            item = self.items[item_index]
            result = item.use(user, target)
            self.remove_item(item)
            return result
        return "Неверный индекс предмета"

    def __str__(self):
        if not self.items:
            return "Инвентарь пуст"
        return "\n".join([f"{i}. {item}" for i, item in enumerate(self.items)])
