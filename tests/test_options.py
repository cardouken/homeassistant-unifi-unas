from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send

from conftest import DOMAIN, ROOT_TOPIC, entry_data, setup_entry


def interval_publishes(mqtt_mock):
    return [
        (call.args[1], call.args[3])
        for call in mqtt_mock.async_publish.call_args_list
        if call.args[0] == f"{ROOT_TOPIC}/control/monitor_interval"
    ]


async def test_migration_moves_the_interval_to_options(hass, mqtt_mock, ssh):
    entry = await setup_entry(
        hass, scan_interval=5.0, last_deploy_version="0.9.7", last_cleanup_version="0.9.7"
    )
    assert entry.minor_version == 2
    assert entry.options == {"scan_interval": 5}
    assert not {"scan_interval", "last_deploy_version", "last_cleanup_version"} & set(entry.data)
    assert entry.data["mqtt_password"] == "x"
    assert interval_publishes(mqtt_mock) == [("5", True)]


async def test_interval_change_applies_without_a_reload(hass, mqtt_mock, ssh):
    entry = await setup_entry(hass)
    runtime = entry.runtime_data
    mqtt_mock.async_publish.reset_mock()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["data_schema"]({})["scan_interval"] == 5
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"scan_interval": 10.0}
    )
    await hass.async_block_till_done()

    assert entry.options == {"scan_interval": 10}
    assert interval_publishes(mqtt_mock) == [("10", True)]
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data is runtime
    assert len(ssh.instances) == 1


async def test_new_entries_keep_the_interval_in_options(hass, mqtt_mock, ssh):
    identity = {"sysid": "ea51", "serial": "0cea14c0c079"}
    with (
        patch(
            "custom_components.unifi_unas.config_flow.UNASProConfigFlow._probe_ssh",
            return_value=(None, identity),
        ),
        patch("custom_components.unifi_unas.config_flow.probe_mqtt", return_value=None),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        data = {key: value for key, value in entry_data().items() if key != "device_model"}
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {**data, "scan_interval": 15.0}
        )
        await hass.async_block_till_done()
    entry = result["result"]
    assert entry.options == {"scan_interval": 15}
    assert "scan_interval" not in entry.data
    assert entry.minor_version == 2


async def connection_state(hass, mqtt_mock, connected):
    mqtt_mock.connected = connected
    async_dispatcher_send(hass, mqtt.MQTT_CONNECTION_STATE, connected)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_broker_down_at_startup_publishes_the_interval_on_connect(hass, mqtt_mock, ssh):
    # issue 47: a failed publish after the platforms were forwarded left them orphaned
    mqtt_mock.connected = False
    mqtt_mock.async_publish.side_effect = HomeAssistantError("not connected")
    entry = await setup_entry(hass)
    assert entry.state is ConfigEntryState.LOADED
    assert interval_publishes(mqtt_mock) == []

    mqtt_mock.async_publish.side_effect = None
    await connection_state(hass, mqtt_mock, True)
    assert interval_publishes(mqtt_mock) == [("5", True)]

    await connection_state(hass, mqtt_mock, False)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await connection_state(hass, mqtt_mock, True)
    assert interval_publishes(mqtt_mock) == [("5", True)]


async def test_failed_interval_publish_does_not_fail_setup(hass, mqtt_mock, ssh, caplog):
    mqtt_mock.async_publish.side_effect = HomeAssistantError("not connected")
    entry = await setup_entry(hass)
    assert entry.state is ConfigEntryState.LOADED
    assert "Could not publish the monitor interval" in caplog.text
