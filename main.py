import datetime
import os
import sys
import tkinter as tk
from tkinter import filedialog
from utils.data_manager import load_data, save_data
from models.student import Student
from models.professor import Professor
from models.course import Course
from models.thesis import Thesis
from models.user import User

def get_available_courses():
    """
    Returns a list of available thesis courses with open slots.
    """
    courses_data = load_data('courses.json')
    if not courses_data:
        print("Error: Could not load course information.")
        return []
        
    available_courses = []
    
    for course_info in courses_data:
        if 'id' in course_info:
            course_info['course_id'] = course_info.pop('id')
        
        course_obj = Course(**course_info)
        
        if course_obj.capacity > 0:
            available_courses.append(course_obj)
            
    return available_courses

def get_course_info(course_id):
    """
    Returns course information based on its ID.
    """
    courses_data = load_data('courses.json')
    if courses_data:
        for course in courses_data:
            if course['id'] == course_id:
                return course
    return None

def get_student_name(student_id):
    """
    Returns the student's name based on their ID.
    """
    students_data = load_data('students.json')
    if students_data:
        for student in students_data:
            if student['id'] == student_id:
                return student['name']
    return "Unknown"

def get_professor_name(professor_id):
    """
    Returns the professor's name based on their ID.
    """
    professors_data = load_data('professors.json')
    if professors_data:
        for prof in professors_data:
            if prof['id'] == professor_id:
                return prof['name']
    return "Unknown"
    
def request_thesis_course(student_obj):
    """
    Manages the process for a student to request a thesis course.
    """
    print("\n--- Request Thesis Course ---")
    
    available_courses = get_available_courses()
    if not available_courses:
        print("There are currently no thesis courses available.")
        return
        
    print("Available Thesis Courses:")
    for i, course in enumerate(available_courses):
        print(f"{i+1}. {course.title} (Professor: {get_professor_name(course.professor_id)}) | Capacity: {course.capacity}")
        
    try:
        course_choice = int(input("Please enter the number of the course you want to request: "))
        if 1 <= course_choice <= len(available_courses):
            selected_course = available_courses[course_choice - 1]
            
            students_data = load_data('students.json')
            for student in students_data:
                if student['id'] == student_obj.user_id:
                    if 'thesis_requests' not in student:
                        student['thesis_requests'] = []
                    
                    new_request = {
                        "course_id": selected_course.course_id,
                        "submission_date": datetime.date.today().strftime("%Y-%m-%d"),
                        "status": "در انتظار تایید استاد"
                    }
                    student['thesis_requests'].append(new_request)
                    break
            
            save_data(students_data, 'students.json')
            print("Your request has been successfully submitted to the relevant professor.")

        else:
            print("Invalid option.")
    except ValueError:
        print("Invalid input. Please enter a number.")


def view_thesis_requests(student_obj):
    """
    Displays the status of the student's thesis requests.
    """
    print("\n--- Your Request Status ---")
    if not student_obj.thesis_requests:
        print("You have not submitted any thesis course requests.")
        return
        
    for i, request in enumerate(student_obj.thesis_requests):
        course_id = request['course_id']
        submission_date = request['submission_date']
        status = request['status']
        
        courses_data = load_data('courses.json')
        course_title = "Unknown"
        if courses_data:
            for course_info in courses_data:
                if course_info['id'] == course_id:
                    course_title = course_info['title']
                    break
                    
        print(f"Request #{i+1}:")
        print(f"  - Course Title: {course_title}")
        print(f"  - Submission Date: {submission_date}")
        print(f"  - Status: {status}")
        print("-" * 20)


def get_student_thesis(student_obj):
    theses_data = load_data('theses.json')
    if not theses_data:
        return None
        
    for thesis_info in theses_data:
        if 'id' in thesis_info:
            thesis_info['thesis_id'] = thesis_info.pop('id')
        thesis_obj = Thesis(**thesis_info)
        
        if thesis_obj.student_id == student_obj.user_id and thesis_obj.status == "تایید شده":
            return thesis_obj
            
    return None

