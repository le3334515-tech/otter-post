# 《海獭爆单了！》版本日志

[在线试玩](https://le3334515-tech.github.io/otter-post/) · [海湾商城](https://le3334515-tech.github.io/otter-post/#shop) · [Git 提交记录](https://github.com/le3334515-tech/otter-post/commits/main/) · [本版测试记录](https://github.com/le3334515-tech/otter-post/blob/v1.0.0/docs/v1.0.0-checks.md)

## v1.0.0 · 海湾商城与同款订单修复

**2026 年 12 月 31 日**　[本版游戏代码](https://github.com/le3334515-tech/otter-post/tree/d58e3e1eaacdb15bd3a58f1ce99fcf4f4163ea2e) · [与 12 月 30 日版本对比](https://github.com/le3334515-tech/otter-post/compare/40e97da2bab51d1e20748d4f1d10c5598d247a25...d58e3e1eaacdb15bd3a58f1ce99fcf4f4163ea2e)

| 试玩时遇到的问题 | 处理方式 | 复测结果 |
| --- | --- | --- |
| 过关攒了金币，却不知道能买什么 | 首页金币旁、结算页和体力补给页都能进商城。上架 5 套装扮、4 种道具、体力和礼包 | 新档 100 金币，试穿不扣款。花 80 买下「橘子海风」后剩 20，首关通过后为 70，返回结算不会重复发奖 |
| 同款订单同时出现，后来的左箱抢走了右箱的货 | 新局优先补不同品类，重复订单留在队列。旧档按先后顺序装箱，显示「先装」和「排队」 | 再取一件扇贝，右箱从 1/3 变成 2/3，左箱仍是 0/3。暂存回填、临时仓和派件助手遵循相同顺序 |
| 暂停后另开页面购物，回到原局取货时购买被覆盖 | 同步金币、体力、装扮和道具，保留进行中的货架与计时 | 两个标签页分别游戏和购物。继续取货、扩建一次并刷新后，货架、装扮、余额和剩余库存均正确 |
| 避开重复订单后，前几关变得太容易 | 重筛第 2、3 关首次游玩的三组布局，保留失败后的减压机制 | 每关模拟 600 局，只优先取同款且不续关，第 2 关通过率为 86.7%，第 3 关为 88.8%。这是脚本模拟结果 |

联机双方都使用新版时启用新规则。与旧版同房时保留原来的补单顺序，避免双方看到不同的货架。

**验证范围**　105 项本地测试和 43 组云端浏览器检查通过。已核对 10,496 套基础货架的无道具通关路线。浏览器检查使用模拟触控，实体手机和微信内置浏览器仍待实测。

## 开发进度

按北京时间整理至 `d58e3e1` 的 65 次 Git 提交。此前按开发日期记录，本次沿用工程版本号，首次标记发布标签。下方短编号可打开对应的代码差异。

| 日期 | 主要进展 | 提交数 |
| --- | --- | ---: |
| 2026-12-31 | 商城、同款订单、早期难度和跨页存档 | 4 |
| 2026-12-30 | 交棒停表、限时规则、首关三星和前期货物轮换 | 2 |
| 2026-12-28 | 纸箱动画、五站剧情、海獭小屋、接力传输、选关补星和音乐恢复 | 38 |
| 2026-12-27 | 四种模式、站点地图、连单反馈、救场练习和战绩分享 | 21 |

### 2026-12-31　海湾商城与订单修复

| 时间 | 提交 | 类型 | 修改内容 |
| --- | --- | --- | --- |
| 02:55 | [`d58e3e1`](https://github.com/le3334515-tech/otter-post/commit/d58e3e1eaacdb15bd3a58f1ce99fcf4f4163ea2e) | 测试 | 使用固定货架实走 16 步，确认寄出 2 单、占满 6 格后正常结算并生成战绩小票。 |
| 02:53 | [`e35dd59`](https://github.com/le3334515-tech/otter-post/commit/e35dd59c1315411480f981cc5dcb6aafda495429) | 存档 | 修复暂停时跨页购买被覆盖的问题，续玩和刷新后仍保留购买记录。 |
| 02:38 | [`2adb6b4`](https://github.com/le3334515-tech/otter-post/commit/2adb6b499d2a094263cd0babf80027bb7b7f950d) | 适配 | 修正小屏按钮点击范围，支持从已打开的首页直达商城。 |
| 02:34 | [`69af273`](https://github.com/le3334515-tech/otter-post/commit/69af2732d6332cb4f06aca5fd1276f5d92c7a491) | 商城 | 上线海湾商城和五套新装扮，加入道具、体力与礼包。优先补不同品类的单，旧档同款先到先装，重筛第 2、3 关首玩布局。 |

### 2026-12-30　试玩反馈调整

| 时间 | 提交 | 类型 | 修改内容 |
| --- | --- | --- | --- |
| 23:42 | [`40e97da`](https://github.com/le3334515-tech/otter-post/commit/40e97da2bab51d1e20748d4f1d10c5598d247a25) | 修复 | 核对双方换手提示和防误触，给已通关的旧档补齐首关三星，避免重复发奖。 |
| 23:35 | [`b9a12fc`](https://github.com/le3334515-tech/otter-post/commit/b9a12fc578ede8ac58f5bdad3f18ec4f9a8b6865) | 玩法 | 接力加入 1 秒换手保护，限时暂存台增到 6 格，调整新手委托和前期货物。 |

### 2026-12-28　剧情、接力、选关和音乐

<details>
<summary>展开 38 次提交</summary>

| 时间 | 提交 | 类型 | 修改内容 |
| --- | --- | --- | --- |
| 23:06 | [`8f7ddeb`](https://github.com/le3334515-tech/otter-post/commit/8f7ddeb81bf675ad407a1198d92380d25086ae39) | 测试 | 按音频调度记录核对开局提示音，修正检测误报。 |
| 23:04 | [`1203594`](https://github.com/le3334515-tech/otter-post/commit/120359467fe2614aaf1b70e9d3eb969e8f8d5481) | 测试 | 确认接力双方均在倒计时结束后听到一次开局提示。 |
| 23:01 | [`a1fb639`](https://github.com/le3334515-tech/otter-post/commit/a1fb6396897056300fd189fb778e22ac900d1f62) | 性能 | 前几关复用手机货物预渲染图，检查真实松手事件。 |
| 22:59 | [`fe0d81f`](https://github.com/le3334515-tech/otter-post/commit/fe0d81faa9452905f40fb0b508243b3a8d458713) | 测试 | 在事件捕获阶段记录输入，核对触控后的声音恢复。 |
| 22:57 | [`b32f806`](https://github.com/le3334515-tech/otter-post/commit/b32f80638fa52c3805ba6a8933985bf888bbfc4f) | 音频 | 先安排音乐再绘制货架，处理音频设备挂起或重建后的恢复。 |
| 22:56 | [`fd518ca`](https://github.com/le3334515-tech/otter-post/commit/fd518ca66c2b1aeb9a3a720d3c1c0c626d642177) | 测试 | 修正首帧对照实验所用样式表。 |
| 22:55 | [`9661af0`](https://github.com/le3334515-tech/otter-post/commit/9661af0578e2a8af3b62c91080ff08fa2349cff1) | 测试 | 区分音频时钟中波形出现的时刻与页面定时器实际采样的时刻。 |
| 22:53 | [`257c0e9`](https://github.com/le3334515-tech/otter-post/commit/257c0e98d07ec4a89bd1598ad41b430280676d0b) | 测试 | 对照首帧绘制开销和单独的背景音乐时序。 |
| 22:47 | [`5362744`](https://github.com/le3334515-tech/otter-post/commit/536274437a14e60df7fa4cdd2a15f3f03a74034a) | 测试 | 在开启音效时分开记录手势、货架绘制和音乐播放时间。 |
| 22:12 | [`14828b9`](https://github.com/le3334515-tech/otter-post/commit/14828b936477cfa74cfcf50bf0ab5b2405d8bf2c) | 测试 | 核对浏览器测试中尚未返回的音乐下载时间。 |
| 22:07 | [`242b38a`](https://github.com/le3334515-tech/otter-post/commit/242b38a85c4f2d9663b43f71fb4ebd8ffaa2538b) | 修复 | 处理预解码挂起和整局无法下载音乐的情况。 |
| 22:03 | [`695260e`](https://github.com/le3334515-tech/otter-post/commit/695260e2ee13783c62215d39e5da90f7e9c65581) | 音频 | 提前准备开头乐段，复测启动、中断、静音和重开。 |
| 21:59 | [`55be04f`](https://github.com/le3334515-tech/otter-post/commit/55be04f683efe297f59fd8c983b28531cec2f527) | 音频 | 将开头乐段随程序加载，整曲下载完成后按当前进度接续。 |
| 21:54 | [`62e4d14`](https://github.com/le3334515-tech/otter-post/commit/62e4d140bdc341008d35bacf7e5129f3f9d5cce8) | 测试 | 延迟整曲下载，测量首次在页面中读到背景音乐的时间。 |
| 21:09 | [`37ef199`](https://github.com/le3334515-tech/otter-post/commit/37ef199141e7d148b72d96eb13c46d59e1326b9f) | 选关 | 按当前进度提示如何补星，让小屏也能看到完整进度。 |
| 21:03 | [`96e45b5`](https://github.com/le3334515-tech/otter-post/commit/96e45b51e14e8a95b2ae3cba8c86bfb29263f9bb) | 美术 | 绘制五站专属邮标，从装货到发车保持各站图案一致。 |
| 21:00 | [`10dffc0`](https://github.com/le3334515-tech/otter-post/commit/10dffc0481c462f0b62652e942b319a43d95f3f9) | 测试 | 核对选关页各尺寸的排布，区分金币图案和实际可点区域。 |
| 20:59 | [`05eb96e`](https://github.com/le3334515-tech/otter-post/commit/05eb96eb0902af1b39d7369e71cab13b8636d122) | 选关 | 首页、地图、结算均可补星，按站点筛选并保留每关最高星级。 |
| 20:37 | [`ca6c01c`](https://github.com/le3334515-tech/otter-post/commit/ca6c01c73e61786ffe8821bd2f5f34905bd4c5f5) | 测试 | 独立验证操作消息重发及七种加速图片缺失后的替代显示。 |
| 20:31 | [`448365b`](https://github.com/le3334515-tech/otter-post/commit/448365bd18ff4526c241a70897fe17eb5ca9745a) | 测试 | 覆盖暂停后恢复旧存档和对局中刷新时的用时保存。 |
| 20:26 | [`fd81703`](https://github.com/le3334515-tech/otter-post/commit/fd81703033a1fde03b3e3b6d2886cd5d961fa1cd) | 修复 | 适配小屏长委托文案，暂停时保存已用时间。 |
| 20:19 | [`8c23a97`](https://github.com/le3334515-tech/otter-post/commit/8c23a97c72486d015335e602309e75f72b51dc65) | 委托 | 增加常驻三星委托条、实时进度、暂停说明和具体结算提示。 |
| 20:08 | [`1860d91`](https://github.com/le3334515-tech/otter-post/commit/1860d915550b13e2e7d6bfdad002f5070e0d2d7b) | 测试 | 同步录制接力双方画面，覆盖四次换手。 |
| 20:06 | [`ba14dcd`](https://github.com/le3334515-tech/otter-post/commit/ba14dcd6fc3eda467daf51d38457ff0c302c7c0b) | 性能 | 预渲染货架阴影，优化交接动画，向双方显示受保护的时间。 |
| 19:59 | [`d2df07a`](https://github.com/le3334515-tech/otter-post/commit/d2df07af0b03def8da12ec6ca5856ec45271f968) | 测试 | 在两台独立云机上分别使用 Chromium 和 WebKit 核对共享货架。 |
| 19:57 | [`85aa6a7`](https://github.com/le3334515-tech/otter-post/commit/85aa6a7deee020bcca7893748457e1c8781c15b0) | 联机 | 交棒数据在途、两人都不能操作时暂停共享计时。 |
| 19:51 | [`826d06f`](https://github.com/le3334515-tech/otter-post/commit/826d06f3e9b3174fedecfb599a9ef3a3554f0fd3) | 联机 | 合并动画布局计算，切换连接时保护接力点按。 |
| 19:45 | [`c7bf562`](https://github.com/le3334515-tech/otter-post/commit/c7bf56298ecbc7af66d8ca81ba22e6bd81e2617a) | 联机 | 交棒时利用直连和中转传输，增加操作确认，只更新有变化的货架。 |
| 19:37 | [`1a6d432`](https://github.com/le3334515-tech/otter-post/commit/1a6d4324aa8fb55ff3e8b179cf3c8bc8d90e77dc) | 测试 | 记录三轮接力中从按下货物到队友看到交棒的时间。 |
| 19:29 | [`79dbcef`](https://github.com/le3334515-tech/otter-post/commit/79dbceff3e16933bde2b32e0a076600b080ae9af) | 加载 | 预载连单表扬和故事道具，图片加载慢时先显示文字反馈。 |
| 19:15 | [`e0dc947`](https://github.com/le3334515-tech/otter-post/commit/e0dc9474f92d59f30ead96b418d5e656fbea2779) | 小屋 | 支持逐件触摸家具、切换星空灯，完善各站之间的送件过程。 |
| 19:07 | [`c5acd86`](https://github.com/le3334515-tech/otter-post/commit/c5acd86996c399c0899df206f9971cfb2a671fae) | 体验 | 协调快速连续发车和图解教学，录制首次游玩流程。 |
| 18:58 | [`6c3b786`](https://github.com/le3334515-tech/otter-post/commit/6c3b78616ffcd9c99278218edf40eac3dce94c31) | 剧情 | 为开瓶、星际路线和小芽收件增加动作与声音，加入小屋互动。 |
| 18:49 | [`4579a76`](https://github.com/le3334515-tech/otter-post/commit/4579a76c07b1e69b58382d6f7f42d9200248c0c4) | 修复 | 修正资源文件名匹配，让星星来信和星图正常显示。 |
| 18:45 | [`9793e21`](https://github.com/le3334515-tech/otter-post/commit/9793e21ed439e0bcbea7bd3a9c49933a7662c29e) | 剧情 | 将五幕漂流瓶故事串联到首次到站流程，解锁 12 件家具并保存布置。 |
| 18:33 | [`47838b6`](https://github.com/le3334515-tech/otter-post/commit/47838b6cd9fbfe2ff9dcbbe248da264515b5f80c) | 修复 | 根据实际合盖进度衔接下一箱，改善慢设备上的动画时序。 |
| 18:29 | [`eda1a9a`](https://github.com/le3334515-tech/otter-post/commit/eda1a9aa20ad745ca9132fcb28033f9c81fa70d1) | 修复 | 恢复限时模式站点显示，让救场的最后一个包裹完整离场。 |
| 18:25 | [`424b5c7`](https://github.com/le3334515-tech/otter-post/commit/424b5c7fe01d337173d00383e3e6930fca06e150) | 美术 | 将团队绘制的纸箱接入装箱、合盖、封箱和传送带发车动画。 |

</details>

### 2026-12-27　首个可玩版本与反馈优化

<details>
<summary>展开 21 次提交</summary>

| 时间 | 提交 | 类型 | 修改内容 |
| --- | --- | --- | --- |
| 19:02 | [`1fbc76c`](https://github.com/le3334515-tech/otter-post/commit/1fbc76cd688cd3f802da9599cbfbae9650912132) | 适配 | 弹窗动画只移动标题和角色，固定操作按钮并扩大分享与关闭热区。 |
| 18:59 | [`5e2a722`](https://github.com/le3334515-tech/otter-post/commit/5e2a7220acb2724293b48135162aa398015d7a85) | 测试 | 反复快速切换邮戳册、结算页和战绩小票，检查连续点按。 |
| 18:49 | [`892756d`](https://github.com/le3334515-tech/otter-post/commit/892756df19d7f945fda152edb8022e26e23a9a31) | 修复 | 暂停时冻结计时显示，标出救场加秒总数，补充水手海獭庆祝动作。 |
| 18:43 | [`dd15e16`](https://github.com/le3334515-tech/otter-post/commit/dd15e16d1650e8cc727603969d92a5d8deb95ac1) | 测试 | 在 Chromium 和 WebKit 核对触控、接力进度与多批限时计时。 |
| 18:31 | [`621a22b`](https://github.com/le3334515-tech/otter-post/commit/621a22b1c6c6c212e63bf68482c2fdb527816ecb) | 美术 | 调整发车包裹与印章的前后关系，绘制链接分享封面。 |
| 18:17 | [`655ce87`](https://github.com/le3334515-tech/otter-post/commit/655ce87afa6ef78d0ad735f1174f169f5551bcd2) | 联机 | 补充装箱和点按反馈，提高分享码清晰度，修正同时结束的对决结算。 |
| 18:07 | [`007bfe0`](https://github.com/le3334515-tech/otter-post/commit/007bfe0ae30c0279bd2801e05e2bca8a1d2cda11) | 分享 | 绘制战绩小票，调整长关卡名排版，核对小票二维码。 |
| 18:02 | [`7660528`](https://github.com/le3334515-tech/otter-post/commit/76605285a95df496463a799e47118523cd685492) | 体验 | 修正库存数字和标题间距，暂存空间告急时让音乐提速。 |
| 17:53 | [`28f29e6`](https://github.com/le3334515-tech/otter-post/commit/28f29e6b0071132fd5b53a3d9465bdc4600c8e72) | 收集 | 增加 12 枚可收集邮戳，支持查看达成进度和回顾记录。 |
| 17:46 | [`7db14a8`](https://github.com/le3334515-tech/otter-post/commit/7db14a8e52405780700f672f6aea901f9d4736b5) | 适配 | 将游戏画面固定在可见区域，逐一检查弹窗边界。 |
| 17:42 | [`45fcb8d`](https://github.com/le3334515-tech/otter-post/commit/45fcb8dea16dd78b78beb614343bf1907d7a90f3) | 引导 | 增加分拣教学动画，调整两位数订单和站点卡片的显示。 |
| 17:39 | [`7b7d653`](https://github.com/le3334515-tech/otter-post/commit/7b7d6533e5264c7d78ea65cf18c4a4aa800da817) | 美术 | 绘制 23 种货物，丰富角色姿势，接通海岛地图并检查连单混音。 |
| 15:48 | [`5ec10e2`](https://github.com/le3334515-tech/otter-post/commit/5ec10e25d5fce927e10704475e81fe12dc5374bd) | 体验 | 更新海岛快递站、海獭动作和可解货架，加入四档连单语音。 |
| 15:28 | [`62d85c3`](https://github.com/le3334515-tech/otter-post/commit/62d85c3e71beae316c9dcb221e4fe0c564b1a42b) | 音频 | 调整手机混音音量，限制心跳和救场声叠加时的峰值。 |
| 15:24 | [`95dd8c3`](https://github.com/le3334515-tech/otter-post/commit/95dd8c357739346308a07e0ccc0c4199b56139d3) | 音频 | 接入 165 BPM 的对局音乐，连单时增强节奏，提示声出现时压低配乐。 |
| 15:09 | [`9f3edfa`](https://github.com/le3334515-tech/otter-post/commit/9f3edfa7a3b2a0e7be64077e3e5d4012c1131374) | 难度 | 调整后段挑战和失败后的重试节奏，按搭档保留接力进度，改善点按反馈。 |
| 14:48 | [`b0a0dfe`](https://github.com/le3334515-tech/otter-post/commit/b0a0dfe444b55d83d055c6d6ca1a102be2fa24d5) | 玩法 | 增加可操作的救场练习、海獭表情和结束时的计时显示。 |
| 14:42 | [`b064687`](https://github.com/le3334515-tech/otter-post/commit/b064687f24cb8e58d9b84211d9b23aec0601c222) | 引导 | 增加自动装箱教学，调整短屏布局和视频播放兼容性。 |
| 14:40 | [`3b41e09`](https://github.com/le3334515-tech/otter-post/commit/3b41e09b970ad1ee4bd09c6aa303837763b31dd8) | 测试 | 用两个独立浏览器会话核对邀请入房、接力轮次和再战。 |
| 14:37 | [`ee06710`](https://github.com/le3334515-tech/otter-post/commit/ee06710d1c31b17c333d83f258b6add76a883a16) | 玩法 | 完成经典闯关、限时暴走、双人接力、好友对决和站点地图的首个可玩版本。 |
| 14:14 | [`f0f660c`](https://github.com/le3334515-tech/otter-post/commit/f0f660cfa34a520f05a81a13ba508eabce3979f4) | 测试 | 建立手动触发的移动端浏览器试玩流程，保存截图和测试结果。 |

</details>
