class Student:
    def __init__(self, name, class_name):
        self.name = name
        self.class_name = class_name
class Teacher:
    def __init__(self, name, branch):
        self.name = name
        self.branch = branch
class School:
    def __init__(self, name, foundation_year, students, teachers):
        self.name = name
        self.foundation_year = foundation_year
        self.students = students
        self.teachers = teachers

    def get_info(self):
        return f"{self.name} was founded in {self.foundation_year}."
    
    def add_new_student(self, student_name, class_name):
        self.students.append(Student(student_name, class_name))
        print(f"{student_name} has been added to {self.name}.")
    
    def add_new_teacher(self, teacher_name, branch):
        self.teachers.append(Teacher(teacher_name, branch))
        print(f"{teacher_name} has been added to {self.name}.")
    
    def view_student_list(self):
        print(f"Students in {self.name}:")
        for student in self.students:
            print(f"- {student.name} ({student.class_name})")
    def view_teacher_list(self):
        print(f"Teachers in {self.name}:")
        for teacher in self.teachers:
            print(f"- {teacher.name} ({teacher.branch})")
Student_1 = Student("Alice", "10A")
Student_2 = Student("Bob", "11B")
Teacher_1 = Teacher("Charlie", "Math")
Teacher_2 = Teacher("David", "Science")
classroom_1 = School("Greenwood High", 1995, [Student_1, Student_2], [Teacher_1, Teacher_2])
print(classroom_1.get_info()) 
classroom_1.view_student_list()
classroom_1.add_new_student("Eve", "12C")
classroom_1.add_new_teacher("Frank", "History")
classroom_1.add_new_student(Student_1.name, Student_1.class_name)
classroom_1.add_new_teacher(Teacher_1.name, Teacher_1.branch)
print("\nUpdated Student List:")
classroom_1.view_student_list()
print("\nUpdated Teacher List:")
classroom_1.view_teacher_list()
