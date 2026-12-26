from enum import Enum as PyEnum
import enum


class Statut(PyEnum):
    CREE = 'cree'
    COLLECTE = 'collecte'
    ENSTOCK = 'enstock'
    ENTRANSIT = 'entransit'
    LIVRE = 'livre'


class Priorite(PyEnum):
    BASSE = 'basse'
    NORMALE = 'normale'
    HAUTE = 'haute'

class UserRole(str, enum.Enum):
    CLIENT = "client"
    LIVREUR = "livreur"
    GESTIONNAIRE = "gestionnaire"