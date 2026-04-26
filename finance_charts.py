# finance_charts.py
import matplotlib.pyplot as plt

class ChartManager:
    def __init__(self, db, user_id):
        self.db = db
        self.user_id = user_id

    def show_expense_chart(self, start=None, end=None):
        # Get expense totals by category
        sql = """
            SELECT COALESCE(c.name, 'Uncategorized') AS category, SUM(e.amount) AS total
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.id
            WHERE e.user_id = ?
        """
        params = [self.user_id]
        
        if start:
            sql += " AND e.date >= ?"
            params.append(start)
        if end:
            sql += " AND e.date <= ?"
            params.append(end)
            
        sql += " GROUP BY c.name"
        
        rows = self.db.fetchall(sql, tuple(params))
        
        if not rows:
            import tkinter.messagebox as mb
            mb.showinfo("No Data", "No expenses to chart.")
            return
            
        labels = [row['category'] for row in rows]
        values = [row['total'] for row in rows]
        
        plt.figure(figsize=(6,6))
        plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
        plt.title("Expense distribution by category")
        plt.tight_layout()
        plt.show()

    def show_monthly_trend(self):
        # fallback simple bar of totals by month
        rows = self.db.fetchall("""
            SELECT strftime('%Y-%m', date) AS month, SUM(amount) AS total
            FROM expenses
            WHERE user_id=?
            GROUP BY month
            ORDER BY month
        """, (self.user_id,))
        if not rows:
            import tkinter.messagebox as mb
            mb.showinfo("No Data", "No expenses to chart.")
            return
        months = [r["month"] for r in rows]
        totals = [r["total"] for r in rows]
        plt.figure(figsize=(8,4))
        plt.bar(months, totals)
        plt.xticks(rotation=45)
        plt.title("Monthly expense trend")
        plt.tight_layout()
        plt.show()