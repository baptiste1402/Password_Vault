# 🔒 Coffre-fort de Mots de Passe (Password Vault)

Un gestionnaire de mots de passe local et sécurisé, développé en Python. Ce projet utilise une interface graphique (Tkinter) et une base de données SQLite chiffrée pour stocker vos identifiants en toute sécurité.

## 📋 Fonctionnalités

* **Sécurité Renforcée** : Chiffrement AES (via Fernet) des mots de passe. Le mot de passe maître n'est jamais stocké.
* **CRUD Complet** : Ajouter, Lire, Modifier et Supprimer des identifiants.
* **Générateur de Mots de Passe** : Création automatique de mots de passe forts et aléatoires.
* **Recherche** : Filtrage rapide des entrées par nom de site ou nom d'utilisateur.
* **Presse-papier** : Copie automatique du mot de passe déchiffré lors de la consultation.
* **Sauvegarde Sécurisée** : Exportation de la base de données vers un fichier texte chiffré.
* **Base de données locale** : Utilisation de SQLite pour un stockage léger et performant.

## 🛠️ Prérequis

* Python 3.x installé.
* Bibliothèque `cryptography`.

## 🚀 Installation et Lancement

1.  **Cloner ou télécharger le projet** dans un dossier.

2.  **Créer un environnement virtuel** (recommandé) :
    ```bash
    python -m venv venv
    # Windows :
    .\venv\Scripts\activate
    # Mac/Linux :
    source venv/bin/activate
    ```

3.  **Installer les dépendances** :
    ```bash
    pip install cryptography
    ```

4.  **Lancer l'application** :
    ```bash
    python main.py
    ```

## 📖 Guide d'Utilisation

### 1. Premier Lancement
Au premier démarrage, l'application vous demandera de **créer un Mot de Passe Maître**.
> ⚠️ **IMPORTANT :** Retenez-le bien ! Si vous l'oubliez, vos données seront mathématiquement irrécupérables.

### 2. Gestion des Identifiants
* **Ajouter (+)** : Remplissez les champs Site, Utilisateur et Mot de passe. Vous pouvez utiliser le bouton "dés" (🎲) pour générer un code fort.
* **Consulter** : Cliquez simplement sur une ligne du tableau. Le mot de passe sera déchiffré et copié dans votre presse-papier automatiquement.
* **Modifier (✎)** : Sélectionnez une ligne et cliquez sur Modifier pour changer les infos.
* **Rechercher (🔍)** : Tapez quelques lettres dans la barre du haut pour filtrer la liste.

### 3. Exportation
Le bouton **Export (💾)** permet de créer un fichier `.txt` contenant tous vos mots de passe. Ce fichier est lui-même chiffré : il est illisible sans passer par un outil de déchiffrement utilisant votre clé.

### 4. Réinitialisation (En cas d'oubli du mot de passe maître)
Pour recommencer à zéro (attention, cela efface toutes les données !) :
1.  Supprimez le fichier `vault.db`.
2.  Supprimez le fichier `salt.key`.
3.  Relancez l'application.

## 🏗️ Structure du Projet

* `main.py` : Gère l'interface graphique (Tkinter) et les interactions utilisateur.
* `backend.py` : Contient la logique métier (Cryptographie et Base de données).
* `vault.db` : La base de données SQLite (créée automatiquement).
* `salt.key` : Le fichier contenant le "sel" cryptographique pour sécuriser la clé (créé automatiquement).

## 🔐 Détails Techniques (Cryptographie)

Ce projet utilise la bibliothèque **Fernet** (implémentation de AES-128 en mode CBC avec signature HMAC).
* La clé de chiffrement n'est pas stockée en dur.
* Elle est dérivée de votre mot de passe maître à chaque connexion via l'algorithme **PBKDF2HMAC** (SHA256) avec un sel unique.
* Cela protège contre les attaques par dictionnaire (Rainbow Tables).

---
*Projet réalisé dans le cadre d'un stage de développement - 2026*