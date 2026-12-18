from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestL10nVeDpt(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.country_alpha = cls.env['res.country'].create({
            'name': 'DPT Test Country Alpha',
            'code': 'XA',
        })
        cls.country_beta = cls.env['res.country'].create({
            'name': 'DPT Test Country Beta',
            'code': 'XB',
        })

        cls.state_alpha = cls.env['res.country.state'].create({
            'name': 'Estado Prueba',
            'code': 'EPA',
            'country_id': cls.country_alpha.id,
        })
        cls.state_beta = cls.env['res.country.state'].create({
            'name': 'Estado Prueba',
            'code': 'EPB',
            'country_id': cls.country_beta.id,
        })
        cls.state_aragua = cls.env['res.country.state'].create({
            'name': 'Aragua Test',
            'code': 'ART',
            'country_id': cls.country_alpha.id,
        })
        cls.state_carabobo = cls.env['res.country.state'].create({
            'name': 'Carabobo Test',
            'code': 'CBT',
            'country_id': cls.country_alpha.id,
        })

        cls.muni_sf_alpha = cls.env['res.country.state.municipality'].create({
            'name': 'San Francisco Test',
            'code': 'SFA',
            'state_id': cls.state_alpha.id,
        })
        cls.muni_sf_carabobo = cls.env['res.country.state.municipality'].create({
            'name': 'San Francisco Test',
            'code': 'SFC',
            'state_id': cls.state_carabobo.id,
        })
        cls.muni_lib_aragua = cls.env['res.country.state.municipality'].create({
            'name': 'Libertador Test',
            'code': 'LBA',
            'state_id': cls.state_aragua.id,
        })
        cls.muni_lib_carabobo = cls.env['res.country.state.municipality'].create({
            'name': 'Libertador Test',
            'code': 'LBC',
            'state_id': cls.state_carabobo.id,
        })

        cls.parish_sf_alpha = cls.env['res.country.state.municipality.parish'].create({
            'name': 'Parroquia Centro Test',
            'code': 'PCT',
            'municipality_id': cls.muni_sf_alpha.id,
        })
        cls.parish_sf_carabobo = cls.env['res.country.state.municipality.parish'].create({
            'name': 'Parroquia Centro Test',
            'code': 'PCC',
            'municipality_id': cls.muni_sf_carabobo.id,
        })
        cls.parish_parens = cls.env['res.country.state.municipality.parish'].create({
            'name': 'San José De Prueba (El Tigrito)',
            'code': 'SJP',
            'municipality_id': cls.muni_lib_aragua.id,
        })

    def test_municipality_display_name_and_name_search(self):
        Municipality = self.env['res.country.state.municipality']
        orphan = Municipality.new({'name': 'Sin Estado'})
        self.assertEqual(orphan.display_name, 'Sin Estado')

        self.assertEqual(
            self.muni_sf_carabobo.display_name,
            'San Francisco Test (Carabobo Test)',
        )
        self.assertEqual(
            self.muni_sf_carabobo.with_context(formatted_display_name=True).display_name,
            'San Francisco Test \t --Carabobo Test--',
        )

        # Exact search by composite display_name and state code must disambiguate
        for pattern, expected in [
            ('San Francisco Test (Carabobo Test)', self.muni_sf_carabobo),
            ('San Francisco Test (CBT)', self.muni_sf_carabobo),
            ('Libertador Test (ART)', self.muni_lib_aragua),
            ('Libertador Test (Aragua Test)', self.muni_lib_aragua),
        ]:
            with self.subTest(pattern=pattern):
                self.assertEqual(
                    Municipality.name_search(pattern, operator='='),
                    [(expected.id, expected.display_name)],
                )

        # Flexible search with ilike and list search with in
        self.assertEqual(
            Municipality.name_search('Libertador Test (Arag)', operator='ilike'),
            [(self.muni_lib_aragua.id, self.muni_lib_aragua.display_name)],
        )
        self.assertEqual(
            Municipality.name_search(['San Francisco Test (CBT)'], operator='in'),
            [(self.muni_sf_carabobo.id, self.muni_sf_carabobo.display_name)],
        )

        # Context state_id filtering
        self.assertEqual(
            Municipality.with_context(state_id=self.state_carabobo.id).name_search(
                'San Francisco Test', operator='='
            ),
            [(self.muni_sf_carabobo.id, self.muni_sf_carabobo.display_name)],
        )

    def test_parish_display_name_and_name_search(self):
        Parish = self.env['res.country.state.municipality.parish']
        orphan = Parish.new({'name': 'Parroquia Huérfana'})
        self.assertEqual(orphan.display_name, 'Parroquia Huérfana')

        self.assertEqual(
            self.parish_sf_carabobo.display_name,
            'Parroquia Centro Test (San Francisco Test, Carabobo Test)',
        )
        self.assertEqual(
            self.parish_sf_carabobo.with_context(formatted_display_name=True).display_name,
            'Parroquia Centro Test \t --San Francisco Test, Carabobo Test--',
        )

        for pattern, expected in [
            ('Parroquia Centro Test (San Francisco Test, Carabobo Test)', self.parish_sf_carabobo),
            ('Parroquia Centro Test (SFC, CBT)', self.parish_sf_carabobo),
            ('Parroquia Centro Test (SFA)', self.parish_sf_alpha),
            ('San José De Prueba (El Tigrito) (Libertador Test, Aragua Test)', self.parish_parens),
        ]:
            with self.subTest(pattern=pattern):
                self.assertEqual(
                    Parish.name_search(pattern, operator='='),
                    [(expected.id, expected.display_name)],
                )

        self.assertEqual(
            Parish.name_search(['Parroquia Centro Test (SFC, CBT)'], operator='in'),
            [(self.parish_sf_carabobo.id, self.parish_sf_carabobo.display_name)],
        )
        self.assertEqual(
            Parish.with_context(municipality_id=self.muni_sf_alpha.id).name_search(
                'Parroquia Centro Test', operator='='
            ),
            [(self.parish_sf_alpha.id, self.parish_sf_alpha.display_name)],
        )
        self.assertEqual(
            Parish.with_context(state_id=self.state_carabobo.id).name_search(
                'Parroquia Centro Test', operator='='
            ),
            [(self.parish_sf_carabobo.id, self.parish_sf_carabobo.display_name)],
        )

    def test_partner_dpt_constrains_and_onchange(self):
        Partner = self.env['res.partner']

        # Valid hierarchy succeeds
        partner = Partner.create({
            'name': 'DPT Valid Partner',
            'country_id': self.country_alpha.id,
            'state_id': self.state_carabobo.id,
            'municipality_id': self.muni_sf_carabobo.id,
            'parish_id': self.parish_sf_carabobo.id,
        })
        self.assertEqual(partner.municipality_id, self.muni_sf_carabobo)
        self.assertEqual(partner.parish_id, self.parish_sf_carabobo)

        # Municipality without state
        with self.assertRaises(ValidationError):
            Partner.create({
                'name': 'DPT Invalid No State',
                'country_id': self.country_alpha.id,
                'municipality_id': self.muni_sf_carabobo.id,
            })

        # Municipality from another state
        with self.assertRaises(ValidationError):
            Partner.create({
                'name': 'DPT Invalid Mismatch State',
                'country_id': self.country_alpha.id,
                'state_id': self.state_aragua.id,
                'municipality_id': self.muni_sf_carabobo.id,
            })

        # Parish without municipality
        with self.assertRaises(ValidationError):
            Partner.create({
                'name': 'DPT Invalid No Municipality',
                'country_id': self.country_alpha.id,
                'state_id': self.state_carabobo.id,
                'parish_id': self.parish_sf_carabobo.id,
            })

        # Parish from another municipality
        with self.assertRaises(ValidationError):
            Partner.create({
                'name': 'DPT Invalid Mismatch Municipality',
                'country_id': self.country_alpha.id,
                'state_id': self.state_carabobo.id,
                'municipality_id': self.muni_lib_carabobo.id,
                'parish_id': self.parish_sf_carabobo.id,
            })

        # Onchange clears child fields when parent changes
        draft = Partner.new({
            'name': 'DPT Onchange Partner',
            'country_id': self.country_alpha.id,
            'state_id': self.state_carabobo.id,
            'municipality_id': self.muni_sf_carabobo.id,
            'parish_id': self.parish_sf_carabobo.id,
        })
        draft.municipality_id = self.muni_lib_carabobo
        draft._onchange_municipality_id_clear_parish()
        self.assertFalse(draft.parish_id)

        draft.parish_id = self.parish_sf_carabobo
        draft.municipality_id = self.muni_sf_carabobo
        draft.state_id = self.state_aragua
        draft._onchange_state_id_clear_municipality()
        self.assertFalse(draft.municipality_id)
        self.assertFalse(draft.parish_id)

    def test_partner_import_load_disambiguation_and_validation(self):
        Partner = self.env['res.partner']

        # Successful disambiguated import using composite display names
        result = Partner.load(
            ['name', 'state_id', 'municipality_id', 'parish_id'],
            [
                [
                    'Imported Disambiguated State Partner',
                    'Estado Prueba (XB)',
                    '',
                    '',
                ],
                [
                    'Imported Disambiguated Partner',
                    'Carabobo Test (XA)',
                    'San Francisco Test (Carabobo Test)',
                    'Parroquia Centro Test (San Francisco Test, Carabobo Test)',
                ],
            ],
        )
        self.assertEqual(result['messages'], [])
        self.assertEqual(len(result['ids']), 2)
        imported_state = Partner.browse(result['ids'][0])
        self.assertEqual(imported_state.state_id, self.state_beta)
        imported = Partner.browse(result['ids'][1])
        self.assertEqual(imported.state_id, self.state_carabobo)
        self.assertEqual(imported.municipality_id, self.muni_sf_carabobo)
        self.assertEqual(imported.parish_id, self.parish_sf_carabobo)

        # Verify Venezuelan seed data disambiguation in load()
        ve_result = Partner.load(
            ['name', 'state_id', 'municipality_id'],
            [
                [
                    'Imported VE Disambiguated Bolivar Partner',
                    'Bolívar (VE)',
                    'Sucre (Bolívar)',
                ],
                [
                    'Imported VE Disambiguated Falcon Partner',
                    'Falcón (VE)',
                    'San Francisco (Falcón)',
                ],
            ],
        )
        self.assertEqual(ve_result['messages'], [])
        self.assertEqual(len(ve_result['ids']), 2)
        ve_partner_bol = Partner.browse(ve_result['ids'][0])
        self.assertEqual(ve_partner_bol.state_id, self.env.ref('l10n_ve_dpt.est_ve_BOL'))
        self.assertEqual(ve_partner_bol.municipality_id, self.env.ref('l10n_ve_dpt.mun_ve_BOL_SUC'))
        ve_partner_fal = Partner.browse(ve_result['ids'][1])
        self.assertEqual(ve_partner_fal.state_id, self.env.ref('l10n_ve_dpt.est_ve_FAL'))
        self.assertEqual(ve_partner_fal.municipality_id, self.env.ref('l10n_ve_dpt.mun_ve_FAL_SFR'))

        # Inconsistent state/municipality pair fails cleanly with validation error
        invalid_result = Partner.load(
            ['name', 'state_id', 'municipality_id'],
            [[
                'Imported Invalid Hierarchy Partner',
                'Aragua Test (XA)',
                'San Francisco Test (Carabobo Test)',
            ]],
        )
        self.assertFalse(invalid_result['ids'])
        self.assertTrue(any(msg.get('type') == 'error' for msg in invalid_result['messages']))
        self.assertFalse(Partner.search([('name', '=', 'Imported Invalid Hierarchy Partner')]))
