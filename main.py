import tkinter as tk
from tkinter import messagebox, simpledialog, ttk, filedialog
import os
from backend import SecurityManager, DatabaseManager, PasswordGenerator

class VaultApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Coffre-fort Sécurisé")
        self.root.geometry("850x550") # Un peu plus large pour le nouveau bouton

        self.db = DatabaseManager()
        self.security = SecurityManager()
        self.credentials_cache = [] 

        self.authenticate()

    def authenticate(self):
        salt_file = "salt.key"
        stored_salt = None
        
        if os.path.exists(salt_file):
            with open(salt_file, "rb") as f:
                stored_salt = f.read()

        prompt_text = "Créer un mot de passe maître" if not stored_salt else "Entrez votre mot de passe maître"
        master_pwd = simpledialog.askstring("Login", prompt_text, show='*')
        
        if master_pwd:
            try:
                new_salt = self.security.generate_key(master_pwd, stored_salt)
                if not stored_salt:
                    with open(salt_file, "wb") as f:
                        f.write(new_salt)
                self.build_ui()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur critique : {e}")
                self.root.destroy()
        else:
            self.root.destroy()

    def build_ui(self):
        # --- Zone de Recherche ---
        search_frame = tk.Frame(self.root, pady=10, padx=10, bg="#f0f0f0")
        search_frame.pack(fill=tk.X)
        
        tk.Label(search_frame, text="🔍 Rechercher :", bg="#f0f0f0").pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.search_entry.bind("<KeyRelease>", self.filter_list)


        # --- Tableau Principal ---
        main_frame = tk.Frame(self.root, padx=10, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "site", "username")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings")
        
        self.tree.heading("site", text="Site Web / Service")
        self.tree.heading("username", text="Nom d'utilisateur")
        
        self.tree.column("id", width=0, stretch=tk.NO) 
        self.tree.heading("id", text="ID") 
        self.tree["displaycolumns"] = ("site", "username")

        self.tree.pack(fill=tk.BOTH, expand=True, pady=5)
        self.tree.bind('<<TreeviewSelect>>', self.show_details)

        # --- Boutons ---
        btn_frame = tk.Frame(self.root, padx=10, pady=10)
        btn_frame.pack(fill=tk.X)

        # Gauche
        tk.Button(btn_frame, text="Ajouter (+)", command=self.open_add_window, bg="#dddddd").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Modifier (✎)", command=self.edit_password, bg="#ffcc00").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Supprimer (-)", command=self.delete_password, fg="red").pack(side=tk.LEFT, padx=5)
        
        # Droite
        tk.Button(btn_frame, text="Générateur MDP", command=self.generate_password_popup).pack(side=tk.RIGHT, padx=5)
        # NOUVEAU BOUTON EXPORT
        tk.Button(btn_frame, text="Export (💾)", command=self.export_database, bg="#add8e6").pack(side=tk.RIGHT, padx=5)

        self.refresh_list()

    def refresh_list(self):
        self.credentials_cache = self.db.get_all_entries()
        self.filter_list()

    def filter_list(self, event=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search_term = self.search_var.get().lower()

        for entry in self.credentials_cache:
            site = entry[1].lower()
            user = entry[2].lower()

            if search_term in site or search_term in user:
                self.tree.insert("", tk.END, values=(entry[0], entry[1], entry[2]))

    def get_selected_data(self):
        selected_item = self.tree.selection()
        if not selected_item: return None
        tree_values = self.tree.item(selected_item[0], 'values')
        selected_id = int(tree_values[0]) 
        for entry in self.credentials_cache:
            if entry[0] == selected_id:
                return entry
        return None

    def open_add_window(self):
        top = tk.Toplevel(self.root)
        top.title("Ajouter")
        top.geometry("300x350")

        tk.Label(top, text="Site Web:").pack(pady=5)
        entry_site = tk.Entry(top); entry_site.pack(pady=5)

        tk.Label(top, text="Nom d'utilisateur:").pack(pady=5)
        entry_user = tk.Entry(top); entry_user.pack(pady=5)

        tk.Label(top, text="Mot de passe:").pack(pady=5)
        entry_pwd = tk.Entry(top); entry_pwd.pack(pady=5)
        
        def fill_random_pwd():
            entry_pwd.delete(0, tk.END)
            entry_pwd.insert(0, PasswordGenerator.generate())
        tk.Button(top, text="🎲 Aléatoire", command=fill_random_pwd, font=("Arial", 8)).pack()

        tk.Label(top, text="Notes:").pack(pady=5)
        entry_notes = tk.Entry(top); entry_notes.pack(pady=5)

        def save_action():
            if entry_site.get() and entry_user.get() and entry_pwd.get():
                encrypted_pwd = self.security.encrypt_password(entry_pwd.get())
                self.db.add_entry(entry_site.get(), entry_user.get(), encrypted_pwd, entry_notes.get())
                top.destroy()
                self.refresh_list()
            else:
                messagebox.showwarning("Erreur", "Remplissez Site, User et MDP")

        tk.Button(top, text="Sauvegarder", command=save_action, bg="#4CAF50", fg="white").pack(pady=20, fill=tk.X, padx=20)

    def edit_password(self):
        entry_data = self.get_selected_data()
        if not entry_data:
            messagebox.showwarning("Attention", "Veuillez sélectionner une ligne.")
            return

        entry_id, old_site, old_user, old_pwd_blob, old_notes = entry_data
        try:
            old_pwd = self.security.decrypt_password(old_pwd_blob)
        except:
            old_pwd = "" 

        top = tk.Toplevel(self.root)
        top.title(f"Modifier : {old_site}")
        top.geometry("300x350")

        tk.Label(top, text="Site Web:").pack(pady=5)
        e_site = tk.Entry(top); e_site.insert(0, old_site); e_site.pack()

        tk.Label(top, text="Nom d'utilisateur:").pack(pady=5)
        e_user = tk.Entry(top); e_user.insert(0, old_user); e_user.pack()

        tk.Label(top, text="Mot de passe:").pack(pady=5)
        e_pwd = tk.Entry(top); e_pwd.insert(0, old_pwd); e_pwd.pack()
        
        def gen_pwd():
            e_pwd.delete(0, tk.END); e_pwd.insert(0, PasswordGenerator.generate())
        tk.Button(top, text="🎲", command=gen_pwd).pack()

        tk.Label(top, text="Notes:").pack(pady=5)
        e_notes = tk.Entry(top); e_notes.insert(0, old_notes); e_notes.pack()

        def update_action():
            if e_site.get() and e_user.get() and e_pwd.get():
                enc = self.security.encrypt_password(e_pwd.get())
                self.db.update_entry(entry_id, e_site.get(), e_user.get(), enc, e_notes.get())
                top.destroy()
                self.refresh_list()
                messagebox.showinfo("Succès", "Mis à jour !")

        tk.Button(top, text="Mettre à jour", command=update_action, bg="#ffcc00").pack(pady=20, fill=tk.X, padx=20)

    def show_details(self, event):
        if not self.tree.selection(): return
        entry_data = self.get_selected_data()
        if entry_data:
            try:
                decrypted = self.security.decrypt_password(entry_data[3])
                msg = f"Site: {entry_data[1]}\nUser: {entry_data[2]}\n\nMot de passe: {decrypted}\n\nNotes: {entry_data[4]}"
                self.root.clipboard_clear()
                self.root.clipboard_append(decrypted)
                messagebox.showinfo("Détails (Copié !)", msg)
            except:
                messagebox.showerror("Erreur", "Décryptage impossible.")

    def delete_password(self):
        entry_data = self.get_selected_data()
        if not entry_data: return
        if messagebox.askyesno("Confirmer", "Supprimer cette entrée ?"):
            self.db.delete_entry(entry_data[0]) 
            self.refresh_list()

    def generate_password_popup(self):
        pwd = PasswordGenerator.generate()
        self.root.clipboard_clear()
        self.root.clipboard_append(pwd)
        messagebox.showinfo("Générateur", f"Copié :\n{pwd}")

    # --- NOUVELLE FONCTION D'EXPORTATION ---
    def export_database(self):
        # 1. Demander où sauvegarder
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Fichier Texte Chiffré", "*.txt")],
            title="Sauvegarder le coffre-fort"
        )
        if not filename: return # Si l'utilisateur annule

        # 2. Construire le contenu texte
        all_data_text = "--- BACKUP COFFRE-FORT ---\n"
        entries = self.db.get_all_entries()
        
        for entry in entries:
            # On décrypte chaque mot de passe pour le mettre dans le fichier
            # (Le fichier final sera lui-même re-crypté)
            try:
                decrypted_pwd = self.security.decrypt_password(entry[3])
            except:
                decrypted_pwd = "[ERREUR DECRYPTAGE]"
            
            # Format : Site | User | Pass | Notes
            line = f"Site: {entry[1]} | User: {entry[2]} | Pass: {decrypted_pwd} | Notes: {entry[4]}\n"
            all_data_text += line

        # 3. Chiffrer TOUT le fichier avec la même clé que d'habitude
        try:
            encrypted_file_content = self.security.encrypt_password(all_data_text)
            
            # 4. Écrire le fichier (en mode binaire 'wb' car c'est chiffré)
            with open(filename, 'wb') as f:
                f.write(encrypted_file_content)
            
            messagebox.showinfo("Succès", f"Sauvegarde chiffrée créée :\n{filename}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec de l'exportation : {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = VaultApp(root)
    root.mainloop()