#!/usr/bin/env python3
"""Génère .pages.yml (configuration de l'interface d'édition Pages CMS) à partir des JSON de contenu.
Relancer après tout changement de STRUCTURE des fichiers content/ (pas après un simple changement de texte)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
LAB = {"meta": "Pour Google et le partage du lien (vous pouvez laisser)", "title": "Titre", "desc": "Description",
       "kicker": "Surtitre", "h1": "Titre principal", "lead": "Chapeau", "intro": "Introduction",
       "note": "Note", "fr": "Français", "en": "Anglais", "t": "Titre", "d": "Texte", "k": "Surtitre"}
def label(k):
    if k in LABELS.get(CUR, {}): return LABELS[CUR][k]
    if CUR != "site" and k in HEAD: return HEAD[k]
    if k in LAB: return LAB[k]
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", k).replace("-", " ").replace("_", " ")
    return s[:1].upper() + s[1:]
# Intitulés en français courant, dans l'ordre où le visiteur lit la page.
HEAD = {"kicker": "Petit mot au-dessus du titre", "title": "Grand titre de la page", "subtitle": "Sous-titre",
        "intro": "Texte d'introduction (un cadre = un paragraphe)"}
LABELS = {
  "home": {"heroSig": "Phrase sur la grande photo du haut", "concept": "Texte sous la grande photo (un cadre = un paragraphe)",
    "doorsIntro": "Petit titre au-dessus des trois portes", "museumTitle": "Titre · Un musée dès le seuil", "museumBody": "Texte · Un musée dès le seuil",
    "aptTitle": "Titre · Quatre appartements", "aptBody": "Texte · Quatre appartements", "essaouiraTitle": "Titre · Essaouira",
    "essaouiraBody": "Texte · Essaouira", "inviteTitle": "Phrase au-dessus du lien vers Réserver"},
  "la-villa": {"progTitle": "Titre · La maison, niveau par niveau", "prog": "Texte · La maison, niveau par niveau",
    "immersionTitle": "Titre · Immersion culturelle", "immersion": "Texte · Immersion culturelle"},
  "les-residences": {"apts": "Les quatre appartements", "name": "Nom de l'appartement", "level": "Étage", "desc": "Texte de présentation",
    "link": "Phrase sur la communication entre appartements", "facts": "Surface, lits, salles de bains", "equipment": "Équipement (identique pour les 4 appartements)",
    "onRequest": "Fourni à la demande (identique pour les 4 appartements)", "note": "Note en bas de la page"},
  "l-experience": {"rituals": "Les trois moments de la journée", "k": "Petit mot au-dessus du titre", "t": "Titre", "d": "Texte",
    "servicesTitle": "Titre · Services de la maison", "services": "Liste des services (un cadre = un service)"},
  "spa-hammam": {"note": "Note en bas de la page"},
  "essaouira": {"entries": "Les quatre textes sur Essaouira", "t": "Titre", "d": "Texte", "galleryTitle": "Titre au-dessus des photos", "galleryIntro": "Texte au-dessus des photos"},
  "rachid-haloui": {"factsTitle": "Titre · 1re partie", "facts": "Texte · 1re partie", "villaTitle": "Titre · 2e partie (la Villa)", "villa": "Texte · 2e partie (la Villa)",
    "signTitle": "Titre · 3e partie (le signe)", "sign": "Texte · 3e partie (le signe)"},
  "reserver": {"form": "Mots du formulaire", "name": "Nom", "email": "E-mail", "arrival": "Arrivée", "departure": "Départ", "guests": "Nombre de personnes",
    "apt": "Appartement", "aptAny": "Choix « sans préférence »", "message": "Message", "submit": "Bouton d'envoi", "formPending": "Note au-dessus du formulaire",
    "altTitle": "Titre · Autrement", "alt": "Téléphone et WhatsApp (à modifier avec Abderrahman)"},
  "site": {"name": "Nom de la maison", "category": "Catégorie", "slogan": "Slogan", "baseline": "Phrase d'accroche", "territory": "Les quatre mots", "longSig": "Phrase en bas de chaque page",
    "city": "Quartier et ville", "address": "Adresse affichée", "legalName": "Nom de la société", "email": "E-mail (active le formulaire de réservation, à voir avec Abderrahman)", "phone": "Téléphone affiché (à modifier avec Abderrahman)",
    "phoneHref": "Lien du téléphone (à modifier avec Abderrahman)", "whatsapp": "Lien WhatsApp (à modifier avec Abderrahman)", "instagram": "Lien Instagram"}}
# Listes à nombre fixe : on modifie les blocs, on n'en ajoute ni n'en retire.
FIXED = {"apts", "rituals", "entries"}
REQUIRED = {"name", "city", "phone", "phoneHref"}  # indispensables à la construction des pages
# Champs que le site n'affiche pas : masqués, leur valeur est conservée.
HIDDEN = {"baseline", "territory", "legalName", "instagram"}
CUR = None  # page en cours de génération
def is_lang(v): return isinstance(v, dict) and set(v) == {"fr", "en"}
def field(k, v):
    if k == "meta":
        f = {"name": k, "label": label(k), "type": "object", "fields": [field(kk, vv) for kk, vv in v.items()]}
        f["fields"][0]["label"], f["fields"][1]["label"] = "Titre affiché dans Google", "Description affichée dans Google"
        f["required"] = True
        for x in f["fields"]:
            x["required"] = True
            for y in x["fields"]: y["required"] = True  # un texte vide arrêterait la publication
        return f
    f = {"name": k, "label": label(k)}
    if CUR == "site" and k in HIDDEN: f["hidden"] = True
    if CUR == "site" and k in REQUIRED: f["required"] = True
    if is_lang(v):
        a, b = v["fr"], v["en"]
        if isinstance(a, list):
            f.update(type="object", fields=[{"name": "fr", "label": "Français", "type": "text", "list": True},
                                            {"name": "en", "label": "Anglais", "type": "text", "list": True}])
        else:
            long_ = max(len(str(a)), len(str(b))) > 90
            t = "text" if long_ else "string"
            f.update(type="object", fields=[{"name": "fr", "label": "Français", "type": t},
                                            {"name": "en", "label": "Anglais", "type": t}])
    elif isinstance(v, dict):
        f.update(type="object", fields=[field(kk, vv) for kk, vv in v.items()])
    elif isinstance(v, list):
        if v and isinstance(v[0], dict):
            keys = {}
            for it in v:
                for kk, vv in it.items(): keys.setdefault(kk, vv)
            lst = {"min": len(v), "max": len(v)} if k in FIXED else True
            f.update(type="object", list=lst, fields=[field(kk, vv) for kk, vv in keys.items()])
        else:
            f.update(type="text" if any(len(str(x)) > 90 for x in v) else "string", list=True)
    elif isinstance(v, bool): f["type"] = "boolean"
    elif isinstance(v, (int, float)): f["type"] = "number"
    else: f["type"] = "text" if len(str(v)) > 90 else "string"
    return f
PAGES = [("home", "Accueil"), ("la-villa", "La Villa"), ("les-residences", "Les Résidences"),
         ("la-collection", "Les Collections"), ("l-experience", "L'Expérience"),
         ("spa-hammam", "Hammam & Bien-être"), ("rooftop", "Rooftop"), ("essaouira", "Essaouira"),
         ("rachid-haloui", "Rachid Haloui"), ("reserver", "Réserver")]
content = []
for slug, lab in PAGES:
    d = json.loads((R / f"content/pages/{slug}.json").read_text())
    CUR = slug
    # Ordre de lecture de la page ; le référencement Google en dernier.
    rank = list(HEAD) + list(LABELS.get(slug, {}))
    keys = sorted((k for k in d if k != "meta"), key=lambda k: rank.index(k) if k in rank else 999) + ["meta"]
    content.append({"name": f"page-{slug}", "label": f"Page · {lab}", "type": "file",
                    "path": f"content/pages/{slug}.json", "format": "json", "operations": {"create": False, "delete": False},
                    "fields": [field(k, d[k]) for k in keys]})
s = json.loads((R / "content/site.json").read_text())
CUR = "site"
content.append({"name": "site", "label": "Coordonnées & slogan", "type": "file", "path": "content/site.json",
                "format": "json", "operations": {"create": False, "delete": False}, "fields": [field("site", s["site"])]})
N = len(json.loads((R / "src/media.json").read_text())["images"])
content.append({"name": "photos", "label": "Photos du site", "type": "file", "path": "src/media.json", "format": "json",
  "operations": {"create": False, "delete": False},
  "fields": [
    {"name": "sourceDir", "label": "Dossier (ne pas modifier)", "type": "string", "hidden": True},
    {"name": "credit", "label": "Crédit photo", "type": "string", "hidden": True},
    {"name": "images", "label": "Photos", "type": "object", "list": {"min": N, "max": N, "collapsible": {"collapsed": True, "summary": "{index}. {altFR}"}}, "fields": [
        {"name": "id", "label": "Identifiant (ne pas modifier)", "type": "string", "required": True, "readonly": True},
        {"name": "emplacement", "label": "Pages où la photo apparaît", "type": "string", "readonly": True},
        {"name": "file", "label": "Photo", "type": "image", "required": True},
        {"name": "altFR", "label": "Légende (français)", "type": "string", "required": True},
        {"name": "altEN", "label": "Légende (anglais)", "type": "string", "required": True},
        {"name": "panorama", "label": "Panorama", "type": "boolean", "hidden": True},
        {"name": "lowres", "label": "Basse définition", "type": "boolean", "hidden": True},
        {"name": "provisional", "label": "Provisoire", "type": "boolean", "hidden": True}]}]})
cfg = {"media": {"input": "photos", "output": "photos", "extensions": ["jpg", "jpeg", "png", "webp", "heic", "heif"]}, "content": content}
# Pages CMS retire du JSON les cases vidées : sans ce contrôle, régénérer ferait disparaître ces cases de l'interface.
def noms(fs, pre=""):
    return {n for x in fs for n in {pre + x["name"]} | noms(x.get("fields", []), pre + x["name"] + ".")}
def tous(c): return {n for e in c["content"] for n in noms(e.get("fields", []), e["name"] + ".")}
ancien = R / ".pages.yml"
perdus = tous(json.loads(ancien.read_text())) - tous(cfg) if ancien.exists() else set()
if perdus: raise SystemExit("Arrêt : ces cases disparaîtraient de l'interface : " + ", ".join(sorted(perdus)))
(R / ".pages.yml").write_text(json.dumps(cfg, ensure_ascii=False, indent=2))  # JSON est du YAML valide
print("ok", len(content), "entrées")
