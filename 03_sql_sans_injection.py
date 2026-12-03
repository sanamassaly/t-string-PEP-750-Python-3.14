"""Démo 3 — SQL sans injection : la t-string devient une requête paramétrée.

Lancer :  python3.14 03_sql_sans_injection.py
"""
import sqlite3
from string.templatelib import Template, Interpolation


def sql(template: Template) -> tuple[str, list]:
    """Transforme une t-string en (requête avec ?, paramètres)."""
    requete, params = [], []
    for partie in template:
        if isinstance(partie, Interpolation):
            requete.append("?")              # la valeur ne touche JAMAIS le SQL
            params.append(partie.value)
        else:
            requete.append(partie)
    return "".join(requete), params


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE comptes (titulaire TEXT, solde INTEGER)")
db.executemany("INSERT INTO comptes VALUES (?, ?)",
               [("Awa", 150_000), ("Lamine", 80_000), ("Cheikh", 320_000)])

saisie = "x' OR '1'='1"          # tentative d'injection classique

print("=== f-string : injection réussie ===")
requete = f"SELECT * FROM comptes WHERE titulaire = '{saisie}'"
print("SQL    :", requete)
print("Lignes :", db.execute(requete).fetchall(), "<- toute la table a fuité !")

print("\n=== t-string : même syntaxe, requête paramétrée ===")
requete, params = sql(t"SELECT * FROM comptes WHERE titulaire = {saisie}")
print("SQL    :", requete)
print("Params :", params)
print("Lignes :", db.execute(requete, params).fetchall(), "<- rien ne fuit")

print("\n=== Usage normal ===")
minimum = 100_000
requete, params = sql(t"SELECT titulaire, solde FROM comptes WHERE solde >= {minimum}")
print("SQL    :", requete, params)
print("Lignes :", db.execute(requete, params).fetchall())

print("\n=== Garde-fou : refuser les str classiques ===")
def executer(requete):
    if not isinstance(requete, Template):
        raise TypeError("executer() n'accepte que des t-strings")
    return db.execute(*sql(requete)).fetchall()

try:
    executer(f"SELECT * FROM comptes WHERE titulaire = '{saisie}'")
except TypeError as e:
    print("f-string refusée :", e)
print("t-string acceptée :", executer(t"SELECT solde FROM comptes WHERE titulaire = {'Awa'}"))
