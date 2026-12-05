# ruff: noqa: ANN201, D100, D102, INP001, PT009, SLF001

import unittest
from unittest.mock import MagicMock, Mock, patch

from custom_components.eufy_sdk.button import EufySdkRefreshMapButton, async_setup_entry
from custom_components.eufy_sdk.const import SIGNAL_MAP_REQUEST

ROBOT = "T2292B0000000001"
CAMERA = "T8161P0000000001"


def _coordinator() -> Mock:
    coord = Mock()
    coord.data = {
        ROBOT: {"name": "Robovac", "capabilities": ["vacuum_clean"]},
        CAMERA: {"name": "Garden", "capabilities": ["camera", "battery"]},
    }
    return coord


class RefreshMapButtonTest(unittest.IsolatedAsyncioTestCase):
    """Vacuums get a Refresh map button that hands the ask to the map image."""

    async def test_only_vacuums_get_one(self):
        entry = Mock()
        entry.runtime_data.coordinator = _coordinator()
        added: list = []
        await async_setup_entry(Mock(), entry, added.extend)
        buttons = [e for e in added if isinstance(e, EufySdkRefreshMapButton)]
        self.assertEqual([b._sn for b in buttons], [ROBOT])
        self.assertEqual(buttons[0].unique_id, f"{ROBOT}_refresh_map")

    async def test_press_signals_the_map_image(self):
        button = EufySdkRefreshMapButton(_coordinator(), ROBOT)
        button.hass = MagicMock()
        with patch("custom_components.eufy_sdk.button.async_dispatcher_send") as send:
            await button.async_press()
        send.assert_called_once_with(button.hass, SIGNAL_MAP_REQUEST.format(ROBOT))


if __name__ == "__main__":
    unittest.main()
