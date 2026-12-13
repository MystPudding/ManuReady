# Contributing · 参与贡献

Start with the [English guide](README.md) or [中文指南](README.zh-CN.md). Check existing issues before opening a new one. Keep each pull request focused on one problem.

先查阅现有议题，每次提交解决一个问题。欢迎修正规则、补充测试、改进可访问性和文档。

1. Fork the repository and work on a branch. 从个人分支开发。
2. Reproduce the issue with synthetic data only. Add a regression test under `tests/`. 使用虚构材料复现并补充回归测试。
3. Run `python -m unittest` from the project root. For UI work, test light and dark themes, narrow layouts, and the sample export. 界面修改需验证两种主题、窄屏与示例报告导出。
4. Run `git diff --check`. Include test results, limitations and redacted screenshots in the pull request. 提交前检查差异并说明测试结果和已知限制。

For journal changes, cite the publisher URL, article type, date and counting exclusions. Preserve the distinction between suggested and mandatory limits. Do not copy entire guides or proprietary ranking tables.

期刊规则须标明官方链接、稿型、核对日期、计数范围及软硬限制。请勿复制整份指南或受限分区表。提交前核实分享权限，勿提交真实稿件、带有身份标识的报告或密钥。

Contributions are submitted under [Apache-2.0](LICENSE). 贡献遵循同一许可。See [conduct](CODE_OF_CONDUCT.md) and [security reporting](SECURITY.md).
