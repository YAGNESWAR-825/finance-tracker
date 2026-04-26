from database_manager import DatabaseManager

class User:
    def __init__(self, user_id, username, password):
        self.id = user_id
        self.username = username
        self.password = password

    @staticmethod
    def signup(db: DatabaseManager, username, password):
        """
        Create a new user account
        Args:
            db: DatabaseManager instance
            username: unique username
            password: user password
        Returns:
            User object
        Raises:
            Exception if username already exists
        """
        # Check if username exists
        row = db.fetchone("SELECT id FROM users WHERE username=?", (username,))
        if row:
            raise Exception("Username already exists")
        
        # Insert new user
        cur = db.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        db.commit()
        user_id = cur.lastrowid
        
        return User(user_id, username, password)

    @staticmethod
    def login(db: DatabaseManager, username, password):
        """
        Login a user
        Args:
            db: DatabaseManager instance
            username: username
            password: user password
        Returns:
            User object
        Raises:
            Exception if credentials are invalid
        """
        row = db.fetchone("SELECT id, username, password FROM users WHERE username=? AND password=?", 
                         (username, password))
        if not row:
            raise Exception("Invalid username or password")
        
        return User(row["id"], row["username"], row["password"])

    @staticmethod
    def change_password(db: DatabaseManager, user_id, old_password, new_password):
        """
        Change user password
        Args:
            db: DatabaseManager instance
            user_id: user ID
            old_password: current password for verification
            new_password: new password
        Returns:
            True if successful
        Raises:
            Exception if old password is incorrect
        """
        # Verify old password
        row = db.fetchone("SELECT id FROM users WHERE id=? AND password=?", (user_id, old_password))
        if not row:
            raise Exception("Current password is incorrect")
        
        # Update password
        db.execute("UPDATE users SET password=? WHERE id=?", (new_password, user_id))
        db.commit()
        
        return True

    @staticmethod
    def get_by_id(db: DatabaseManager, user_id):
        """
        Get user by ID
        Args:
            db: DatabaseManager instance
            user_id: user ID
        Returns:
            User object or None
        """
        row = db.fetchone("SELECT id, username, password FROM users WHERE id=?", (user_id,))
        if row:
            return User(row["id"], row["username"], row["password"])
        return None

    @staticmethod
    def delete_user(db: DatabaseManager, user_id):
        """
        Delete a user account
        Args:
            db: DatabaseManager instance
            user_id: user ID to delete
        """
        # Delete user's expenses
        db.execute("DELETE FROM expenses WHERE user_id=?", (user_id,))
        # Delete user's budgets
        db.execute("DELETE FROM budgets WHERE user_id=?", (user_id,))
        # Delete user
        db.execute("DELETE FROM users WHERE id=?", (user_id,))
        db.commit()

    def __repr__(self):
        return f"User(id={self.id}, username='{self.username}')"

    def __str__(self):
        return f"User: {self.username} (ID: {self.id})"