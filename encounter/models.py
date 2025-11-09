from django.db import models


class Creature(models.Model):
    """Database of creatures in Ironhedge"""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    race = models.CharField(max_length=20)

    # Core stats
    number_encountered = models.CharField(max_length=20, help_text="Dice or count of how many encountered (e.g., 2D6)")
    attack_level = models.CharField(max_length=10, help_text="Attack level or class code (e.g., F2, T3)")
    life_points = models.IntegerField()
    attack_factor = models.CharField(max_length=50, help_text="Weapon or attack factor (e.g., Sw, Sp/Kn, Bite D6)")
    defense_factor = models.CharField(max_length=50, help_text="Shield or defense type (e.g., Sh, Mn, Mj)")
    armor_type = models.CharField(max_length=10, null=True, blank=True, help_text="Armor type (LA=Leather, PA=Plate, etc.)")
    number_of_attacks = models.IntegerField()
    kill_points = models.IntegerField()
    speed_mph = models.IntegerField(help_text="Movement speed in miles per hour")
    image_url = models.URLField(blank=True, null=True)

    # Economy / loot
    money = models.CharField(max_length=20, null=True, blank=True, help_text="Money value or dice formula")
    special_item_chance = models.CharField(max_length=20, null=True, blank=True)
    jewels_chance = models.CharField(max_length=20, null=True, blank=True)

    # Attributes
    strength = models.CharField(max_length=10, null=True, blank=True)
    intelligence = models.CharField(max_length=10, null=True, blank=True)
    dexterity = models.CharField(max_length=10, null=True, blank=True)

    class Meta:
        verbose_name = "Creature"
        verbose_name_plural = "Creatures"
        ordering = ["race", "name"]

    def __str__(self):
        return f"{self.name} ({self.race})"
