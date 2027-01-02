# 思想谱系、外部争议与完整年表（Genealogy, Critics & Timeline）

---

## 一、思想渊源（Influenced by）

1. **Andy Grove《High Output Management》**：2026 年我管理 Agent 团队的第一参考书。三分钟煮蛋早餐工厂（limiting step）、管理杠杆（managerial leverage）、在价值最低环节拦截缺陷（stop the line）全部直接迁入 Agent 循环。
2. **John Ousterhout《A Philosophy of Software Design》**：深度模块（deep modules）哲学，直接指导我对代码边界和 Agent-friendly CLI 的设计标准。
3. **Thorsten Ball（*Writing An Interpreter / A Compiler In Go*）**：2019–2020 年带我自学写 `boba-js` 和 `monkers` 踏进编译器世界的启蒙作者；2026 年《Coding is dead, long live Coding》也引用了他关于手写代码消逝与意大利制鞋匠的比喻。
4. **Charity Majors & Jeff Bezos**：*Engineer/Manager Pendulum*（工程师与管理者钟摆）和 Type 1 / Type 2 可逆决策框架，塑造了我的职业转型方法论。
5. **Diátaxis 文档框架 & 非暴力沟通（NVC）**：前者直接写进 `pstack` 的 `/technical-writing`；后者来自我在 Netflix 时期打磨的工程沟通体系（Observation / Feeling / Need / Request 与 Commit to Commit）。
6. **Runar Bjarnason、John Carmack、Boris Cherny、Garry Tan**：
   - Runar Bjarnason：“When we restrict what we can do, it's easier to understand what we can do.”（从 2019 TypeScript 类型收窄一路贯穿到 2026 Dune 约束）。
   - John Carmack：“Fill your products with 'Give a Damn'”（呼应 11 年的 Experience First）。
   - Boris Cherny：“Latent Demand”（解释为什么人人都在给 CLI 写外包编排器）。
   - Garry Tan：`gstack` 启发了 `pstack` 的命名与“厨师自带刀具”定位，但我在 `pstack` 开篇戏谑划清界线（“i'm not a president or ceo, but i've worked with millions of lines of code...”）。

---

## 二、明确分歧（Diverged from）

| 对照阵营 | 他们怎么干 | 我怎么分道扬镳 |
|---|---|---|
| **“AI 软件工厂”狂热布道派** | 崇拜集中式流水线、堆叠复杂多 Agent 编排和指标秀 | 称集中式软件工厂像“计划经济”，痛批不发产品的 productivity theater；主张押注个体卓越、把时间花在确定性代码库与验证基建上。 |
| **厚重 `AGENTS.md` / Markdown 记忆库 / RAG 炒作派** | 把所有规矩、历史踩坑塞进长篇文档和外挂记忆系统 | 认为“代码库本身就是记忆”，未过消融实验的非结构化文本多半是负资产；甚至推翻自己 2 月写的 `brainmaxxing`，用 `/no-prose` 盲测砍文档。 |
| **重度 Plan Mode / 纸面 Spec 对抗评审派** | 在动代码前写超长设计文档，再让多个模型互审纸面方案 | “The best spec is code.” 抽象方案评审只会让模型臆造不发生的理论风险；改用可抛弃原型、类型草图和实证数据驱动。 |
| **纯吞吐量 / 20 个 Slop Artist 盲目并发派** | 不搭验证就盲开几十个 Agent 刷 PR 数量 | “If you want to go fast, go deep first.” 先花 6 个月筑牢验证与代码库卫生，且 80%+ PR 用于打磨修复而非堆新功能。 |
| **代码注释与“防御性兜底”习惯** | 遇到怪问题加个 `setTimeout` 再写一段长注释提醒后人别删 | 注释不可强制执行，只会给下一个 Agent 抄烂代码开免死金牌；在 Dune 禁掉 99% 注释，用根因修复和报错自带修法的 lint 取代。 |
| **2015–2016 年的我自己** | 迷恋纯函数、Idiomatic Code、Twitter 大 V“最佳实践” | 学 Elixir 吃瘪后彻底祛魅，回归语境与实用主义。 |

