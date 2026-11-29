from gdo.base.GDO_Module import GDO_Module
from gdo.ui.GDT_Link import GDT_Link


class module_dog_website(GDO_Module):
    """
    The Dog Chatbot Website
    """
    def gdo_is_site_module(self) -> bool:
        return True

    def gdo_sitemap_entries(self) -> tuple[tuple[str, str], ...]:
        return (('/dog_website.impressum.html', 'Imprint'),)

    def gdo_load_scripts(self, page):
        self.add_css('css/impressum.css')

    def gdo_init_sidebar(self, page):
        page._bottom_bar.add_field(GDT_Link('impressum').href(self.href('impressum'))
                                   .text('mt_dog_website_impressum').icon('info'))

    def gdo_dependencies(self) -> list:
        return [
            'blackjack',
            'bootstrap5',
            'bridge',
            'contact',
            'discord',
            'irc',
            'login',
            'math',
            'perf',
            'register',
            'slapwarz',
            'telegram',
        ]
