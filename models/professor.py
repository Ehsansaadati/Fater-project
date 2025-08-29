from models.user import User

class Professor(User):
    def __init__(self, user_id, password, name, department, courses, guidance_capacity, review_capacity, guidance_load, review_load):
        super().__init__(user_id, password, name, department)
        self.courses = courses
        self.guidance_capacity = guidance_capacity
        self.review_capacity = review_capacity
        self.guidance_load = guidance_load
        self.review_load = review_load

    def to_dict(self):
        data = super().to_dict()
        data["courses"] = self.courses
        data["guidance_capacity"] = self.guidance_capacity
        data["review_capacity"] = self.review_capacity
        data["guidance_load"] = self.guidance_load
        data["review_load"] = self.review_load
        return data