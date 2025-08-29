class Thesis:
    def __init__(self, thesis_id, title, student_id, course_id, status, submission_date, 
                 approval_date=None, defense_date=None, files=None, reviewers=None, grades=None, defense_result=None):
        self.thesis_id = thesis_id
        self.title = title
        self.student_id = student_id
        self.course_id = course_id
        self.status = status
        self.submission_date = submission_date
        self.approval_date = approval_date
        self.defense_date = defense_date
        self.files = files if files is not None else {}
        self.reviewers = reviewers if reviewers is not None else {}
        self.grades = grades if grades is not None else {}
        self.defense_result = defense_result

    def to_dict(self):
        """
        تبدیل شیء Thesis به یک دیکشنری برای ذخیره در JSON.
        """
        return {
            "id": self.thesis_id,
            "title": self.title,
            "student_id": self.student_id,
            "course_id": self.course_id,
            "status": self.status,
            "submission_date": self.submission_date,
            "approval_date": self.approval_date,
            "defense_date": self.defense_date,
            "files": self.files,
            "reviewers": self.reviewers,
            "grades": self.grades,
            "defense_result": self.defense_result
        }