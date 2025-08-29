from models.user import User

class Student(User):
    def __init__(self, user_id, password, name, department, thesis_requests):
        super().__init__(user_id, password, name, department)
        self.thesis_requests = thesis_requests

    def to_dict(self):
        data = super().to_dict()
        data["thesis_requests"] = self.thesis_requests
        return data