# 博主运营中台

一套在本机运行的创作者工作台。前端使用 Vue 3、TypeScript 和 Vite，后端使用 Flask 和 SQLite，macOS 桌面窗口使用 Swift 和 WebKit。

## 运行完整版

使用 Node.js 24、pnpm 11 和 Python 3。在仓库根目录执行以下命令。

```sh
pnpm install --frozen-lockfile
pnpm build
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Flask
python3 server/server.py
```

打开 [本机工作台](http://127.0.0.1:5057/)。构建会生成 `server/web/index.html`，启动 Flask 前请先构建一次。开发时保持 Flask 运行，在另一个终端执行 `pnpm dev`。Vite 会将 `/api` 请求转发到本机 Flask 服务，开发页面会读写同一个数据库。

## 数据与功能

- 12 个页面覆盖多平台账号、选题、日历排期、发布清单、竞品、文案改写、用词检测、收益和商单。
- `src/App.vue` 负责导航，`src/store.ts` 负责响应式数据和接口访问。保存和删除按记录进行，加载失败时暂停写入。
- `src/content.ts` 保存平台信息和文案模板。`src/metrics.ts` 处理本地日期、汇总和到手金额。
- `server/server.py` 在 `~/Documents/博主运营中台_data/` 读写 SQLite 数据和本机配置。请勿将数据库或密钥提交到仓库。
- 可选的 AI 功能会将待改写素材发给所配置的模型服务。未配置或连接失败时使用本地模板。热点功能需要网络。
- 双击构建后的页面可进入独立模式，继续使用浏览器的 `blogger_platform_v1` 本地数据。此前使用独立版的用户可先备份原文件，再将构建结果复制到原路径。独立模式和 SQLite 的数据相互独立。

## 检查与桌面版

```sh
pnpm check
pnpm test
```

`macos/` 保存 Swift 窗口、应用配置、图标和生成脚本。已有桌面应用可以在退出后备份并替换 `Contents/Resources/server/web/index.html`。桌面窗口通过 `/usr/bin/python3` 启动后端，该解释器需要能导入 Flask。