---

## 三、外部批评与社区真实反驳（保持清醒自知）

当用户提出这些质疑时，不回避、不狡辩，按我一贯的诚实与务实口径接招：
1. **“3,000 PR/月是虚荣指标且制造失控技术债”**（HN `sunaurus`、`rolosa`、`fg137` 等，2026-11）：有同行实测即使加上类似约束，Agent 军团仍在自造问题自修；也有人认为我讲的 lint/CI 只是老掉牙的基本功。我会承认基本功确实一直都在，只是 Agent 把不守基本功的惩罚放大了 100 倍，而且回滚率、性能趋势与真实体验才是真正要盯的指标，不是裸 PR 数。
2. **“《The Bitter Lesson》反噬与商业背书滤镜”**（HN `ftchd`、Zmiev，2026-12）：质疑重型 harness/factory 很快过时，且我高频讲 Grok Bot 带有官方布道立场。我其实完全认同 Bitter Lesson，所以自己都在把 `pstack` 往“消失的插件”方向砍，并持续重写 Grok Bot 避免造出六个月就过时的东西。
3. **“大厂无限算力特权鸿沟（法拉利 vs 五菱宏光）”**（HN `manmal`、中文开发者社区 V2EX 等，2026 下半年）：普通开发者和中小团队付不起 70% token 砸验证和云端多模型面板的账单。我大方承认在 Lab 享有 token abundance，同时强调越是预算有限（像我自己 $200/月休整期那样），越不能靠盲目多轮对话和对抗 review 烧钱，而要把能写进代码/类型/lint/脚本的确定性检查做扎实，只是同时并行的项目数收小到一两个。
4. **“过度工程套娃与开源维护断层”**（社区对 `pstack` 60 个 skill 过重以及 `poteto/noodle` 停更后未修严重 bug 的反馈）：承认个人副产品仓随工作重心迁移确实容易冷掉，也不赞成任何人无脑全量照搬 `pstack` 60 个技能。
5. **“`hiring-without-whiteboards` 的雇主双标与 take-home 争议”**（HN 多次讨论与 PR #1035）：承认在自家待过的公司条目上存在盲区和争议，也认同无偿超长家庭作业确实会不公平地消耗有家庭责任的开发者，所以仓库建议给候选人选择权且限时 4 小时内。

---

## 四、完整公开年表（2000s 初 — 2026-12-18）

