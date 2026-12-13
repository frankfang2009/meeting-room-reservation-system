# V2 发布门禁与证据

状态说明：`[x]` 只表示下方“本轮可复跑证据”已经通过；`[ ]` 表示仍需 CI、
Windows 实机或人工验收。自动化通过不等于客户环境通过。只有全部正式外发必需项
完成后，才可把候选清单中的 `formal_external_release_allowed` 改为 `true`。
自 V2.2.1 起 `formal_external_release_allowed` 按交付物分类适用：Windows 安装包与
累计升级包继续适用上述全部门禁；macOS 自托管版适用独立 macOS 门禁（基础验收见
“V2.2.1 macOS 自托管版证据”；V2.5.0 发布证据保留为历史），其正式
分发渠道是 GitHub Release。V2.5.2 的标签候选与正式发布证据见 E110–E112。

仓库公开仅表示 Apache-2.0 源代码可访问，不代表任何 GitHub Actions 产物或未签名
候选包可正式外发。公开仓库不得托管已撤销的 V1 可执行附件；Windows 候选不得自动
发布，macOS 自托管版只能以带 SHA-256 发布说明的 GitHub Release 形式发布。

公开仓库自动化分层固定如下：`.github/workflows/ci.yml` 对每个 PR 和 main 运行仓库策略、
V2 Linux、V2 Windows 与 V2 macOS 门禁，但不制作或上传安装包；`v2-windows-acceptance.yml` 以相同
触发面运行 T1 Windows 真实安装验收，只在 runner 内部构建一次性测试候选（与正式候选
同名同源、规范命名），不上传、不保留任何可分发制品；`release-candidate.yml` 仅允许从
main 手动运行或由与 `v2/VERSION` 一致的 `v2.*` 标签触发，同一提交构建全新安装与
累计升级两套候选、macOS 便携包/DMG 候选及各自侧车，只保留 7 天且不自动创建
GitHub Release；V1 `windows-upgrade.yml` 只在 V1 路径变化或手动触发时运行。

## V2.5.2 稳定性维护

V2.5.1 的 E106–E109 只记录当时的正式包及回退演练。V2.5.2 的提交、构建和正式下载摘要见 E110–E112。
Windows 仍限受控内部验证，`formal_external_release_allowed=false`。

- [x] 在 Linux 托管机按正式标签运行 `v2/scripts/check.sh`，版本一致，数据库仍为 schema v4。（E112）
- [x] 使用两个合成账号核对新建、修改、取消及交接。默认进入日历时直接打开「工作交接」，
  确认请求、侧栏数量与服务端一致。另一端处理后，发起人侧列表同步更新。
- [x] 验证后台同步保留滚动位置、编辑草稿与原修订号，且不延长 30 分钟空闲会话。
- [x] 在跨月追加或同月翻页过程中改变筛选条件，确认过期响应不污染列表，仍可继续翻页。
- [x] 核对登录过期时有草稿、无草稿、浏览器写入失败三种提示，同账号恢复及换账号隔离。
- [x] 验证 Mac 持续运行跨 02:00、暂停后恢复、关服重启补备份及备份恢复。
- [x] 运行 CI 和候选构建，核对标签、提交、候选摘要与包内容。（E110、E111）
- [x] 从正式 V2.5.1 Mac 安装演练升级，确认账号、预约、工作时间和备份保留。演练首次启动失败后回退。
- [x] macOS arm64 候选完成双构建和九步验收，发布后核对四项资产并更新下载入口。（E111、E112）

### V2.5.2 标签候选与正式发布（2026-12-13）

