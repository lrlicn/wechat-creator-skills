# wechat-creator-skills

面向微信公众号创作者的模块化 AI skills 集合，解决标题、封面配图、正文排版、文末组件和发布检查等重复工作。

## Skills

| 目录 | 用途 |
| --- | --- |
| `wechat-title-lab` | 生成、比较和优化标题候选 |
| `wechat-cover-design` | 设计封面、正文配图和视觉方案 |
| `wechat-article-layout` | 生成可复制的公众号排版 HTML |
| `wechat-footer-builder` | 生成结束语、作者尾签和 CTA |
| `wechat-publish-check` | 检查资源、HTML 和发布风险 |

每个 skill 都是独立目录，包含自己的 `SKILL.md`。可以按需单独使用，不要求文章必须经过完整流水线。

## Skill Studio

仓库内置一个本地可视化工作台，用来查看 `test-output` 和各 skill 文件，预览 Markdown、HTML、图片，运行发布检查，并通过 GitHub 进行同步。

启动：

```powershell
node studio/server.js
```

打开 [http://127.0.0.1:4177](http://127.0.0.1:4177)。服务只监听本机地址。GitHub 面板使用 Fine-grained personal access token；令牌只在当前浏览器会话中使用，不写入仓库。

## 本地验证

在仓库根目录执行：

```powershell
python -X utf8 C:\Users\18237\.codex\skills\.system\skill-creator\scripts\quick_validate.py wechat-title-lab
python -X utf8 C:\Users\18237\.codex\skills\.system\skill-creator\scripts\quick_validate.py wechat-cover-design
python -X utf8 C:\Users\18237\.codex\skills\.system\skill-creator\scripts\quick_validate.py wechat-article-layout
python -X utf8 C:\Users\18237\.codex\skills\.system\skill-creator\scripts\quick_validate.py wechat-footer-builder
python -X utf8 C:\Users\18237\.codex\skills\.system\skill-creator\scripts\quick_validate.py wechat-publish-check
```

排版基础生成器：

```powershell
python wechat-article-layout/scripts/build_wechat_html.py input.md output.html
```

发布包静态扫描器：

```powershell
python wechat-publish-check/scripts/scan_publish_package.py --root <文章目录>
```

自动检查不能替代作者对事实、语气、版权和最终视觉效果的确认。公众号发布前仍需在 1440px、430px 和 375px 宽度下人工预览。

## 人工测试场景

以下测试可以在新的 Codex 对话中分别执行。将 `$skill-name` 替换为对应目录中的 skill 名称，并明确给出文章路径：

```text
Use $wechat-title-lab at D:\code\gzh\skills\wechat-title-lab to analyze D:\code\gzh\05-workhub\公众号发布稿.md and output three ranked title candidates with reasons.
Use $wechat-cover-design at D:\code\gzh\skills\wechat-cover-design to design a cover and body-image plan for D:\code\gzh\05-workhub\公众号发布稿.md.
Use $wechat-article-layout at D:\code\gzh\skills\wechat-article-layout to format D:\code\gzh\05-workhub\公众号发布稿.md as copyable WeChat HTML.
Use $wechat-footer-builder at D:\code\gzh\skills\wechat-footer-builder to create the ending components for D:\code\gzh\05-workhub\公众号发布稿.md.
Use $wechat-publish-check at D:\code\gzh\skills\wechat-publish-check to check the existing package at D:\code\gzh\05-workhub.
```

人工验收重点：输出是否遵守对应格式、是否引用真实内容、是否区分固定模板和动态判断、是否报告不确定事项，以及排版结果在手机宽度下是否需要人工调整。
