"""Tests for Nimly lock quirks."""

import pytest
from zha.quirks import DEVICE_REGISTRY
from zigpy.zcl import ClusterType

import zhaquirks
from zhaquirks.nimly import NIMLY
from zhaquirks.nimly.lock import (
    NimlyDoorLock,
    last_action_converter,
    last_action_source_converter,
    last_action_user_converter,
)

zhaquirks.setup()


def test_last_action_source_converter() -> None:
    """Test the last action source converter for Nimly Door Lock cluster."""
    assert last_action_source_converter(0x00020001) == "zigbee", (
        "Expected 'zigbee' for value 0x00010001"
    )
    assert last_action_source_converter(0x03010001) == "fingerprint", (
        "Expected 'fingerprint' for value 0x03010001"
    )
    assert last_action_source_converter(0x99010001) is None, (
        "Expected None for value 0x99010001"
    )


def test_last_action_converter() -> None:
    """Test the last action converter for Nimly Door Lock cluster."""
    assert last_action_converter(0x0A010001) == "lock", (
        "Expected 'lock' for value 0x0a010001"
    )
    assert last_action_converter(0x00020001) == "unlock", (
        "Expected 'unlock' for value 0x00020001"
    )
    assert last_action_converter(0x01030001) is None, (
        "Expected None for value 0x01030001"
    )


def test_last_action_user_converter() -> None:
    """Test the last action user converter for Nimly Door Lock cluster."""
    assert last_action_user_converter(0x01020001) == 1, (
        "Expected user ID 1 for value 0x01020001"
    )
    assert last_action_user_converter(0x02020010) == 16, (
        "Expected user ID 16 for value 0x02020010"
    )


@pytest.mark.parametrize("model", ["EasyFingerTouch", "NimlyPRO"])
def test_pin_code_is_not_an_entity(zigpy_device_from_v2_quirk, model: str) -> None:
    """The last used PIN code opens the door, so no entity may expose it."""
    device = zigpy_device_from_v2_quirk(
        NIMLY,
        model,
        endpoint_ids=[11],
        cluster_ids={11: {NimlyDoorLock.cluster_id: ClusterType.Server}},
    )
    entry = DEVICE_REGISTRY.match_entry(device)
    attributes = {
        getattr(metadata, "attribute_name", None)
        for metadata in entry.zha_device_factory.quirk_definition.entity_metadata
    }

    assert NimlyDoorLock.AttributeDefs.nimly_last_lock_unlock_source.name in attributes
    assert NimlyDoorLock.AttributeDefs.nimly_last_pin_code.name not in attributes
