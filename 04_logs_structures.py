"""Démo 4 — Logs structurés : un message lisible ET des champs JSON, d'une seule t-string.

Lancer :  python3.14 04_logs_structures.py
"""
import json
import logging
from string.templatelib import Template, Interpolation, convert


class MessageStructure:
    """Rendu paresseux : rien n'est formaté si le niveau de log est désactivé."""

    def __init__(self, template: Template):
        self.template = template

    @property
    def champs(self) -> dict:
        # le nom de l'expression sert de clé : {montant} -> "montant"
        return {i.expression: i.value for i in self.template.interpolations}

    def __str__(self) -> str:
        texte = "".join(
            p if isinstance(p, str)
            else format(convert(p.value, p.conversion), p.format_spec)
            for p in self.template
        )
        return f"{texte}  >>> {json.dumps(self.champs, ensure_ascii=False)}"


logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("paiement")

marchand = "Boutique Sandaga"
montant = 25_000
operateur = "Wave"
statut = "SUCCES"

log.info(MessageStructure(
    t"Paiement {montant:,} FCFA via {operateur} chez {marchand} : {statut}"
))

# Niveau DEBUG désactivé : __str__ n'est jamais appelé, donc zéro coût de formatage
class Couteux:
    def __format__(self, spec):
        print("   (formatage coûteux exécuté !)")
        return "gros objet"

gros = Couteux()
log.debug(MessageStructure(t"Détail : {gros}"))
print("DEBUG ignoré -> aucun formatage coûteux n'a eu lieu")
