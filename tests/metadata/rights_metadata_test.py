"""Tests for rights metadata."""
from datetime import date, datetime, timezone
from pathlib import Path

import pytest
import xml_helpers

from mets_builder.metadata import (OtherRightsInformation,
                                   RightsStatementMetadata, StatuteInformation)
from mets_builder.metadata.rights_metadata import _datetime_to_str


def test_serialization():
    """Test serializing the rights statement object."""
    data = RightsStatementMetadata(
        rights_identifier="_4b312d1a-06be-483a-983c-a645f4a5ac0f",
        rights_identifier_type="preservation-rights",
        basis="fi-dpres-sensitive-data",
        statute_informations=[
            StatuteInformation(jurisdiction="fi", citation="this-reason"),
            StatuteInformation(
                jurisdiction="fi", citation="some other reason",
                start_date="2020-01-01",
                end_date="2022-01-01"
            )
        ],
        other_rights_information=OtherRightsInformation(
            basis="this and that law",
            start_date="2020-01-01",
            end_date="2022-01-01"
        )
    )

    result = xml_helpers.utils.serialize(
        data.to_xml_element_tree()
    ).decode("utf-8")

    expected_xml = Path(
        "tests/data/expected_rights_metadata.xml"
    ).read_text()

    assert result == expected_xml


def test_other_rights_information_start_date_required():
    """Test that 'start_date' is required if 'end_date' is provided"""
    with pytest.raises(ValueError) as exc:
        OtherRightsInformation(
            basis="this",
            end_date="2020-01-01"
        )

    assert "'start_date' has to be provided" in str(exc.value)


def test_statute_inforamtion_start_date_required():
    """Test that 'start_date' is required if 'end_date' is provided"""
    with pytest.raises(ValueError) as exc:
        StatuteInformation(
            jurisdiction="fi",
            citation="this and that",
            end_date="2020-01-01"
        )

    assert "'start_date' has to be provided" in str(exc.value)


@pytest.mark.parametrize(
    "date_,output",
    [
        (
            datetime(2025, 1, 1, 12, 0, 5, 1234, timezone.utc),
            # Resulting string is truncated to remove microseconds
            "2025-01-01T12:00:05+00:00"
        ),
        (
            date(2025, 1, 1),
            "2025-01-01"
        ),
        (
            # Strings are passed-is; we trust the user to provide
            # 'edftSimpleDate' compliant date strings and do not validate
            # them ourselves.
            "2025-??",
            "2025-??"
        )
    ]
)
def test_datetime_to_string(date_, output):
    assert _datetime_to_str(date_) == output
