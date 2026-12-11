# Copyright (c) Huawei Technologies Co., Ltd. 2026. All rights reserved.
# MindIE is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#         http://license.coscl.org.cn/MulanPSL2
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
# See the Mulan PSL v2 for more details.

import json
from pathlib import Path

import pytest

from motor.config.node_manager import NodeManagerConfig


@pytest.mark.parametrize(
    "env_path, expected",
    [
        (None, "/usr/local/Ascend/Motor/conf/mmc-local-inprocess.conf"),
        ("/mounted/memcache/mmc-local-inprocess.conf", "/mounted/memcache/mmc-local-inprocess.conf"),
    ],
)
def test_memcache_config_path_ignores_legacy_json_value(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, env_path: str | None, expected: str
) -> None:
    monkeypatch.setenv("ROLE", "decode")
    if env_path is None:
        monkeypatch.delenv("MMC_LOCAL_CONFIG_PATH", raising=False)
    else:
        monkeypatch.setenv("MMC_LOCAL_CONFIG_PATH", env_path)
    path = tmp_path / "user_config.json"
    kv_config = {"backend": "memcache", "local_config_path": "/legacy/mmc-local-inprocess.conf"}
    path.write_text(json.dumps({"kv_cache_store_config": kv_config}), encoding="utf-8")

    config = NodeManagerConfig.from_json(str(path))

    assert config.kv_cache_store_config.local_config_path == expected


def test_glm53_a5_layerwise_example_selects_trigger_for_both_roles() -> None:
    """The pooled layerwise recipe must select the D-triggered P/D protocol explicitly."""
    config_path = Path(__file__).resolve().parents[2] / "model_configs/vllm/models/glm_5.3/A5/user_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for role in ("prefill", "decode"):
        engine = config[f"motor_engine_{role}_config"]
        assert engine["dispatch_profile"] == "trigger"
        connectors = engine["engine_config"]["kv_transfer_config"]["kv_connector_extra_config"]["connectors"]
        assert connectors[0]["kv_connector"] == "MooncakeConnectorV2"
        assert connectors[0]["kv_connector_extra_config"]["use_layerwise"] is True
        assert "concurrent_engine_sync" in NodeManagerConfig._infer_dispatch_capabilities(engine)
        assert "prefill_handoff_decode" not in NodeManagerConfig._infer_dispatch_capabilities(engine)
    prefill_store = config["motor_engine_prefill_config"]["engine_config"]["kv_transfer_config"][
        "kv_connector_extra_config"
    ]["connectors"][1]["kv_connector_extra_config"]
    decode_store = config["motor_engine_decode_config"]["engine_config"]["kv_transfer_config"][
        "kv_connector_extra_config"
    ]["connectors"][1]["kv_connector_extra_config"]
    assert prefill_store["use_layerwise"] is True
    assert prefill_store["layerwise_prefetch_layers"] == 4
    assert decode_store["use_layerwise"] is False


@pytest.mark.parametrize(("model", "hardware"), [("glm_5.2", "A3"), ("glm_5.2", "A5"), ("glm_5.3", "A3")])
def test_glm_layerwise_examples_explicitly_select_trigger(model: str, hardware: str) -> None:
    """Keep P/D dispatch consistent with the Mooncake layerwise transport."""
    config_path = (
        Path(__file__).resolve().parents[2] / "model_configs/vllm/models" / model / hardware / "user_config.json"
    )
    config = json.loads(config_path.read_text(encoding="utf-8"))
    for role in ("prefill", "decode"):
        engine = config[f"motor_engine_{role}_config"]
        assert engine["dispatch_profile"] == "trigger"
        connectors = engine["engine_config"]["kv_transfer_config"]["kv_connector_extra_config"]["connectors"]
        assert connectors[0]["kv_connector"] == "MooncakeConnectorV2"
        assert connectors[0]["kv_connector_extra_config"]["use_layerwise"] is True
        assert "concurrent_engine_sync" in NodeManagerConfig._infer_dispatch_capabilities(engine)
