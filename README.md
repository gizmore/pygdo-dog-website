# pygdo-dog-website
The PyGDO Dog Chatbot website. A pygdo module.

The footer links to `/dog_website.impressum.html`. The original and current ITMB
logos appear next to the contact details on that page. Review `tpl/impressum.html`
before publishing.

On `mogwai.mira-gpt.org`, the install hook seeds PyGDO Core, MiraConnect and
PHPGDO7. Maintain their default prices and German/English product copy in
[`InstallShop.py`](./InstallShop.py). Rerunning the seed updates the titles, short
and long descriptions, and DE/EN translations of these three products in place.
It fills missing covers but preserves product IDs, existing prices, checkout
actions and reserved slugs. The seed does not enable checkout or grant credits
or licenses.

For an existing installation, install the updated `language` module to create
`gdo_i18n`, migrate `shop` to add `product_long_description`, then run the
`dog_website` install hook. Take a database backup before the migration.

`/dog_website.buy_modules.html` lets signed-in users switch between PHPGDOv7
and PyGDOv8 and preview adding monthly, yearly or lifetime module licenses.
The matrix uses the GDO price catalog and shows repository owners and links from
the ITMB inventory. Only modules with at least one price are shown; missing
prices on visible rows are shown as `--- n/a ---`. The matrix
stays visible without a matching active Core license. In that case the
selection is disabled. Active module licenses cannot be selected again.
Tap a module name to see its GitHub link, maintainer, optional license label,
and the first prose paragraph of its local README. The page does not fetch
remote README files.
The preview calculates a total from stored prices and does not write orders,
debit credits, call PayPal, or change licenses.