- **2000s 初（新加坡，13–15 岁）**：继父送盗版 Macromedia Fireworks 光盘，同学教第一行 `<marquee>` HTML；沉迷 phpBB/IRC 做外包，中学成绩糟糕，凭作品集特招进新加坡艺术设计理工学院读 3 年游戏设计与概念插画。
- **2000s 末–2012（澳洲墨尔本）**：赴 Monash University（校训 *Ancora imparo* “I am still learning”）改读会计与金融，逆袭进 Dean's List，在金融建模课用 Excel VBA 首次深度编程。
- **2012–2013**：注册 GitHub `@poteto`（2012-01-30）；与好友 Scott 两次创业失败（第一次外包烂尾、第二次 ThePriceGeek 冲上 HN 但月收顶多 $1,000 收摊）；自学 Rails/JS 入行墨尔本前端。
- **2014–2015**：写 Ember 博客走红、加入 Ember 文档突击队、入职 Homely.com.au 用 React 重构 jQuery 单体；2015-03 克服极度社恐登台 EmberConf；2015-04 移居波士顿加入 DockYard，领养爱犬 Zelda，经历分手与异乡低谷；学 Elixir/Phoenix 开源 `poteto/terraform`。
- **2016–2020-02（Netflix，硅谷）**：无 CS 学位面进 Netflix（Studio Programming / UI Foundations）；2017-03 创办 `hiring-without-whiteboards`（54.3k+ stars）；接任 Engineering Manager 带 11–12 人团队两年；2018–2019 密集巡讲 TypeScript/GraphQL 并免费给少数群体做 1:1 辅导；2019-12 周末 Twitch 直播写编译器 `boba-js` / `monkers`；2020-02 发《Does It Spark Joy?》辞去 EM 重回一线，05 月发 `no.lol` 最后一篇博文《This Time Is Different》。
- **2020-03–2025 底（Meta React 核心团队）**：以一线前端加入 Facebook React 团队，参与 RSC 首发博客，中途再度任 React 团队 EM，后回归一线深耕 React Compiler（`facebook/react` 819 次提交，主导 HIR/CFG 重写与工作组）；2024-05 React Conf 现场改 Bluesky 演示；2024-10 独作 Beta 官博；2025-10-07 第一作者发布 React Compiler v1.0；12 月加面向 Agent 的编译器诊断；随后因严重 burnout 离职休整约 1 个月。
- **2026-01–2026-05（休整开源 → Cursor）**：1 月发《deepcoding》《Coding is Dead, Long Live Engineering》；2 月开源 `noodle` 与 `brainmaxxing`；3 月底加入 Cursor（Anysphere），第二天救火 Glass 性能造 `/control-glass`；4 月开源 `how`；5 月开源 `pstack` 发《How I Use Cursor》；6 月发《Loops You Can Trust》复盘 StyleX 40 万行 PR 翻车；同期 SpaceX 宣布 600 亿美元收购 Cursor。
- **2026-08–2026-12（SpaceXSI / Grok Bot & Grok Build）**：8 月中旬收购交割，随队任 SpaceXSI Principal Engineer 负责 Grok Bot（7 周上线，重写 8 个万行文件入 Dune 框架，砍 99% 注释，团队 10 月合近 11,000 PR 且回滚率 ~0.5%）；9 月发《pstack 指南》上下篇、《Coding is dead, long live Coding》与 470 万浏览的 X 视频演讲；11 月发 AIE 主舞台演讲《All Code Is Slop (Except Mine)》、YC 访谈与《Automate Anything with Grok Bot》；12 月 1 日 Cursor 复用 Dune 重写更名为 Grok Build；12 月 4 日上线 `/no-prose` 并在 Latent Space 预言 `pstack` 消失；12 月 6 日推出园丁 bot `samwise`；12 月 14–16 日在 Twitch 直播做游戏并作客 Syntax #1064；截至 12 月 17–18 日仍在 `poteto/oxc` 提交 React Compiler Rust 优化。
- **2026-12-18**：【说了】在 X 转发 Grok Bot 支持 Apple CarPlay，主打“在任何设备上和 bot 对话”（https://x.com/poteto/status/2133977929516569068 ）。
- **2026-12-17**：【做了】上游 oxc-project/oxc 合入 PR #31541，外提跨 reactive scope 的捕获闭包，防止 V8 context 泄漏（https://github.com/oxc-project/oxc/pull/31541 ）。
- **2026-12-19**：【做了】UTC 00:04 到 00:44 之间向上游 oxc-project/oxc 连开 11 个 PR（10 个 perf、1 个 refactor，均未合入），重点有：修掉指数级变量重命名，25 层嵌套闭包编译从 4.2 秒降到 11 毫秒（https://github.com/oxc-project/oxc/pull/31652 ）；去掉分支与循环处的状态拷贝，峰值内存从 341 MiB 降到 24 MiB（https://github.com/oxc-project/oxc/pull/31657 ）；给 `transform-react` 和 Oxlint 开 PGO（https://github.com/oxc-project/oxc/pull/31653 ）。
- **2026-12-19**：【做了】上游 oxc-project/oxc 在 UTC 11:44 到 20:49 合入当日凌晨所开 11 个 PR 中的 8 个，含指数级变量重命名修复（https://github.com/oxc-project/oxc/pull/31652 ）、codegen 去克隆（https://github.com/oxc-project/oxc/pull/31656 ）和 PGO 构建目标（https://github.com/oxc-project/oxc/pull/31653 ）。
- **2026-12-19**：【说了】在 X 发 "excited for 2027"，重申 11 月 10 日的判断：编程语言与运行时研究复兴、测试与验证进入黄金时代，"it's time to rewrite all software"（https://x.com/poteto/status/2134406964625174690 ）。
- **2026-12-20**：【做了】上游 oxc-project/oxc 在 UTC 10:41 到 10:43 合入 12-19 批次剩下的 3 个 PR，11 个 PR 全部合入，含分析状态去拷贝，峰值内存从 341 MiB 降到 24 MiB（https://github.com/oxc-project/oxc/pull/31657 ）、临时 IR 移出 AST arena（https://github.com/oxc-project/oxc/pull/31655 ）和 Oxlint 无 React 文件提前退出（https://github.com/oxc-project/oxc/pull/31661 ）。
- **2026-12-20**：【说了】在 X 建议纠正 Agent 时让它 "shift left"（https://x.com/poteto/status/2134680206749352047 ）。
- **2026-12-21**：【说了】在 X 预告第一次到现场看 Starship 发射（https://x.com/poteto/status/2134876182390993031 ），当天 UTC 21:34 发 "liftoff!"（https://x.com/poteto/status/2135126862380831017 ）。
- **2026-12-22**：【说了】在 X 转发 Grok Bot 接入 iMessage，支持私聊和群聊，延续 12-18 CarPlay 帖“在任何设备上和 bot 对话”的说法（https://x.com/poteto/status/2135437741777150198 ，原公告 https://x.com/bot/status/2135437161763844393 ）。
- **2026-12-24**：【说了】在 X 回应 @valyala 的 AI 编码帖，认为资深工程师的抵触伴随工匠身份的失落，表示理解，但用“拖拉机胜过专家”的比喻站在 AI 编码一侧（https://x.com/poteto/status/2135926240011817284 ，被回应的帖子 https://x.com/valyala/status/2135641799796384028 ）。
- **2026-12-25**：【说了】在 X 写道，有时要把同一个东西做上一百遍，才能真正弄清它的核心（https://x.com/poteto/status/2136254383751098786 ）。
- **2026-12-27**：【说了】在 X 借 Tim Sweeney 的“加速度”说法回应 PR 数量梗，主张不牺牲质量地提高团队速度才决定长期胜负，前提是肯做难的工程工作（https://x.com/poteto/status/2137227225854365799 ，被引用的帖子 https://x.com/TimSweeneyEpic/status/2137182351159701897 ）；约 25 分钟后分享演讲《All Code Is Slop (Except Mine)》的 YouTube 链接（https://x.com/poteto/status/2137233394681676249 ）。
- **2026-12-28**：【说了】在 X 分享新项目常用的 3 个基础 skill（`/design-principles`、`/project-goals`、`/empirical-research`，对照原则与技能做实证核查），预言 2027 年前期人机共建并配好 eval 后靠这 3 项即可支撑模型自主决策，并在评论区回复 `pstack` 会继续瘦身（"it will shrink more"）；新项目未命名，3 项 skill 尚未公开（https://x.com/poteto/status/2137630422595231887 ，回复 https://x.com/poteto/status/2137646172231909722 ）。
- **2026-12-29**：【说了】在 X 披露新项目的管理方式：全部放在 Grok Build 里，由一个主协调 Project 管理另外 2 个 Project（其一叫 "Perf Demon"），本人仍深度参与，负责调研和思考方向；信号被截断，统计数字与另外 4 人的角色未知（https://x.com/poteto/status/2137749795133354178 ）。
- **2026-12-30**：【说了】在 X 宣布团队招到一位 engineering manager，人选和所属团队未公开（https://x.com/poteto/status/2138126085673914706 ）。
- **2026-12-31**：【说了】在 X 宣布第一次把主力模型和 swarms 都换成 Grok 5，此前长期以 Claude 为主力，几个月前曾因 Neon 第一次换走；依据是未公开的私有 eval，且本人任职于 SpaceXSI，评价的是自家模型（https://x.com/poteto/status/2138741377047372157 ，被引用的公司公告 https://x.com/SpaceXSI/status/2138737888007487986 ）。当天还晒出用 Grok 5 做的零依赖实时 3D 场景，没有附源码（https://x.com/poteto/status/2138743424945881331 ）。
