# 用便宜模型的播放器 · CheapPlayer

一个给东方 Project 同人音源量身定做的 Android 播放器：单 Activity + WebView 前端 + 原生 `MediaSession`，本地音视频、弹幕、封面墙、在线搜索一体。

> 安装包体积较大（约 195 MiB），已作为 **Release 资产** 发布，不放进仓库文件树。

## 下载

**[⬇ cheap-player-v1.14.514.apk](https://github.com/lizihan114514/yg-cheapplayer/releases/download/v1.14.514-0721.67/cheap-player-v1.14.514.apk)** · 195 MiB

在手机上点开安装即可（需允许「安装未知来源应用」）。全部版本见 [Releases](../../releases)。

## 应用信息

| 项目 | 值 |
| --- | --- |
| 应用名 | 便宜模型做的播放器 |
| 包名 | `com.yg.cheapplayer` |
| 版本名 | `1.14.514-0721.67` |
| 版本号 | `114514` |
| minSdkVersion | 23（Android 6.0） |
| targetSdkVersion | 33（Android 13） |
| 安装包大小 | 203,866,030 字节（约 195 MiB） |
| SHA-256 | `22b2a8944ec1ca4ce8aa4578e8b80986149e95d0daea53ff35a6555bf57cdaea` |
| 签名 | 自签名证书 `CN=YG, OU=DSH, O=YG` |

## 功能

- **本地播放**：音乐、视频统一入口，支持文件夹扫描与播放列表
- **弹幕**：内置 `danmaku.js` 弹幕引擎与词库，视频页可滚动弹幕、可调字号与透明度
- **通知栏与耳机键**：`MediaSession` + `MediaStyle` 通知，支持上一首 / 播放暂停 / 下一首，锁屏可控
- **后台播放**：前台服务 + `WakeLock`，切到后台不断音
- **在线搜索**：页面内直接搜在线音源，支持私人 FM、今日推荐、最近播放
- **歌词**：跟随播放滚动显示
- **外观**：专辑封面墙、可换背景与皮肤、深色适配
- **导出**：可把内置封面 / 图片写入相册（`MediaStore`）
- **内置素材**：5 段东方同人 MV（bad apple、琪露诺、いろは 等）+ 100 余首 `.ogg` 音源 + 封面图

## 技术栈

- 前端：`assets/index.html`（约 190 KB，原生 JS/CSS，无框架）
- 原生：Java，单 `classes.dex`（约 33 KB），仅依赖 Android Framework —— 无 AndroidX、无 ExoPlayer、无 Kotlin
- 桥接：`WebView` + `@JavascriptInterface`，前端通过 JS Bridge 调原生播放器与通知控制
- 媒体：`MediaPlayer` / `VideoView` 系原生播放能力

## 体积说明（为什么走 Release）

GitHub 单个文件上限 100 MiB，直接 `git push` 一个 195 MiB 的 APK 会被拒绝。因此：

1. 仓库只放说明与脚本；
2. APK 通过 **Release 资产** 上传（单文件上限 2 GiB）；
3. 需要把 APK 纳入 git 历史时，改用 Git LFS（免费额度 1 GiB）。

上传脚本见 [`upload_release.py`](upload_release.py)：

```bash
export GITHUB_TOKEN=ghp_xxxxxxxx
python3 upload_release.py \
  --repo OWNER/REPO \
  --apk "cheap-player-v1.14.514.apk" \
  --tag v1.14.514-0721.67 \
  --name "便宜模型做的播放器 v1.14.514" \
  --notes-file README.md
```

## 已知限制

- 自签名证书，无法覆盖安装官方签名的版本
- `targetSdk 33`，在 Android 14+ 上部分后台行为受系统限制
- 素材为东方 Project 同人作品，版权归原作者，仅供学习交流

## 更新日志

### v1.14.514-0721.67
- 当前发布版本
