from gdo.core.GDT_Enum import GDT_Enum


class GDT_GDOCores(GDT_Enum):
    CORES = {'phpgdo': 'PHPGDOv7', 'pygdo': 'PyGDOv8'}

    def __init__(self, name='core'):
        super().__init__(name)
        self.choices(self.CORES.copy()).not_null().initial('pygdo').label('dog_buy_core')