def choose_file(title="Select a file"):
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title=title,
        filetypes=[("PDF files", "*.pdf")]
    )
    return file_path

def submit_defense_request(student_obj):
    print("\n--- Submit Defense Request ---")
    
    student_thesis = get_student_thesis(student_obj)
    
    if not student_thesis:
        print("You do not have an approved thesis. You must first take the thesis course.")
        return
        
    try:
        if not student_thesis.approval_date:
            print("Your thesis approval date is not specified. Please contact your advisor.")
            return

        approval_date = datetime.datetime.strptime(student_thesis.approval_date, "%Y-%m-%d").date()
        today = datetime.date.today()
        if (today - approval_date).days < 90:
            remaining_days = 90 - (today - approval_date).days
            print(f"You cannot submit a defense request yet. At least 90 days (approx. 3 months) must pass since your thesis was approved.")
            print(f"Time remaining: {remaining_days} days.")
            return

    except ValueError:
        print("Error processing the date. Please contact the system administrator.")
        return

    if student_thesis.status in ["منتظر دفاع", "آماده دفاع", "دفاع شده", "دفاع مجدد"]:
        print(f"Your thesis status is '{student_thesis.status}'. You cannot resubmit a request.")
        return
    
    print("\nPlease enter the required thesis information:")
    new_title = input("Final thesis title: ")
    if not new_title:
        print("Title cannot be empty.")
        return

    new_abstract = input("Thesis abstract: ")
    if not new_abstract:
        print("Abstract cannot be empty.")
        return

    new_keywords_str = input("Keywords (separate with commas): ")
    if not new_keywords_str:
        print("Keywords cannot be empty.")
        return
    new_keywords = [kw.strip() for kw in new_keywords_str.split(',')]

    print("\nPlease select the thesis PDF file from the window that opens.")
    pdf_path = choose_file(title="Select Thesis PDF File")

    if not pdf_path:
        print("PDF file selection was canceled. Defense request not submitted.")
        return

    file_extension = os.path.splitext(pdf_path)[1]
    if file_extension.lower() != '.pdf':
        print("Invalid file type. Please select a PDF file.")
        return

    standardized_filename = f"{student_obj.user_id}{file_extension}"
    simulated_upload_path = f"uploads/{standardized_filename}"

    theses_data = load_data('theses.json')
    for i, thesis in enumerate(theses_data):
        if thesis['id'] == student_thesis.thesis_id:
            thesis['status'] = "منتظر دفاع"
            thesis['title'] = new_title
            thesis['files'] = {
                "abstract": new_abstract,
                "keywords": new_keywords,
                "pdf_path": simulated_upload_path,
                "cover_image_path": "",
                "last_page_image_path": ""
            }
            break

    if save_data(theses_data, 'theses.json'):
        print("Your defense request has been submitted successfully and sent to the advisor.")
        print(f"File path saved as: {simulated_upload_path}")
    else:
        print("Error submitting the request. Please try again.")

def view_supervised_theses(professor_obj):
    print("\n--- Supervised Theses ---")
    theses_data = load_data('theses.json')
    if not theses_data:
        print("No theses have been registered in the system.")
        return

    supervised_theses = []

    for thesis_info in theses_data:
        if 'id' in thesis_info:
            thesis_info['thesis_id'] = thesis_info.pop('id')
        thesis_obj = Thesis(**thesis_info)
        
        course_info = get_course_info(thesis_obj.course_id)
        if course_info and course_info['professor_id'] == professor_obj.user_id:
            supervised_theses.append(thesis_obj)

    if not supervised_theses:
        print("You are not currently supervising any theses.")
        return

    print(f"You are supervising {len(supervised_theses)} theses:")
    for i, thesis in enumerate(supervised_theses):
        print(f"\n#{i+1}:")
        print(f"  - Title: {thesis.title}")
        print(f"  - Student: {get_student_name(thesis.student_id)}")
        print(f"  - Status: {thesis.status}")
        print(f"  - Approval Date: {thesis.approval_date}")
        print("-" * 20)

