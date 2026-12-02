"""Mogwai catalogue texts and defaults for new products."""

from gdo.core.module_core import module_core
from gdo.shop.GDO_ShopProduct import GDO_ShopProduct
from gdo.shop.GDO_ShopSlug import GDO_ShopSlug
from gdo.shop.SlugService import SlugService
from gdo.shop.module_shop import module_shop

PYGDO_CORE_MODULES = ', '.join(('core', *module_core().gdo_dependencies()))
# PHPGDOv7: ModuleProviders::getCoreModuleNames().
PHPGDO_CORE_MODULES = 'Core, Date, Form, Language, UI, User'
PYGDO_GITHUB = 'https://github.com/gizmore/pygdo'
PHPGDO_GITHUB = 'https://github.com/gizmore/phpgdo'
MIRACONNECT_GITHUB = 'https://github.com/ChicoShi/mira-connect'


# Entries contain the slug, title, initial EUR price, source language and
# localized (short description, long description) pairs.
PRODUCTS = (
    ('pygdo-8-0-3-core', 'PyGDOv8.0.3 Core', '299.99', 'en', {
        'en': (
            'Lifetime PyGDO Core license and updates for one host.',
            'This purchase covers PyGDO Core and its updates for one host, without a fixed expiry. '
            'Where online checkout is available, buy while signed in so the confirmed payment can be linked '
            'to your account and the license can appear under My Licenses. This is a Core-only license: '
            'paid add-on modules are not included and are sold separately.'
            f'\n\nCore Modules: {PYGDO_CORE_MODULES}'
            f'\n\nGitHub: {PYGDO_GITHUB}',
        ),
        'de': (
            'Unbefristete PyGDO-Core-Lizenz samt Updates für einen Host.',
            'Der Kauf umfasst PyGDO Core und dessen Updates für einen Host, ohne festes Ablaufdatum. '
            'Wenn der Online-Kauf verfügbar ist, melde dich vor dem Kauf an, damit die bestätigte Zahlung '
            'deinem Konto zugeordnet werden kann und die Lizenz unter „My Licenses“ erscheint. '
            'Die Lizenz gilt nur für Core. Kostenpflichtige Zusatzmodule sind nicht enthalten und werden separat verkauft.'
            f'\n\nCore-Module: {PYGDO_CORE_MODULES}'
            f'\n\nGitHub: {PYGDO_GITHUB}',
        ),
    }),
    ('miraconnect', 'MiraConnect', '14.49', 'de', {
        'en': (
            'Connect your application to Mira. Includes €8.00 starting credit.',
            'MiraConnect is a separate product. Where online checkout is available, sign in before buying '
            'so the confirmed payment can be linked to your account. The purchase does not include a PyGDO or '
            'PHPGDO Core license or other paid GDO modules; those are separate products.'
            f'\n\nGitHub: {MIRACONNECT_GITHUB}',
        ),
        'de': (
            'Verbinde deine Anwendung mit Mira. Inklusive 8,00 € Startguthaben.',
            'MiraConnect ist ein eigenständiges Produkt. Wenn der Online-Kauf verfügbar ist, melde dich vor '
            'dem Kauf an, damit die bestätigte Zahlung deinem Konto zugeordnet werden kann. Eine PyGDO- oder '
            'PHPGDO-Core-Lizenz und andere kostenpflichtige GDO-Module sind nicht enthalten.'
            f'\n\nGitHub: {MIRACONNECT_GITHUB}',
        ),
    }),
    ('phpgdo7', 'PHPGDO7', '600.00', 'de', {
        'en': (
            'Perpetual single-seat license for PHPGDO7 Core.',
            'This purchase grants a perpetual single-seat license for PHPGDO7 Core. '
            'Where online checkout is available, buy while signed in so the confirmed payment can be linked '
            'to your account and the license can appear under My Licenses. Paid add-on modules are sold separately.'
            f'\n\nCore Modules: {PHPGDO_CORE_MODULES}'
            f'\n\nGitHub: {PHPGDO_GITHUB}',
        ),
        'de': (
            'Unbefristete Einzelplatzlizenz für PHPGDO7 Core.',
            'Der Kauf umfasst eine unbefristete Einzelplatzlizenz für PHPGDO7 Core. Wenn der Online-Kauf '
            'verfügbar ist, melde dich vor dem Kauf an, damit die bestätigte Zahlung deinem Konto zugeordnet '
            'werden kann und die Lizenz unter „My Licenses“ erscheint. Kostenpflichtige Zusatzmodule '
            'sind nicht enthalten und werden separat verkauft.'
            f'\n\nCore-Module: {PHPGDO_CORE_MODULES}'
            f'\n\nGitHub: {PHPGDO_GITHUB}',
        ),
    }),
    ('fuenf-kartons', 'Fünf Kartons und eine Maus', '4.95', 'de', {
        'de': ('Eine Maus. Fünf verdächtige Verpackungen.',
               'Ein kleines Suchspiel für den Linux-Desktop mit X11. Wähle einen Karton '
               'per Maus oder mit den Tasten 1–5, dann klickst du selbst. '
               'Zum Nachspielen am Tisch: fünf nummerierte Faltbögen auf A4. '
               'Digitales Spiel; kein physischer Versand.'),
        'en': ('One mouse. Five suspicious boxes.',
               'A hide-and-seek game for the Linux desktop with X11. Pick a box '
               'with the mouse or keys 1–5, then click it yourself. For the tabletop '
               'version, fold the five numbered A4 sheets. Digital game; no shipping.'),
    }),
    ('kevin-mitblick', 'Kevin Mitblick', '4.95', 'de', {
        'de': ('Ein Satz, noch nicht zu Ende. Zwei Blicke auf dieselbe Zeile.',
               'Du lässt den Cursor mitten im Gedanken blinken. Drei Absätze weiter oben steht das Wort, '
               'nach dem du suchst. Du scrollst zurück: „Mira, schau mal hier.“ '
               'Mit Mitblick hat dieses kleine „hier“ für dich und die KI denselben Ort. '
               'Mira kann den sichtbaren Text im freigegebenen Tab lesen, noch bevor du speicherst. '
               'Wie der Satz endet, ist deine Sache.\n\n'
               'Für PyCharm 2026.3 unter Linux. Digitales Produkt ohne Versand. '
               'Quakwork Yellow mit Faltbogen: Origami 2 – The Successor. '
               'Serviervorschlag: bei Kerzenschein. Der Wein ist optional.'),
        'en': ('One unfinished sentence. Two pairs of eyes on the same line.',
               'The cursor blinks halfway through a thought. Three paragraphs up is the word '
               'you were looking for. You scroll back. “Mira, look here.” '
               'With Mitblick, that little word “here” means the same place to you and the AI. '
               'Mira can read the passage in the tab you share, even before you save. '
               'How the sentence ends is up to you.\n\n'
               'For PyCharm 2026.3 on Linux. Digital product; no physical shipment. '
               'Quakwork Yellow fold-up carton: Origami 2 – The Successor. '
               'Serving suggestion: by candlelight. Wine optional.'),
    }),
)


def seed_product_texts(item, name, source, texts):
    short, long = texts[source]
    values = {'product_name': name, 'product_description': short, 'product_long_description': long}
    if changed := {field: value for field, value in values.items() if item.gdo_val(field) != value}:
        item.save_vals(changed)
    for iso, (short, long) in texts.items():
        item.set_translation('product_name', iso, name)
        item.set_translation('product_description', iso, short)
        item.set_translation('product_long_description', iso, long)


def seed_shop(only_slug=None):
    shop = module_shop.instance()
    for slug, name, price, source, texts in PRODUCTS:
        if only_slug is not None and slug != only_slug:
            continue
        short, long = texts[source]
        item = GDO_ShopProduct.table().get_by_vals({'product_slug': slug})
        if not item:
            if GDO_ShopSlug.table().get_by_vals({'slug_name': slug}):
                continue
            item = SlugService.create({
                'product_slug': slug, 'product_name': name, 'product_description': short,
                'product_long_description': long, 'product_price': price,
                'product_published': '1', 'product_catalogue': '1',
                'product_packaging': '0', 'product_needs_shipping': '0',
            })
        shop._seed_product_image(item, slug)
        seed_product_texts(item, name, source, texts)
