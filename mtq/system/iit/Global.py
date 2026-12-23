from dataclasses import dataclass
from enum import Enum
from abc import abstractmethod

@dataclass(frozen=True)
class TypeIIT:
    code: str
    description: str

    def __str__(self): return self.description

    def __repr__(self):
        return (
            f"TypeIIT(code='{self.code}', "
            f"description='{self.description}')"
        )

@dataclass(frozen=True)
class TypeCodeIIT(TypeIIT):
    
    def __int__(self): return int(self.code)

class EnumTypeIIT(Enum):

    @classmethod
    def from_code(cls, code):
        for item in cls:
            try:
                if isinstance(item.value, TypeCodeIIT):
                    if int(item.code) == int(code): return item
                else:
                    if item.code == str(code): return item
            except: pass
        return None

    @classmethod
    def from_description(cls, description:str):
        return next(
            (item for item in cls if item.value.description.lower() == description.lower().strip()),
            None
        )

    @classmethod
    def from_value(cls, value):
        if isinstance(value, cls): return value
        if enum_type := cls.from_code(value): return enum_type
        if enum_type := cls.from_description(str(value)): return enum_type
        for item in cls:
            if str(item) == str(value): return item
    
        raise ValueError(f"Type invalide! {cls.name()} : {value}")

    def __str__(self): return f"[{self.code}] - {self.description}"

    def __repr__(self): return f"[{self.code}] - {self.description}"

    def __int__(self): return int(self.code)

    @property
    def code(self): return self.value.code

    @property
    def description(self): return self.value.description

    @abstractmethod
    def name(self): pass
