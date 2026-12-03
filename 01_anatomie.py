"""Démo 1 — Anatomie d'une t-string (PEP 750, Python 3.14+).

Lancer :  python3.14 01_anatomie.py
"""
from string.templatelib import Template, Interpolation, convert

nom = "Awa"
solde = 1234.5

# --- 1. Une f-string donne un str, une t-string donne un Template -----------
f = f"Bonjour {nom} !"
t = t"Bonjour {nom} !"
print("f-string :", type(f).__name__, "->", repr(f))
print("t-string :", type(t).__name__, "->", repr(t))

# --- 2. Les parties statiques et les valeurs sont séparées ------------------
t = t"Client {nom!r} : solde {solde:,.2f} FCFA"
print("\nstrings        :", t.strings)         # toujours len(values) + 1
print("values         :", t.values)

# --- 3. Chaque interpolation garde tout son contexte ------------------------
print("\nInterpolations :")
for i in t.interpolations:
    print(f"  value={i.value!r:10} expression={i.expression!r:8} "
          f"conversion={i.conversion!r:5} format_spec={i.format_spec!r}")

# --- 4. Itérer : alternance str / Interpolation, dans l'ordre ---------------
print("\nItération :")
for partie in t:
    genre = "statique" if isinstance(partie, str) else "dynamique"
    print(f"  {genre:9} -> {partie!r}")

# --- 5. Pas de __str__ magique : c'est à NOUS de décider du rendu -----------
print("\nstr(t) ne rend PAS le texte :", str(t)[:45], "...")


def rendre(template: Template) -> str:
    """Réimplémente le comportement d'une f-string, en 8 lignes."""
    morceaux = []
    for partie in template:
        match partie:
            case str() as texte:
                morceaux.append(texte)
            case Interpolation(value, _, conversion, format_spec):
                valeur = convert(value, conversion)      # applique !r / !s / !a
                morceaux.append(format(valeur, format_spec))
    return "".join(morceaux)


print("rendre(t)      :", rendre(t))
assert rendre(t) == f"Client {nom!r} : solde {solde:,.2f} FCFA"

# --- 6. L'évaluation est immédiate (comme les f-strings), pas paresseuse ----
compteur = 0
def incremente():
    global compteur
    compteur += 1
    return compteur

t2 = t"appel n°{incremente()}"
print("\nAprès création de t2, compteur =", compteur, "(déjà évalué)")

# --- 7. Concaténation : Template + Template seulement -----------------------
t3 = t"Bonjour " + t"{nom}"
print("Concaténation  :", t3.strings, t3.values)
try:
    t"Bonjour " + "texte brut"
except TypeError as e:
    print("Template + str :", "TypeError ->", e)
