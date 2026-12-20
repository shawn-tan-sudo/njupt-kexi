# 课隙 · 南邮仙林自习助手

刚在教一上完课，45 分钟后要去教四，值得去趟图书馆吗？

「课隙」用 Python、Flask 和 MySQL 做了两个页面。一个帮你找地方自习，另一个让你顺手告诉下一位同学哪里还有空座。

![从教一去教四的自习地点查询结果](docs/home.png)

## 课间能坐下来多久

以图书馆 302 自然科学阅览室为例，去程用 5 分钟，赶去教四再用 6 分钟，提前 5 分钟进教室。这段课间还剩 **45 − 5 − 6 − 5 = 29 分钟** 可以自习。两段路程都包含楼内步行时间。

- 在教一至教四、4 栋学科楼、图书馆 8 个区域中筛选，支持“需要插座”和“只看有位”。
- 优先展示空位充足的地点，座况相同时按可自习时间从长到短排列。
- 每次查询只采用最近 30 分钟内的最新反馈。没有有效反馈时显示“待确认”。
- 同一浏览器会话在每个地点保留一条反馈，可以修改或撤回。无需注册。

![更新图书馆 204 教学参考阅览室的座况](docs/edit.png)

本项目为非官方的本地演示应用。步行时间、插座和样例座况均为演示数据。楼栋开放范围请以现场安排为准，应用未接入学校的预约或门禁系统。

## 本地运行

使用 Python 3.12 和 MySQL Community Server 测试。请先启动本机 MySQL，在项目根目录打开终端。

### 1. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell 可用 `py -m venv .venv` 创建环境，再运行 `.\.venv\Scripts\Activate.ps1` 激活。

### 2. 初始化 MySQL

使用有建库、建表和创建视图权限的账号连接数据库。

```bash
mysql --default-character-set=utf8mb4 -u root -p
```

确认没有同名业务库后，在 MySQL 命令行依次执行下列命令。首次安装时执行一次即可。

```sql
SOURCE schema.sql
SOURCE demo.sql
EXIT
```

脚本创建 `njupt_kexi` 数据库，导入 9 栋楼、45 条步行时间记录、16 个自习地点和 6 条示例反馈。

### 3. 启动应用

在 macOS 的 zsh 终端输入以下命令，按提示输入 MySQL 密码。

```zsh
read -s "DB_PASSWORD?MySQL 密码 " && export DB_PASSWORD
python app.py
```

Windows PowerShell 可用以下命令。

```powershell
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", (Read-Host "MySQL 密码" -AsSecureString)).Password
python app.py
```

打开 <http://127.0.0.1:5233/>。按 Ctrl+C 停止服务。

### 4. 验证两个页面的数据交互

1. 在首页选择教一到教四、课间 45 分钟，勾选“需要插座”和“只看有位”，点击“查找座位”。
2. 在隐私窗口打开首页，选择“图书馆”，为 204 室提交一条“空位充足”的反馈。
3. 刷新原窗口，查看 204 室的留言和排序。回到隐私窗口，在“管理反馈”里修改或撤回，再刷新原窗口检查结果。

示例反馈从导入时开始计时。若打开应用时已经过期，取消“只看有位”，提交新反馈即可继续体验。

## 配置

| 环境变量 | 用途 |
| --- | --- |
| `DB_USER` | 本机 MySQL 用户名，默认 `root`。也可使用仅有查询和反馈写入权限的专用账号。 |
| `DB_PASSWORD` | 数据库密码，默认为空。请在本机设置。 |
| `DB_PORT` | 本机 MySQL 端口，默认 `3306`。 |
| `DB_SOCKET` | 可选的 Unix 套接字路径。 |
| `KEXI_KEY` | Flask 会话密钥。默认每次启动随机生成，若需跨重启保留会话，请在本机设置稳定的随机密钥。 |

清除浏览器 Cookie 后将失去原会话的反馈管理权限。请勿将数据库密码或密钥提交到仓库。

## 校园资料

楼栋名称参考南京邮电大学的[教学楼信息](https://www.njupt.edu.cn/2026/0611/c72a303994/page.htm)和[学院所在楼栋](https://yzb.njupt.edu.cn/gyjspydwlxfs/list.psp)。馆内区域参考[仙林馆阅览室分布](https://lib.njupt.edu.cn/2025/0905/c1429a288168/page.htm)与[经典阅读共享空间](https://lib.njupt.edu.cn/2026/1113/c1428a311606/page.htm)。校园插画以[图书馆彩虹阶梯](https://lib.njupt.edu.cn/2024/0927/c1429a270488/page.htm)为灵感。

## 许可证

Copyright © 2026 Shawn. [MIT License](LICENSE)
