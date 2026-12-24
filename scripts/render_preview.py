"""Renders a 2x3 visual preview mosaic of all 6 screens directly from the
generated hanh-trinh-van-lang.sb3 archive using headless Chrome.
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import tempfile
import zipfile


def _svg_data_uri(svg_bytes: bytes) -> str:
    b64 = base64.b64encode(svg_bytes).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def _render_scene_html(
    title: str,
    backdrop_uri: str,
    layers: list[tuple[str, float, float, float, float, float]],
) -> str:
    """layers: list of (uri, scratch_x, scratch_y, rcx, rcy, scale)."""
    imgs = [f'<img src="{backdrop_uri}" style="position:absolute;left:0;top:0;width:480px;height:360px;">']
    for uri, sx, sy, rcx, rcy, scale in layers:
        # Convert Scratch coordinates (origin center, y-up) to CSS top-left (origin top-left, y-down)
        cx = 240 + sx
        cy = 180 - sy
        left = cx - rcx * scale
        top = cy - rcy * scale
        imgs.append(
            f'<img src="{uri}" style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;'
            f'transform:scale({scale});transform-origin:top left;">'
        )
    return (
        '<div class="card">'
        f'<div class="label">{title}</div>'
        f'<div class="stage">{"".join(imgs)}</div>'
        "</div>"
    )


def render_preview(sb3_path: str, out_png: str) -> None:
    with zipfile.ZipFile(sb3_path, "r") as zf:
        proj = json.loads(zf.read("project.json").decode("utf-8"))
        by_name = {t["name"]: t for t in proj["targets"]}

        def costume_info(target_name: str, costume_name: str):
            for c in by_name[target_name]["costumes"]:
                if c["name"] == costume_name:
                    uri = _svg_data_uri(zf.read(c["md5ext"]))
                    return uri, c["rotationCenterX"], c["rotationCenterY"]
            raise KeyError(f"{target_name}.{costume_name}")

        def layer(target_name: str, costume_name: str, x: float, y: float, scale: float = 1.0):
            uri, rcx, rcy = costume_info(target_name, costume_name)
            return (uri, x, y, rcx, rcy, scale)

        scenes = [
            _render_scene_html(
                "Màn hình chào — Hành Trình Về Phong Châu",
                costume_info("Stage", "Man_hinh_chao")[0],
                [layer("Nút Bắt Đầu", "Bat_dau", 0, -88)],
            ),
            _render_scene_html(
                "Màn 1: Mê cung rừng núi gặp Vua Hùng",
                costume_info("Stage", "Man_1_Me_cung")[0],
                [
                    layer("Tường Rừng Núi", "Me_cung_Rung_Nui", 0, 0),
                    layer("Nhân Vật Chính", "Lac_Viet_Me_cung", -196, -146),
                    layer("Vua Hùng", "Vua_Hung_Nho", 196, 114),
                ],
            ),
            _render_scene_html(
                "Màn 2: Hứng lúa & nông cụ Văn Lang",
                costume_info("Stage", "Man_2_Lua_Nuoc")[0],
                [
                    layer("Nhân Vật Chính", "Nong_dan_Van_Lang", -20, -135),
                    layer("Vật Phẩm Lúa & Nông Cụ", "Bong_lua", -110, 65),
                    layer("Vật Phẩm Lúa & Nông Cụ", "Luoi_cay_dong", 35, 10),
                    layer("Vật Phẩm Lúa & Nông Cụ", "Riu_dong", 150, 85),
                    layer("Vật Phẩm Lúa & Nông Cụ", "Da_lan", -165, -25),
                ],
            ),
            _render_scene_html(
                "Màn 3: Kéo thả dựng làng Văn Lang",
                costume_info("Stage", "Man_3_Keo_Tha")[0],
                [
                    layer("Vị Trí Nhà Sàn", "Cho_dat", -150, 14),
                    layer("Vị Trí Trống Đồng", "Cho_dat", -5, 36),
                    layer("Vị Trí Thuyền", "Cho_dat", 145, -24),
                    layer("Trống Đồng", "Chinh", -140, -142, 0.88),
                    layer("Thuyền", "Chinh", 0, -142, 0.92),
                    layer("Nhà Sàn", "Chinh", 140, -142, 0.88),
                ],
            ),
            _render_scene_html(
                "Màn 4: Đố vui Lịch sử cùng Vua Hùng",
                costume_info("Stage", "Man_4_Quiz")[0],
                [
                    layer("Vua Hùng", "Vua_Hung_Lon", -178, -48, 0.92),
                    layer("Bảng Câu Hỏi", "Cau_1", 0, 96),
                    layer("Nút Đáp Án A", "Cau_1", 48, 18),
                    layer("Nút Đáp Án B", "Cau_1", 48, -32),
                    layer("Nút Đáp Án C", "Cau_1", 48, -82),
                ],
            ),
            _render_scene_html(
                "Hoàn thành — Nhận Huy Hiệu Văn Lang",
                costume_info("Stage", "Man_Chien_Thang")[0],
                [
                    layer("Vua Hùng", "Vua_Hung_Lon", -155, -20, 1.05),
                    layer("Phần Thưởng", "Huy_hieu_Vang", 65, 10),
                    layer("Nút Bắt Đầu", "Choi_lai", 0, -134),
                ],
            ),
        ]

    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1520px;
    background: #1C1917;
    font-family: Arial, Helvetica, sans-serif;
    padding: 20px;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(3, 480px);
    gap: 20px;
  }}
  .card {{
    background: #292524;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #F59E0B;
  }}
  .label {{
    padding: 8px 12px;
    color: #FEF3C7;
    font-weight: bold;
    font-size: 14px;
    background: #451A03;
    border-bottom: 1px solid #B45309;
  }}
  .stage {{
    position: relative;
    width: 480px;
    height: 360px;
    overflow: hidden;
  }}
</style>
</head>
<body>
  <div class="grid">{"".join(scenes)}</div>
</body>
</html>"""

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html)
        html_path = tf.name

    try:
        subprocess.run(
            [
                "google-chrome",
                "--headless",
                "--no-sandbox",
                "--disable-gpu",
                "--window-size=1520,860",
                f"--screenshot={out_png}",
                f"file://{html_path}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"[Preview] Rendered {out_png} ({os.path.getsize(out_png):,} bytes)")
    finally:
        os.unlink(html_path)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    render_preview(
        os.path.join(root, "hanh-trinh-van-lang.sb3"),
        os.path.join(root, "docs", "gameplay-preview.png"),
    )
