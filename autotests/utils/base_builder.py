from copy import deepcopy

class BaseBuilder:
    def __init__(self):
        self.payload = {}

    def without(self, field: str):
        self.payload.pop(field, None)
        return self

    def build(self) -> dict:
        return deepcopy(self.payload)