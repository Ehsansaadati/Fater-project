class Course:
    def __init__(self, course_id, title, professor_id, year, semester, capacity, resources, sessions, units):
        self.course_id = course_id
        self.title = title
        self.professor_id = professor_id
        self.year = year
        self.semester = semester
        self.capacity = capacity
        self.resources = resources
        self.sessions = sessions
        self.units = units
    
    def to_dict(self):
        """
        تبدیل شیء Course به یک دیکشنری برای ذخیره در JSON.
        """
        return {
            "id": self.course_id,
            "title": self.title,
            "professor_id": self.professor_id,
            "year": self.year,
            "semester": self.semester,
            "capacity": self.capacity,
            "resources": self.resources,
            "sessions": self.sessions,
            "units": self.units
        }