def get_pending_thesis_requests(professor_obj):
    all_students_data = load_data('students.json')
    pending_requests = []
    
    if not all_students_data:
        return pending_requests
        
    for student_info in all_students_data:
        student_id = student_info['id']
        for request in student_info.get('thesis_requests', []):
            if request['status'] == "در انتظار تایید استاد":
                course_id = request['course_id']
                course_info = get_course_info(course_id)
                if course_info and course_info['professor_id'] == professor_obj.user_id:
                    request_with_details = request.copy()
                    request_with_details['student_id'] = student_id
                    request_with_details['course_title'] = course_info['title']
                    pending_requests.append(request_with_details)
                    
    return pending_requests


def get_professors_by_department(department, current_professor_id):
    professors_data = load_data('professors.json')
    if not professors_data:
        return []
    
    department_professors = []
    for prof_info in professors_data:
        if prof_info['department'] == department and prof_info['id'] != current_professor_id:
            department_professors.append(prof_info)
            
    return department_professors


def manage_thesis_requests(professor_obj):
    print("\n--- Pending Thesis Course Requests ---")
    pending_requests = get_pending_thesis_requests(professor_obj)
    
    if not pending_requests:
        print("There are no new requests for you at the moment.")
        return
        
    print(f"You have {len(pending_requests)} new requests:")
    for i, req in enumerate(pending_requests):
        print(f"\n#{i+1}:")
        print(f"  - Student: {get_student_name(req['student_id'])}")
        print(f"  - Thesis Title: {req['course_title']}")
        print(f"  - Submission Date: {req['submission_date']}")
    
    try:
        choice = int(input("\nPlease enter the number of the request to review (0 to return): "))
        if choice == 0:
            return
        
        if 1 <= choice <= len(pending_requests):
            selected_request = pending_requests[choice - 1]
            print("\n--- Request Details ---")
            print(f"  - Student: {get_student_name(selected_request['student_id'])}")
            print(f"  - Thesis Title: {selected_request['course_title']}")
            print(f"  - - Submission Date: {selected_request['submission_date']}")
            
            action = input("Do you want to Approve (A) or Reject (R) this request? (A/R): ").upper()
            if action == 'A':
                if professor_obj.guidance_load >= professor_obj.guidance_capacity:
                    print("Your guidance capacity is full. You cannot approve a new request.")
                    return
                
                approve_thesis_request(selected_request, professor_obj)
            elif action == 'R':
                decline_thesis_request(selected_request)
            else:
                print("Invalid option.")
        else:
            print("Invalid number.")
    except ValueError:
        print("Invalid input. Please enter a number.")


def approve_thesis_request(request_info, professor_obj):
    students_data = load_data('students.json')
    for i, student in enumerate(students_data):
        if student['id'] == request_info['student_id']:
            for req in student.get('thesis_requests', []):
                if req['course_id'] == request_info['course_id'] and req['status'] == "در انتظار تایید استاد":
                    req['status'] = "تایید شده"
                    req['approval_date'] = datetime.date.today().strftime("%Y-%m-%d")
                    break
            break
            
    professors_data = load_data('professors.json')
    for prof in professors_data:
        if prof['id'] == professor_obj.user_id:
            prof['guidance_load'] += 1
            break

    theses_data = load_data('theses.json')
    new_thesis_id = f"T{len(theses_data) + 1}"
    new_thesis = Thesis(
        thesis_id=new_thesis_id,
        title=request_info['course_title'],
        student_id=request_info['student_id'],
        course_id=request_info['course_id'],
        status="تایید شده",
        submission_date=request_info['submission_date'],
        approval_date=datetime.date.today().strftime("%Y-%m-%d")
    )
    theses_data.append(new_thesis.to_dict())

    save_data(students_data, 'students.json')
    save_data(professors_data, 'professors.json')
    save_data(theses_data, 'theses.json')
    
    print("Request successfully approved.")
    print(f"A new thesis with ID {new_thesis_id} has been created.")


