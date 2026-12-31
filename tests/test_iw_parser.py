"""Tests for WirelessEngine.parseIWoutput()."""

import pytest
from wirelessengine import WirelessEngine


def parse_network(channel, secondary, vht_width=None):
    lines = [
        "BSS 02:00:00:00:00:01(on wlan0)",
        "\tsignal: -50.00 dBm",
        "\tSSID: test",
        "\tHT capabilities:",
        "\t\tCapabilities: 0x9ef",
        "\t\t\tHT20/HT40",
        "\tHT operation:",
        f"\t\t * primary channel: {channel}",
        f"\t\t * secondary channel offset: {secondary}",
        f"\t\t * STA channel width: {'20 MHz' if secondary == 'no secondary' else 'any'}",
    ]
    if vht_width:
        lines += [
            "\tVHT operation:",
            f"\t\t * channel width: {vht_width}",
        ]
    (network,) = WirelessEngine.parseIWoutput("\n".join(lines)).values()
    return network


class TestChannelWidth:
    @pytest.mark.parametrize("channel, secondary, vht_width, bandwidth, channel_string", [
        (6, "no secondary", None, 20, "6"),
        (6, "above", None, 40, "6+10"),
        (11, "below", None, 40, "11+7"),
        (165, "no secondary", "0 (20 or 40 MHz)", 20, "165"),
        (36, "above", "0 (20 or 40 MHz)", 40, "36+40"),
        (36, "above", "1 (80 MHz)", 80, "36"),
        (36, "above", "2 (160 MHz)", 160, "36"),
        (36, "above", "3 (80+80 MHz)", 80, "36"),
    ])
    def test_channel_width(self, channel, secondary, vht_width, bandwidth, channel_string):
        network = parse_network(channel, secondary, vht_width)
        assert network.bandwidth == bandwidth
        assert network.getChannelString() == channel_string
