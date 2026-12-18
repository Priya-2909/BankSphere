class Branch:
    def __init__(self, branch_id=None, branch_name="", city=""):
        self._branch_id = branch_id
        self._branch_name = branch_name
        self._city = city

    @property
    def branch_id(self): return self._branch_id
    @branch_id.setter
    def branch_id(self, value): self._branch_id = value

    @property
    def branch_name(self): return self._branch_name
    @branch_name.setter
    def branch_name(self, value): self._branch_name = value

    @property
    def city(self): return self._city
    @city.setter
    def city(self, value): self._city = value