def decline_thesis_request(request_info):
    students_data = load_data('students.json')
    for student in students_data:
        if student['id'] == request_info['student_id']:
            for req in student.get('thesis_requests', []):
                if req['course_id'] == request_info['course_id'] and req['status'] == "در انتظار تایید استاد":
                    req['status'] = "رد شده"
                    break
            break
            
    save_data(students_data, 'students.json')
    print("Request successfully rejected.")


def get_defendable_theses(professor_obj):
    theses_data = load_data('theses.json')
    if not theses_data:
        return []

    defendable_theses = []
    
    for thesis_info in theses_data:
        if 'id' in thesis_info:
            thesis_info['thesis_id'] = thesis_info.pop('id')
        thesis_obj = Thesis(**thesis_info)
        
        if thesis_obj.status == "منتظر دفاع":
            course_info = get_course_info(thesis_obj.course_id)
            if course_info and course_info['professor_id'] == professor_obj.user_id:
                defendable_theses.append(thesis_obj)
    
    return defendable_theses


def get_defensible_theses(professor_obj):
    theses_data = load_data('theses.json')
    if not theses_data:
        return []
    
    defensible_theses = []
    for thesis_info in theses_data:
        if 'id' in thesis_info:
            thesis_info['thesis_id'] = thesis_info.pop('id')
        thesis_obj = Thesis(**thesis_info)
        
        if thesis_obj.status == "آماده دفاع":
            course_info = get_course_info(thesis_obj.course_id)
            if course_info and course_info['professor_id'] == professor_obj.user_id:
                defensible_theses.append(thesis_obj)
                
    return defensible_theses


def record_final_grade(professor_obj):
    print("\n--- Record Final Thesis Grade ---")
    defensible_theses = get_defensible_theses(professor_obj)
    
    if not defensible_theses:
        print("There are currently no theses ready for final grade submission.")
        return

    print("Theses ready for grade submission:")
    for i, thesis in enumerate(defensible_theses):
        print(f"\n#{i+1}:")
        print(f"  - Title: {thesis.title}")
        print(f"  - Student: {get_student_name(thesis.student_id)}")
        print(f"  - Defense Date: {thesis.defense_date}")
        
    try:
        choice = int(input("\nPlease enter the number of the thesis to record the grade (0 to return): "))
        if choice == 0:
            return
        
        if 1 <= choice <= len(defensible_theses):
            selected_thesis = defensible_theses[choice - 1]
            
            internal_grade = float(input("Please enter the internal reviewer's grade (10-20): "))
            external_grade = float(input("Please enter the external reviewer's grade (10-20): "))
            final_grade = float(input("Please enter the final grade (10-20): "))

            if not (10 <= internal_grade <= 20 and 10 <= external_grade <= 20 and 10 <= final_grade <= 20):
                print("The grade entered is not within the valid range (10-20).")
                return

            result_choice = input("Please enter the defense result (دفاع/دفاع مجدد): ")
            if result_choice not in ["دفاع", "دفاع مجدد"]:
                print("Invalid defense result.")
                return

            selected_thesis.status = "دفاع شده" if result_choice == "دفاع" else "دفاع مجدد"
            selected_thesis.grades = {
                "internal_reviewer_grade": internal_grade,
                "external_reviewer_grade": external_grade,
                "final_grade": final_grade
            }
            selected_thesis.defense_result = result_choice
            
            theses_data = load_data('theses.json')
            for i, thesis in enumerate(theses_data):
                if thesis['id'] == selected_thesis.thesis_id:
                    theses_data[i] = selected_thesis.to_dict()
                    break
            
            save_data(theses_data, 'theses.json')

            print("\nGrade and defense result have been successfully recorded.")
        else:
            print("Invalid number.")
    except (ValueError, IndexError):
        print("Invalid input.")


