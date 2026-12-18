from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    municipality_id = fields.Many2one('res.country.state.municipality', 'Municipality')
    parish_id = fields.Many2one('res.country.state.municipality.parish', 'Parish')

    @api.model
    def _address_fields(self):
        address_fields = set(super(ResPartner, self)._address_fields())
        address_fields.add('municipality_id')
        address_fields.add('parish_id')
        return list(address_fields)

    @api.onchange('country_id', 'state_id')
    def _onchange_state_id_clear_municipality(self):
        for partner in self:
            if partner.municipality_id and (
                partner.municipality_id.state_id != partner.state_id
                or (partner.country_id and partner.municipality_id.state_id.country_id != partner.country_id)
            ):
                partner.municipality_id = False
                partner.parish_id = False

    @api.onchange('municipality_id')
    def _onchange_municipality_id_clear_parish(self):
        for partner in self:
            if partner.parish_id and partner.parish_id.municipality_id != partner.municipality_id:
                partner.parish_id = False

    @api.constrains('state_id', 'municipality_id', 'parish_id')
    def _check_dpt_hierarchy(self):
        """Ensure partner municipality belongs to state and parish belongs to municipality."""
        for partner in self:
            if partner.municipality_id:
                if not partner.state_id:
                    raise ValidationError(_(
                        "You must select a state before assigning municipality '%(municipality)s'.",
                        municipality=partner.municipality_id.display_name,
                    ))
                if partner.municipality_id.state_id != partner.state_id:
                    raise ValidationError(_(
                        "Municipality '%(municipality)s' does not belong to state '%(state)s'.",
                        municipality=partner.municipality_id.display_name,
                        state=partner.state_id.display_name,
                    ))
            if partner.parish_id:
                if not partner.municipality_id:
                    raise ValidationError(_(
                        "You must select a municipality before assigning parish '%(parish)s'.",
                        parish=partner.parish_id.display_name,
                    ))
                if partner.parish_id.municipality_id != partner.municipality_id:
                    raise ValidationError(_(
                        "Parish '%(parish)s' does not belong to municipality '%(municipality)s'.",
                        parish=partner.parish_id.display_name,
                        municipality=partner.municipality_id.display_name,
                    ))

