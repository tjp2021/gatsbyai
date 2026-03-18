"""Enumerations for GatsbyAI."""

from enum import Enum


class MetaphorTheme(str, Enum):
    """The seven metaphor/symbol themes tracked in The Great Gatsby analysis."""

    GREEN_LIGHT = "green_light"
    ECKLEBURG_EYES = "eckleburg_eyes"
    VALLEY_OF_ASHES = "valley_of_ashes"
    EAST_WEST_EGG = "east_west_egg"
    GATSBYS_PARTIES = "gatsbys_parties"
    WEATHER = "weather"
    COLORS = "colors"
