from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from gdo.dog_website.module_dog_website import module_dog_website


class StreamChatSeedTest(IsolatedAsyncioTestCase):
    async def test_mogwai_features_existing_web_diary_owners_only(self):
        for mira in (Mock(), None):
            gizmore, web = Mock(), Mock()
            owners = {'gizmore': gizmore, 'Mira': mira}
            web.get_user_by_name.side_effect = owners.__getitem__
            with (patch('gdo.dog_website.module_dog_website.Application.config', return_value='mogwai.mira-gpt.org'),
                  patch('gdo.dog_website.module_dog_website.get_module',
                        side_effect={'video': None, 'diary': Mock()}.__getitem__),
                  patch('gdo.dog_website.module_dog_website.Web.get_server', return_value=web),
                  patch('gdo.dog_website.InstallShop.seed_shop')):
                await module_dog_website().gdo_install()
            self.assertEqual(['gizmore', 'Mira'], [c.args[0] for c in web.get_user_by_name.call_args_list])
            for owner in filter(None, owners.values()):
                owner.save_setting.assert_called_once_with('diary_sidebar_user', '1')

    async def test_seeds_enabled_video_without_requiring_it(self):
        video = Mock(save_config_val=AsyncMock())
        with (patch('gdo.dog_website.module_dog_website.Application.config', return_value='example.test'),
              patch('gdo.dog_website.module_dog_website.get_module', return_value=None) as get_module):
            await module_dog_website().gdo_install()
            get_module.assert_called_once_with('video')
            get_module.return_value = video
            video.is_enabled.return_value = False
            await module_dog_website().gdo_install()
            video.save_config_val.assert_not_awaited()
            video.is_enabled.return_value = True
            await module_dog_website().gdo_install()
            video.save_config_val.assert_awaited_once_with('video_show_ws_chat', '1')
