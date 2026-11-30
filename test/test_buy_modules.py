import os
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.date.Time import Time
from gdo.dog_website.GDT_GDOCores import GDT_GDOCores
from gdo.dog_website.RepositoryReadme import readme_intro
from gdo.dog_website.method.buy_modules import active_modules, buy_modules, matrix_rows, preview_selection
from gdo.gdo_website.GDO_GDOMod import GDO_GDOMod
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses
from gdo.gdo_website.InstallGDOMods import InstallGDOMods


ROWS = {'7': ('video', 'pygdo-video', 'https://github.com/mira-gpt/pygdo-video',
              {'monthly': Decimal('2.50'), 'yearly': Decimal('20.00'), 'lifetime': None},
              'mira', 'MIT')}


class BuyModulesTest(TestCase):
    def setUp(self):
        self.enterContext(patch.object(Application.STORAGE, 'mode', Mode.render_html, create=True))

    def test_core_selector_keys_and_labels(self):
        field = GDT_GDOCores()
        self.assertEqual({'phpgdo': 'PHPGDOv7', 'pygdo': 'PyGDOv8'}, field.init_choices())
        self.assertEqual('pygdo', field.get_val())

    def test_core_gate_keeps_matrix_visible_and_uses_selected_core(self):
        method = buy_modules().input('core', 'phpgdo')
        method._env_user = Mock(get_id=Mock(return_value='20'))
        method.t = lambda key, args: key
        with (patch.object(GDT_GDOCores, 'render_form', return_value='SELECTOR'),
              patch.object(Application, 'get_request_method', return_value='GET'),
              patch('gdo.dog_website.method.buy_modules.active_modules', return_value={'pygdo': 'pygdo.core'}),
              patch('gdo.dog_website.method.buy_modules.matrix_rows', return_value=ROWS) as rows,
              patch('gdo.dog_website.method.buy_modules.readme_intro', return_value='Fast <video> streams.')):
            output = method.gdo_execute().render_html()
        rows.assert_called_once_with('phpgdo')
        self.assertIn('dog_buy_core_required', output)
        self.assertIn('shop.product.phpgdo7.html', output)
        self.assertIn('aria-label="video" disabled', output)
        self.assertIn('2.50 EUR', output)
        self.assertIn('mira-gpt', output)
        repo_url = 'https://github.com/mira-gpt/pygdo-video'
        self.assertIn(f'<td><a href="{repo_url}">pygdo-video</a></td>', output)
        self.assertIn(f'<dd><a href="{repo_url}">{repo_url}</a></dd>', output)
        self.assertIn('--- n/a ---', output)
        self.assertIn('data-repo-popup="dog-repo-7"', output)
        self.assertIn('<dialog id="dog-repo-7"', output)
        self.assertIn('<dd>Mira</dd>', output)
        self.assertIn('<dd>MIT</dd>', output)
        self.assertIn('<th scope="col">dog_buy_repo_license</th>', output)
        self.assertIn('<td>MIT</td>', output)
        self.assertIn('Fast &lt;video&gt; streams.', output)

    def test_readme_preview_takes_first_prose_paragraph_from_module_directory(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / 'pygdo'
            for core, folder in [('pygdo', root / 'gdo'), ('phpgdo', root.parent / 'phpgdo' / 'GDO')]:
                module = folder / 'demo'
                module.mkdir(parents=True)
                (module / 'README.md').write_text(
                    'Project title\n=============\n\n[![badge](badge.png)](https://example.com)\n\n'
                    '<!-- not displayed -->\n\nFirst **paragraph** with a [link](https://example.com).\n'
                    'Wrapped line.\n\nSecond paragraph.\n', encoding='utf-8')
                with patch.object(Application, 'file_path', return_value=str(root)):
                    self.assertEqual('First paragraph with a link. Wrapped line.', readme_intro(core, 'demo'))
                    self.assertEqual('', readme_intro(core, '../demo'))
                    (folder / 'external').symlink_to(module, target_is_directory=True)
                    self.assertEqual('', readme_intro(core, 'external'))

    def test_preview_never_accepts_owned_unavailable_or_unlisted_items(self):
        self.assertEqual(({'7': 'monthly'}, Decimal('2.50')),
                         preview_selection({'7': ['monthly']}, ROWS, {}, True))
        for pick, owned, core in (
                ({'7': ['monthly']}, {}, False),
                ({'7': ['monthly']}, {'pygdo-video': 'pygdo.video'}, True),
                ({'7': ['lifetime']}, {}, True),
                ({'8': ['monthly']}, {}, True),
                ({'7': {'a': ['monthly']}}, {}, True),
                ({'7': ['monthly', 'yearly']}, {}, True)):
            with self.subTest(pick=pick, owned=owned, core=core), self.assertRaises(ValueError):
                preview_selection(pick, ROWS, owned, core)

    @skipUnless(os.environ.get('SHOP_MYSQL_TEMP_TEST') == '1', 'requires isolated MySQL test config')
    def test_catalog_and_active_license_queries(self):
        Application.init_test(os.getcwd())
        db = Application.db()
        if not db or Application.config('db.name') != 'pygdo_test':
            self.skipTest('isolated pygdo_test database unavailable')
        original = db.query
        with patch.object(db, 'query', side_effect=lambda query, *args, **kwargs:
                          original(query.replace('CREATE TABLE IF NOT EXISTS ', 'CREATE TEMPORARY TABLE ', 1),
                                   *args, **kwargs)):
            for cls in (GDO_GDOMod, GDO_ITMB_Module, GDO_ITMB_UserLicenses):
                db.create_table(cls.table())
                self.addCleanup(original, f'DROP TEMPORARY TABLE IF EXISTS {cls.gdo_table_name()}')
        for repo, name in [('pygdo', 'core'), ('pygdo-video', 'video')]:
            GDO_ITMB_Module.blank({'mod_id': repo, 'mod_fqmn': 'pygdo.' + name, 'mod_family': 'pygdo',
                                  'mod_code_lang': 'py', 'mod_github_url': f'https://github.com/gizmore/{repo}'}).insert()
            GDO_GDOMod.blank({'gdomod_framework': 'pygdo', 'gdomod_name': name, 'gdomod_monthly_price': '5.00'}).insert()
        GDO_ITMB_UserLicenses.blank({'ulic_owner': '1', 'ulic_itmb_module_id': 'pygdo'}).insert()
        GDO_ITMB_UserLicenses.blank({'ulic_owner': '1', 'ulic_itmb_module_id': 'pygdo-video',
                                     'ulic_valid_until': '2000-01-01 00:00:00'}).insert()
        GDO_ITMB_UserLicenses.blank({'ulic_owner': '2', 'ulic_itmb_module_id': 'pygdo-video'}).insert()
        with patch.object(Time, 'get_date_sec', return_value='2026-01-01 00:00:00'):
            self.assertEqual({'pygdo': 'pygdo.core'}, active_modules(1))
        self.assertEqual({}, matrix_rows('pygdo'))  # Legacy placeholders stay hidden.
        self.assertEqual(1, InstallGDOMods.seed_prices({'pygdo': [('pygdo-video', None, None, None)]}))
        self.assertEqual({}, matrix_rows('pygdo'))  # Explicitly unpriced modules stay hidden too.
        self.assertEqual(1, InstallGDOMods.seed_prices({'pygdo': [('pygdo-video', '2.50', None, None)]}))
        row_id, = matrix_rows('pygdo')
        row = matrix_rows('pygdo')[row_id]
        self.assertEqual(('video', 'pygdo-video', 'https://github.com/gizmore/pygdo-video'), row[:3])
        method = buy_modules().input(f'pick[{row_id}]', 'monthly')
        method._env_user = Mock(get_id=Mock(return_value='1'))
        method.t = lambda key, args: key
        with patch.object(Application, 'get_request_method', return_value='POST'):
            output = method.gdo_execute().render_html()
        self.assertIn('PHPGDOv7', output)
        self.assertIn('PyGDOv8', output)
        self.assertIn('dog_buy_total: <strong>2.50 EUR</strong>', output)
        self.assertIn('value="monthly" selected', output)
        self.assertEqual(1, InstallGDOMods.seed_prices({'pygdo': [('pygdo-video', 0.00, None, None)]}))
        rows = matrix_rows('pygdo')
        self.assertEqual(({row_id: 'monthly'}, Decimal('0.00')),
                         preview_selection({row_id: ['monthly']}, rows, {}, True))
        with patch.object(Application, 'get_request_method', return_value='GET'):
            output = method.gdo_execute().render_html()
        self.assertIn('dog_buy_free', output)
        self.assertIn('0.00 EUR', output)
        self.assertIn('--- n/a ---', output)
