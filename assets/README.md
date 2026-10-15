# Skill 资源目录说明

`assets/` 用于存放 Skill 在生成结果时会复制、改写或引用的资源。

当前资源：

```text
assets/templates/
```

其中的文件是项目文档模板，不是当前项目的实际文档。使用时应复制到目标项目的 `docs/` 或 `records/` 目录，并根据项目情况填写。

首次使用请先阅读 `assets/templates/README.md`。

如果项目会长期使用 AI 助手，还应阅读：

```text
assets/templates/11_实施计划模板.md
assets/templates/12_记忆库使用说明.md
assets/templates/13_记忆库入口模板.md
```

前两者规定如何拆分和验证单个实施步骤、如何规划可选的 `memory-bank/`；后者可直接复制成项目的 `memory-bank/README.md`，用于声明唯一真相源和 AI 使用规则。

