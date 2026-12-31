# 海獭爆单了！ · Otter Post

**[在线试玩](https://le3334515-tech.github.io/otter-post/)**　[中文版本日志](CHANGELOG.md)　[v1.0.0 测试记录](docs/v1.0.0-checks.md)　[发布说明与 PDF](https://github.com/le3334515-tech/otter-post/releases/tag/v1.0.0)　[历史提交](https://github.com/le3334515-tech/otter-post/commits/main/)

帮栗子和阿浪开一家海边快递站。看纸箱上的订单，点前排同款货物，装满三件就发车。暂时用不到的货可以先放到暂存台，匹配的新订单会自动取走它们。

## v1.0.0　海湾商城开张

2026 年 12 月 31 日更新。通关赚来的金币可以给栗子换装，也能买道具和体力。同款订单按到达顺序装箱，旧存档中的两张同款订单会标出「先装」和「排队」。

[![海湾商城试穿、购买后穿戴、道具补给和旧档同款订单装箱前后对照](docs/shop-orders.png)](docs/shop-orders.png)

## 从这里开始

| 玩法 | 试玩方法 |
| --- | --- |
| [经典闯关](https://le3334515-tech.github.io/otter-post/) | 第一关跟随亮圈装完 4 箱。之后可在[选关页](https://le3334515-tech.github.io/otter-post/#levels)查看缺星委托 |
| 限时暴走 | 首页点「限时暴走」，60 秒开局，6 格暂存，每寄一单加 1 秒，每满 3 连再加 2 秒 |
| [双人接力](https://le3334515-tech.github.io/otter-post/#relay) | 两人共用一个货架，每取 5 件交棒，换手时停表 1 秒。支持同机和好友房 |
| [好友对决](https://le3334515-tech.github.io/otter-post/#duel) | 两端使用相同货架，60 秒内抢先寄出 10 单 |

[逛商城](https://le3334515-tech.github.io/otter-post/#shop) · [体验六秒救场](https://le3334515-tech.github.io/otter-post/#rescue) · [回看漂流瓶](https://le3334515-tech.github.io/otter-post/#story) · [布置海獭小屋](https://le3334515-tech.github.io/otter-post/#loft)

进度、金币和装扮保存在当前浏览器。双人联机建议双方先刷新到同一版本，再创建房间。

## 仓库内容

这里保存网页发布版本和试玩记录。主分支通过 GitHub Pages 提供游戏。网页入口为 [index.html](index.html)，打包后的游戏逻辑在 [app.js](app.js)，界面和素材见 [style.css](style.css) 与 [art](art/)。[浏览器测试脚本](.github/browser.py)和[工作流](.github/workflows/check.yml)记录了如何复测。音乐、字体和依赖的许可信息见 [licenses.txt](licenses.txt)。
