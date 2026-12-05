# MyTV 订阅

在 MyTV 的「片源管理 → 添加订阅」中粘贴对应地址。

- [全部聚合订阅](https://raw.githubusercontent.com/rangerTao/zxlik-mytv-subscription/main/mytv-all.json)包含下方两份订阅的点播站点和直播源。

- [普通聚合订阅](https://raw.githubusercontent.com/rangerTao/zxlik-mytv-subscription/main/mytv-general.json)以 CN Fast 为基础，补充 Source Harvester 的免引擎 CMS 站点和 IPTV-org 中文直播。
- [ZXLIK 成人版订阅](https://raw.githubusercontent.com/rangerTao/zxlik-mytv-subscription/main/zxlik-adult-mytv.json)保留原配置，仅对 MyTV 所需的 `flags` 格式做转换。

GitHub Actions 每天北京时间 04:43 尝试刷新。有变化时提交新版，下载或校验失败时保留上次发布的文件。
