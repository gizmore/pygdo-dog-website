from decimal import Decimal, InvalidOperation

from gdo.base.Application import Application
from gdo.base.Method import Method
from gdo.base.Result import ResultType
from gdo.base.Util import html
from gdo.base.util.href import href
from gdo.date.Time import Time
from gdo.dog_website.GDT_GDOCores import GDT_GDOCores
from gdo.dog_website.RepositoryReadme import readme_intro
from gdo.gdo_website.GDO_GDOMod import GDO_GDOMod
from gdo.gdo_website.GDO_ITMB_Module import GDO_ITMB_Module
from gdo.gdo_website.GDO_ITMB_UserLicenses import GDO_ITMB_UserLicenses
from gdo.gdo_website.InstallGDOMods import InstallGDOMods
from gdo.message.GDT_HTML import GDT_HTML


TERMS = ('monthly', 'yearly', 'lifetime')
CORE_PRODUCTS = {'phpgdo': 'phpgdo7', 'pygdo': 'pygdo-8-0-3-core'}


def matrix_rows(core):
    prices = GDO_GDOMod.table()
    inventory = GDO_ITMB_Module.gdo_table_name()
    columns = ', '.join(f'gdomod_{term}_price' for term in TERMS)
    query = (prices.select(f'gdomod_id, gdomod_name, mod_id, mod_github_url, mod_maintainer, mod_licenses, '
                           f'gdomod_prices_placeholder, {columns}')
             .join(f"LEFT JOIN {inventory} ON mod_fqmn=CONCAT(gdomod_framework, '.', gdomod_name)")
             .where(f'gdomod_framework={prices.quote(core)}')
             .order('gdomod_name, gdomod_id'))
    rows = {}
    for row_id, name, module, url, maintainer, license_text, placeholder, *values in query.exec().iter(ResultType.ROW):
        if str(placeholder) == '1' or not InstallGDOMods.is_priceable(core, name):
            continue
        amounts = dict(zip(TERMS, map(valid_price, values)))
        if any(price is not None for price in amounts.values()):
            rows[str(row_id)] = (name, module, InstallGDOMods.github_url(url), amounts, maintainer, license_text)
    return rows


def valid_price(value):
    try:
        price = Decimal(str(value))
    except InvalidOperation:
        return None
    return price if price.is_finite() and price >= 0 else None


def active_modules(owner):
    owner = int(owner)
    if owner <= 0:
        raise ValueError('Invalid license owner')
    licenses = GDO_ITMB_UserLicenses.table()
    inventory = GDO_ITMB_Module.gdo_table_name()
    query = (licenses.select('mod_id, mod_fqmn')
             .join(f'JOIN {inventory} ON mod_id=ulic_itmb_module_id')
             .where(f'ulic_owner={owner} AND (ulic_valid_until IS NULL'
                    f' OR ulic_valid_until>{licenses.quote(Time.get_date_sec())})'))
    return {row[0]: row[1] for row in query.exec().iter(ResultType.ROW)}


def preview_selection(raw, rows, owned, has_core):
    """Validate only submitted choices, and compute the total from stored prices."""
    if not isinstance(raw, dict):
        raise ValueError('Invalid module selection')
    picked = {}
    total = Decimal('0.00')
    for row_id, values in raw.items():
        if values == ['']:
            continue
        if (not has_core or not isinstance(values, list) or len(values) != 1
                or not isinstance(term := values[0], str) or term not in TERMS or row_id not in rows):
            raise ValueError('Invalid module selection')
        _, module, _, prices, _, _ = rows[row_id]
        price = prices[term]
        if not module or module in owned or price is None:
            raise ValueError('Unavailable module selection')
        picked[row_id] = term
        total += price
    return picked, total


