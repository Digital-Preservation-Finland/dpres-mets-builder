"""Module for RightsStatementMetadata classes."""
from __future__ import annotations

import contextlib
from datetime import datetime, date

import premis
from lxml import etree

from mets_builder.metadata import (ComparableMixin, Metadata, MetadataFormat,
                                   MetadataType)


def _datetime_to_str(datetime_: date | datetime | str) -> str | None:
    """
    Convert date(time) to string while conserving the underlying time
    specification in the ISO 8601 string. For example, 'date' objects
    will not produce a time, but 'datetime' objects will.

    :returns: Date object as ISO 8601 string or None if None was provided
    """
    if datetime_ is None:
        return None

    with contextlib.suppress(AttributeError, TypeError):
        return datetime_.isoformat(timespec="seconds")  # datetime
    with contextlib.suppress(AttributeError):
        return datetime_.isoformat()  # date

    return str(datetime_)


class OtherRightsInformation(ComparableMixin):
    """Class for holding information about other rights"""

    def __init__(
        self,
        basis: str,
        start_date: datetime | str | None = None,
        end_date: datetime | str | None = None
    ):
        """Constructor for OtherRightsInformation

        :param basis: Basis for other rights
        :param start_date: Start date for the rights being asserted.
            Mandatory if 'end_date' is also provided.
        :param end_date: End date for the rights being asserted

        :raises ValueError: If 'end_date' is provided but 'end_date' is not
        """
        if end_date and not start_date:
            raise ValueError(
                "'start_date' has to be provided if 'end_date' is set"
            )

        self.basis = basis
        self.start_date = start_date
        self.end_date = end_date


class StatuteInformation(ComparableMixin):
    """Class holding information about statute rights"""

    def __init__(
        self,
        jurisdiction: str,
        citation: str,
        start_date: datetime | str | None = None,
        end_date: datetime | str | None = None
    ):
        """Constructor for StatuteInformation

        :param jurisdiction: Jurisdiction of the statute.
            ISO 3166-1 alpha-2 or alpha-3 country codes
            such as 'fi' or 'fin' are recommended.
        :param citation: Statute citation
        :param start_date: Start date for the rights being asserted.
            Mandatory if 'end_date' is also provided.
        :param end_date: End date for the rights being asserted.

        :raises ValueError: If 'end_date' is provided but 'end_date' is not
        """
        if end_date and not start_date:
            raise ValueError(
                "'start_date' has to be provided if 'end_date' is set"
            )

        self.jurisdiction = jurisdiction
        self.citation = citation
        self.start_date = start_date
        self.end_date = end_date


class RightsStatementMetadata(Metadata):
    """Class for representing rights statement metadata."""
    METADATA_TYPE = MetadataType.RIGHTS
    METADATA_FORMAT = MetadataFormat.PREMIS_RIGHTS
    METADATA_FORMAT_VERSION = "2.3"

    def __init__(
        self,
        basis: str,
        statute_informations: list[StatuteInformation] | None = None,
        other_rights_information: OtherRightsInformation | None = None,
        rights_identifier: str | None = None,
        rights_identifier_type: str | None = None,
        **kwargs
    ):
        """Constructor for RightsStatementMetadata class.

        Other arguments common to the Metadata class can be
        given here as well. See :meth:`Metadata.__init__` for details.

        :param basis: Rights basis
        :param statute_informations: List of statute informations concerning
            this rights statement
        :param other_rights_information: Additional rights information
            concerning this rights statement
        :param rights_identifier: The rights identifier value. If not given by
            the user, the identifier is generated automatically.
        :param rights_identifier_type: Type of the rights identifier.

        :raises ValueError: If 'rights_identifier_type' is provided
            without 'rights_identifier'
        """
        if not statute_informations:
            statute_informations = []

        self._set_rights_identifier_and_type(
            rights_identifier_type, rights_identifier
        )
        self.basis = basis
        self.statute_informations = statute_informations
        self.other_rights_information = other_rights_information

        super().__init__(
            metadata_type=self.METADATA_TYPE,
            metadata_format=self.METADATA_FORMAT,
            format_version=self.METADATA_FORMAT_VERSION,
            **kwargs
        )

    def _set_rights_identifier_and_type(self, identifier_type, identifier):
        """Resolve rights identifier and identifier type.

        If identifier is given, also identifier type must be declared by the
        user. If identifier is not given by the user rights identifier will
        be generated later during serialization.
        """
        if identifier and not identifier_type:
            raise ValueError(
                "Rights identifier type is not given, but rights identifier "
                "is."
            )

        if not identifier:
            identifier_type = "UUID"
            identifier = None

        self.rights_identifier_type = identifier_type
        self.rights_identifier = identifier

    def _vars(self):
        vars_ = super()._vars()

        vars_["statute_informations"] = tuple(self.statute_informations)

        return vars_

    def _to_xml_element_tree(self, state) -> etree._Element:
        """Serialize this metadata object to XML

        :returns: The root element of the XML document
        """
        child_elements = []

        if self.other_rights_information:
            child_elements += [
                premis.other_rights_information(
                    basis=self.other_rights_information.basis,
                    start_date=_datetime_to_str(
                        self.other_rights_information.start_date
                    ),
                    end_date=_datetime_to_str(
                        self.other_rights_information.end_date
                    )
                )
            ]

        for statute in self.statute_informations:
            child_elements.append(
                premis.statute_information(
                    citation=statute.citation,
                    jurisdiction=statute.jurisdiction,
                    start_date=_datetime_to_str(statute.start_date),
                    end_date=_datetime_to_str(statute.end_date)
                )
            )

        rights = premis.rights(
            statement_identifier_type=self.rights_identifier_type,
            statement_identifier_value=state.get_rights_identifier(self),
            basis=self.basis,
            child_elements=child_elements
        )

        return rights
