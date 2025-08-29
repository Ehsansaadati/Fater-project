class User:
    def __init__(self, user_id, password, name, department):
        self.user_id = user_id
        self.password = password
        self.name = name
        self.department = department

    def to_dict(self):
        return {
            "id": self.user_id,
            "password": self.password,
            "name": self.name,
            "department": self.department
        }