class buy_modules(Method):
    """Browse the license matrix and preview an addition without buying it."""

    def gdo_connectors(self):
        return 'web'

    def gdo_needs_authentication(self):
        return True

    def gdo_user_type(self):
        return 'member,guest,link'

    def gdo_transactional(self):
        return False

    def gdo_parameters(self):
        return [GDT_GDOCores()]

    def gdo_execute(self):
        selector = self.parameter('core')
        core = selector.get_val()
        if core not in GDT_GDOCores.CORES:
            return self.err('dog_buy_invalid')
        owned = active_modules(self._env_user.get_id())
        has_core = f'{core}.core' in {name.casefold() for name in owned.values()}
        rows = matrix_rows(core)
        picked, total, invalid = {}, None, False
        if Application.get_request_method() == 'POST':
            try:
                picked, total = preview_selection(self._raw_args.get_val('pick', {}), rows, owned, has_core)
            except ValueError:
                invalid = True
        return GDT_HTML().html(self.render_matrix(selector, core, rows, owned, has_core, picked, total, invalid))

    def render_matrix(self, selector, core, rows, owned, has_core, picked, total, invalid):
        def label(key):
            return html(self.t(key, ()))

        base_url = href('dog_website', 'buy_modules')
        lang = html(Application.get_lang_iso())
        switch = (f'<form method="get" action="{html(base_url.split("?", 1)[0])}">'
                  f'<input type="hidden" name="_lang" value="{lang}">{selector.render_form()}'
                  f'<button type="submit">{label("dog_buy_switch")}</button></form>')
        warning = ''
        if not has_core:
            core_link = href('shop', 'product', positional=(CORE_PRODUCTS[core],))
            warning = (f'<p role="status"><strong>{label("dog_buy_core_required")}</strong> '
                       f'<a href="{html(core_link)}">{html(GDT_GDOCores.CORES[core])}</a></p>')
        if invalid:
            warning += f'<p role="alert">{label("dog_buy_invalid")}</p>'
        if total is not None:
            warning += f'<p role="status">{label("dog_buy_total")}: <strong>{total:.2f} EUR</strong></p>'

        headers = ('dog_buy_module', 'dog_buy_owner', 'dog_buy_repository', 'dog_buy_repo_license',
                   *(f'dog_buy_{term}' for term in TERMS), 'dog_buy_selection')
        head = ''.join(f'<th scope="col">{label(key)}</th>' for key in headers)
        body = []
        for row_id, (name, module, url, prices, maintainer, license_text) in rows.items():
            owner = html(url.split('/')[3]) if url else '—'
            repo = f'<a href="{html(url)}">{html(url.rsplit("/", 1)[-1])}</a>' if url else '—'
            popup_repo = f'<a href="{html(url)}">{html(url)}</a>' if url else '—'
            title = self.repo_popup(core, row_id, name, popup_repo, maintainer, license_text, label)
            if prices['monthly'] == 0 and prices['yearly'] is None and prices['lifetime'] is None:
                title += f' <small>({label("dog_buy_free")})</small>'
            price_cells = ''.join(f'<td>{prices[term]:.2f} EUR</td>' if prices[term] is not None
                                  else '<td>--- n/a ---</td>'
                                  for term in TERMS)
            if module in owned:
                choice = label('dog_buy_owned')
            elif module and any(price is not None for price in prices.values()):
                options = [f'<option value="">{label("dog_buy_none")}</option>']
                for term in TERMS:
                    if prices[term] is not None:
                        selected = ' selected' if picked.get(row_id) == term else ''
                        options.append(f'<option value="{term}"{selected}>{label(f"dog_buy_{term}")}</option>')
                disabled = '' if has_core else ' disabled'
                choice = (f'<select name="pick[{html(row_id)}]" aria-label="{html(name)}"{disabled}>'
                          f'{"".join(options)}</select>')
            else:
                choice = '—'
            body.append(f'<tr><th scope="row">{title}</th><td>{owner}</td><td>{repo}</td>'
                        f'<td>{html(license_text) if license_text else "—"}</td>'
                        f'{price_cells}<td>{choice}</td></tr>')
        if not body:
            body.append(f'<tr><td colspan="{len(headers)}">{label("dog_buy_empty")}</td></tr>')
        action = html(href('dog_website', 'buy_modules', f'&core={core}'))
        button = f'<button type="submit">{label("dog_buy_preview")}</button>' if has_core else ''
        return (f'<section class="dog-buy-modules">{switch}{warning}<p>{label("dog_buy_notice")}</p>'
                f'<form method="post" action="{action}"><div class="dog-buy-scroll">'
                f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
                f'{button}</form></section>')

    @staticmethod
    def repo_popup(core, row_id, name, repo, maintainer, license_text, label):
        popup_id = f'dog-repo-{html(row_id)}'
        team = GDO_ITMB_Module.MAINTAINERS.get(maintainer, '—')
        intro = readme_intro(core, name)
        license_info = (f'<dt>{label("dog_buy_repo_license")}</dt><dd>{html(license_text)}</dd>'
                        if license_text else '')
        description = html(intro) if intro else label('dog_buy_readme_unavailable')
        return (f'<button class="dog-buy-repo" type="button" data-repo-popup="{popup_id}" '
                f'aria-haspopup="dialog">{html(name)}</button>'
                f'<dialog id="{popup_id}" aria-labelledby="{popup_id}-title">'
                f'<h3 id="{popup_id}-title">{html(name)}</h3>'
                f'<dl><dt>{label("dog_buy_repository")}</dt><dd>{repo}</dd>'
                f'<dt>{label("dog_buy_maintainer")}</dt><dd>{html(team)}</dd>{license_info}</dl>'
                f'<h4>README</h4><p>{description}</p>'
                f'<button type="button" data-close-repo-popup autofocus>{label("dog_buy_close")}</button>'
                '</dialog>')
