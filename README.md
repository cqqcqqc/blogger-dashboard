# 博主运营中台

本地管理内容日历、选题、平台账号、运营数据、竞品和商务合作。桌面版使用 Swift 和 WebKit，后端使用 Flask 和 SQLite。

## 运行完整版

在项目根目录执行以下命令。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Flask
python3 server/server.py
```

打开 [本地首页](http://127.0.0.1:5057/)。程序首次启动时在 `~/Documents/博主运营中台_data/` 创建数据库。个人数据和 AI 配置不随代码分发。

## 文件说明

- `server/web/index.html` 是桌面版使用的前端，包含账号编辑和一键粘贴功能。
- `server/server.py` 提供本地接口并保存数据。
- `macos/` 包含桌面窗口、应用配置和图标源码。桌面版从应用包的 `Contents/Resources/server/` 启动服务，使用的 `/usr/bin/python3` 需要能导入 Flask。
- `博主运营中台.html` 是可以单独打开的早期版本，使用浏览器本地存储，与完整版的数据相互独立。
