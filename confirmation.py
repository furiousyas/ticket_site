from tkinter import *
from tkinter import ttk
from styles import *
import qrcode
from html import escape
import smtplib
from email.message import EmailMessage
from email.utils import formataddr
import random

VERT = "#22a559"
STATUT = ["Eleve", "Intervenant"]
CURSUS = ["Ingénieur", "Bachelor"]
NIVEAU_ING = ["Aéro 1", "Aéro 2", "Aéro 3", "Aéro 4", "Aéro 5"]
NIVEAU_BACH = ["Bachelor 1", "Bachelor 2", "Bachelor 3"]
INTERVENANT = ["Professeur", "Administration", "Personnel d'entretien"]
AGE = [i for i in range(15, 121)]


def pointilles(cadre, ligne, taille=8):
    texte(cadre, "-" * 80, taille, "", GRIS_TEXTE).grid(
        row=ligne, column=0, columnspan=2, pady=4)

def nettoyer(texte):
    # remplace tout caractère interdit dans un nom de fichier (/ : ' etc.) par un tiret
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in str(texte))

def chemin_ticket(nom, prenom, film, date, heure, places):
    return TICKETS / f"ticket_{nettoyer(nom)}_{nettoyer(prenom)}_{nettoyer(film)}_{nettoyer(date)}_{nettoyer(heure)}_{nettoyer(','.join(places))}.png"

def generer_qr(nom, prenom, mail, film, date, heure, places):
    # même ordre que celui attendu par check_qr.py : nom;prenom;film;date;heure;places
    contenu = ";".join([nom, prenom, film, date, heure, ",".join(places)])
    image = qrcode.make(contenu)
    TICKETS.mkdir(parents=True, exist_ok=True)
    image.save(str(chemin_ticket(nom, prenom, film, date, heure, places)))
    return image

def ajouter_places_indisponibles(places, fichier):
    with open(fichier, "a", encoding="utf-8") as f:
        for place in places:
            f.write(f"{place}\n")

def ajouter_client(nom, prenom, mail, age, type_personne, cursus, niveau, places, total, film, date, heure, nb_popcorn=0, nb_soda=0):
    with open(DATA / "clients.csv", "a", encoding="utf-8") as f:
        f.write(f"{nom};{prenom};{mail};{age};{type_personne};{cursus};{niveau};{','.join(places)};{total};{film};{date};{heure};{nb_popcorn};{nb_soda}\n")

adresse_auto = [""]
def preremplissage(nom, prenom, entree):
    if entree.get() == "" or entree.get() == adresse_auto[0]:
        adresse_auto[0] = f"{prenom.lower()}.{nom.lower()}@ipsa.fr"
        entree.delete(0, END)
        entree.insert(0, adresse_auto[0])


CODES = ["seance", "reduction", "boisson", "popcorn", "perdu"]
PROBA = [0.1, 10.9, 20, 20, 49]
URL_SITE = "https://ton-site.netlify.app"

def lien_ticket():
    code = random.choices(CODES, PROBA)[0]
    return f"{URL_SITE}/index.html?gain={code}"


def remplir_billet(film, commande, fin, date, heure, salle, place, total, lien):
    with open("C:\\Users\\yasmi\\Desktop\\coding\\gpp\\synops'ips\\assets\\billet.html", encoding="utf-8") as f:
        page = f.read()
    valeurs = {
        "film": film,
        "commande": commande,
        "date": date,
        "heure": heure,
        "salle": salle,
        "place": place,
        "qrcode": "cid:qrcode",
        "total": total,
        "heure_fin": fin,
        "lien_ticket": lien
    }



def envoyer(contenu, sujet, destinataire, fichier, html):
    try:
        message = EmailMessage()
        message.set_content(contenu)
        message['Subject'] = sujet
        message['From'] = formataddr(("Synops'IPS", "@gmail.com"))
        message['To'] = destinataire

        message.add_alternative(html, subtype="html")
        with open(fichier, "rb") as f:
            message.get_payload()[1].add_related(f.read(), maintype="image", subtype="png", cid="<qrcode>")
        with open(IMAGES / "logo.png", "rb") as f:
            message.get_payload()[1].add_related(f.read(), maintype="image", subtype="png", cid="<logo>")

        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=10)
        server.starttls()
        server.login(

            )
        server.send_message(message)
        server.quit()

    except Exception as erreur:
        return str(erreur)
    return None
    


