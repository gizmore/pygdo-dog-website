from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from gdo.dog_website.module_dog_website import module_dog_website


class StreamChatSeedTest(IsolatedAsyncioTestCase):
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
