# 01 电脑环境准备 - Windows

这一步的目的是让电脑具备运行 backend、frontend 和 MySQL database 的基础工具。

## 需要安装的软件

- JDK 17：运行 Spring Boot backend。
- Maven 3.8 或更高版本：下载 Java dependency 并启动 backend。
- Node.js 18 或更高版本：运行 Vue 3 frontend。
- npm：随 Node.js 一起安装，用来下载 frontend dependency。
- MySQL 8.0：保存项目数据。

## 检查方式

1. 在项目根目录双击 `scripts\check-env.bat`。
2. 如果看到 Java、Maven、Node.js、npm 的版本号，说明 PATH 基本配置正确。
3. 如果某一项显示 `[缺失]`，请安装对应软件，安装后重新打开一个 PowerShell 窗口再检查。

## PowerShell 手动检查命令

```powershell
java -version
mvn -version
node --version
npm --version
mysql --version
```

## 解压路径建议

建议把 zip 解压到 `D:\bishe-delivery\failed-real_generate-3a864211`。路径越简单越好，避免空格、特殊符号和太长的中文路径。
