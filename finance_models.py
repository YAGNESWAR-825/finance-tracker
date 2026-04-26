from database_manager import DatabaseManager

class Expense:
    def __init__(self, expense_id, user_id, date, category, amount, description):
        self.id = expense_id
        self.user_id = user_id
        self.date = date
        self.category = category
        self.amount = amount
        self.description = description

    @staticmethod
    def add(db: DatabaseManager, user_id, date, category, amount, description):
        """Add a new expense"""
        # Convert date to string if it's a date object
        date_str = str(date) if hasattr(date, 'strftime') else date
        
        db.execute(
            "INSERT INTO expenses (user_id, date, category_id, amount, description) VALUES (?, ?, NULL, ?, ?)",
            (user_id, date_str, amount, description)
        )
        db.commit()

    @staticmethod
    def update(db: DatabaseManager, expense_id, date, category, amount, description):
        """Edit an existing expense"""
        # Convert date to string if it's a date object
        date_str = str(date) if hasattr(date, 'strftime') else date
        
        db.execute(
            "UPDATE expenses SET date=?, amount=?, description=? WHERE id=?",
            (date_str, amount, description, expense_id)
        )
        db.commit()

    @staticmethod
    def delete(db: DatabaseManager, expense_id):
        """Delete an expense"""
        db.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
        db.commit()

    @staticmethod
    def get_all(db: DatabaseManager, user_id):
        """Fetch all expenses for a user"""
        rows = db.fetchall(
            "SELECT * FROM expenses WHERE user_id=? ORDER BY date DESC", 
            (user_id,)
        )
        expenses = []
        for row in rows:
            # Handle category_id being None
            category = row["category_id"] if row["category_id"] else "Uncategorized"
            expense = Expense(
                row["id"], 
                row["user_id"], 
                row["date"], 
                category, 
                row["amount"], 
                row["description"] or ""
            )
            expenses.append(expense)
        return expenses

    @staticmethod
    def get_by_id(db: DatabaseManager, expense_id):
        """Fetch a single expense by ID"""
        row = db.fetchone("SELECT * FROM expenses WHERE id=?", (expense_id,))
        if row:
            category = row["category_id"] if row["category_id"] else "Uncategorized"
            return Expense(
                row["id"], 
                row["user_id"], 
                row["date"], 
                category, 
                row["amount"], 
                row["description"] or ""
            )
        return None

    @staticmethod
    def get_by_date_range(db: DatabaseManager, user_id, start_date, end_date):
        """Fetch expenses within a date range"""
        rows = db.fetchall(
            "SELECT * FROM expenses WHERE user_id=? AND date BETWEEN ? AND ? ORDER BY date DESC",
            (user_id, start_date, end_date)
        )
        expenses = []
        for row in rows:
            category = row["category_id"] if row["category_id"] else "Uncategorized"
            expense = Expense(
                row["id"], 
                row["user_id"], 
                row["date"], 
                category, 
                row["amount"], 
                row["description"] or ""
            )
            expenses.append(expense)
        return expenses

    @staticmethod
    def get_total(db: DatabaseManager, user_id):
        """Get total expenses for a user"""
        row = db.fetchone(
            "SELECT SUM(amount) as total FROM expenses WHERE user_id=?",
            (user_id,)
        )
        return row["total"] if row and row["total"] else 0.0

    def __repr__(self):
        return f"Expense(id={self.id}, date={self.date}, amount={self.amount})"

    def __str__(self):
        return f"{self.date}: ${self.amount:.2f} - {self.description}"


