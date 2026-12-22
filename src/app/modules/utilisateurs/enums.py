from enum import Enum

class RoleUtilisateur(str, Enum):
    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT = "CLIENT"