# Cloudflare Pages 静态镜像构建与部署

本目录保存线上站点 `meow-ai-arena.pages.dev` 的可复现构建源码。线上站点是
整个仓库的浏览器可浏览静态镜像，由 `build_pages.py` 从仓库内容生成：

- 逐文件原样复制仓库内容（排除 `.git` 和本 `_deploy` 目录）；
- 为每个**没有** `index.html` 的目录生成一个目录索引页（仓库自带的
  `index.html`，例如各集回放查看器，一律原样保留、不覆盖）；
- 根目录使用 `homepage.html` 作为定制首页。

生成结果（`_deploy/dist/`）与线上部署逐字节一致：8349 个文件、文件清单相同、
随机抽样 60 个文件 SHA-256 全部一致。

## 重新构建并部署

```bash
export CLOUDFLARE_API_TOKEN='<your token>'
export CLOUDFLARE_ACCOUNT_ID='<your account id>'
bash _deploy/deploy.sh
```

脚本会先用 `build_pages.py` 生成 `_deploy/dist/`，再用 Wrangler 上传到
Cloudflare Pages 项目 `meow-ai-arena`（生产分支 `main`）。

`build_pages.py` 顶部的 `MIRROR_DATE` / `UPSTREAM_HASH` 是为保持与当前线上
内容逐字节一致而固定的显示常量，可按需要更新。