class Budget:
    def __init__(self, budget_id, user_id, month, limit_amount, spent_amount):
        self.id = budget_id
        self.user_id = user_id
        self.month = month
        self.limit_amount = limit_amount
        self.spent_amount = spent_amount

    @staticmethod
    def add(db: DatabaseManager, user_id, month, limit_amount):
        """Add or update monthly budget"""
        row = db.fetchone("SELECT id FROM budgets WHERE user_id=? AND month=?", (user_id, month))
        if row:
            db.execute(
                "UPDATE budgets SET limit_amount=? WHERE id=?",
                (limit_amount, row["id"])
            )
        else:
            db.execute(
                "INSERT INTO budgets (user_id, month, limit_amount, spent_amount) VALUES (?, ?, ?, 0)",
                (user_id, month, limit_amount)
            )
        db.commit()

    @staticmethod
    def update(db: DatabaseManager, budget_id, month, limit_amount):
        """Update an existing budget"""
        db.execute(
            "UPDATE budgets SET month=?, limit_amount=? WHERE id=?",
            (month, limit_amount, budget_id)
        )
        db.commit()

    @staticmethod
    def delete(db: DatabaseManager, budget_id):
        """Delete a budget"""
        db.execute("DELETE FROM budgets WHERE id=?", (budget_id,))
        db.commit()

    @staticmethod
    def update_spent(db: DatabaseManager, user_id, month, spent):
        """Update spent amount for a user's monthly budget"""
        db.execute(
            "UPDATE budgets SET spent_amount=? WHERE user_id=? AND month=?",
            (spent, user_id, month)
        )
        db.commit()

    @staticmethod
    def get(db: DatabaseManager, user_id, month):
        """Fetch a user's budget for the given month"""
        row = db.fetchone(
            "SELECT * FROM budgets WHERE user_id=? AND month=?", 
            (user_id, month)
        )
        if row:
            return Budget(
                row["id"], 
                row["user_id"], 
                row["month"], 
                row["limit_amount"], 
                row["spent_amount"] or 0
            )
        return None

    @staticmethod
    def get_all(db: DatabaseManager, user_id):
        """Fetch all budgets for a user"""
        rows = db.fetchall(
            "SELECT * FROM budgets WHERE user_id=? ORDER BY month DESC", 
            (user_id,)
        )
        budgets = []
        for row in rows:
            budget = Budget(
                row["id"], 
                row["user_id"], 
                row["month"], 
                row["limit_amount"], 
                row["spent_amount"] or 0
            )
            budgets.append(budget)
        return budgets

    @staticmethod
    def get_by_id(db: DatabaseManager, budget_id):
        """Fetch a single budget by ID"""
        row = db.fetchone("SELECT * FROM budgets WHERE id=?", (budget_id,))
        if row:
            return Budget(
                row["id"], 
                row["user_id"], 
                row["month"], 
                row["limit_amount"], 
                row["spent_amount"] or 0
            )
        return None

    @staticmethod
    def calculate_spent(db: DatabaseManager, user_id, month):
        """Calculate total spent for a month"""
        # Get first and last day of month
        row = db.fetchone(
            """SELECT SUM(amount) as total 
               FROM expenses 
               WHERE user_id=? AND strftime('%Y-%m', date)=?""",
            (user_id, month)
        )
        return row["total"] if row and row["total"] else 0.0

    @staticmethod
    def update_all_spent_amounts(db: DatabaseManager, user_id):
        """Update spent amounts for all user's budgets based on actual expenses"""
        budgets = Budget.get_all(db, user_id)
        for budget in budgets:
            spent = Budget.calculate_spent(db, user_id, budget.month)
            Budget.update_spent(db, user_id, budget.month, spent)

    def get_remaining(self):
        """Get remaining budget amount"""
        return self.limit_amount - self.spent_amount

    def get_percentage_used(self):
        """Get percentage of budget used"""
        if self.limit_amount == 0:
            return 0
        return (self.spent_amount / self.limit_amount) * 100

    def is_over_budget(self):
        """Check if budget is exceeded"""
        return self.spent_amount > self.limit_amount

    def __repr__(self):
        return f"Budget(id={self.id}, month={self.month}, limit={self.limit_amount})"

    def __str__(self):
        return f"{self.month}: ${self.spent_amount:.2f} / ${self.limit_amount:.2f}"