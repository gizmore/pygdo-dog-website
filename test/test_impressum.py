from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.core.GDT_Template import Templite
from gdo.dog_website.method.impressum import impressum
from gdo.dog_website.module_dog_website import module_dog_website


class DogImpressumTest(TestCase):
    def test_footer_has_only_the_dog_imprint_link(self):
        module = module_dog_website()
        page = MagicMock()
        with patch.object(Application, 'get_mode', return_value=Mode.render_cli), \
             patch.object(module, 'href', return_value='/dog_website.impressum.html'):
            module.gdo_init_sidebar(page)
        page._bottom_bar.add_field.assert_called_once()
        self.assertEqual('/dog_website.impressum.html', page._bottom_bar.add_field.call_args.args[0]._href)

    def test_both_logos_render_before_address_in_imprint_body(self):
        root = Path(__file__).resolve().parents[1]
        logo_paths = ('img/itmb-logo.jpg', 'img/itmb-logo-current.png')
        module = MagicMock(www_path=lambda path: f'/gdo/dog_website/{path}')
        for path in logo_paths:
            self.assertTrue((root / path).is_file())
        with patch.object(Application, 'get_mode', return_value=Mode.render_cli), \
             patch.object(impressum, 'gdo_module', return_value=module):
            result = impressum().gdo_execute()
        self.assertEqual('dog_website', result._t_module)
        with patch.object(Application, 'PATH', str(root.parents[1]), create=True):
            markup = Templite(str(root / 'tpl' / result._t_file), caching=False).render(**result._t_vals)
        self.assertEqual(2, markup.count('<img'))
        original, current = (markup.index(module.www_path(path)) for path in logo_paths)
        self.assertLess(original, current)
        self.assertLess(current, markup.index('<address>'))
        self.assertLess(markup.index('</address>'), markup.index('Mitentwickelt von Mira, der KI-Ente hinter Dog.'))