def manage_defense_requests(professor_obj):
    print("\n--- Manage Defense Requests ---")
    defendable_theses = get_defendable_theses(professor_obj)
    
    if not defendable_theses:
        print("There are currently no theses ready for defense.")
        return

    print("Theses ready for defense:")
    for i, thesis in enumerate(defendable_theses):
        print(f"\n#{i+1}:")
        print(f"  - Title: {thesis.title}")
        print(f"  - Student: {get_student_name(thesis.student_id)}")
        print(f"  - Approval Date: {thesis.approval_date}")
        
    try:
        choice = int(input("\nPlease enter the number of the thesis to set the defense date (0 to return): "))
        if choice == 0:
            return
        
        if 1 <= choice <= len(defendable_theses):
            selected_thesis = defendable_theses[choice - 1]
            
            defense_date_str = input("Please enter the defense date (YYYY-MM-DD format): ")
            try:
                defense_date_obj = datetime.datetime.strptime(defense_date_str, "%Y-%m-%d").date()
                if defense_date_obj < datetime.date.today():
                    print("The defense date cannot be in the past.")
                    return
            except ValueError:
                print("Invalid date format.")
                return

            print("\nSelect Internal Reviewer:")
            department_professors = get_professors_by_department(professor_obj.department, professor_obj.user_id)
            if not department_professors:
                print("No professors are available in your department for review.")
                return

            for i, prof in enumerate(department_professors):
                print(f"{i+1}. {prof['name']} (Review Capacity: {prof['review_capacity'] - prof['review_load']})")

            internal_reviewer_choice = int(input("Please enter the number of the internal reviewer: "))
            internal_reviewer = department_professors[internal_reviewer_choice - 1]

            print("\nSelect External Reviewer:")
            external_reviewer_choice = int(input("Please enter the number of the external reviewer: "))
            external_reviewer = department_professors[external_reviewer_choice - 1]

            selected_thesis.status = "آماده دفاع"
            selected_thesis.defense_date = defense_date_str
            selected_thesis.reviewers = {
                "internal_reviewer_id": internal_reviewer['id'],
                "external_reviewer_id": external_reviewer['id']
            }
            
            professors_data = load_data('professors.json')
            for prof in professors_data:
                if prof['id'] == internal_reviewer['id']:
                    prof['review_load'] += 1
                elif prof['id'] == external_reviewer['id']:
                    prof['review_load'] += 1
            
            theses_data = load_data('theses.json')
            for i, thesis in enumerate(theses_data):
                if thesis['id'] == selected_thesis.thesis_id:
                    theses_data[i] = selected_thesis.to_dict()
                    break
            
            save_data(theses_data, 'theses.json')
            save_data(professors_data, 'professors.json')

            print("\nDefense date and reviewers have been successfully set.")
            print("Thesis status changed to 'Ready for Defense'.")
        else:
            print("Invalid number.")
    except (ValueError, IndexError):
        print("Invalid input.")


def student_menu(student_obj):
    while True:
        print("\n--- Student Menu ---")
        print("1. Request Thesis Course")
        print("2. View Request Status")
        print("3. Submit Defense Request")
        print("4. Search Thesis Repository")
        print("5. Logout")
        
        choice = input("Please enter your choice: ")
        
        if choice == '1':
            request_thesis_course(student_obj)
        elif choice == '2':
            view_thesis_requests(student_obj)
        elif choice == '3':
            submit_defense_request(student_obj)
        elif choice == '4':
            search_theses()
        elif choice == '5':
            print("Logged out successfully.")
            break
        else:
            print("Invalid option. Please try again.")

def professor_menu(professor_obj):
    while True:
        print("\n--- Professor Menu ---")
        print("1. Review Thesis Course Requests")
        print("2. View Supervised Theses")
        print("3. Manage Defense Requests")
        print("4. Record Final Thesis Grade")
        print("5. Search Thesis Repository")
        print("6. Logout")
        
        choice = input("Please enter your choice: ")
        
        if choice == '1':
            manage_thesis_requests(professor_obj)
        elif choice == '2':
            view_supervised_theses(professor_obj)
        elif choice == '3':
            manage_defense_requests(professor_obj)
        elif choice == '4':
            record_final_grade(professor_obj)
        elif choice == '5':
            search_theses()
        elif choice == '6':
            print("Logged out successfully.")
            break
        else:
            print("Invalid option. Please try again.")


