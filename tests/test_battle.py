import unittest
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.characters import Warrior, Mage, Healer
from core.boss import Boss
from core.effects import DamageOverTimeEffect
from core.items import HealthPotion


class TestBattleSystem(unittest.TestCase):

    def setUp(self):
        self.warrior = Warrior("Тестовый Воин", 1)
        self.mage = Mage("Тестовый Маг", 1)
        self.healer = Healer("Тестовый Лекарь", 1)
        self.boss = Boss("Тестовый Босс", 5)

    def test_character_creation(self):
        self.assertEqual(self.warrior.name, "Тестовый Воин")
        self.assertTrue(self.warrior.is_alive)
        self.assertGreater(self.warrior.strength, 0)
        self.assertGreater(self.warrior.max_hp, 0)

    def test_basic_attack(self):
        initial_hp = self.boss.hp
        self.warrior.basic_attack(self.boss)
        self.assertLess(self.boss.hp, initial_hp)

    def test_skill_usage(self):
        initial_mp = self.mage.mp
        self.mage.use_skill(self.boss, "fireball")
        self.assertLess(self.mage.mp, initial_mp)

    def test_effect_application(self):
        dot = DamageOverTimeEffect("Тест", 2, 5)
        initial_hp = self.warrior.hp
        dot.apply_effect(self.warrior)
        self.assertEqual(self.warrior.hp, initial_hp - 5)

    def test_item_usage(self):
        potion = HealthPotion()
        initial_hp = self.warrior.hp
        self.warrior.take_damage(30)
        potion.use(self.warrior)
        self.assertGreater(self.warrior.hp, initial_hp - 30)

    def test_boss_strategy_change(self):
        # Тестируем смену стратегии босса
        self.boss.hp = self.boss.max_hp * 0.8  # 80% HP
        self.boss.update_strategy()
        self.assertEqual(self.boss.current_strategy.__class__.__name__, "AggressiveStrategy")

        self.boss.hp = self.boss.max_hp * 0.4  # 40% HP
        self.boss.update_strategy()
        self.assertEqual(self.boss.current_strategy.__class__.__name__, "CunningStrategy")

        self.boss.hp = self.boss.max_hp * 0.2  # 20% HP
        self.boss.update_strategy()
        self.assertEqual(self.boss.current_strategy.__class__.__name__, "DefensiveStrategy")


if __name__ == '__main__':
    unittest.main()