def libelle_commande(nb_popcorn, nb_soda):
    # ex : "2 pop corns, 1 boisson" ou "Aucun extra"
    elements = []
    if nb_popcorn > 0:
        elements.append(f"{nb_popcorn} pop corn{'s' if nb_popcorn > 1 else ''}")
    if nb_soda > 0:
        elements.append(f"{nb_soda} boisson{'s' if nb_soda > 1 else ''}")
    return ", ".join(elements) or "Aucun extra"


def afficher_information(root, choix_final, total, film, nb_popcorn, nb_soda, fin, retour_call=None, date="", heure="", fichier_indispo=DATA / "indisponible.csv", image_fond=None):
    root.title("Synops'IPS - Finalisation de la commande")
    cadre = creer_fiche(root, 25, 20)

    entete(cadre, texte_gauche=film, texte_droite=f"{date} - {heure}" if date else "Date, heure")

    texte(cadre, "FINALISATION DE LA COMMANDE", 20).grid(row=1, column=0, columnspan=2, pady=(20, 5))
    pointilles(cadre,2)

    etiquette(cadre, "NOM").grid(row=3, column=0, columnspan=2, sticky="w")
    cadre_nom, e_nom = champ(cadre, largeur=35)
    cadre_nom.grid(row=4, column=0, sticky="ew", pady=(3, 8), padx=(0, 4))

    etiquette(cadre, "PRENOM").grid(row=3, column=1, columnspan=2, sticky="w")
    cadre_prenom, e_prenom = champ(cadre, largeur=35)
    cadre_prenom.grid(row=4, column=1, sticky="ew", pady=(3, 8), padx=(4, 0))

    etiquette(cadre, "AGE").grid(row=5, column=0, columnspan=2, sticky="w")
    cb_age = ttk.Combobox(cadre, values=AGE, font=police(10, font="Arial"), width=12, state="readonly")
    cb_age.grid(row=6, column=0, columnspan=2, sticky="ew", padx=(0, 5), pady=(3, 8), ipady=5)

    etiquette(cadre, "STATUT").grid(row=7, column=0, columnspan=2, sticky="w")
    cb_statut = ttk.Combobox(cadre, values=STATUT, font=police(9, font="Arial"), width=12, state="readonly")
    cb_statut.grid(row=8, column=0, columnspan=2, sticky="ew", padx=(0, 5), pady=(3, 8), ipady=5)
    cb_statut.set("Choisi d'abord ton statut au sein de l'établissement")

    etiquette(cadre, "FILIERE").grid(row=9, column=0, sticky="w")
    cb_cursus = ttk.Combobox(cadre, values=None, font=police(10, font="Arial"), width=12, state="readonly")
    cb_cursus.grid(row=10, column=0, sticky="ew", padx=(0, 5), pady=(3, 8), ipady=5)

    cb_niveau = ttk.Combobox(cadre, values=[], font=police(10, font="Arial"), width=12, state="readonly")
    cb_niveau.grid(row=10, column=1, sticky="ew", padx = (5, 0),pady=(3, 8), ipady=5)
    cb_niveau.configure(state="disabled")

    def maj_statut(event=None):
        if cb_statut.get() == "Eleve":
            cb_cursus.config(values=CURSUS)
            cb_cursus.set("Choisi ici ton cursus")
            cb_niveau.set("← Choisi d'abord ton cursus")
        elif cb_statut.get() == "Intervenant":
            cb_cursus.config(values=INTERVENANT)
            cb_cursus.set("Professeur")
            cb_niveau.configure(state="disabled")
            cb_niveau.set("")

    def maj_niveau(event=None):
        cb_niveau.configure(state="readonly")
        if cb_cursus.get() == "Ingénieur":
            cb_niveau.config(values=NIVEAU_ING)
            cb_niveau.set("Aéro 1")
        elif cb_cursus.get() == "Bachelor":
            cb_niveau.config(values=NIVEAU_BACH)
            cb_niveau.set("Bachelor 1")

    cb_statut.bind("<<ComboboxSelected>>", maj_statut)
    cb_cursus.bind("<<ComboboxSelected>>", maj_niveau)
    
    

    etiquette(cadre, "ADRESSE MAIL").grid(row=12, column=0, columnspan=2, sticky="w")
    cadre_mail, e_mail = champ(cadre)
    cadre_mail.grid(row=13, column=0, columnspan=2, sticky="ew", pady=(3, 8))
    e_mail.bind("<FocusIn>", lambda event: preremplissage(e_nom.get(), e_prenom.get(), e_mail))

    etiquette(cadre, "PLACES SELECTIONNEES").grid(row=14, column=0, sticky="w")
    cadre_places, e_place = champ_texte(cadre, choix_final, largeur=12)
    e_place.configure(font=police(10, font="Arial"))
    cadre_places.grid(row=15, column=0, columnspan=2, sticky="ew", pady=(3, 8))

    etiquette(cadre, "TOTAL A REGLER").grid(row=16, column=0, sticky="w")
    cadre_total, e_total = champ_texte(cadre, total, largeur=12)
    e_total.configure(font=police(10, font="Arial"))
    cadre_total.grid(row=17, column=0, columnspan=2, sticky="ew", pady=(3, 8))

    pointilles(cadre, 18)

    message = texte(cadre, "", 10, couleur=ROUGE)
    message.grid(row=19, column=0, columnspan=2, pady=(0, 5))

    def valider():
        nom = e_nom.get().strip()
        prenom = e_prenom.get().strip()
        mail = e_mail.get().strip()
        age = cb_age.get().strip()
        aregler = total

        if nom == "" or prenom == "":
            message.config(text="Le nom ou le prénom est vide.", fg=ROUGE)
            jouer_son("winerror.wav")
            return
        elif ";" in nom + prenom + mail:
            message.config(text="Le caractère ';' est interdit.", fg=ROUGE)
            jouer_son("winerror.wav")
            return
        elif "@" not in mail or "." not in mail.split("@")[-1]:
            message.config(text="Adresse mail invalide.", fg=ROUGE)
            jouer_son("winerror.wav")
            return
        elif cb_statut.get() not in STATUT:
            message.config(text="Statut invalide.", fg=ROUGE)
            jouer_son("winerror.wav")
            return
        elif cb_cursus.get() not in CURSUS + INTERVENANT:
            message.config(text="Cursus invalide.", fg=ROUGE)
            jouer_son("winerror.wav")
            return
        elif cb_statut.get() == "Eleve" and cb_niveau.get() not in NIVEAU_ING + NIVEAU_BACH:
            message.config(text="Niveau invalide.", fg=ROUGE)
            jouer_son("winerror.wav")
            return

        generer_qr(nom, prenom, mail, film, date, heure, choix_final)


        commande = libelle_commande(nb_popcorn, nb_soda)


        texte_mail = (
            f"Bonjour {prenom},\n\n"
            f"Merci pour votre réservation.\n\n"
            f"Vous trouverez ici votre ticket au format QR code.\n\n"
            f"On a hâte de vous retrouver,\n"
            f"L'équipe Synops'IPS"
        )

        page = remplir_billet(film, commande, fin, date, heure, "Ariane - Amphithéatre", ", ".join(choix_final), aregler, lien_ticket())
        erreur = envoyer(texte_mail, "Confirmation de réservation", mail, chemin_ticket(nom, prenom, film, date, heure, choix_final), page)

        if erreur is None:
            message.config(text="Réservation confirmée, mail envoyé.", fg=VERT)
            ajouter_places_indisponibles(choix_final, fichier_indispo)
            ajouter_client(nom, prenom, mail, age, cb_statut.get(), cb_cursus.get(), cb_niveau.get(), choix_final, aregler, film, date, heure, nb_popcorn, nb_soda)
            jouer_son("success.wav")
            root.after(2500, retour_accueil)
        else:
            message.config(text="Mail non envoyé : " + erreur, fg=ROUGE)
            jouer_son("winerror.wav")

    def retour_accueil():
        cadre.destroy()
        if image_fond is not None:
            from accueil import afficher_accueil
            afficher_accueil(root, image_fond)
        else:
            root.destroy()

    def retour():
        cadre.place_forget()
        if retour_call is not None:
            retour_call()

    bouton_gris(cadre, "RETOUR", retour, taille=9).grid(row=20, column=0, sticky="ew", ipady=3, padx=(0, 4))
    bouton_final(cadre, "► CONFIRMER", valider, taille=9).grid(row=20, column=1, sticky="ew", ipady=3, padx=(4, 0))

    montrer_fiche(cadre)