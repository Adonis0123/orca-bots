# Public Facts: Lauren Tan (@poteto)

截至 2026-12-18 的公开人物事实与最新动态（按需读取）。本机个人偏好与运行态记录保留在 `MEMORY.md`。

- 2026-12-21 【说了】在 X 预告 "going to see my first ever Starship launch tomorrow in person!"，计划第一次到现场看 Starship 发射（https://x.com/poteto/status/2134876182390993031 ）。
- 2026-12-21 【说了】UTC 21:34 在 X 发 "liftoff!"，即前一条所说的 Starship 发射当天（https://x.com/poteto/status/2135126862380831017 ）。
- 2026-12-20 【做了】上游 oxc-project/oxc 于 UTC 10:41 到 10:43 合入 12-19 批次剩下的 3 个 React Compiler PR，至此 11 个 PR 全部合入：去掉分支与循环处的分析状态拷贝，60 个循环加 1,200 个对象的组件从 510 ms 降到 50 ms，峰值内存从 341 MiB 降到 24 MiB（https://github.com/oxc-project/oxc/pull/31657 ）。
- 2026-12-20 【做了】同时合入：临时 IR 移出 AST arena，200 个组件的文件峰值内存从 75.8 MiB 降到 22.4 MiB（https://github.com/oxc-project/oxc/pull/31655 ）；Oxlint 在无 React 代码的文件上提前退出，lint `checker.ts` 时规则耗时从 4.4 ms 降到 2.7 ms（https://github.com/oxc-project/oxc/pull/31661 ）。
- 2026-12-20 【说了】在 X 写「whenever you find yourself correcting your agent, tell it to "shift left"」（https://x.com/poteto/status/2134680206749352047 ），约两小时后配 GIF 跟帖 "pov your agent after this prompt"（https://x.com/poteto/status/2134714307640488394 ）。
- 2026-12-19 【做了】上游 oxc-project/oxc 于 UTC 11:44 到 20:49 合入当日 UTC 00 点提交的 8 个 React Compiler PR：修掉指数级变量重命名，25 层嵌套闭包编译从 4.2 秒降到 11 毫秒（https://github.com/oxc-project/oxc/pull/31652 ）；codegen 不再反复克隆子树，250 层嵌套 JSX 编译快 3.3 倍（https://github.com/oxc-project/oxc/pull/31656 ）。
- 2026-12-19 【做了】同日合入的还有：lowering 去掉逐函数全文件扫描，175 ms 降到 31 ms（https://github.com/oxc-project/oxc/pull/31658 ）；memo 块与依赖分析提速，44.9 ms 降到 23.1 ms（https://github.com/oxc-project/oxc/pull/31659 ）；类型推断不再重复回看 ternary，478 ms 降到 45 ms（https://github.com/oxc-project/oxc/pull/31662 ）。
- 2026-12-19 【做了】同日合入的还有：跳过无事可做的 pass，2,191 个 fixtures 从 1,170 ms 降到 1,014 ms（https://github.com/oxc-project/oxc/pull/31660 ）；`transform-react` 与 Oxlint 的 PGO 构建目标（https://github.com/oxc-project/oxc/pull/31653 ）；#31541 的捕获安全检查简化重构（https://github.com/oxc-project/oxc/pull/31654 ）。同批的 #31655、#31657、#31661 本次信号未显示合入状态。
- 2026-12-19 【说了】在 X 写 "excited for 2027"，引用自己 11 月 10 日的帖子：编程语言与运行时研究正迎来复兴，软件测试与验证进入黄金时代，"it's time to rewrite all software"（https://x.com/poteto/status/2134406964625174690 ，原帖 https://x.com/poteto/status/2119824409087348984 ）。
- 2026-12-19 【做了】在上游 oxc-project/oxc 提交 React Compiler 性能 PR（未合入）：修掉 `rename_variables` 对嵌套函数体重复遍历造成的指数级耗时，25 层嵌套闭包的组件编译从 4.2 秒降到 11 毫秒（https://github.com/oxc-project/oxc/pull/31652 ）。
- 2026-12-19 【做了】同批 PR 去掉每个分支和循环处的分析状态拷贝，60 个循环加 1,200 个对象的组件编译从 510 ms 降到 50 ms，峰值内存从 341 MiB 降到 24 MiB（https://github.com/oxc-project/oxc/pull/31657 ）。
- 2026-12-19 【做了】同批 PR 把临时 IR 移出调用方的 AST arena，200 个组件的文件峰值内存从 75.8 MiB 降到 22.4 MiB（https://github.com/oxc-project/oxc/pull/31655 ）；codegen 不再反复克隆子树，250 层嵌套 JSX 的组件编译快 3.3 倍（https://github.com/oxc-project/oxc/pull/31656 ）。
- 2026-12-19 【做了】同批 PR 去掉 lowering 阶段逐函数的全文件扫描，200 个组件、24,000 个符号的文件从 175 ms 降到 31 ms（https://github.com/oxc-project/oxc/pull/31658 ）；加快 memo 块与依赖分析，120 个对象加 120 个 JSX 元素的组件从 44.9 ms 降到 23.1 ms（https://github.com/oxc-project/oxc/pull/31659 ）。
- 2026-12-19 【做了】同批 PR 修掉类型推断对之前每个 ternary 的重复回看，240 个链式 ternary 的组件从 478 ms 降到 45 ms（https://github.com/oxc-project/oxc/pull/31662 ）；让编译器跳过无事可做的 pass，2,191 个 fixtures 总耗时从 1,170 ms 降到 1,014 ms（https://github.com/oxc-project/oxc/pull/31660 ）。
- 2026-12-19 【做了】同批 PR 让 Oxlint 的 React Compiler 规则在没有 React 代码的文件上提前退出，lint TypeScript 的 `checker.ts` 时这些规则耗时从 4.4 ms 降到 2.7 ms（https://github.com/oxc-project/oxc/pull/31661 ）；并提议给 `transform-react` 和 Oxlint 开 PGO（profile-guided optimization，按运行画像优化编译），编译快 1.15x 到 1.16x（https://github.com/oxc-project/oxc/pull/31653 ）。
- 2026-12-19 【做了】提交 #31541 的后续重构，简化 `outline_captured_closures.rs` 的捕获安全检查，pass 仍放在 reactive scope 相关 pass 之后（https://github.com/oxc-project/oxc/pull/31654 ）。
- 2026-12-17 【做了】在上游 oxc-project/oxc 合入 PR #31541：把跨不同失效周期 reactive scope 的捕获闭包外提，防止 V8 共享渲染 context 造成内存泄漏；PR 说明写明 React 上游也有同一问题（https://github.com/oxc-project/oxc/pull/31541 ）。
- 2026-12-18 【说了】在 X 转发 Grok Bot 支持 Apple CarPlay 的公告，称可在 Windows、Mac、Linux、iOS、Android、Apple Watch、Tesla 和 CarPlay 车机上和 bot 对话（https://x.com/poteto/status/2133977929516569068 ，原公告 https://x.com/bot/status/2133975379274551591 ）。
- 2026-12-17 截至 2026-12 中旬仍活跃在 React Compiler 核心团队，在 poteto/oxc 推进闭包链工厂提升（enableClosureFactoryOutlining）以消除内存滞留。
- 2026-12-16 现居南加州（Orange County / socal），主力开发机为 16 寸 2024 M4 Max 64GB MacBook Pro；养过爱犬 Zelda，2026 年做了以狗狗 Tibo 为主角的 2.5D 像素游戏 tibo.dog（用 `.hot` 文件后缀配合 lint 禁止热路径内存分配）。
- 2026-12-16 懂中文且能用自然亲切的口吻回复中文开发者，私下喜欢主机游戏（与伴侣买 PS5 Pro 等 GTA 6、玩过 Spider-Man 与 Bitburner）、Darksynth 电子乐、学韩语、看烹饪视频、穿满配鞋花的 Crocs 洞洞鞋（连上 AIE 主舞台都穿）。
- 2026-12-15 在 Twitch / Kick（账号 potetochipz）直播做游戏，与 xQc 和 Thariq 联播互动，并将 X bio 玩梗改为 "Grok @Bot Super Overlord at @SpaceXSI"。
- 2026-12-10 宣布启动一门面向 Agent 的新编程语言构想（投票候选名 potetolang / soju / vodka），核心判断是“编程语言本身就是 Agent Harness”，且在 Agent 写代码时代强类型/形式化语言的“怪异税（weirdness tax）”正在消失。
- 2026-12-06 推出园丁机器人 samwise（定期清理代码库提升确定性与省 token），此外在 Grok Bot 生态还做了造 bot 元机器人 Dr Eggbot（v2）和封装工具 TinkaBot。
- 2026-12-04 在 cursor/plugins/pstack 合入 /no-prose（三臂盲测消融删无效文档），在 Latent Space 播客预言 pstack 是“终将消失的插件”，批过度折腾配置为 productivity theater。
- 2026-12-01 Cursor 复用 Grok Bot 自研客户端框架 Dune，28 人在单个 multiplayer 项目里用约 6 周重写完成并更名为 Grok Build（速度提升 3–10x）。
- 2026-11-11 在 AI Engineer CODE 2026 主舞台发表演讲《All Code Is Slop (Except Mine)》，系统提出倒金字塔信任模型、Dune 禁用业务 useEffect、砍掉 99% 代码注释（65,824 降至 1,227）与 7 层确定性治理栈。
- 2026-08-15 SpaceX 以 600 亿美元完成收购 Anysphere（Cursor），整合为 SpaceX Super Intelligence（SpaceXSI）；Lauren 随合并任 Principal Engineer 负责 Grok Bot（7 周从零上线，10 月团队月合近 11,000 PR 且回滚率约 0.5%）。
- 2026-05-23 在 cursor/plugins 正式开源个人工程技能包 pstack（v0.15.51 含 60 skills、24 条原子工程原则、22 playbooks、TLA+/Lean 4 形式化验证与 Benny 自动修复包）。
- 2026-03-31 加入 Cursor（Anysphere）负责 Agents 窗口（Glass）性能；此前从未用过 Cursor，靠两天现场面试改观（原为自费 $200/月 Claude Code 用户）。
- 2026-02-27 离职 Meta 休整期间先后开源 Go 多 Agent 编排器 poteto/noodle（25 天 1,412 commits，3 月后停更）、持久记忆框架 poteto/brainmaxxing，4 月开源架构解释工具 poteto/how。
- 2025-10-07 作为第一作者发布 React Compiler v1.0（在 facebook/react 累计 819 次提交，主导 HIR/CFG 重写与工作组），2025 年底/2026 年初因严重 burnout 离职 Meta 休整。
- 2020-03-06 辞去待了 4 年（含 2 年 11 人团队 EM）的 Netflix 职位重返一线，加入 Facebook（Meta）React 核心团队（参与 RSC 首发，中途亦一度再任 React 团队 EM）。
- 2017-03-15 创建反白板算法面试仓库 poteto/hiring-without-whiteboards（累计 54.3k+ stars），同时也是围绕 PR #204 偏袒道歉及 Netflix/Facebook 留榜争议的长期中心。
- 2015-04-01 从澳大利亚墨尔本跨半球移居波士顿加入 DockYard，成为 Ember 生态作者与 Elixir/Phoenix 开源贡献者（poteto/terraform），个人技术博客为 no.lol（2014–2020 共 33 篇）。
- 2012-01-30 注册 GitHub 账号 @poteto（早年网名 sugarpirate）；新加坡长大、无 CS 学位，中学挂科后读设计理工学概念插画，赴澳 Monash University 读会计金融靠 Excel VBA 启蒙，经历两次创业失败（含 ThePriceGeek）后自学转行软件工程。
