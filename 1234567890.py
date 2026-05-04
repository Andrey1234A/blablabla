import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

# Вставьте ваш ключ здесь или вынесите в отдельный файл
API_KEY = "ВАШ_КЛЮЧ_API"
HISTORY_FILE = "history.json"

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter Pro")
        self.root.geometry("500x600")

        # Список популярных валют (можно расширить)
        self.currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]

        self.setup_ui()
        self.load_history()

    def setup_ui(self):
        # Фрейм ввода
        input_frame = tk.LabelFrame(self.root, text="Конвертация", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(input_frame, text="Сумма:").grid(row=0, column=0)
        self.amount_entry = tk.Entry(input_frame)
        self.amount_entry.grid(row=0, column=1, padx=5)

        tk.Label(input_frame, text="Из:").grid(row=1, column=0)
        self.from_val = ttk.Combobox(input_frame, values=self.currencies)
        self.from_val.current(0)
        self.from_val.grid(row=1, column=1, pady=5)

        tk.Label(input_frame, text="В:").grid(row=2, column=0)
        self.to_val = ttk.Combobox(input_frame, values=self.currencies)
        self.to_val.current(1)
        self.to_val.grid(row=2, column=1, pady=5)

        self.convert_btn = tk.Button(input_frame, text="Конвертировать", 
                                   command=self.convert, bg="#2ecc71", fg="white")
        self.convert_btn.grid(row=3, columnspan=2, pady=10, sticky="we")

        # Таблица истории
        tk.Label(self.root, text="История операций:").pack()
        columns = ("date", "amount", "result")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("amount", text="Исходное")
        self.tree.heading("result", text="Результат")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

    def convert(self):
        amount = self.amount_entry.get()
        from_c = self.from_val.get()
        to_c = self.to_val.get()

        # Валидация
        try:
            amount = float(amount)
            if amount <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите положительное число")
            return

        # Запрос к API
        url = f"https://exchangerate-api.com{API_KEY}/pair/{from_c}/{to_c}/{amount}"
        
        try:
            response = requests.get(url)
            data = response.json()
            
            if data["result"] == "success":
                res = round(data["conversion_result"], 2)
                result_str = f"{amount} {from_c} = {res} {to_c}"
                messagebox.showinfo("Результат", result_str)
                self.save_to_history(from_c, to_c, amount, res)
            else:
                messagebox.showerror("Ошибка API", "Не удалось получить курс")
        except Exception as e:
            messagebox.showerror("Ошибка сети", f"Проверьте соединение: {e}")

    def save_to_history(self, f, t, amt, res):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = {"date": now, "from": f, "to": t, "amount": amt, "result": res}
        
        # Обновляем таблицу
        self.tree.insert("", 0, values=(now, f"{amt} {f}", f"{res} {t}"))
        
        # Сохраняем в JSON
        history = []
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        
        history.append(entry)
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=4)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
                for item in reversed(history):
                    self.tree.insert("", "end", values=(
                        item["date"], 
                        f"{item['amount']} {item['from']}", 
                        f"{item['result']} {item['to']}"
                    ))

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