def search_theses():
    print("\n--- Search Thesis Repository ---")
    theses_data = load_data('theses.json')
    if not theses_data:
        print("No theses have been registered in the system.")
        return
        
    print("Searchable fields: (1.Title, 2.Abstract, 3.Keywords, 4.Author, 5.Supervisor, 6.Year/Semester, 7.Reviewers)")
    search_term = input("Please enter your search term: ")
    
    found_theses = []
    
    for thesis_info in theses_data:
        if 'id' in thesis_info:
            thesis_info['thesis_id'] = thesis_info.pop('id')
        thesis_obj = Thesis(**thesis_info)

        match_found = False
        
        if search_term.lower() in thesis_obj.title.lower():
            match_found = True
        
        if 'files' in thesis_obj.files and 'abstract' in thesis_obj.files['abstract'] and search_term.lower() in thesis_obj.files['abstract'].lower():
            match_found = True

        if 'files' in thesis_obj.files and 'keywords' in thesis_obj.files['keywords']:
            for keyword in thesis_obj.files['keywords']:
                if search_term.lower() in keyword.lower():
                    match_found = True
                    break
        
        if search_term.lower() in get_student_name(thesis_obj.student_id).lower():
            match_found = True

        course_info = get_course_info(thesis_obj.course_id)
        if course_info:
            prof_name = get_professor_name(course_info['professor_id'])
            if search_term.lower() in prof_name.lower():
                match_found = True
        
        if thesis_obj.reviewers:
            internal_rev_name = get_professor_name(thesis_obj.reviewers.get('internal_reviewer_id'))
            external_rev_name = get_professor_name(thesis_obj.reviewers.get('external_reviewer_id'))
            if search_term.lower() in internal_rev_name.lower() or search_term.lower() in external_rev_name.lower():
                match_found = True

        if match_found:
            found_theses.append(thesis_obj)

    if not found_theses:
        print("No results were found for your search term.")
        return

    print(f"\n{len(found_theses)} results found:")
    for i, thesis in enumerate(found_theses):
        print(f"\n#{i+1}:")
        print(f"  - Title: {thesis.title}")
        print(f"  - Author: {get_student_name(thesis.student_id)}")
        
        course_info = get_course_info(thesis.course_id)
        if course_info:
            print(f"  - Year and Semester: {course_info['year']} - {course_info['semester']}")
            print(f"  - Supervisor: {get_professor_name(course_info['professor_id'])}")

        if thesis.defense_result:
            print(f"  - Defense Result: {thesis.defense_result}")
            print(f"  - Final Grade: {thesis.grades.get('final_grade', 'Not Recorded')}")
        print("-" * 20)
        
def login():
    print("\n--- Login ---")
    user_id = input("Please enter your user ID: ")
    password = input("Please enter your password: ")
    
    logged_in_user = authenticate_user(user_id, password)
    
    if logged_in_user:
        print(f"Login successful. Welcome, {logged_in_user.name}!")
        if isinstance(logged_in_user, Student):
            student_menu(logged_in_user)
        elif isinstance(logged_in_user, Professor):
            professor_menu(logged_in_user)
    else:
        print("Incorrect user ID or password.")


def authenticate_user(user_id, password):
    students_data = load_data('students.json')
    for student_info in students_data:
        if student_info['id'] == user_id and student_info['password'] == password:
            student_info['user_id'] = student_info.pop('id')
            return Student(**student_info)
            
    professors_data = load_data('professors.json')
    for prof_info in professors_data:
        if prof_info['id'] == user_id and prof_info['password'] == password:
            prof_info['user_id'] = prof_info.pop('id')
            return Professor(**prof_info)

    return None

def main_menu():
    while True:
        print("\n--- Main Menu ---")
        print("1. Login")
        print("2. Exit")
        
        choice = input("Please enter your choice: ")
        
        if choice == '1':
            login()
        elif choice == '2':
            print("Exiting the program.")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main_menu()