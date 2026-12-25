# Frontier model request · 25 December 2026

The user asked about Kimi K3, Qwen3.8-Max-0902, GLM-5.3,
Hy4-preview and DeepSeek. These are reasonable models to research for
capability, but the primary Kitty experiment runs on an M2 Pro with 32 GB
unified memory and has no paid compute authorization. None of the full
frontier checkpoints is an appropriate local routing benchmark under that
constraint. A general agent benchmark is not evidence of low false payment
triggers on Kitty chats.

| Model | Official evidence | Local decision |
| --- | --- | --- |
| [Kimi K3](https://huggingface.co/moonshotai/Kimi-K3) | Moonshot releases weights under its Kimi K3 License. The card lists roughly 2.8T parameters. | Full checkpoint is far beyond this Mac's memory. No API evaluation without a cost and privacy decision. |
| [Qwen3.8-Max-0902](https://docs.qwencloud.com/models/qwen3-8-max) | A QwenCloud snapshot. The related open [Qwen3.8-2.4T-A95B](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B) is text-only, 2.4T total, 95B active. | The named Max snapshot is an API model. The open checkpoint is too large locally. |
| [GLM-5.3](https://huggingface.co/zai-org/GLM-5.3) | Z.ai publishes weights under a GLM-5.3 license and documents multi-GPU deployment. | Full checkpoint requires more hardware than this Mac. Review license terms before any future deployment. |
| [Hy4-preview](https://huggingface.co/tencent/Hy4-preview) | Tencent lists Apache 2.0 weights with 770B total and 49B active parameters. | Too large for the local memory budget. |
| [DeepSeek-V3.2](https://huggingface.co/deepseek-ai/DeepSeek-V3.2) | DeepSeek publishes a roughly 685B parameter model. Smaller [R1 distilled models](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B) also exist. | Full V3.2 is too large. A distilled checkpoint could fit but needs a separate Kitty accuracy and latency case before download. |

A sparse mixture-of-experts model still needs access to its full weights.
Extreme disk offload would not meet Kitty's latency goal on this Mac.
Remote APIs would incur potential costs and send chat context off-device.
Continue with the local dataset and abstention work. If future data shows a
specific gap that justifies another checkpoint, compare one locally supported
candidate under the same protocol and inspect its official license first.
