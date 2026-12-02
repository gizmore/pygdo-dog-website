from unittest import IsolatedAsyncioTestCase
from unittest.mock import MagicMock, patch

from gdo.base.Application import Application
from gdo.dog_website.InstallShop import PRODUCTS, seed_shop
from gdo.dog_website.module_dog_website import module_dog_website
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
from gdo.shop.GDO_ShopSlug import GDO_ShopSlug
from gdo.shop.SlugService import SlugService
from gdo.shop.module_shop import module_shop


class ShopSeedTest(IsolatedAsyncioTestCase):
    def test_core_module_lists_are_in_both_locales(self):
        products = {slug: texts for slug, _, _, _, texts in PRODUCTS}
        expected = {
            'pygdo-8-0-3-core': 'core, base, date, file, form, language, mail, message, net, table, ui, user',
            'phpgdo7': 'Core, Date, Form, Language, UI, User',
        }
        for slug, modules in expected.items():
            self.assertIn('Core Modules: ' + modules, products[slug]['en'][1].splitlines())
            self.assertIn('Core-Module: ' + modules, products[slug]['de'][1].splitlines())
        self.assertNotIn('Core Modules:', products['miraconnect']['en'][1])

    def test_github_repositories_are_in_both_locales(self):
        expected = {'pygdo-8-0-3-core': 'gizmore/pygdo', 'miraconnect': 'ChicoShi/mira-connect',
                    'phpgdo7': 'gizmore/phpgdo'}
        for slug, _, _, _, texts in PRODUCTS:
            if slug in ('kevin-mitblick', 'fuenf-kartons'):
                continue  # Local project, no published GitHub URL.
            for iso in ('de', 'en'):
                self.assertIn(f'GitHub: https://github.com/{expected[slug]}', texts[iso][1].splitlines())

    async def test_seed_runs_only_on_mogwai(self):
        for domain, expected in [('mogwai.mira-gpt.org', 1), ('other.test', 0)]:
            with (patch.object(Application, 'config', return_value=domain),
                  patch('gdo.dog_website.module_dog_website.get_module', return_value=None),
                  patch('gdo.dog_website.InstallShop.seed_shop') as seed):
                await module_dog_website().gdo_install()
                self.assertEqual(expected, seed.call_count)

    def test_fresh_shop_seeds_five_bilingual_products(self):
        created = {}

        def create_item(values):
            item = MagicMock()
            item.gdo_val.side_effect = values.get
            created[values['product_slug']] = (values, item)
            return item

        with (patch.object(module_shop, 'instance') as shop,
              patch.object(GDO_ShopProduct, 'table') as products,
              patch.object(GDO_ShopSlug, 'table') as slugs,
              patch.object(SlugService, 'create', side_effect=create_item)):
            products.return_value.get_by_vals.return_value = None
            slugs.return_value.get_by_vals.return_value = None
            seed_shop()

        self.assertEqual({'pygdo-8-0-3-core': '299.99', 'miraconnect': '14.49', 'phpgdo7': '600.00',
                          'kevin-mitblick': '4.95', 'fuenf-kartons': '4.95'},
                         {slug: values['product_price'] for slug, (values, _) in created.items()})
        for slug, (values, item) in created.items():
            with self.subTest(slug=slug):
                self.assertEqual('1', values['product_published'])
                self.assertNotIn('prod_after_paid', values)
                shop.return_value._seed_product_image.assert_any_call(item, slug)
                texts = {call.args[:2]: call.args[2] for call in item.set_translation.call_args_list}
                self.assertEqual(6, len(texts))
                for iso in ('de', 'en'):
                    self.assertEqual(values['product_name'], texts['product_name', iso])
                    self.assertTrue(texts['product_description', iso])
                    self.assertTrue(texts['product_long_description', iso])
                self.assertNotEqual(texts['product_long_description', 'de'],
                                    texts['product_long_description', 'en'])

    def test_seed_updates_existing_texts_and_respects_reserved_slug(self):
        existing = MagicMock()
        existing.gdo_val.side_effect = {'product_name': 'Custom title',
                                        'product_description': 'Existing short description',
                                        'product_long_description': 'Existing long description'}.get
        with (patch.object(module_shop, 'instance') as shop,
              patch.object(GDO_ShopProduct, 'table') as products,
              patch.object(GDO_ShopSlug, 'table') as slugs,
              patch.object(SlugService, 'create') as create):
            products.return_value.get_by_vals.side_effect = [existing] + [None] * (len(PRODUCTS) - 1)
            slugs.return_value.get_by_vals.side_effect = [None] + [object() for _ in PRODUCTS[2:]]
            seed_shop()
        new = create.call_args.args[0]
        create.assert_called_once()
        self.assertEqual('miraconnect', new['product_slug'])
        self.assertEqual('14.49', new['product_price'])
        self.assertIn('eigenständiges Produkt', new['product_long_description'])
        updated = existing.save_vals.call_args.args[0]
        self.assertEqual('PyGDOv8.0.3 Core', updated['product_name'])
        self.assertEqual({'product_name', 'product_description', 'product_long_description'}, set(updated))
        shop.return_value._seed_product_image.assert_any_call(existing, 'pygdo-8-0-3-core')
        translations = existing.set_translation.call_args_list
        self.assertEqual({(field, iso) for iso in ('de', 'en') for field in
                          ('product_name', 'product_description', 'product_long_description')},
                         {call.args[:2] for call in translations})
        self.assertIn(('product_long_description', 'en', updated['product_long_description']),
                      [call.args for call in translations])
