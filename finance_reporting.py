# finance_reporting.py
import csv
from datetime import datetime
from collections import defaultdict

class Report:
    """Handles report generation and data summaries for personal finance."""

    def __init__(self, db, user_id):
        self.db = db
        self.user_id = user_id

    def monthly_summary(self, month):
        """Return a summary of expenses for a given month."""
        query = """
        SELECT c.name AS category, SUM(e.amount) AS total
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = ? AND strftime('%m', e.date) = ?
        GROUP BY c.name
        """
        rows = self.db.fetchall(query, (self.user_id, month))
        summary = {row["category"]: row["total"] for row in rows}
        return summary

    def yearly_summary(self, year):
        """Return a summary of total expenses for each month in a given year."""
        query = """
        SELECT strftime('%m', date) AS month, SUM(amount) AS total
        FROM expenses
        WHERE user_id = ? AND strftime('%Y', date) = ?
        GROUP BY month
        ORDER BY month
        """
        rows = self.db.fetchall(query, (self.user_id, year))
        summary = {row["month"]: row["total"] for row in rows}
        return summary

    def category_summary(self):
        """Return overall expenses grouped by category."""
        query = """
        SELECT c.name AS category, SUM(e.amount) AS total
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = ?
        GROUP BY c.name
        ORDER BY total DESC
        """
        rows = self.db.fetchall(query, (self.user_id,))
        summary = {row["category"]: row["total"] for row in rows}
        return summary

    def export_to_csv(self, filename="expense_report.csv"):
        """Export all expenses of a user to a CSV file."""
        query = """
        SELECT e.date, c.name AS category, e.amount, e.description
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = ?
        ORDER BY e.date DESC
        """
        rows = self.db.fetchall(query, (self.user_id,))
        if not rows:
            return "No data to export."

        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Category", "Amount", "Description"])
            for row in rows:
                writer.writerow([row["date"], row["category"], row["amount"], row["description"]])

        return f"Report exported successfully to {filename}"

    def total_expenses(self):
        """Return total amount spent by the user."""
        query = "SELECT SUM(amount) AS total FROM expenses WHERE user_id = ?"
        row = self.db.fetchone(query, (self.user_id,))
        return row["total"] if row and row["total"] else 0.0

    def monthly_expense_trend(self):
        """Return total expenses grouped by month for trend visualization."""
        query = """
        SELECT strftime('%Y-%m', date) AS month, SUM(amount) AS total
        FROM expenses
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month
        """
        rows = self.db.fetchall(query, (self.user_id,))
        return {row["month"]: row["total"] for row in rows}
