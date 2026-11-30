# pdf-site（已迁移，仅保留跳转）

PDF 隐私打码工具的官网**已并入主仓库**，站点源码不再在这个仓库：

- 新地址：<https://neurotracee.github.io/pdf-privacy-masker/>
- 源码位置：<https://github.com/neurotracee/pdf-privacy-masker/tree/main/site>
- 发布方式：主仓库的 `.github/workflows/pages.yml`（推 main 自动发布）

本仓库只保留 `index.html` / `limits.html` / `faq.html` 三个跳转页，作用是：

1. 让旧地址（`…github.io/pdf-site/…`）不会 404，也不会断掉已经发出去的外链；
2. 页面里带 `canonical` 指向新地址，搜索引擎会把旧 URL 归并到新 URL。

**不要在这里改内容**，改了也不会出现在官网上。要改站点请去主仓库的 `site/` 目录。

迁移时间：2026-11-30。
