import os
import sys
import unittest

# Негізгі қалтаны (root directory) Python іздеу жолына қосу:
sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from student import Student


class TestStudent(unittest.TestCase):

    def test_student_creation(self):
        student = Student("101", "Ахметов Данияр", "IS-23", 3.5, "ЖРВИ")

        self.assertEqual(student.student_id, "101")
        self.assertEqual(student.name, "Ахметов Данияр")
        self.assertEqual(student.group, "IS-23")
        self.assertEqual(student.gpa, 3.5)
        self.assertEqual(student.diagnosis, "ЖРВИ")

    def test_student_display(self):
        student = Student("102", "Нұрланова Айгерім", "IS-24", 3.8, "Сау")

        result = student.display()

        self.assertIn("Нұрланова Айгерім", result)
        self.assertIn("IS-24", result)


if __name__ == "__main__":
    unittest.main()