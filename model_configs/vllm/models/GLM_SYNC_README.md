# GLM vLLM Ascend 典配说明

GLM-5.1 A3/950、GLM-5.2、GLM-5.3 和 GLM-5.3-Flash 典配参照 [vLLM Ascend v0.34.0rc 的 GLM-5.1](https://docs.vllm.ai/projects/ascend/zh-cn/v0.34.0rc/tutorials/models/GLM5.html)、[GLM-5.2](https://docs.vllm.ai/projects/ascend/zh-cn/v0.34.0rc/tutorials/models/GLM5.2.html) 和 [GLM-5.3-Flash](https://docs.vllm.ai/projects/ascend/zh-cn/v0.34.0rc/tutorials/models/GLM5.3-Flash.html) 部署示例转换为 Motor 配置。GLM-5.2 的该文档说明示例基于 releases/v0.30.0。配置为参考示例，部署前应根据硬件、镜像、权重、网络和负载调整，并验证启动、精度和性能。

- GLM-5.1 A2 保留历史配置：上游当前文档未提供对应的 A2 PD 示例，不能视为已按 0.34.0 验证。
- GLM-5 已在 vLLM Ascend v0.30.0 停止支持，保留的历史典配不适用于 0.34.0；请使用对应历史版本文档。
- GLM-5.2 和 GLM-5.3 常规目录使用 KV Cache Pool；`long_context/A3` 和 `long_context/A5` 分别为 1M 普通 PD 配置。每个目录内的 `env.json` 与 `user_config.json` 必须配套使用。
- PCP 大于 1 的 Mooncake V2 示例在 P、D 两侧显式设置 `prefill.pcp_size` 和 `decode.pcp_size`，因为本分支的 Motor 尚不会自动注入这些传输元数据。修改 P/D 并行拓扑时，必须同步修改两侧的这两个值；待自动注入修复合入后可依据实现重新核对。
- 这些配置尚未在目标硬件上验证；GLM-5.2、GLM-5.3 和 Flash 使用的池化连接器需在目标环境安装并配置对应 MemCache 服务。

- GLM-5.2/5.3 A3 与 950 池化 PD 两端显式选择 `dispatch_profile: trigger`，Mooncake 两端逐层传输；AscendStore 仅 Prefill 开启逐层池化，Decode 不启用逐层池化。A3 的 Prefill 预取 3 层，GLM-5.3 950 预取 4 层。端口由 Motor 运行时配置。该设置适用于支持 `dispatch_profile` 的 Motor 版本，无法替代现场推理验证。
