"""Web UI layout (SOC Games design): header with brand and nav pills, tab rows under it, aria-current marking."""

import re
import unittest

from test_i18n import parse_dict, read, strip_comments
from test_ui_profile_roles import function_body


class UiLayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read("index.html")
        cls.css = read("app.css")
        cls.js = strip_comments(read("app.js"))
        i18n = read("i18n.js")
        cls.de = parse_dict(i18n, "de")
        cls.en = parse_dict(i18n, "en")

    def test_header_has_brand_pills_and_tools(self):
        header = self.html[self.html.index('<header class="topbar">'):self.html.index("</header>")]
        self.assertIn('class="brand" href="#/tickets"', header)
        self.assertIn('<svg width="26" height="26"', header)
        self.assertIn('data-i18n="app.brand"', header)
        nav = re.search(r'<nav class="mainnav" id="mainnav"[^>]*>(.*?)</nav>', header, re.S)
        self.assertTrue(nav)
        pills = re.findall(r'data-nav="([a-z-]+)"', nav.group(1))
        self.assertEqual(pills, ["tickets", "new", "reports", "admin"])
        self.assertIn('class="create-only" href="#/new"', nav.group(1))
        self.assertIn('id="nav-admin"', nav.group(1))
        for ident in ('id="global-search"', 'id="tenant-switch"', 'id="tenant-name"', 'id="user-name"',
                      'id="logout"'):
            self.assertIn(ident, header)
        self.assertNotIn("sidebar", self.html)
        self.assertNotIn("sidebar", self.js)

    def test_tab_rows_for_tickets_and_admin(self):
        tickets = re.search(r'<nav class="tabs" id="tabs-tickets"[^>]*>(.*?)</nav>', self.html, re.S).group(1)
        self.assertEqual(re.findall(r'data-nav="([a-z-]+)"', tickets), ["tickets", "mine", "unassigned", "all"])
        admin = re.search(r'<nav class="tabs" id="tabs-admin"[^>]*>(.*?)</nav>', self.html, re.S).group(1)
        self.assertEqual(re.findall(r'data-nav="([a-z-]+)"', admin),
                         ["users", "roles", "teams", "custom-fields", "webhooks", "audit", "pairing", "tenants"])
        self.assertIn('class="platform-only" href="#/admin/tenants"', admin)
        # the tab rows sit in the centred frame right above the render target
        shell = self.html.index('<div class="shell">')
        self.assertLess(shell, self.html.index('id="tabs-tickets"'))
        self.assertLess(self.html.index('id="tabs-admin"'), self.html.index('<main id="main"'))

    def test_active_pill_and_tab_use_aria_current(self):
        mark = function_body(self.js, "markNav")
        self.assertIn('a.setAttribute("aria-current", "page")', mark)
        self.assertIn('mark("#mainnav a", section)', mark)
        self.assertIn('mark(".tabs a", nav)', mark)
        self.assertIn("markNav(nav, r.path)", function_body(self.js, "route"))
        chrome = function_body(self.js, "setChrome")
        self.assertIn('each("#tabs-admin a"', chrome)
        self.assertIn('adminPill.setAttribute("href", firstAdmin.getAttribute("href"))', chrome)
        for rule in ("nav.tabs a[aria-current=page]", ".mainnav a[aria-current=page]", "max-width: 1240px",
                     ":focus-visible { outline: 3px solid var(--red)"):
            self.assertIn(rule, self.css)
        self.assertNotRegex(self.css, r"#1f5ea8|--blue")  # old palette is gone
        self.assertNotRegex(self.css, r"@import|url\(")  # no external fonts or assets

    def test_new_texts_exist_in_both_languages(self):
        for key in ("app.brand", "nav.main", "nav.ticket_views", "nav.admin_pages", "nav.new", "nav.administration"):
            self.assertIn(key, self.de, key)
            self.assertIn(key, self.en, key)
        self.assertEqual(self.de["nav.new"], "Neu")
        self.assertEqual(self.en["nav.new"], "New")
        self.assertEqual(self.de["nav.ticket_views"], "Ticket-Ansichten")
        self.assertEqual(sorted(self.de), sorted(self.en))


if __name__ == "__main__":
    unittest.main()
