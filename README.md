# Saitama vs. Genos in 3D

![Saitama and Genos](cover.jpg)

**[Download the complete project · V24 Director’s Cut · 415 MiB](https://github.com/Quiante20/Saitama-vs-Genos-3D/releases/download/v24-directors-cut/Saitama-vs-Genos-3D-V24-DirectorsCut.zip)** · [107 shots](Shots.csv) · [Renderer guide](03_V24/README.md)

An unofficial One Punch Man fan project. I kept coming back to the split second when Saitama stops his punch. After 24 versions, that pause still reminds me how much the original animators could say with a single drawing.

### What should I open?

Extract the full release ZIP first. GitHub’s green **Code** button gives you the source without the scene data.

- **Watch** the first 12 seconds in `01_V24_Preview.mp4` (silent).
- **Explore the animation** in `02_V20_Animation.blend` (tested with Blender 5.3.1). Try frame 9817 to see the punch stop. This is an earlier animation study. Changes here do not update V24.
- **Edit the final visuals** in `03_V24`. Python controls motion and camera timing. ModernGL and GLSL render the frames. There is no V24 Blender file.

### Working from a clone

Copy `03_V24/project/V20/work/` from the full ZIP to the same location in your clone. Keep all five version folders. Install the [dependencies](03_V24/README.md), then try shot 37.

```sh
cd 03_V24
python scene.py verify
python render.py --shot 37 --width 640 --samples 2 --name shot37
```

Open `out/shot37/render.mp4`. The output has no audio. Pick a different name for another run.

### 中文说明

**[下载完整工程包](https://github.com/Quiante20/Saitama-vs-Genos-3D/releases/download/v24-directors-cut/Saitama-vs-Genos-3D-V24-DirectorsCut.zip)**。请先完整解压。点绿色 Code 按钮下载的源码缺少场景数据。

只想看效果，打开 12 秒无声样片。想拆开看动作和镜头，用 Blender 打开 V20，拖到第 9817 帧看停拳。想改成片里的画面，进入 [03_V24](03_V24/README.md)。V24 的后续调整写在代码里，和 Blender 文件不会互相同步。

如果你已经克隆了仓库，把完整包里的 `03_V24/project/V20/work/` 复制到仓库的相同位置，再按上面的命令试渲染。无需 AI 账号。

### Project notes

No original anime footage or soundtrack is included. Characters belong to their respective rights holders. No open-source license is included.

Full ZIP SHA-256: `b05f088655729cf50cf8915fe80c802f6c0676485353da0ad5831c509ada43f4`
