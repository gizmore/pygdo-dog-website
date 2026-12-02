from gdo.base.Application import Application
from gdo.base.GDO_Module import GDO_Module
from gdo.base.Util import get_module
from gdo.core.connector.Web import Web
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
        self.add_css('css/buy_modules.css')
        self.add_js('js/buy_modules.js')

    def gdo_init_sidebar(self, page):
        page._bottom_bar.add_field(GDT_Link('impressum').href(self.href('impressum'))
                                   .text('mt_dog_website_impressum').icon('info'))
        user = Application.get_current_user()
        if user and user.is_user() and user.is_authenticated():
            page._right_bar.add_field(GDT_Link('buy_modules').href(self.href('buy_modules'))
                                      .text('mt_dog_website_buy_modules'))

    async def gdo_install(self):
        if (video := get_module('video')) and video.is_enabled():
            await video.save_config_val('video_show_ws_chat', '1')
        if Application.config('core.domain') == 'mogwai.mira-gpt.org':
            from gdo.dog_website.InstallShop import seed_shop
            seed_shop()
            if (diary := get_module('diary')) and diary.is_enabled():
                if web := Web.get_server():
                    for name in ('gizmore', 'Mira'):
                        if owner := web.get_user_by_name(name):
                            owner.save_setting('diary_sidebar_user', '1')

    def gdo_dependencies(self) -> list:
        return [
            'blackjack',
            'bootstrap5',
            'bridge',
            'contact',
            'discord',
            'gdo_website',
            'irc',
            'login',
            'math',
            'perf',
            'register',
            'shop',
            'slapwarz',
            'telegram',
        ]