轻量标签 [`v2.5.2`](https://github.com/frankfang2009/meeting-room-reservation-system/tree/v2.5.2) 指向 [`ea886ba3ae7a7c1c280c902c3d9381fcd37979aa`](https://github.com/frankfang2009/meeting-room-reservation-system/commit/ea886ba3ae7a7c1c280c902c3d9381fcd37979aa)。
[GitHub Release](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.5.2) 于 2026-12-13 13:04:59 UTC 发布，仅分发 macOS 13 及以上 Apple Silicon 自托管版，未签名、未公证。

| 编号 | 验收记录 | 结果与范围 |
| --- | --- | --- |
| E110 | [主分支 CI](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49065562560)、[CodeQL](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49065562605)、[Windows 安装和升级](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49065562553) | 8 个任务均通过。Windows 托管机完成全新安装、V2.1.0 累计升级及注入健康检查失败后的回退，旧版服务恢复，事务清除，随后升级成功。此结果不代表 #65 的全部历史故障已查明。 |
| E111 | [主分支候选 #21](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49066722380)、[标签候选 #22](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49069784122) | 两次构建均为上述提交。#22 的 [Linux](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49069784122/job/150940411236)、[Windows](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49069784122/job/150940766249)、[macOS](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49069784122/job/150940410985) 均通过。三套 ZIP 各自独立构建两次，字节一致。Windows 两个零参数入口通过检查。Apple Silicon 托管机从 DMG 完成九步自动验收，团队实体机访达首启与系统授权抽验仍待完成。 |
| E112 | [发布及 Latest 下载验证](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49113082136)、[固定版本下载与标签源码复核](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49113256551) | GitHub Latest 返回正式版 `v2.5.2`（ID `480417505`），非草稿、非预发布。四项资产的固定版本和 Latest 链接均返回 HTTP 200，下载文件与 GitHub 摘要一致。ZIP 校验文件可直接使用。[公开更新清单](https://github.com/frankfang2009/meeting-room-reservation-system/releases/latest/download/latest-macos.json) 与包内清单一致，返回 `meeting-room-reservation-system-v2`、`macos-selfhost`、`2.5.2`、`v2.5.2`。 |

**公开资产（E112）**

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| [meeting-room-v2-2.5.2-macOS-arm64.dmg](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/meeting-room-v2-2.5.2-macOS-arm64.dmg) | 50078415 | `aa5b97764e9fa4903dfda8af9e5aea40f9382e13926418a638fbaacd4cb50b81` |
| [meeting-room-v2-2.5.2-macOS-arm64.zip](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/meeting-room-v2-2.5.2-macOS-arm64.zip) | 39572552 | `da137ad069ab42dbb0c774b41cbe41d4d6a6c3322dc17531e5ebf56a8e50a660` |
| [meeting-room-v2-2.5.2-macOS-arm64.zip.sha256.txt](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/meeting-room-v2-2.5.2-macOS-arm64.zip.sha256.txt) | 104 | `a9446893ba77f635cb31490a666260804b48d21a068980868a1c07e0c86b5b59` |
| [latest-macos.json](https://github.com/frankfang2009/meeting-room-reservation-system/releases/download/v2.5.2/latest-macos.json) | 126 | `c5e8d9599800ae29bd8da935fa31a651217f5c8448a73501f331c19330484576` |

**候选核对（E111）**

- #22 的 Actions 外层归档 SHA-256 分别为 macOS `b4c9ad1b95925aa5c905d390b2da764b0b94261eda02b2f92ecc4c243af69994`
  和 Windows `e36cf564b2aef51b320ddca3842b0a83f2a6be65d9fcdacf376c44015ac1f4a9`。核对版本、摘要侧车、文件清单、运行时来源、SBOM 和第三方声明。
  反向读取 macOS ZIP 1,142 项、Windows 安装包 292 项、累计升级包 293 项，并校验 Windows 内层载荷。
- #21 与 #22 的 ZIP、更新清单和原始侧车逐字节一致。#21 的 DMG 摘要为
  `5c09cbae0b8da158ae88de882ad6046b7818283427523be362cf222ece188db2`，仅供追溯。
  正式 DMG 取自 #22，见 E112。公开 ZIP 校验文件使用与下载文件一致的英文文件名。
- Windows 内测安装包 SHA-256 为 `c8112a3893d17a6d0ac1501e4b405b42727b0730993773fd9847434583e96eb7`，
  累计升级包为 `50ad54de0ec43eb567b5347d0c813114fdf4482fdf11370895d128e05457b6c8`，升级来源仅支持 V2.1.0。
  两包都未上传 Release，`formal_external_release_allowed=false`。

本地复跑时有 11 项后端测试因无法绑定端口而未能执行。E112 在 Linux 托管机上对标签原始源码
运行完整的 `v2/scripts/check.sh`，后端 172 项均通过。

### 本机隔离验证（2026-12-13，发布前）

- 以 main `bcb0d658` 为基线。前端 207 项通过，安装器 120 项通过、1 项平台专属跳过，
  跨层 36 项通过。后端 172 项中 161 项通过，另 11 项因本机不允许绑定端口未能执行，
  包括 1 项 Waitress 首次设置交接及 10 项更新检查。完整网络验收由 CI 另行记录。
- 用生产 React 构建、模拟 DOM 与真实 Flask 测试客户端，以两名合成员工及一名管理员验证。
  换号和空闲超时两组分别通过 48 与 49 个断言，包含重复场景。覆盖远端新建、改期、取消、
  接受与撤回、交接到期、换日乱序、分页、编辑冲突保留、断线重试和同号恢复。滚动验证限
  节点复用与位置值，未作实体浏览器布局验收。存储拒绝写入和无草稿提示另有单元及渲染测试。
- V2.5.2 Apple Silicon 本地候选 ZIP 的 SHA-256 为
  `da137ad069ab42dbb0c774b41cbe41d4d6a6c3322dc17531e5ebf56a8e50a660`。
  复用与正式 V2.5.1 同一锁定的冻结运行时，独立打包两次并比较 ZIP、清单与侧车。
  用包内运行时及合成数据验证首次设置、备份、从 V2.5.1 升级、处理原有交接和重启。
  新版只读启动与缺少运行时启动失败均演练回退。跨 02:00 与唤醒补做通过调度测试，
  未模拟整机睡眠。本地候选摘要仅用于本轮核对，标签与 DMG 另行验收。

### Windows 回退与临时文件占用（2026-12-13）

[主分支升级验收](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/49063775575/job/150921222564)
在故意使新版健康检查失败后退出 6。最后记录为 `security_verified/sharing-violation/app`，
原版本号尚在、事务未清理、旧服务未恢复。该结果确认一次应用目录共享冲突，不能推断 #65 所有历史失败同因。

仅在回退清理 app 或 runtime 遇到 WinError 32 时，对该目录剩余内容最多重试 20 次、
等待预算 5 秒。停服验证、快照校验、恢复顺序和权限检查不变。持续占用仍保留事务与快照，
权限拒绝不重试。本机已模拟部分清理后解除占用、持续占用后用同一包恢复、权限拒绝。
Windows 节点另用真实文件句柄测试，且须继续通过原健康失败回退与累计升级验收。

## Mac 手动升级与回退演练（2026-11-24）

| 编号 | 环境与证据 | 验收范围 |
| --- | --- | --- |
| E108 | Apple Silicon macOS 托管机，[PR #71 的正式包演练](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/45214058410/job/137830301353)及[同一提交的演练脚本](https://github.com/frankfang2009/meeting-room-reservation-system/blob/bf2bc8b75486b221691c4493b9feef2f9b1a2e2e/v2/installer/tests/test_macos_released_upgrade.py) | 从 GitHub Release 下载 V2.5.0、V2.5.1 DMG 及 V2.5.1 ZIP，校验 E105–E107 所列摘要。对 V2.5.1 正式包复跑九步验收，并用合成账号和预约走通旧版备份、停服、复制三个完整目录、新版登录与核对。新版首次启动缺少运行时时，用旧目录恢复服务；重新复制升级后，在新版写入并重启，新增预约保留，旧目录未被改写。 |
| E109 | Apple Silicon 本机隔离数据演练（Flask 测试客户端，V2.5.0 标签后端与 V2.5.1 正式 ZIP 内的运行时和应用） | 核对账号、笔录室、工作时间、原预约和最近备份，逐字节比对安装身份与隐藏密钥。两份目录中的备份数据库均通过 SQLite 完整性检查，保有升级前预约；新版新增记录在重新打开后可读，旧库中不存在该记录。 |

上述托管机验收使用命令行挂载和启动，V2.5.1 团队成员在实体机通过访达完成首启及系统授权的抽验仍待补。现有 v2.5.1 标签与四份公开资产继续使用 E106/E107 的摘要。

## V2.5.0 Windows 自动化测试证据（历史，2026-08-29）

当时的实体 Windows 10/11 验收按
[`V2.5.0-WINDOWS-PHYSICAL-ACCEPTANCE-GUIDE.md`](V2.5.0-WINDOWS-PHYSICAL-ACCEPTANCE-GUIDE.md)
执行；指南固定候选 run、SHA、首次安装范围、人工步骤和脱敏证据模板，不授权公开 Windows
二进制。

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E103 | PR #40 最终提交的 [Windows acceptance run 33243388757](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/33243388757) | `2d8149c4` 的全新安装 job `99076473165` 与 V2.1.0→V2.5.0 累计升级/健康失败回滚 job `99076473228` 均通过，分别输出 `MRV2_T1=PASS`、`MRV2_T1U=PASS`；该提交与合并/标签 `32a0bbbd` 的 Git tree 同为 `b24daa83…1aa04`。较早的 `3999505b` 升级验收曾在回滚块失败，最终提交加入脱敏 checkpoint 后完整复验通过；失败历史与限制未隐去，详见 [`V2.5.0-WINDOWS-TEST-EVIDENCE.md`](V2.5.0-WINDOWS-TEST-EVIDENCE.md) |
| E104 | `v2.5.0` 标签 [candidate run 33244067191](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/33244067191)（`32a0bbbdbec26c250f02660db5b7aac37a31239b`） | 三车道全绿；Windows 双候选两次独立构建字节一致并输出 `MRV2_REPRODUCIBLE_BUILD=PASS`，安装包 SHA-256 `4e8a3288…151f5`、累计升级包 `f26ae373…0c22e`；candidate-windows 零参数安装与升级门禁通过。内部 artifact 仅保留 7 天，未上传 GitHub Release；普通用户 Win10/11、UAC/SmartScreen/EDR、真重启、第二台设备与 Authenticode 仍未完成，`formal_external_release_allowed=false` |

## V2.5.0 macOS 正式发布证据（历史，2026-08-29）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E105 | GitHub Release [v2.5.0](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.5.0) 与 latest 状态复核 | 正式发布（非草稿、非预发）并设为 latest；仅附四项 macOS arm64 资产。`meeting-room-v2-2.5.0-macOS-arm64.dmg` SHA-256 为 `b00679ebd990cd741fb7650bfd810f406725ac0408082b4b4b1ba72b24dd2094`，ZIP SHA-256 为 `65bf07132d7706d21601adc22c24556bc9bc887057a26f9bd21f6fee6dd14928`；ZIP 校验侧车 GitHub digest 为 `1cb812866bab168a8e4dddf8fab2102a6d782fdc5a5815b6eabef882e120516d`，`latest-macos.json` digest 为 `6146dee42e4df4754b2061f45b721253167a53dab9ee098070867630abbee4e8`。Windows 双候选未上传 Release，仍保持 `formal_external_release_allowed=false` |

## V2.5.1 标签候选与正式发布证据（2026-08-31）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E106 | `v2.5.1` 轻量标签 [candidate run 33372046159](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/33372046159)（`c6947d2578bd8fa9c6a01dbfbf307a8f4ab4911a`） | candidate-linux `99425137684`、candidate-windows `99425476870`、candidate-macos `99425137851` 三车道全绿；Windows 双候选独立双构建字节一致，零参数安装/累计升级入口门禁通过。下载标签产物后重新计算并与侧车一致：安装包 SHA-256 `b2ee65a0eb84867c73e9dd90d53a74bee3bca49e182c3fe46023525e10316c23`，累计升级包 `4ac771cd48dc4fed836170e2e6b35a9fa230b7f2a003e456789082b2188adce0`，macOS ZIP `1d256d686a77463c0b95dea2b8b6b3f32bc7c2141df21faedddf2213d1b64853`，DMG `f2c0024eaf05226c640be2d9e301e97375294f4557e4c04bc5bae0b8ebdb4895`；三个 ZIP 均通过反向完整性检查。Windows artifact 只保留 7 天并复制到本地受控内部目录，不上传 GitHub Release，`formal_external_release_allowed=false` |
| E107 | GitHub Release [v2.5.1](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.5.1)、latest API 与 `releases/latest/download/latest-macos.json` 复核 | 正式发布（非草稿、非预发）并设为 latest；仅附四项 macOS arm64 资产。DMG/ZIP SHA-256 分别为 `f2c0024eaf05226c640be2d9e301e97375294f4557e4c04bc5bae0b8ebdb4895` / `1d256d686a77463c0b95dea2b8b6b3f32bc7c2141df21faedddf2213d1b64853`；ZIP 校验侧车 GitHub digest 为 `c3cc6a1b66706d307013ce9004dd2011b3dcdc448aa58003d978f5495f5b2d7c`，`latest-macos.json` digest 为 `1d0c9454f6c1fb63d02c39bc0616d0131991a387fd5a2b10bcfcd0b5f3abb0e5`，公开 latest JSON 返回 version/tag `2.5.1`/`v2.5.1`。Windows 双候选未上传 Release，仅在发布说明和本证据表登记 SHA，未签名且继续受 `formal_external_release_allowed=false` 约束 |

## V2.4.0 发布与最终真机收口证据（2026-08-19）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E101 | Windows 11 23H2 最终真机验收 PR [#36](https://github.com/frankfang2009/meeting-room-reservation-system/pull/36)（证据 E96–E100）与 `v2.4.0` 标签 run [32259333040](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/32259333040)（标签 `25636dad`） | 最终候选安装包/累计升级包 SHA-256 与真机验收逐字节一致（`8ec0650c…2474` / `fa6d1f1d…f3ef`）；T1 全新安装 13 步、混合 2 条变更 + 2 条交接双分辨率弹窗、管理员候选排除创建者且允许自我指派、指派结果不可拒绝通知、通知偏好关闭场景和清理闭环全部 PASS。标签 run candidate-linux、candidate-windows、candidate-macos 三车道全绿；本机下载标签产物复核 macOS zip `8133d4cd…e385`、DMG `4698df27…d7b1`，zip 摘要与侧车一致 |
| E102 | GitHub Release [v2.4.0](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.4.0) 与 latest 固定链接验证 | 正式发布（非草稿/非预发）并设为 latest；仅附 macOS DMG、zip、sha256 侧车与 `latest-macos.json` 四项 ASCII 规范命名资产，GitHub 端 digest 与标签 artifact 一致；`releases/latest/download/latest-macos.json` 返回 version/tag `2.4.0`/`v2.4.0`，DMG 经资产重定向返回 200。Windows 双交付物只在发布说明登记 SHA，未上传公开 Release；`formal_external_release_allowed=false` 继续适用于未签名 Windows 资产 |

## V2.3.0 发布与 T2 实机收口证据（2026-08-19）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E83 | `v2.3.0` 标签 run [32207285782](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/32207285782)（标签 `4aa3df3c`，含 PR #28 证据与 PR #29 四项 T2 交付修复） | candidate-linux、candidate-windows、candidate-macos 三车道全绿；本机下载 tag artifact 核对 SHA-256：macOS zip `c0250402…4dbe`、DMG `d291f5e6…7708`、Windows 安装包内部候选 `c6c36f1b…dd80`、累计升级包内部候选 `e163f21a…d43c`，mac zip 摘要与侧车 sha256.txt 一致 |
| E84 | GitHub Release [v2.3.0](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.3.0) 与 latest 重定向验证（含资产名修正） | 正式发布（非草稿/非预发）并设为 latest：初版资产名被 GitHub 剥离中文成 `-V2.3.0-*`，已删换为规范 ASCII 名 `meeting-room-v2-2.3.0-*`（GitHub 端 digest 前后一致）；`releases/latest/download/latest-macos.json` 返回 version/tag `2.3.0`/`v2.3.0`，latest DMG 经资产重定向 200；Windows 双交付物仅登记 SHA 未上传资产，`formal_external_release_allowed=false` 维持（Authenticode 签名与 E 类补测未完成）；Windows 真机 T2 证据 E64–E82 见 `v2/docs/T2-WINDOWS-EVIDENCE-2026-08-18.md` |

## V2.4.0 工作交接页面与历史状态证据（2026-08-18）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E85 | `V2_PYTHON=… v2/scripts/check.sh`（本机允许回环测试服务器） | Ruff、compileall、`git diff --check` 全绿；backend 128、installer 85、跨层 29、frontend 163 项测试通过；Vite 6.4.3 生产构建成功（CSS 160.88 kB，JS 501.63 kB） |
| E86 | 隔离真实服务 + 应用内浏览器 1456×890，管理员/双员工合成账号 | 「我的预约」移除突兀交接区块，新增独立「工作交接」主导航、待我确认徽标、待我确认/我发起的两段开放台账；交接弹窗可稍后处理且不改变请求；员工选择先选中再确认；待处理详情禁用重复发起；控制台 0 error/0 warning、文档无横向溢出 |
| E87 | 真实 pending / completed / cancelled 交接记录与后端回归 | active 历史列表分别显示“交接中 / 已交接”，普通预约仍显示标签色点；取消记录只显示“已取消”，先前交接保留在详情事件时间线。服务端对 cancelled 投影 `handoverState=null`，前端只为 active 渲染辅助状态；事件文案统一为“预约者由 A 交接给 B”，CSV 表头统一“预约者”；同时修复 handover 联表把 request id 投影为 reservation id 的缺陷并以请求/收件/发件三处 ID 断言锁定 |
| E88 | 用户确认的方案 3 + 隔离真实服务浏览器走查，1024×720 / 1280×720 / 1440×900 / 1920×1080 | 工作交接移除概览带；空分组不渲染，单侧状态只保留对应分组，双侧保持待我确认在上，全空只留一行安静提示；操作区顺序固定，发起侧“处理中”使用产品陶土色令牌；1024 无横向溢出，详情抽屉可打开/关闭，控制台 0 error，详见 `v2/frontend/design-qa.md` |
| E89 | `V2_PYTHON=… v2/scripts/check.sh`（临时排除并原样恢复未跟踪 `.mimosa` 本机记录） | 最终全绿：Ruff、compileall、`git diff --check`、backend 150、installer 113、跨层 32、frontend 173 项测试通过；Vite 6.4.3 生产构建成功（CSS 164.76 kB，JS 506.04 kB） |
| E90 | 用户批准空状态 mockup + 隔离合成数据真实服务预览，1759×894 同尺寸对照与 1024×720 防御性桌面走查 | 全空状态改为 88px 陶土色柔和圆形交接图标、“暂无工作交接”标题和说明文案在剩余画布居中；不渲染卡片、操作、分组壳、零计数或概览带；1024 无裁切、控制台 0 error。完整 `check.sh` 全绿：backend 150、installer 113、跨层 32、frontend 173，Vite 产物 CSS 165.28 kB / JS 506.24 kB；详见 `v2/frontend/design-qa.md` |

## V2.3.0 变更通知身份与视觉修正证据（2026-08-18）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E62 | `V2_PYTHON=… v2/scripts/check.sh`（本机允许回环测试服务器） | Ruff、backend/installer/跨层 unittest、compileall、ESLint、前端 160 项契约测试、Vite 生产构建与 `git diff --check` 全绿；新增回归确认旧通知的“原预约”绑定变更事件快照，不被预约本人后续编辑污染 |
| E63 | 选定 mockup 与隔离真实服务同图对照、1495×1052 + 640×900 浏览器走查 | “王芳”明确标为当事人，并同时显示事项与原预约；竖向三项变更、44px 动作、默认焦点、Tab/Shift+Tab 闭环、背景 inert、控制台 0 error；首轮 590px 密度偏小和 640px 溢出均修复，最终无 P0/P1/P2，详见 `v2/frontend/design-qa.md` |

## V2.2.3 体验打磨版证据（2026-08-18）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E57 | V2.2.3 集成分支冷审 | V2.2.2 更新状态语义与体验版人话文案人工合并；修复后台刷新可能重复触发今日日历自动定位的问题；新增相对日期跨月/跨年测试；业务权限、API 与 schema 零变化 |
| E58 | `v2/scripts/check.sh` 与真实服务浏览器走查 | 集成全量检查通过：backend 115、installer 84、跨层 29、frontend 155，Vite 生产构建成功；固定 8080 端口、隔离临时数据完成首次设置与登录，工作时间内切回今天后时间线位于 845px 视口的 281.9px（约上三分之一）；手动滚回 `scrollTop=0` 并跨过一次 30 秒时钟更新后仍为 0，切到明天再回今天才重新定位；控制台仅首次设置监听器重启期间出现一条预期 `/healthz` 瞬时断连，日常流程 0 warning |
| E60 | `v2.2.3` 标签 run [32089926336](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/32089926336)（合并提交 `0a199811`） | candidate-linux、candidate-windows、candidate-macos 三车道全绿；macOS zip `423195cc…45e35`、DMG `75e6ac52…f47e`；Windows 安装包内部候选 `94710996…acd0`、累计升级包内部候选 `a12ce792…508`；Windows 候选继续受 T2 实机与签名门禁约束，不得正式外发 |
| E61 | GitHub Release [v2.2.3](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.2.3) 与 latest 重定向验证 | 正式发布（非草稿/非预发）：仅附 macOS DMG、zip、sha256 侧车与 `latest-macos.json` 四项资产，GitHub 端摘要与标签 artifact 一致；`releases/latest/download/latest-macos.json` 返回 version/tag `2.2.3`/`v2.2.3`，latest DMG 经 `v2.2.3` 资产页重定向到 200、内容长度 49,799,462 字节 |

## V2.2.2 修复版证据（2026-08-18）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E54 | `tests.test_update_check`（21 项，含新增陈旧知识场景） | 先成功（清单==当前）后失败（500）：状态 current → unknown 且 `lastCheckFailed=true`，不再宣称"已是最新"；已知"有新版本"在失败后保留；再成功恢复 current；sidecar 直测 lastErrorAtUtc 非空即陈旧 |
| E55 | 前端契约测试与本地 `check.sh` | 行文案改为按服务端 status 判定（current→已是最新、其余且已检查→"暂时无法确认版本"、未检查→"尚未检查更新"）；check.sh 全绿 |
| E56 | V2.2.2 本机候选构建与 9 步真实验收（2026-08-18，Apple Silicon；打标后以标签 run 为准补记 CI） | 便携包双构建 cmp 字节一致（zip SHA-256 `ad940365…33d8`，1138 条目）；DMG `4161f78a…9502` 反向校验通过；9 步验收 PASS（版本断言从 ZIP 文件名自动推导，currentVersion=2.2.2）；另以真实 GitHub 清单做只读 E2E：V2.2.1 视角 status=current，latest-macos.json 生产链路验证通过（发布 V2.2.2 后同一路径将显示 available） |
| E59 | `v2.2.2` 标签 run [32088401617](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/32088401617) 与 GitHub Release [v2.2.2](https://github.com/frankfang2009/meeting-room-reservation-system/releases/tag/v2.2.2) | 三车道全绿；标签位于合并提交 `5cd6f1ae`；正式 Release 非草稿/非预发并附 macOS 四项资产，zip `ad940365…33d8`、DMG `46c53c96…533a`；Windows 安装包 `d5c06a28…91de` 与累计升级包 `6c66ebf4…fda7` 仅记录为内部候选，未上传 Release |

## V2.2.1 macOS 自托管版证据（2026-08-17）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E47 | 本机（Apple Silicon，macOS）`v2-macos-acceptance.sh` 从候选 DMG 出发的 8 步真实验收 | 挂载 DMG → 从 `/Volumes` 直接启动被拒绝并提示拖出 → 拖出复制 → 启动 → `/healthz` 首启仅回环且未设置 → 首次设置事务 201 → LAN 监听切换且回环可见 install_id → 管理员登录与 bootstrap 版本读取 → 180 秒内首份 catch-up 备份落盘且无 WAL/SHM/journal 伴随 → `停止.command` 干净退出且 service.pid 清理、端口关闭；`data/install.json` 与 `install_id` 自动生成且 `setup_complete` 与数据库一致 |
| E48 | 本机两次独立 `build_macos_package` + `cmp` | 便携包 zip 两次构建逐字节一致（1138 个条目）；zip 反向验证条目、权限（.command 与 runtime/bin 0755）与内容全对齐；`latest-macos.json`、`.sha256.txt`、manifest、SBOM、第三方声明、runtime provenance 侧车齐全；包内无 data/backups/logs、无 `node_modules`、无合成标记 |
| E49 | 本机 `build_runtime_macos` + 冻结解释器冒烟 | python-build-standalone `cpython-3.13.14+20260718` tarball SHA-256 `dca7c3ba…770` 锁定校验通过；裁剪 pip/pydoc/idle/pkgconfig/share/include 后 runtime 94 MB，bin 仅剩 python/python3/python3.13（物化副本、无符号链接）；冻结解释器 `import flask(3.1.3), waitress(3.0.2)` 成功 |
| E50 | 版本检查契约测试（backend `tests.test_update_check`） | 17 项通过：严格 schema、版本比较、24 小时限频、60 秒手动限频、畸形 JSON/超体积/超时/离线安静降级、员工与未登录 403、禁用部署 403、sidecar 损坏自愈、macOS 身份引导幂等与半状态拒绝 |
| E51 | `v2.2.1` 标签 run 32039449562（2026-08-17，合并提交 e6b4839d，三车道全绿） | candidate-linux：Windows 双交付物两次独立构建字节一致；candidate-windows：双零参数门禁 PASS；candidate-macos：便携包双构建字节一致（`MRV2_MACOS_REPRODUCIBLE_BUILD=PASS`，zip SHA-256 `f21b2b0b…2cb77`，与开发机本地构建交叉一致）→ DMG `ee1adcf…413e` 生成与内容校验 → 9 步真实验收 PASS → 候选 artifact 上传。Windows 候选：安装包 `d95508fb…58b1b`、累计升级包 `6e406aed…ab05` |
| E52 | GitHub Release v2.2.1 发布与重定向验证（2026-08-17） | 正式发布（非草稿/非预发）：DMG/zip/sha256 侧车与 `latest-macos.json` 附带；`releases/latest/download/latest-macos.json` 与 DMG 重定向均验证可达。注：GitHub 资产名剥离中文字符，规范中文名写入发布说明，压缩包内顶层文件夹保留中文 |

macOS 自托管版"稳定"门禁 = E47–E51 全绿 + 团队 Apple Silicon 真机抽验 +
GitHub Release 发布说明附全部 SHA-256。本机证据（E47–E50）已于 2026-08-17
在 Apple Silicon Mac 上复跑通过。

## 历史 V2.2.0 本地证据（2026-08-17）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E38 | `v2/scripts/check.sh` | Ruff、compileall、`git diff --check` 通过；backend 94/94、installer 78/78、跨层 29/29、frontend 153/153 通过；真实 Waitress 交接通过；Vite 6.4.3 生产构建成功（CSS 139.88 kB，JS 466.87 kB） |
| E39 | 隔离数据目录、18080 服务、管理员与员工合成账号的真实 Chromium 验收 | 管理员 overall 为有效 3 场、已结束 3 场、4.5 小时、取消 1 场/25%，可切换李静个人 2 场/2.5 小时；员工只有本人面板且无人员选择器，伪造 overall/person 均为 `403 FORBIDDEN`；个人中心已简化为纯设置页，无任何统计入口 |
| E40 | 真实 Chromium 下载两种范围 CSV，并以解析器反读 | 管理员选择李静与员工本人两次下载均为 3 条、15 列，仅含 `QA-EMP-001/002/CANCEL`；UTF-8 BOM、中文表头、文件名和下载完成提示正确；日常正向流程控制台 0 error/0 warning，权限负向测试仅产生两条预期 403 资源错误 |
| E41 | 1440×900 与 1024×720 真实 Chromium 尺寸测量及截图复核 | 两档均为 `document/body/main scrollWidth = clientWidth`；筛选区、三项主指标、取消护栏、趋势、分布、热力图与导出区无文档级横向溢出；1024 档按既定桌面规则有序换行 |
| E42 | 累计升级事务故障注入与包构建测试 | 支持矩阵仅为 V2.1.0；在线备份后先记录并停服再快照完整 data；程序替换失败回滚；身份三文件部分提交可由同包恢复；目标版本提交后的新数据不回滚；确定性更新包、反向加载、篡改拒绝、零参数 BAT 和无 mutable data 均通过 |
| E45 | T1 层 Windows 真实升级验收（PR CI run 32022081677，2026-08-17） | windows-latest 上用冻结 V2.1.0 基线真实 BAT 安装 → V2.2.0 累计升级包真实 BAT 升级一次通过（7m04s）：版本三处一致、install_id 不变、预约/登录会话/房间全部保留、update-receipt complete、无 `.update-*` 残留目录；升级后 app/runtime 树 Users 只读执行、data/backups/logs 无 Users ACE（替换后受保护 DACL 已重固化） |
| E46 | `release-candidate.yml` workflow_dispatch 自 main（run 32022795403，2026-08-17，合并提交 f4104fb8） | 双交付物两次独立构建逐字节一致（`MRV2_REPRODUCIBLE_BUILD=PASS`）：安装包候选 SHA-256 `4fb41974a7c76ac483e68ce69e30356fbb9b401ac20411e621276ce70452f389`，累计升级包候选 SHA-256 `d28873fa4b1e1b6ab3d79d7401e4098cdef831fabad6919660fe2b5f024b055c`；Windows 零参数安装门禁与累计升级包门禁均 PASS |

E43/E44（T1 Windows 真实验收发现的两个备份缺陷修复）已随 v2.1.0 标签基线合入，
记录于下方历史 V2.1.0 证据表。PR #21 已合并（f4104fb8），E38–E42 本地证据已由
合并前 CI 复核；E45/E46 为合并后 main 上的 CI 证据。若后续打 `v2.2.0` 标签，
同源可复现构建应得到与 E46 相同的字节与 SHA（以标签触发的正式 run 为准再行核对）。
T2 层 Windows 实机证据（UAC/SmartScreen/真实重启/局域网第二设备/签名）仍待补，
`formal_external_release_allowed` 继续为 `false`。

## 历史 V2.1.0 增量证据（2026-08-14 至 2026-08-15）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E10 | `v2/scripts/check.sh` | Ruff 和编译检查通过；backend 64/64、installer 60/60、跨层 18/18、frontend 107/107 通过；Vite 6.4.3 生产构建成功（CSS 124.09 kB，JS 425.74 kB） |
| E11 | 对隔离模拟数据库连续创建 3 份备份并以 `keep_count=2` 轮转；在旧备份旁注入伪造 `-wal` / `-shm` / `.part-wal` | 只保留序列 2、3 的 `.db + .json`；伴随文件和隐藏临时文件全部清理；两份可恢复备份均为 `journal_mode=delete` |
| E12 | 使用隔离 18080 服务和模拟账号做真实浏览器回归 | 错误登录后焦点回到密码框；并发占用后草稿跨页保留，选择新时段必须确认原/新时段；成功提示离开日历即清除 |
| E13 | F01 已取消预约详情读取边界；`v2/scripts/check.sh` | 普通员工可读他人 active 详情，读他人 cancelled 稳定返回 `403 FORBIDDEN`；owner/admin 可读 cancelled；全量门禁通过 |
| E14 | F02 笔录室轮询的空闲会话语义；`v2/scripts/check.sh` | 周期性 `GET /api/v1/rooms` 不更新 `_last_active_at`，主动日历 GET 仍更新；全量门禁通过 |
| E15 | F03 备份失败与审计双重故障；`v2/scripts/check.sh` | 失败审计写入异常仅记日志，对管理员仍稳定返回 `500 BACKUP_FAILED`；全量门禁通过 |
| E16 | F04 槽位唯一约束竞争兜底；`v2/scripts/check.sh` | create/update 预检漏过但槽位写入触发唯一约束时均返回 `409 SLOT_CONFLICT` 与最小冲突投影；全量门禁通过 |
| E17 | F05 恢复码回环边界；`v2/scripts/check.sh` | recovery 状态下回环 `/healthz` 可见 `install_id/recovery_code`，局域网来源不返回两字段；全量门禁通过 |
| E18 | F06 长页面键盘滚动；源码测试、真实浏览器与 `v2/scripts/check.sh` | 所有 `.main-canvas` 可聚焦且有可见焦点/滚动条，PageDown 能推动长页滚动；冻结样式 SHA 已同步；全量门禁通过 |
| E19 | F07 会话过期草稿保护；纯函数、源码、真实浏览器与 `v2/scripts/check.sh` | 草稿字段按用户 ID 写入 `sessionStorage`，同账号重登后恢复并提示，异账号不可见，主动退出清除；全量门禁通过 |
| E20 | F08 日历方向键坐标导航；纯函数、真实浏览器与 `v2/scripts/check.sh` | 混合禁用格与预约跨时段占位下，上下键保持笔录室列、左右键保持时段行；全量门禁通过 |
| E21 | F09 时长内部停止点；源码测试、真实浏览器截图与 `v2/scripts/check.sh` | 仅显示 60/90/120/150 四点，并随当前时长和动态上限呈现 reached/available/unavailable；全量门禁通过 |
| E22 | F10 日历换日加载隔离；源码测试、延迟响应真实浏览器与 `v2/scripts/check.sh` | 换日后旧预约不会出现在新日期标题下；加载期间保留房间头、时间轴与安静骨架条；全量门禁通过 |
| E23 | F11 两类预约冲突重检；API/源码测试、真实浏览器与 `v2/scripts/check.sh` | 时段冲突呈现 busy 及仍占用/已可用结果；修订冲突补齐第三动作并按 ID 更新比较基线，同时保留草稿；全量门禁通过 |
| E24 | F12 历史跨月原地追加；API/源码测试、真实浏览器与 `v2/scripts/check.sh` | 更早月份按分隔线追加，不改变月份控件；跨月与同月游标分页复用全部筛选条件；全量门禁通过 |
| E25 | F13 Toast 语义色调；源码/样式测试、真实浏览器与 `v2/scripts/check.sh` | success/info/error 分别映射对勾/信息/警告图标；负面消息不再显示成功对勾，实时播报保留；全量门禁通过 |
| E26 | F14 非模态弹层关闭行为；源码测试、真实浏览器与 `v2/scripts/check.sh` | 预约/日历/历史/用户/审计弹层支持 Esc 与外部点击关闭；Esc 和弹层内完成动作返回触发按钮，外部点击保留新目标焦点；全量门禁通过 |
| E27 | F15 紧凑操作命中区；样式审计、1024×720 真实浏览器与 `v2/scripts/check.sh` | 抽屉返回、提醒确认、地址复制、删除笔录室均不小于 44×44px；新建用户外层原已为 46px，表头与校验摘要不是触控目标；冻结样式 SHA 已同步；全量门禁通过 |
| E28 | F16 三房间日历窄档适配；样式测试、1024×720 截图与 `v2/scripts/check.sh` | 三房间日历由 852/860 的 8px 内部溢出收敛为 852/852，文档宽度保持 1024/1024；更多房间仍可在日历容器内滚动；冻结样式 SHA 已同步；全量门禁通过 |
| E29 | F17 九项低频 UX 小修；纯函数/源码/样式测试、隔离真实浏览器与 `v2/scripts/check.sh` | toast/提醒随抽屉 inert；历史月份限 12 个月且房间/标签为 radio；日历限业务日 ±2 年；个人设置姓名必填并有 busy；事件读取可重试；取消徽章对比度 7.02:1；开始时间按槽对齐；无可用房间给出明确提示；冻结样式 SHA 已同步；全量门禁通过 |
| E30 | F18 API 契约缺口；跨层路由/字段断言与 `v2/scripts/check.sh` | 补齐本人 upcoming、房间删除影响/最多 50 条阻断投影，以及三类只读 integration scope、响应字段、过期与错误码语义；全量门禁通过 |
| E31 | F19 用户裁决；源码/契约断言与 `v2/scripts/check.sh` | 保留预约状态徽章；960/720/620px 仅定义为防御性桌面窗口适配；过期层明确限定当前标签页、预约草稿和同账号恢复；全量门禁通过 |
| E32 | `v2/scripts/check.sh`（V2.1.0 定制收口） | Ruff、compileall、`git diff --check` 通过；backend 79/79、installer 62/62、跨层 20/20、frontend 137/137 通过；Vite 6.4.3 生产构建成功（CSS 129.75 kB，JS 448.43 kB） |
| E33 | schema v1→v2 新库、就地迁移、故障注入和备份恢复自动化 | 新鲜安装直接得到 schema v2；v1 业务数据与 C2/C3/C4/C5 新列在同一事务迁移；中途失败全部回滚；受验证 v1 备份恢复后迁移，迁移失败恢复原现场 |
| E34 | 隔离数据目录、18080 服务与真实 Chromium 浏览器完整回归 | 完成首次设置和 3 笔录室；工作时间修改产生审计；隐藏房间不进入公开大屏；默认标签、60 分钟提醒和个人模板重新进入后仍保存；创建合成预约并复制提醒，剪贴板只含姓名、日期、开始时间和房间，不含案号、事项、备注；控制台 0 错误/0 警告，业务请求均为 200/201 |
| E35 | V2.1.0 版本、安装器与发布契约一致性检查 | `VERSION`、后端产品版本、前端 package/lock、安装启动器与候选 ZIP/payload 名称、SBOM 元数据、产品/API/发布文档统一为 V2.1.0；Linux 可复现构建和 Windows 候选门禁均从 `v2/VERSION` 读取当前名称；旧 V2.0.0 候选与更新基线历史证据未冒充当前发布证据 |
| E36 | 本轮界面跟进的源码/样式回归与 1440×900、1024×720 真实 Chromium 验收 | 工作时间与最近备份均暴露为整行可点击按钮并保留焦点返回；抽屉末个输入与满宽保存操作无重叠；个人中心页头、3 项概览和 4 项数据的布局边界无交叉，两个尺寸下 `scrollWidth = clientWidth`；干净会话控制台 0 错误/0 警告 |
| E37 | 长个人标签预约表单回归、真实 Chromium 边界测量与 `v2/scripts/check.sh` | “本人复核 01”“本人加急 01”等长名称保留完整按钮无障碍名称和悬停文案，视觉文字在各自按钮内省略；四个标签仍保持单行，标签按钮与相邻按钮、备注区域无交叉；全量门禁通过 |
| E43 | T1 Windows 真实安装验收发现备份管道 fsync 只读句柄缺陷；源码修复 + POSIX fcntl 回归测试 + `v2/scripts/check.sh` | 真实 Windows 服务的备份补跑与人工备份此前必然以 `OSError [Errno 9]` 失败（POSIX 单测允许只读 fsync 故未暴露）；`create_backup` 改为读写句柄落盘，新增回归测试锁定备份管道所有 fsync 均为可写句柄；Windows CI 验收见 `v2-windows-acceptance.yml` |
| E44 | T1 Windows 真实安装验收发现备份控制台报告破坏成功路径；源码修复 + pythonw/cp1252 仿真回归测试 + `v2/scripts/check.sh` | fsync 修复后备份文件已成功落盘，但补跑 worker 在 cp1252 重定向句柄上打印中文 `备份完成` 以 `UnicodeEncodeError` 失败并把状态写成 failed；pythonw 计划任务下 stdout 为 None 时 print 同样会失败。备份入口改为重配置 UTF-8 流与 None 安全报告，服务启动补跑子进程注入 `PYTHONUTF8=1`，回归测试仿真两种真实 Windows 上下文 |

本轮修复已改变生产源码，因此下方提交
`e953eff59541f2760e7525b73a2ae2ca54197003` 的 CI 与候选 SHA 只作历史证据；
当前增量提交仍需新 CI、可复现六件套、Windows 实机和签名验收。
`formal_external_release_allowed` 继续为 `false`。

## 历史可复跑证据（2026-08-10 至 2026-08-12）

| 编号 | 命令或证据 | 实际结果 |
| --- | --- | --- |
| E1 | `cd v2/backend && PYTHONWARNINGS=error::ResourceWarning .venv/bin/python -m unittest discover -s tests -v` | runner 64 通过；独立用例 64；继承重复 0；含无有效备份时系统总体告警、备份追平后恢复正常、当前用户已完成活动汇总及本人边界、笔录室删除阻断预约投影、历史状态服务端筛选与游标绑定；真实 Waitress handoff 通过且无 ResourceWarning |
| E2 | `v2/backend/.venv/bin/python -m unittest discover -s v2/installer/tests -v` | runner 60 通过；独立用例 60；继承重复 0 |
| E3 | `v2/backend/.venv/bin/python -m unittest discover -s v2/tests -v` | runner 18 通过；独立用例 18；继承重复 0；含个人活动服务端聚合/本人边界与损坏或迁移后虚拟环境重建契约 |
| E4 | `cd v2/frontend && npm run check` | ESLint 0 告警；104/104 通过；含抽屉首个可见字段自动聚焦/背景隔离、个人中心偏好设置单入口、个人中心真实活动概览/四项统计、热力图及按日下钻删除、账号隔离默认首页、服务端个人标签保存、滑块端点坐标、下一条同室预约动态上限、服务端时间下的过期时段禁用、日历刻度与当前时间线、紧凑日期导航、单/双/多房间布局、房间统计刷新、笔录室删除预检/阻断预约直达调整与返回、临近预约导航时钟徽标、取消记录中文状态/克制标签/正常与已取消筛选、真实 LAN 地址复制及 HTTP fallback、安全审计中文化/隐藏/未读提醒回归；全局 CSS 拆分契约和更新后的源码 SHA 通过；Vite 6.4.3 生产构建成功（CSS 121.80 kB，JS 422.69 kB） |
| E5 | `v2/backend/.venv/bin/python -m ruff check --no-cache v2/backend v2/installer v2/tests`、`v2/backend/.venv/bin/python -m compileall -q v2/backend v2/installer v2/tests`、`git diff --check` | 全部通过 |
| E6 | `.github/scripts/v2-reproducible-build.sh` 对历史提交对应源码执行两次独立 source/frontend/runtime/payload/package 构建并导出六件套 | 两个副本分别完成 `npm ci`，两次构建逐层一致并输出 `MRV2_REPRODUCIBLE_BUILD=PASS`；候选 ZIP SHA-256 为 `48d4b2d52feea9e790cbb069ce3bbafe450ff09f359888b2f1e7de8bf084177b`；六件套位于 ignored `v2/out/release-20260812/six-pack-3` |
| E7 | `cd v2/backend && .venv/bin/python -m unittest tests.test_hardening.SetupListenerProcessTests.test_real_waitress_setup_handoff_has_no_bad_file_descriptor -v` | 真实 Waitress 子进程收到 setup 201，连续两次确认 `bind_mode=lan`；无 `Bad file descriptor`/`Errno 9` |
| E8 | 历史提交中的 `.github/workflows/v2-baseline.yml` YAML 解析 | 当时的候选 workflow YAML 解析通过；当前工作流已按上方公开仓库自动化分层替代 |
| E9 | GitHub Actions 对提交 `e953eff59541f2760e7525b73a2ae2ca54197003` 的 [push run 31611162491](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/31611162491) 与 [PR run 31611166614](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/31611166614) | 两条运行均通过 Linux contracts、独立双构建、六件套上传及 Windows hosted candidate gate；下载 push artifact 后与本地六件套六个文件逐字节一致，ZIP SHA-256 同为 `48d4b2d52feea9e790cbb069ce3bbafe450ff09f359888b2f1e7de8bf084177b`；仅有 Actions Node 20 弃用提示，不影响本轮结论 |

此前本地候选 ZIP SHA-256
`e3c371e360beb4fa9242b353cec81236d17b36d5e57fd8d37b5faea9b976c6a8`
已因后续滑块、过期时段和本次 P1/P2 修复明确作废，不得分发。历史源码的本地六件套
位于 ignored `v2/out/release-20260812/six-pack-3`，ZIP SHA-256 为
`48d4b2d52feea9e790cbb069ce3bbafe450ff09f359888b2f1e7de8bf084177b`。
该候选已因 2026-08-14 生产源码变更明确撤销，不得分发或作为当前验收证据。

## 源码、契约与安全自动化

- [x] 角色统一为 `admin | employee`，共享日历可见性与本人/管理员写权限由前后端共同锁定。（E1、E3）
- [x] fresh-install、无 V1 读取/迁移/删除边界已写入产品契约并有相邻 V1 指纹测试。（E1、E2、E3）
- [x] 预约、占用槽和事件的 create/update/cancel 故障点均验证事务回滚。（E1）
- [x] 公开大屏由服务端白名单投影，前端遇到额外私有字段立即拒绝。（E1、E3、E4）
- [x] setup 响应完成后才由 Waitress 主循环关闭旧 listener；前端等待两个稳定 LAN 健康响应后自动跳转，失败可重试。（E1、E4、E7）
- [x] 重新登录在 session+bootstrap 完整校验前完全卸载旧工作台 DOM；失败仍保持隔离，用户或角色变化再通过 keyed remount 清除抽屉、token、审计、用户列表和草稿。（E4）
- [x] 管理员编辑他人预约时使用原 owner 的个人标签；缺少 owner 标签时不回退到管理员语义。（E1、E3、E4）
- [x] 日期、月份、带时区审计范围及绑定筛选的游标覆盖最小值、最大值、非法格式和反向范围；`9999-12` 稳定返回 422 JSON。（E1）
- [x] `purpose` 在前端、后端、API 契约和产品契约中统一为必填，服务端不注入默认事项。（E1、E3、E4）
- [x] API 413/404/405/500/503、requestId、登录限速、会话空闲/绝对过期、备份失败和恢复 fail-closed 自动化通过。（E1、E4）
- [x] 普通用户错误提示覆盖服务未启动、非 JSON、权限不足、session 失效、数据库恢复、端口冲突及备份/恢复失败，详细异常只写日志。（E1、E3、E4）
- [x] 正式 Runtime 钉死 CPython 3.13.14 官方 `embed-amd64` URL/SHA、requirements lock 摘要和完整 runtime 树；伪 PE、替换身份和合成 fixture 不能进入正式 `Bundle.load`。（E2、E3、E6、E9）
- [x] 制品级 CycloneDX SBOM 与许可证侧车生成逻辑覆盖 CPython/Python runtime 和 package-lock 中的前端生产依赖；开发构建工具不冒充运行时依赖，内外 manifest 绑定正式 lock 摘要。（E2、E3、E6、E9）
- [x] 候选构建脚本在两个独立源码目录分别构建 frontend、wheelhouse、runtime、payload、全新安装包与累计升级包，并比较每层结果；V2.5.1 标签已取得同源 CI 证据。（E106）
- [x] Windows BAT 与候选门禁对 launcher 缺失、工具目录缺失、runtime Python 缺失/启动失败、产品拒绝和产品成功使用独立码或精确 marker。（E2、E3）
- [x] 未使用的 `getReservation/getUsers/getPreferences` 已删除；`getRooms` 作为预约变更后的房间统计刷新接口保留并有调用；变更记录、审计和提醒接口保留。（E4）
- [x] 个人中心简化为纯偏好设置页（移除“我的活动”统计页），个人统计唯一入口是数据中心本人视角；全应用只有一套 reports 统计口径。（E38、E39）
- [x] 数据中心对两种角色开放；员工 self-only，管理员 overall/self/person；范围先由服务端解析，员工扩权请求稳定 403。看板不含排名、绩效分数、案件量或利用率。（E38、E39、E41）
- [x] CSV 复用当前服务端范围和筛选，固定 15 列、UTF-8 BOM、CRLF、20,000 行上限、公式防护与无业务内容审计；真实下载与反读通过。（E38、E40）
- [x] 系统数据库可用但尚无有效备份时，总体状态与备份服务一致显示告警；完成备份并追平当前序列后才恢复“系统运行正常”。（E1）
- [x] 抽屉打开时首个可见字段立即获得焦点，主工作台同步进入 `inert`/`aria-hidden` 隔离；关闭后焦点返回原触发控件。个人中心偏好设置只保留标签页单入口。（E4；本轮本地真实浏览器已复核 1024×720 与 1440 宽度，Windows 实机仍按下方门禁执行）
- [x] 日历头部把日期跳转合并到日期标题，并将前一天/今天/后一天收为一个分段控件；正式 LAN 模式只在真实地址存在时提供复制操作，普通 HTTP 浏览器有安全 fallback。（E4）
- [x] 笔录室删除先由只读服务端预检分流；无未结束预约才确认删除，有阻断预约则返回最多 50 条管理员可操作投影及总数，前端列出并直达调整/详情且可返回原清单；DELETE 仍在事务中复检。（E1、E4）
- [x] V2.2.0 离线累计升级器、独立 runtime、零参数 BAT、确定性构建器、来源矩阵、停服快照、程序/数据回滚、部分身份提交恢复及提交后数据保护已有自动化；评审修复后升级在替换 `app`/`runtime` 后重新固化受保护 DACL，回滚/恢复路径同样固化，断电遗留旧程序临时目录自动清理；正式外发仍由 Windows 10/11、普通用户与签名门禁阻断。（E38、E42）
- [x] 项目本地 Python/Node 版本、隔离依赖、Ruff/ESLint 及一键 bootstrap/check 命令已经固定；V2 不再复用视觉原型的 `node_modules`。（E4、E5）
- [x] 全局 CSS 继续按功能域拆分；入口顺序和更新后的源码 SHA 由测试锁定，滑块、日历、房间和安全审计规则只落在对应功能域。（E4、E6、E9）

## V2.5.2 Windows 门禁（实机与签名仍未完成）

- [x] 历史 `v2.5.0` 标签已在 GitHub Actions 完成 Linux 双构建、Windows hosted candidate gate 与 macOS 候选验收并归档 artifact。（E104）
- [x] 历史 V2.5.1 合并前 CI 已覆盖 Linux/macOS/Windows、Windows 全新安装以及 V2.1.0→V2.5.1 累计升级与健康失败回滚；其中 PR #51 的 [run 33369760223](https://github.com/frankfang2009/meeting-room-reservation-system/actions/runs/33369760223) 验证了回滚前任务定义为 `Disabled` 且活动实例归零的 fail-closed 修复；正式标签候选 SHA 与制品摘要已登记为 E106。
- [x] V2.5.2 完成 Windows 全新安装、V2.1.0 累计升级和故障回滚自动化（E110），核对
  [#65](https://github.com/frankfang2009/meeting-room-reservation-system/issues/65) 所跟踪的间歇性回滚失败。
- [ ] 使用 V2.5.2 候选及本次 SHA 在无客户数据的专用测试机执行验收。
  [V2.5.1 内部复测清单](V2.5.1-WINDOWS-INTERNAL-RETEST-CHECKLIST.md) 只用于追溯原候选。
- [ ] 普通用户在 Windows 10 双击真实候选零参数 BAT，记录 UAC 接受与取消。
- [ ] 普通用户在 Windows 11 双击真实候选零参数 BAT，记录 UAC 接受与取消。
- [ ] 从最终冻结 V2.1.0 实机安装执行 V2.5.2 零参数累计升级，核对账号、预约、设置、备份、日志、install_id、原任务/防火墙/运行状态全部保持。
- [ ] 在 V2.1.0→V2.5.2 实机升级的程序替换、健康检查和身份提交阶段分别故障注入，验证提交前回滚与提交后不回滚新数据。
  `V2.5.0-WINDOWS-PHYSICAL-ACCEPTANCE-GUIDE.md` 只绑定历史 V2.5.0 全新安装候选；
  执行 V2.5.2 实机门禁前必须另建并审核当前任务书，不得替换旧指南版本号或复用
  V2.3/V2.4.1 历史任务书。
- [ ] 验证固定 `%ProgramFiles%\会议室预约系统V2` 安装、中文 UI、标准用户账户和 UAC 路径。
- [ ] 首次设置前第二台局域网电脑无法连接；设置完成后自动上线且第二台电脑可连接。
- [ ] private/domain 防火墙规则只开放 TCP 8080 到 `LocalSubnet`。
- [ ] 真实重启后 V2 专属主任务与每日备份任务正常启动、补跑且不重复并发，并定点复核局域网地址已刷新为当前有效地址。
- [ ] 实机端口冲突不杀未知进程、不换端口，并显示可操作提示。
- [ ] 标准用户不能修改程序，也不能读取数据库、secret、PID、日志或备份；维护入口按需 UAC。
- [ ] 删除、损坏或代际篡改已设置数据库后不初始化、不重开 setup，并完成真实备份恢复演练。
- [ ] 每日备份、超过一天启动补备份、30 份轮转、恢复故障回滚和跨重启恢复通过。
- [ ] SmartScreen、EDR、AppLocker、单位组策略及未签名包分发结果已记录；不得关闭安全软件规避。
- [ ] 1024×720、1280×720、1440×900、1920×1080 的 Windows 浏览器视觉回归通过。
- [ ] 键盘焦点、抽屉焦点陷阱、管理员→员工会话过期重登、电视大屏长时间刷新完成实机验收。
- [ ] Authenticode 签名、签名后验签与签名制品 SHA 归档完成；没有证书时正式外发门禁保持关闭。

## 发布物

V2.5.2 以 E110–E112 为准。下列 E104–E107 为历史发布证据。

- [x] 对 V2.5.2 两套 Windows 包与 macOS 便携包执行独立双构建，核验摘要、清单、SBOM、
  第三方声明、运行时来源及反向加载。（E111）
- [x] macOS V2.5.2 已设为 Latest，四项资产下载及摘要复核通过。（E112）
- [ ] 候选包不得包含业务数据、密钥、日志、备份或测试文件。逐项检查发现 Windows 冻结运行时
  随第三方依赖带有 `colorama/tests/`，因此不将 Windows 无测试文件这一项标为已通过。

- [x] 为 V2.5.1 标签源码生成全新安装与累计升级两套 ZIP、SHA、manifest、SBOM、第三方许可证和 runtime provenance，并完成反向加载。（E106）
- [x] 正式标签 workflow 对两套 Windows 候选与 macOS 便携包完成独立双构建及字节一致性门禁。（E106）
- [x] V2.5.1 标签候选确认不含数据库、secret、日志、备份、测试文件、`node_modules` 或源码映射。（E106）
- [x] 用户说明明确 V2 全新安装、V1 不迁移，以及恢复/日志/网络安全边界。（E2、E3）
- [ ] 将通过 CI 和 Windows 实机验收的最终同一 SHA 两套候选及侧车移入受控发布归档。
- [x] macOS 历史证据：`v2.5.0` 标签 run 的候选 ZIP/DMG/清单已作为正式发布物；GitHub Release 仅附四项 macOS arm64 资产并记录完整 SHA-256，且设为 latest。（E104、E105）
- [x] macOS：以 `v2.5.1` 标签 run 的候选 ZIP/DMG/清单发布 GitHub Release，仅附四项 macOS arm64 资产并记录完整 SHA-256，且设为 latest。（E106、E107）
- [ ] macOS 团队 Apple Silicon 真机抽验：从 V2.5.2 GitHub Release 下载正式 DMG 核对 SHA 并复跑 9 步验收，补记独立于 CI 的实体设备证据。
- [ ] 完整归档 Windows 10/11、标准用户、备份恢复、重启、第二台电脑和安全软件证据。

## 已撤销候选

2026-08-09 首版候选，以及 2026-08-10 早期本地 SHA
`aad1c9b39224db570d129af344cf3a1d12ec1677f159985154527fc282a48e1a` 和仍保留在
ignored `v2/out` 验证目录中的
`eedee50ece4a198c98e79867b7bf961a36d6432d7aa4a3954ae6f9e967f259d6`，以及 CSS 拆分后但本次 UI 修复前的
`e3c371e360beb4fa9242b353cec81236d17b36d5e57fd8d37b5faea9b976c6a8`，以及 2026-08-12 后续历史候选
`48d4b2d52feea9e790cbb069ce3bbafe450ff09f359888b2f1e7de8bf084177b`，均已明确撤销，
不得继续分发或用作验收证据。旧审核只保留问题追踪价值；本清单只承认上方各证据表
按编号明确列出的可复跑结果。历史自动化与已撤销候选均不能批准 Windows 正式外发。
