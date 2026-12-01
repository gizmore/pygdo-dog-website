from gdo.base.Method import Method
from gdo.core.GDT_Template import GDT_Template


class impressum(Method):
    def gdo_execute(self):
        return GDT_Template().template('dog_website', 'impressum.html', {
            'logo_url': self.gdo_module().www_path('img/itmb-logo.jpg'),
            'current_logo_url': self.gdo_module().www_path('img/itmb-logo-current.png'),
        })
