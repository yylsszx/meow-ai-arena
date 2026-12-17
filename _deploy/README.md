# meow-ai-arena · 交互应用 + 静态镜像（Cloudflare Pages 部署源码）

本目录是站点 `meow-ai-arena.pages.dev` 的部署源码。站点现由一个**交互式单页应用（SPA）**作为主入口，同时保留整仓库的静态文件镜像供应用内的链接直接打开。

## 目录内容

- `app/`：交互式单页应用（本站首页）。
  - `index.html`：SPA 主体，hash 路由，包含六个视图：总览、赛事一览、分集详情、排行榜、角色图鉴、回放中心、资料与源码。
  - `data.js`：由仓库自动生成的结构化数据（`window.MEOW_DATA`）：15 期赛事、7 张可解析排行榜、77 个回放、22 张立绘、13 组表情。
  - `assets/`：经 WebP 压缩缩略的立绘与表情（约 5.8 MB），保证应用轻量。
  - 应用内所有「回放 / README / 文档」链接以 `../` 指向镜像中的原始文件。
- `build_pages.py`：静态镜像生成器。逐文件原样复制仓库（排除 `.git` 与 `_deploy`），为无 `index.html` 的目录生成索引页，仓库自带的回放查看器一律保留。
- `homepage.html`：原手写镜像首页，部署后位于 `/mirror.html`。
- `deploy.sh`：一键构建 + 部署脚本。

## 部署产物布局（`dist/`）

```
index.html   -> 入口，自动跳转到 /app/
app/         -> 交互 SPA（含 assets、data.js）
mirror.html  -> 原镜像首页
<repo>/...   -> 逐字节镜像的仓库文件（回放、文档、源码、素材）
```

## 重新构建并部署

```bash
export CLOUDFLARE_API_TOKEN='<your token>'
export CLOUDFLARE_ACCOUNT_ID='<your account id>'
bash _deploy/deploy.sh
```

脚本用 `build_pages.py` 生成 `_deploy/dist/`（8349 个镜像文件），复制 SPA 到 `dist/app/`，写入入口跳转页，再用 Wrangler 上传到 Cloudflare Pages 项目 `meow-ai-arena`（生产分支 `main`）。

## 数据生成

`app/data.js` 由生成脚本扫描仓库得到：排行榜从各集 `results/*.json` 提取（land/bomberman/ctf 的 BT 实力值、tank 终场赛、battle 总榜、bridge 关卡均分），其余集的专项成绩以 README 链接呈现。素材用 Pillow 转为 WebP 缩略图。

`build_pages.py` 顶部的 `MIRROR_DATE` / `UPSTREAM_HASH` 是为保持镜像显示一致而固定的常量，可按需更新。
