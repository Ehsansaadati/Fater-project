from utils.data_manager import load_data
from models.student import Student
from models.professor import Professor

def authenticate_user(user_id, password):
    """
    بررسی می‌کند که آیا کاربر با اطلاعات ورودی وجود دارد و رمز عبور صحیح است.
    در صورت موفقیت، شیء مربوط به کاربر (Student یا Professor) را برمی‌گرداند.
    """
    students_data = load_data('students.json')
    professors_data = load_data('professors.json')
    
    if students_data:
        for student_info in students_data:
            if student_info['id'] == user_id and student_info['password'] == password:
                student_info['user_id'] = student_info.pop('id') 
                return Student(**student_info)
    
    if professors_data:
        for professor_info in professors_data:
            if professor_info['id'] == user_id and professor_info['password'] == password:
                professor_info['user_id'] = professor_info.pop('id')
                return Professor(**professor_info)
    
    return None