class Student:
    """Медициналық карта / Студенттік жазба модулі"""
    def __init__(self, student_id: str, name: str, group: str, gpa: float, diagnosis: str = "Сау"):
        self.student_id = student_id
        self.name = name
        self.group = group
        self.gpa = gpa
        self.diagnosis = diagnosis

    def display(self) -> str:
        return f"ID: {self.student_id} | Аты-жөні: {self.name} | Тобы: {self.group} | GPA: {self.gpa} | Диагноз: {self.diagnosis}"
