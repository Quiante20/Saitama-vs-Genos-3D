# 师徒对练 · Saitama vs Genos 3D / V24 Director's Cut

这里就是视频里用的最新版。你可以直接从这里改画面，不用先打开 Blender。上一级的 .blend 文件停在 V20，两边的修改不会互相同步。

看到 project 下面有 V20 到 V24 五个文件夹，全部留着就好。它们各自存着最新版要用的东西。照下面的步骤运行，程序会自己找到它们。

这里用 Python 控制动作和镜头，用 ModernGL 和 GLSL 生成画面。输出的视频没有声音。

## 在 Windows 上运行 / Quick start

使用 Python 3.12 和支持 OpenGL 4.3 的显卡。导出 MP4 还需将带 libx264 的 FFmpeg 加入 PATH。解压后在本文件所在目录打开命令提示符。

~~~bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python scene.py verify
python render.py --list
python render.py --frames 1191 --width 960 --name still
python render.py --shot 37 --width 640 --samples 2 --name shot37
~~~

在 out/still 看单帧，在 out/shot37/render.mp4 看视频。重复渲染时请换一个 --name，程序不会覆盖已有输出。

## 修改镜头 / Editing

- shots.csv 列出 107 个镜头。帧号按 30 fps 计，从 0 开始，区间包含起点、不含终点。视频输出为 60 fps。
- project/V24/src/direction.py 是 V24 导演调整入口。V20 到 V24 共同组成当前渲染器，各目录均需保留。
- project/V20/work 存放场景数据。如校验失败，请从原压缩包重新解压。
- 全片渲染命令为 `python render.py --range 0 5976 --width 1920 --name full`。

This editable Python / GLSL project renders silent footage without the original video. Use Python 3.12, OpenGL 4.3 and FFmpeg with libx264. Run the commands above in Windows Command Prompt. Choose a new output name for each run. Keep all V20–V24 directories together.

## 权利说明 / Rights

非官方同人项目。原作角色及相关权利归原权利人。此包未附开放许可。
Unofficial fan project. Original characters belong to their respective rights holders. No open-source license is included.

## 用 AI 助手试改一个镜头 / Optional AI editing

在 03_V24 打开编程助手，复制下面这段。手动编辑也可按相同步骤先对比一帧。

> 先读 README.md 和 shots.csv，校验场景数据。找到控制第 37 镜火光的代码，先以 960 宽渲染第 1191 帧作为 before。只在工程副本中稍微降低这一镜的火光亮度，用相同参数输出 after。对比前后两帧并列出改动文件，再渲染第 37 镜检查连续性。保留原始数据和已有输出。

shots.csv 使用 30 Hz 帧号。例子中的 1191 对应 Blender 第 2383 帧。上级目录的 V20 文件仅供动作参考，修改它不会传回这里。
The renderer uses precomputed data. Blender frame = 2 × start30 + 1 at a shot's first frame. V20 edits are independent.
