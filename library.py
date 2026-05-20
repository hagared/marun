"""
Мини-база данных для библиотеки.
Учёт книг (автор, название, статус "Выдана"/"В наличии")
с сохранением в CSV-файл.
"""
import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


DATA_FILE = "books.csv"
STATUSES = ("В наличии", "Выдана")


class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Библиотека — учёт книг")
        self.root.geometry("760x520")
        self.root.minsize(620, 420)

        self.data_file = DATA_FILE
        self.books = []  # список [author, title, status]

        self._build_ui()
        self._load_books()

    # ---------- интерфейс ----------
    def _build_ui(self):
        # форма ввода
        form = ttk.LabelFrame(self.root, text="Книга")
        form.pack(fill="x", padx=10, pady=8)

        ttk.Label(form, text="Автор:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        self.author_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.author_var, width=30).grid(
            row=0, column=1, padx=6, pady=4
        )

        ttk.Label(form, text="Название:").grid(row=0, column=2, sticky="w", padx=6, pady=4)
        self.title_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.title_var, width=30).grid(
            row=0, column=3, padx=6, pady=4
        )

        ttk.Label(form, text="Статус:").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.status_var = tk.StringVar(value=STATUSES[0])
        ttk.Combobox(
            form,
            textvariable=self.status_var,
            values=STATUSES,
            state="readonly",
            width=15,
        ).grid(row=1, column=1, sticky="w", padx=6, pady=4)

        # кнопки действий
        btns = ttk.Frame(self.root)
        btns.pack(fill="x", padx=10)

        ttk.Button(btns, text="Добавить", command=self.add_book).pack(side="left", padx=4)
        ttk.Button(btns, text="Изменить", command=self.update_book).pack(side="left", padx=4)
        ttk.Button(btns, text="Удалить", command=self.delete_book).pack(side="left", padx=4)
        ttk.Button(btns, text="Сменить статус", command=self.toggle_status).pack(
            side="left", padx=4
        )
        ttk.Button(btns, text="Экспорт CSV…", command=self.export_csv).pack(side="right", padx=4)
        ttk.Button(btns, text="Сохранить", command=self.save_books).pack(side="right", padx=4)

        # поиск
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=10, pady=(8, 0))
        ttk.Label(search_frame, text="Поиск:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_tree())
        ttk.Entry(search_frame, textvariable=self.search_var).pack(
            side="left", fill="x", expand=True, padx=6
        )

        # таблица
        cols = ("author", "title", "status")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings")
        self.tree.heading("author", text="Автор")
        self.tree.heading("title", text="Название")
        self.tree.heading("status", text="Статус")
        self.tree.column("author", width=220)
        self.tree.column("title", width=320)
        self.tree.column("status", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=8)

        # цвет строк по статусу
        self.tree.tag_configure("available", background="#e8f5e9")
        self.tree.tag_configure("issued", background="#ffebee")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # статус-бар
        self.status_bar = ttk.Label(self.root, anchor="w", relief="sunken")
        self.status_bar.pack(fill="x", side="bottom")

    # ---------- данные ----------
    def _seed(self):
        return [
            ["Александр Пушкин", "Евгений Онегин", "В наличии"],
            ["Лев Толстой", "Война и мир", "Выдана"],
            ["Федор Достоевский", "Преступление и наказание", "В наличии"],
            ["Михаил Булгаков", "Мастер и Маргарита", "Выдана"],
            ["Антон Чехов", "Вишневый сад", "В наличии"],
        ]

    def _load_books(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, encoding="utf-8", newline="") as f:
                    reader = csv.reader(f)
                    self.books = [row for row in reader if len(row) == 3]
            except Exception as e:
                messagebox.showerror(
                    "Ошибка", f"Не удалось загрузить {self.data_file}:\n{e}"
                )
                self.books = []
        else:
            self.books = self._seed()
            self._save_to_disk()
        self._refresh_tree()

    def _save_to_disk(self):
        with open(self.data_file, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(self.books)

    def save_books(self):
        try:
            self._save_to_disk()
            self._set_status(
                f"Сохранено в {self.data_file} ({len(self.books)} записей)"
            )
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV-файлы", "*.csv")],
            initialfile="library_export.csv",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Автор", "Название", "Статус"])
                w.writerows(self.books)
            self._set_status(f"Экспортировано в {path}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать:\n{e}")

    # ---------- обновление таблицы ----------
    def _refresh_tree(self):
        q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        self.tree.delete(*self.tree.get_children())
        for i, book in enumerate(self.books):
            if q and q not in book[0].lower() and q not in book[1].lower():
                continue
            tag = "issued" if book[2] == "Выдана" else "available"
            self.tree.insert("", "end", iid=str(i), values=book, tags=(tag,))
        issued = sum(1 for b in self.books if b[2] == "Выдана")
        self._set_status(
            f"Всего книг: {len(self.books)}, выдано: {issued}, в наличии: "
            f"{len(self.books) - issued}"
        )

    def _on_select(self, _evt):
        idx = self._selected_index()
        if idx is None:
            return
        a, t, s = self.books[idx]
        self.author_var.set(a)
        self.title_var.set(t)
        self.status_var.set(s)

    def _selected_index(self):
        sel = self.tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except ValueError:
            return None

    def _form_values(self):
        return (
            self.author_var.get().strip(),
            self.title_var.get().strip(),
            self.status_var.get().strip() or STATUSES[0],
        )

    def _validate(self, author, title):
        if not author or not title:
            messagebox.showwarning("Проверка", "Автор и название обязательны.")
            return False
        return True

    def _clear_form(self):
        self.author_var.set("")
        self.title_var.set("")
        self.status_var.set(STATUSES[0])

    # ---------- действия ----------
    def add_book(self):
        a, t, s = self._form_values()
        if not self._validate(a, t):
            return
        self.books.append([a, t, s])
        self._save_to_disk()
        self._refresh_tree()
        self._clear_form()

    def update_book(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Изменение", "Выберите книгу в таблице.")
            return
        a, t, s = self._form_values()
        if not self._validate(a, t):
            return
        self.books[idx] = [a, t, s]
        self._save_to_disk()
        self._refresh_tree()

    def delete_book(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Удаление", "Выберите книгу в таблице.")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную книгу?"):
            return
        del self.books[idx]
        self._save_to_disk()
        self._refresh_tree()
        self._clear_form()

    def toggle_status(self):
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("Статус", "Выберите книгу в таблице.")
            return
        cur = self.books[idx][2]
        self.books[idx][2] = STATUSES[1] if cur == STATUSES[0] else STATUSES[0]
        self._save_to_disk()
        self._refresh_tree()

    def _set_status(self, msg):
        self.status_bar.config(text=msg)


def main():
    root = tk.Tk()
    LibraryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
