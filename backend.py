import sqlite3
import base64
import os
import secrets
import string
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# --- Gestion de la Sécurité ---
class SecurityManager:
    def __init__(self):
        self.fernet = None
        self.salt = None

    def generate_key(self, master_password, salt=None):
        """Génère la clé de chiffrement à partir du mot de passe maître."""
        password = master_password.encode()
        
        if salt is None:
            self.salt = os.urandom(16)
        else:
            self.salt = salt

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=480000,
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password))
        self.fernet = Fernet(key)
        return self.salt

    def encrypt_password(self, plain_password):
        if not self.fernet:
            raise ValueError("Clé non initialisée.")
        return self.fernet.encrypt(plain_password.encode())

    def decrypt_password(self, encrypted_password):
        if not self.fernet:
            raise ValueError("Clé non initialisée.")
        return self.fernet.decrypt(encrypted_password).decode()

# --- Gestion de la Base de Données ---
class DatabaseManager:
    def __init__(self, db_name="vault.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site TEXT NOT NULL,
            username TEXT NOT NULL,
            password BLOB NOT NULL,
            notes TEXT
        )
        """
        self.cursor.execute(query)
        self.conn.commit()

    def add_entry(self, site, username, encrypted_password, notes):
        query = "INSERT INTO credentials (site, username, password, notes) VALUES (?, ?, ?, ?)"
        self.cursor.execute(query, (site, username, encrypted_password, notes))
        self.conn.commit()

    def update_entry(self, entry_id, site, username, encrypted_password, notes):
        query = """
        UPDATE credentials 
        SET site=?, username=?, password=?, notes=? 
        WHERE id=?
        """
        self.cursor.execute(query, (site, username, encrypted_password, notes, entry_id))
        self.conn.commit()

    def get_all_entries(self):
        query = "SELECT * FROM credentials"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def delete_entry(self, entry_id):
        query = "DELETE FROM credentials WHERE id = ?"
        self.cursor.execute(query, (entry_id,))
        self.conn.commit()
    
    def close(self):
        self.conn.close()

# --- Générateur de MDP ---
class PasswordGenerator:
    @staticmethod
    def generate(length=16):
        alphabet = string.ascii_letters + string.digits + string.punctuation
        return ''.join(secrets.choice(alphabet) for i in range(length))