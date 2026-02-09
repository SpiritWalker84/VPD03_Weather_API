"""Десктопное приложение для просмотра текущей погоды (Яндекс.Погода API)."""
import tkinter as tk
from tkinter import ttk, messagebox
from weather import get_weather_for_city, get_available_cities, get_cached_weather_display


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Погода в городах РФ")
        self.root.geometry("620x460")
        self.root.resizable(True, True)

        self.city_var = tk.StringVar()
        self.result_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Выберите город и нажмите «Узнать погоду»")

        self.create_widgets()

    def create_widgets(self):
        """Создаёт виджеты интерфейса."""
        # Заголовок
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text="🌤 Погода в городах РФ",
            font=("Arial", 18, "bold"),
            bg="#2c3e50",
            fg="white",
        )
        title_label.pack(pady=15)

        # Основной контейнер
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Блок запроса
        query_frame = tk.LabelFrame(
            main_frame,
            text="Город",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10,
        )
        query_frame.pack(fill=tk.X, pady=(0, 15))

        city_frame = tk.Frame(query_frame)
        city_frame.pack(fill=tk.X, pady=10)

        tk.Label(city_frame, text="Город:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.city_combo = ttk.Combobox(
            city_frame,
            textvariable=self.city_var,
            font=("Arial", 10),
            width=35,
        )
        self.city_combo["values"] = get_available_cities()
        self.city_combo.pack(side=tk.LEFT)
        self.city_combo.bind("<Return>", lambda e: self.fetch_weather())

        # Кнопка
        fetch_btn = tk.Button(
            query_frame,
            text="Узнать погоду",
            command=self.fetch_weather,
            font=("Arial", 11, "bold"),
            bg="#3498db",
            fg="white",
            relief=tk.RAISED,
            padx=20,
            pady=10,
            cursor="hand2",
        )
        fetch_btn.pack(pady=15)

        # Результат
        result_frame = tk.LabelFrame(
            main_frame,
            text="Текущая погода",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=10,
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        result_label = tk.Label(
            result_frame,
            textvariable=self.result_var,
            font=("Arial", 11),
            fg="#2c3e50",
            bg="#ecf0f1",
            relief=tk.SUNKEN,
            padx=12,
            pady=12,
            justify=tk.LEFT,
            anchor=tk.NW,
            wraplength=540,
        )
        result_label.pack(fill=tk.BOTH, expand=True)

        # Статус-бар
        status_frame = tk.Frame(self.root, bg="#34495e", height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)

        status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Arial", 9),
            bg="#34495e",
            fg="white",
            anchor=tk.W,
            padx=10,
        )
        status_label.pack(fill=tk.X)

    def _display_weather(self, w: dict) -> None:
        """Заполняет блок «Текущая погода» по словарю из get_weather_for_city или кэша."""
        temp = w.get("temp", "—")
        feels = w.get("feels_like", "—")
        cond = w.get("condition_ru", "—")
        humidity = w.get("humidity")
        pressure = w.get("pressure_mm")
        wind = w.get("wind_speed")
        lines = [
            f"Город: {w['city']}",
            f"Температура: {temp} °C",
            f"Ощущается как: {feels} °C",
            f"Условия: {cond}",
        ]
        if humidity is not None:
            lines.append(f"Влажность: {humidity} %")
        if pressure is not None:
            lines.append(f"Давление: {pressure} мм рт. ст.")
        if wind is not None:
            lines.append(f"Ветер: {wind} м/с")
        if w.get("from_cache"):
            lines.append("(из кэша)")
        self.result_var.set("\n".join(lines))

    def fetch_weather(self):
        """Запрашивает погоду для выбранного города."""
        city = self.city_var.get().strip()
        if not city:
            messagebox.showwarning("Внимание", "Введите или выберите город")
            return

        self.status_var.set("Запрос погоды...")
        self.result_var.set("")
        self.root.update()

        try:
            w = get_weather_for_city(city)
            self._display_weather(w)
            self.status_var.set(f"Погода для {w['city']} загружена")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            self.status_var.set("Ошибка: город не найден")
        except Exception as e:
            cached = get_cached_weather_display()
            if cached:
                cached_at = cached.get("cached_at", "")
                if messagebox.askyesno(
                    "Сетевая ошибка",
                    f"Не удалось подключиться к API.\nПоказать данные из кэша?\n(сохранены: {cached_at})",
                ):
                    self._display_weather(cached)
                    self.status_var.set(f"Данные из кэша ({cached['city']})")
                    return
            messagebox.showerror("Ошибка", str(e))
            self.status_var.set("Ошибка запроса к API")


def main():
    """Точка входа в GUI приложения погоды."""
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
