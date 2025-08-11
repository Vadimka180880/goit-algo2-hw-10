from __future__ import annotations
from dataclasses import dataclass, field    
from typing import Set, List

# Модель викладача 
@dataclass
class Teacher:
    first_name: str
    last_name: str  
    age: int
    email: str
    can_teach_subjects: Set[str]
    # сюди під час алгоритму запишемо призначені предмети
    assigned_subjects: Set[str] = field(default_factory=set)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"    


#  Жадібний алгоритм 

def create_schedule(subjects: Set[str], teachers: List[Teacher]) -> List[Teacher] | None:
    """
    Призначає мінімальну (жадібно) кількість викладачів так, щоб покрити всі предмети.
    На кожному кроці обираємо викладача, який покриває найбільше ще не охоплених предметів.
    Якщо таких кілька — обираємо наймолодшого (менший вік).
    Повертає список обраних викладачів із заповненими assigned_subjects або None,
    якщо покрити всі предмети неможливо.
    """
    uncovered = set(subjects)               # ще не покриті предмети
    remaining = teachers[:]                 # кандидати, яких ще не призначали
    selected: List[Teacher] = []

    while uncovered:
        # Оцінюємо кожного доступного викладача
        best: Teacher | None = None 
        best_cover: Set[str] = set() 

        for t in remaining:
            can_now = t.can_teach_subjects & uncovered  
            if not can_now:
                continue 

            # кращий за кількістю предметів; за рівності — молодший за віком
            if (best is None or
                len(can_now) > len(best_cover) or
                (len(can_now) == len(best_cover) and t.age < best.age)):
                best = t    
                best_cover = can_now

        if best is None:
            return None 

        # Призначаємо кращого та відмічаємо покриті предмети
        best.assigned_subjects = set(sorted(best_cover))        
        uncovered -= best_cover     
        selected.append(best)         
        remaining = [t for t in remaining if t is not best]     

    return selected

if __name__ == '__main__':
    # Множина предметів
    subjects: Set[str] = {'Математика', 'Фізика', 'Хімія', 'Інформатика', 'Біологія'}

    # Список викладачів
    teachers: List[Teacher] = [
        Teacher("Олександр", "Іваненко", 45, "o.ivanenko@example.com", {'Математика', 'Фізика'}),
        Teacher("Марія", "Петренко", 38, "m.petrenko@example.com", {'Хімія'}),
        Teacher("Сергій", "Коваленко", 50, "s.kovalenko@example.com", {'Інформатика', 'Математика'}),
        Teacher("Наталія", "Шевченко", 29, "n.shevchenko@example.com", {'Біологія', 'Хімія'}),
        Teacher("Дмитро", "Бондаренко", 35, "d.bondarenko@example.com", {'Фізика', 'Інформатика'}),
        Teacher("Олена", "Гриценко", 42, "o.grytsenko@example.com", {'Біологія'}),
    ]

    # Створення розкладу
    schedule = create_schedule(subjects, teachers)

    # Виведення
    if schedule:    
        print("Розклад занять:")    
        for teacher in schedule:    
            subjects_line = ", ".join(sorted(teacher.assigned_subjects)) if teacher.assigned_subjects else "—"
            print(f"{teacher.first_name} {teacher.last_name}, {teacher.age} років, email: {teacher.email}")
            print(f"   Викладає предмети: {subjects_line}\n")
    else:
        print("Неможливо покрити всі предмети наявними викладачами.")   
