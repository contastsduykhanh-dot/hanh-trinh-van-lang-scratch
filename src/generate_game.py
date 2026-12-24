"""Generates the complete 4-level Scratch 3.0 (.sb3) historical game:
'Hành Trình Về Phong Châu — Nước Văn Lang'

Levels:
  1. Hành trình về Phong Châu (Maze): Navigate mountains & forests to meet Vua Hùng.
  2. Nghề trồng lúa nước (Catching game): Collect rice & bronze tools, learn history.
  3. Dựng làng Văn Lang (Drag & Drop): Place Nhà Sàn, Thuyền, Trống Đồng correctly.
  4. Đố vui Lịch sử Văn Lang (Quiz): Answer 6 historical questions to win the award!
"""

from __future__ import annotations

import os
import sys

# Allow running from repository root or src/
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from assets import (
    DROP_ZONES,
    MAZE_GOAL_CELL,
    MAZE_START_CELL,
    QUIZ_QUESTIONS,
    build_all_sounds,
    cell_to_scratch_xy,
    svg_award_medallion,
    svg_backdrop_level1,
    svg_backdrop_level2,
    svg_backdrop_level3,
    svg_backdrop_level4,
    svg_backdrop_title,
    svg_backdrop_victory,
    svg_button,
    svg_drop_zone,
    svg_farmer_basket,
    svg_hero_maze,
    svg_item_axe,
    svg_item_plow,
    svg_item_rice,
    svg_item_rock,
    svg_maze_walls,
    svg_nha_san,
    svg_quiz_option_button,
    svg_quiz_question_card,
    svg_thuyen,
    svg_trong_dong,
    svg_vua_hung,
    verify_maze_solvable,
)
from sb3_builder import ScratchProject, TargetBuilder


def _add_sounds(target: TargetBuilder, sounds: dict[str, tuple[bytes, int, int]], names: list[str]) -> None:
    for name in names:
        wav_bytes, sc, rate = sounds[name]
        target.add_wav_sound(name, wav_bytes, sc, rate)


def build_game(output_path: str) -> dict:
    # 1. Verify maze path mathematically before generating anything
    path = verify_maze_solvable()
    print(f"[Maze] Verified solvable path from {MAZE_START_CELL} to {MAZE_GOAL_CELL} ({len(path)} steps).")

    proj = ScratchProject()
    sounds = build_all_sounds()

    # -----------------------------------------------------------------------
    # Global Variables & Lists (on Stage)
    # -----------------------------------------------------------------------
    stage = proj.stage
    stage.add_variable("Điểm", 0)
    stage.add_variable("Màn chơi", 0)
    stage.add_variable("Lúa & Nông cụ", 0)
    stage.add_variable("Vật phẩm đúng", 0)
    stage.add_variable("Câu hỏi", 1)
    stage.add_variable("Điểm Quiz", 0)
    stage.add_variable("Đang khóa chọn", 0)
    stage.add_variable("Đáp án đã chọn", "")

    stage.add_list("Đáp án đúng", [q["ans"] for q in QUIZ_QUESTIONS])
    stage.add_list("Giải thích", [q["explain"] for q in QUIZ_QUESTIONS])

    # Stage Monitors (positioned cleanly below top banner)
    proj.add_var_monitor("Điểm", x=375, y=42, visible=False)
    proj.add_var_monitor("Lúa & Nông cụ", x=10, y=42, visible=False)
    proj.add_var_monitor("Vật phẩm đúng", x=10, y=42, visible=False)
    proj.add_var_monitor("Điểm Quiz", x=10, y=42, visible=False)

    # Stage Backdrops (480x360)
    stage.add_svg_costume("Man_hinh_chao", svg_backdrop_title(), 240, 180)
    stage.add_svg_costume("Man_1_Me_cung", svg_backdrop_level1(), 240, 180)
    stage.add_svg_costume("Man_2_Lua_Nuoc", svg_backdrop_level2(), 240, 180)
    stage.add_svg_costume("Man_3_Keo_Tha", svg_backdrop_level3(), 240, 180)
    stage.add_svg_costume("Man_4_Quiz", svg_backdrop_level4(), 240, 180)
    stage.add_svg_costume("Man_Chien_Thang", svg_backdrop_victory(), 240, 180)

    _add_sounds(stage, sounds, ["Bat_dau", "Qua_man", "Chien_thang", "Trong_dong"])

    # Stage Scripts: Game State Controller
    stage.script(
        stage.hat_flag(),
        [
            stage.stop_all_sounds(),
            stage.set_var("Điểm", 0),
            stage.set_var("Màn chơi", 0),
            stage.set_var("Lúa & Nông cụ", 0),
            stage.set_var("Vật phẩm đúng", 0),
            stage.set_var("Câu hỏi", 1),
            stage.set_var("Điểm Quiz", 0),
            stage.set_var("Đang khóa chọn", 0),
            stage.hide_var("Điểm"),
            stage.hide_var("Lúa & Nông cụ"),
            stage.hide_var("Vật phẩm đúng"),
            stage.hide_var("Điểm Quiz"),
            stage.switch_backdrop("Man_hinh_chao"),
            stage.broadcast("Màn hình chào"),
        ],
        x=40,
        y=40,
    )

    stage.script(
        stage.hat_broadcast("Bắt đầu Màn 1"),
        [
            stage.set_var("Điểm", 0),
            stage.set_var("Màn chơi", 1),
            stage.set_var("Lúa & Nông cụ", 0),
            stage.set_var("Vật phẩm đúng", 0),
            stage.set_var("Câu hỏi", 1),
            stage.set_var("Điểm Quiz", 0),
            stage.set_var("Đang khóa chọn", 0),
            stage.switch_backdrop("Man_1_Me_cung"),
            stage.show_var("Điểm"),
            stage.hide_var("Lúa & Nông cụ"),
            stage.hide_var("Vật phẩm đúng"),
            stage.hide_var("Điểm Quiz"),
            stage.play_sound("Bat_dau"),
        ],
        x=40,
        y=440,
    )

    stage.script(
        stage.hat_broadcast("Qua Màn 1"),
        [
            stage.play_sound("Qua_man"),
        ],
        x=360,
        y=40,
    )

    stage.script(
        stage.hat_broadcast("Bắt đầu Màn 2"),
        [
            stage.set_var("Màn chơi", 2),
            stage.set_var("Lúa & Nông cụ", 0),
            stage.switch_backdrop("Man_2_Lua_Nuoc"),
            stage.show_var("Điểm"),
            stage.show_var("Lúa & Nông cụ"),
            stage.hide_var("Vật phẩm đúng"),
            stage.hide_var("Điểm Quiz"),
            stage.play_sound("Bat_dau"),
        ],
        x=360,
        y=160,
    )

    stage.script(
        stage.hat_broadcast("Qua Màn 2"),
        [
            stage.play_sound("Qua_man"),
        ],
        x=360,
        y=440,
    )

    stage.script(
        stage.hat_broadcast("Bắt đầu Màn 3"),
        [
            stage.set_var("Màn chơi", 3),
            stage.set_var("Vật phẩm đúng", 0),
            stage.switch_backdrop("Man_3_Keo_Tha"),
            stage.show_var("Điểm"),
            stage.hide_var("Lúa & Nông cụ"),
            stage.show_var("Vật phẩm đúng"),
            stage.hide_var("Điểm Quiz"),
            stage.play_sound("Bat_dau"),
        ],
        x=680,
        y=40,
    )

    stage.script(
        stage.hat_broadcast("Qua Màn 3"),
        [
            stage.play_sound("Qua_man"),
        ],
        x=680,
        y=340,
    )

    stage.script(
        stage.hat_broadcast("Bắt đầu Màn 4"),
        [
            stage.set_var("Màn chơi", 4),
            stage.set_var("Câu hỏi", 1),
            stage.set_var("Điểm Quiz", 0),
            stage.set_var("Đang khóa chọn", 0),
            stage.switch_backdrop("Man_4_Quiz"),
            stage.show_var("Điểm"),
            stage.hide_var("Lúa & Nông cụ"),
            stage.hide_var("Vật phẩm đúng"),
            stage.show_var("Điểm Quiz"),
            stage.play_sound("Trong_dong"),
            stage.broadcast("Hiện câu hỏi"),
        ],
        x=680,
        y=460,
    )

    stage.script(
        stage.hat_broadcast("Chiến thắng"),
        [
            stage.set_var("Màn chơi", 5),
            stage.switch_backdrop("Man_Chien_Thang"),
            stage.show_var("Điểm"),
            stage.hide_var("Lúa & Nông cụ"),
            stage.hide_var("Vật phẩm đúng"),
            stage.show_var("Điểm Quiz"),
            stage.play_sound("Chien_thang"),
        ],
        x=980,
        y=40,
    )

    # -----------------------------------------------------------------------
    # Sprite 1: Tường Rừng Núi (Level 1 Maze Walls)
    # -----------------------------------------------------------------------
    walls = proj.add_sprite("Tường Rừng Núi", x=0, y=0, visible=False)
    walls.add_svg_costume("Me_cung_Rung_Nui", svg_maze_walls(), 240, 180)
    walls.script(walls.hat_flag(), [walls.hide(), walls.goto_xy(0, 0)], x=40, y=40)
    walls.script(
        walls.hat_broadcast("Bắt đầu Màn 1"),
        [walls.goto_xy(0, 0), walls.show(), walls.goto_layer("back")],
        x=40,
        y=160,
    )
    for ev in ["Màn hình chào", "Qua Màn 1", "Bắt đầu Màn 2", "Bắt đầu Màn 3", "Bắt đầu Màn 4", "Chiến thắng"]:
        walls.script(walls.hat_broadcast(ev), [walls.hide()], x=320, y=40 + 90 * ["Màn hình chào", "Qua Màn 1", "Bắt đầu Màn 2", "Bắt đầu Màn 3", "Bắt đầu Màn 4", "Chiến thắng"].index(ev))

    # -----------------------------------------------------------------------
    # Sprite 2: Nhân Vật Chính (Level 1 Maze Explorer + Level 2 Farmer)
    # -----------------------------------------------------------------------
    start_x, start_y = cell_to_scratch_xy(*MAZE_START_CELL)
    hero = proj.add_sprite("Nhân Vật Chính", x=start_x, y=start_y, visible=False, rotation_style="left-right")
    hero.add_svg_costume("Lac_Viet_Me_cung", svg_hero_maze(), 12, 12)
    hero.add_svg_costume("Nong_dan_Van_Lang", svg_farmer_basket(), 38, 29)
    _add_sounds(hero, sounds, ["Thu_thap", "Va_cham_da"])

    hero.script(
        hero.hat_flag(),
        [hero.stop("other scripts in sprite"), hero.say(""), hero.hide()],
        x=40,
        y=40,
    )

    # Level 1 Maze Movement Loop (4-directional arrows + WASD with smooth axis-separated collision)
    hero.script(
        hero.hat_broadcast("Bắt đầu Màn 1"),
        [
            hero.stop("other scripts in sprite"),
            hero.say(""),
            hero.set_rotation_style("left-right"),
            hero.switch_costume("Lac_Viet_Me_cung"),
            hero.set_size(100),
            hero.goto_xy(start_x, start_y),
            hero.show(),
            hero.goto_layer("front"),
            hero.repeat_until(
                hero.op_not(hero.eq(hero.var("Màn chơi"), 1)),
                [
                    hero.if_then(
                        hero.op_or(hero.key_pressed("right arrow"), hero.key_pressed("d")),
                        [
                            hero.point_dir(90),
                            hero.change_x(4),
                            hero.if_then(hero.touching("Tường Rừng Núi"), [hero.change_x(-4)]),
                        ],
                    ),
                    hero.if_then(
                        hero.op_or(hero.key_pressed("left arrow"), hero.key_pressed("a")),
                        [
                            hero.point_dir(-90),
                            hero.change_x(-4),
                            hero.if_then(hero.touching("Tường Rừng Núi"), [hero.change_x(4)]),
                        ],
                    ),
                    hero.if_then(
                        hero.op_or(hero.key_pressed("up arrow"), hero.key_pressed("w")),
                        [
                            hero.change_y(4),
                            hero.if_then(hero.touching("Tường Rừng Núi"), [hero.change_y(-4)]),
                        ],
                    ),
                    hero.if_then(
                        hero.op_or(hero.key_pressed("down arrow"), hero.key_pressed("s")),
                        [
                            hero.change_y(-4),
                            hero.if_then(hero.touching("Tường Rừng Núi"), [hero.change_y(4)]),
                        ],
                    ),
                    hero.if_then(
                        hero.touching("Vua Hùng"),
                        [
                            hero.set_var("Màn chơi", 1.5),
                            hero.change_var("Điểm", 20),
                            hero.broadcast("Qua Màn 1"),
                        ],
                    ),
                ],
            ),
        ],
        x=40,
        y=200,
    )

    # Level 2 Farmer Catching Movement Loop
    hero.script(
        hero.hat_broadcast("Bắt đầu Màn 2"),
        [
            hero.stop("other scripts in sprite"),
            hero.say(""),
            hero.set_rotation_style("left-right"),
            hero.point_dir(90),
            hero.switch_costume("Nong_dan_Van_Lang"),
            hero.set_size(100),
            hero.goto_xy(0, -135),
            hero.show(),
            hero.goto_layer("front"),
            hero.repeat_until(
                hero.op_not(hero.eq(hero.var("Màn chơi"), 2)),
                [
                    hero.if_then(
                        hero.op_and(
                            hero.op_or(hero.key_pressed("right arrow"), hero.key_pressed("d")),
                            hero.lt(hero.x_pos(), 202),
                        ),
                        [hero.point_dir(90), hero.change_x(9)],
                    ),
                    hero.if_then(
                        hero.op_and(
                            hero.op_or(hero.key_pressed("left arrow"), hero.key_pressed("a")),
                            hero.gt(hero.x_pos(), -202),
                        ),
                        [hero.point_dir(-90), hero.change_x(-9)],
                    ),
                ],
            ),
        ],
        x=420,
        y=200,
    )

    # Level 2 Educational Tips & Milestone Check (runs in parallel thread when an item is caught!)
    hero.script(
        hero.hat_broadcast("Đã hứng vật phẩm"),
        [
            hero.play_sound("Thu_thap"),
            hero.if_then(
                hero.eq(hero.var("Lúa & Nông cụ"), 1),
                [hero.say_for("Cư dân Văn Lang trồng lúa nước ven sông Hồng, sông Mã, sông Cả!", 2.5)],
            ),
            hero.if_then(
                hero.eq(hero.var("Lúa & Nông cụ"), 4),
                [hero.say_for("Họ chế tạo lưỡi cày đồng, rìu đồng để khai khẩn và thu hoạch!", 2.5)],
            ),
            hero.if_then(
                hero.eq(hero.var("Lúa & Nông cụ"), 8),
                [hero.say_for("Cư dân Văn Lang biết đắp đê trị thủy và làm thủy lợi rất giỏi!", 2.5)],
            ),
            hero.if_then(
                hero.op_and(hero.gt(hero.var("Lúa & Nông cụ"), 11), hero.eq(hero.var("Màn chơi"), 2)),
                [
                    hero.set_var("Màn chơi", 2.5),
                    hero.say(""),
                    hero.broadcast("Qua Màn 2"),
                ],
            ),
        ],
        x=800,
        y=200,
    )

    hero.script(
        hero.hat_broadcast("Trúng đá lăn"),
        [
            hero.play_sound("Va_cham_da"),
            hero.say_for("Ui da! Cẩn thận đá lăn nhé (-5 điểm)!", 1.2),
        ],
        x=800,
        y=40,
    )

    for idx_h, ev in enumerate(["Màn hình chào", "Qua Màn 1", "Qua Màn 2", "Bắt đầu Màn 3", "Bắt đầu Màn 4", "Chiến thắng"]):
        hero.script(
            hero.hat_broadcast(ev),
            [hero.stop("other scripts in sprite"), hero.say(""), hero.hide()],
            x=1140,
            y=40 + idx_h * 110,
        )

    # -----------------------------------------------------------------------
    # Sprite 3: Vua Hùng (Level 1 Goal, Level Transitions, Level 4 Quiz Host, Victory)
    # -----------------------------------------------------------------------
    goal_x, goal_y = cell_to_scratch_xy(*MAZE_GOAL_CELL)
    king = proj.add_sprite("Vua Hùng", x=goal_x, y=goal_y, visible=False)
    king.add_svg_costume("Vua_Hung_Nho", svg_vua_hung(large=False), 17, 20)
    king.add_svg_costume("Vua_Hung_Lon", svg_vua_hung(large=True), 42, 52)
    _add_sounds(king, sounds, ["Chinh_xac", "Sai_roi"])

    king.script(
        king.hat_flag(),
        [king.stop("other scripts in sprite"), king.say(""), king.hide()],
        x=40,
        y=40,
    )

    king.script(
        king.hat_broadcast("Bắt đầu Màn 1"),
        [
            king.stop("other scripts in sprite"),
            king.say(""),
            king.switch_costume("Vua_Hung_Nho"),
            king.set_size(100),
            king.goto_xy(goal_x, goal_y),
            king.show(),
            king.goto_layer("front"),
        ],
        x=40,
        y=180,
    )

    king.script(
        king.hat_broadcast("Qua Màn 1"),
        [
            king.stop("other scripts in sprite"),
            king.switch_costume("Vua_Hung_Lon"),
            king.set_size(105),
            king.goto_xy(-125, -20),
            king.show(),
            king.goto_layer("front"),
            king.say_for("Chào mừng con đã vượt rừng núi đến kinh đô Phong Châu — nước Văn Lang!", 2.8),
            king.say("Hãy giúp dân làng thu thập lúa & nông cụ ở Màn 2 nhé! Nhấn nút bên phải để tiếp tục."),
        ],
        x=40,
        y=420,
    )

    king.script(
        king.hat_broadcast("Bắt đầu Màn 2"),
        [king.stop("other scripts in sprite"), king.say(""), king.hide()],
        x=380,
        y=40,
    )

    king.script(
        king.hat_broadcast("Qua Màn 2"),
        [
            king.stop("other scripts in sprite"),
            king.switch_costume("Vua_Hung_Lon"),
            king.set_size(105),
            king.goto_xy(-125, -20),
            king.show(),
            king.goto_layer("front"),
            king.say_for("Xuất sắc! Nhờ nghề trồng lúa nước, cư dân Văn Lang ngày càng ấm no!", 2.8),
            king.say("Tiếp theo hãy cùng dựng làng Văn Lang ở Màn 3 nhé! Nhấn nút để tiếp tục."),
        ],
        x=380,
        y=160,
    )

    king.script(
        king.hat_broadcast("Bắt đầu Màn 3"),
        [king.stop("other scripts in sprite"), king.say(""), king.hide()],
        x=380,
        y=420,
    )

    king.script(
        king.hat_broadcast("Qua Màn 3"),
        [
            king.stop("other scripts in sprite"),
            king.switch_costume("Vua_Hung_Lon"),
            king.set_size(105),
            king.goto_xy(-125, -20),
            king.show(),
            king.goto_layer("front"),
            king.say_for("Tuyệt vời! Nhà sàn, thuyền và trống đồng đã làm ngôi làng Văn Lang thật trù phú!", 2.8),
            king.say("Sẵn sàng cho thử thách cuối cùng — Màn 4 Đố vui Lịch sử chưa? Nhấn nút nhé!"),
        ],
        x=720,
        y=40,
    )

    king.script(
        king.hat_broadcast("Bắt đầu Màn 4"),
        [
            king.stop("other scripts in sprite"),
            king.say(""),
            king.switch_costume("Vua_Hung_Lon"),
            king.set_size(92),
            king.goto_xy(-178, -48),
            king.show(),
            king.goto_layer("front"),
            king.say_for("Hãy chọn đáp án A, B hoặc C đúng nhất nhé!", 1.8),
        ],
        x=720,
        y=300,
    )

    # Central Quiz Answer Verification on Vua Hùng
    king.script(
        king.hat_broadcast("Kiểm tra đáp án"),
        [
            king.if_then(
                king.op_and(king.eq(king.var("Màn chơi"), 4), king.eq(king.var("Đang khóa chọn"), 0)),
                [
                    king.set_var("Đang khóa chọn", 1),
                    king.if_else(
                        king.eq(
                            king.var("Đáp án đã chọn"),
                            king.item_of_list("Đáp án đúng", king.var("Câu hỏi")),
                        ),
                        [
                            king.change_var("Điểm", 15),
                            king.change_var("Điểm Quiz", 1),
                            king.play_sound("Chinh_xac"),
                            king.say_for(
                                king.join("Chính xác (+15đ)! ", king.item_of_list("Giải thích", king.var("Câu hỏi"))),
                                2.4,
                            ),
                        ],
                        [
                            king.play_sound("Sai_roi"),
                            king.say_for(
                                king.join("Chưa đúng! ", king.item_of_list("Giải thích", king.var("Câu hỏi"))),
                                2.6,
                            ),
                        ],
                    ),
                    king.if_else(
                        king.lt(king.var("Câu hỏi"), 6),
                        [
                            king.change_var("Câu hỏi", 1),
                            king.set_var("Đang khóa chọn", 0),
                            king.broadcast("Hiện câu hỏi"),
                        ],
                        [
                            king.set_var("Màn chơi", 5),
                            king.broadcast("Chiến thắng"),
                        ],
                    ),
                ],
            )
        ],
        x=1040,
        y=40,
    )

    king.script(
        king.hat_broadcast("Chiến thắng"),
        [
            king.switch_costume("Vua_Hung_Lon"),
            king.set_size(105),
            king.goto_xy(-155, -20),
            king.show(),
            king.goto_layer("front"),
            king.say(
                king.join_many(
                    [
                        "Chúc mừng con hoàn thành 4 màn chơi! Tổng điểm: ",
                        king.var("Điểm"),
                        " | Quiz: ",
                        king.var("Điểm Quiz"),
                        "/6. Ta ban tặng con Huy hiệu Văn Lang!",
                    ]
                )
            ),
        ],
        x=1040,
        y=480,
    )

    king.script(king.hat_broadcast("Màn hình chào"), [king.say(""), king.hide()], x=720, y=540)

    # -----------------------------------------------------------------------
    # Sprite 4: Vật Phẩm Lúa & Nông Cụ (Level 2 Falling Clones)
    # -----------------------------------------------------------------------
    items = proj.add_sprite("Vật Phẩm Lúa & Nông Cụ", x=0, y=160, visible=False)
    items.add_variable("loai_vat_pham", 1)
    items.add_svg_costume("Bong_lua", svg_item_rice(), 22, 22)
    items.add_svg_costume("Luoi_cay_dong", svg_item_plow(), 22, 22)
    items.add_svg_costume("Riu_dong", svg_item_axe(), 22, 22)
    items.add_svg_costume("Da_lan", svg_item_rock(), 21, 21)

    items.script(items.hat_flag(), [items.stop("other scripts in sprite"), items.hide()], x=40, y=40)

    items.script(
        items.hat_broadcast("Bắt đầu Màn 2"),
        [
            items.stop("other scripts in sprite"),
            items.hide(),
            items.wait(0.6),
            items.repeat_until(
                items.op_not(items.eq(items.var("Màn chơi"), 2)),
                [
                    items.create_clone("_myself_"),
                    items.wait(items.rand(0.65, 1.05)),
                ],
            ),
        ],
        x=40,
        y=160,
    )

    items.script(
        items.hat_clone(),
        [
            items.set_var("loai_vat_pham", items.rand(1, 9)),
            items.if_else(
                items.lt(items.var("loai_vat_pham"), 4),
                [items.switch_costume("Bong_lua")],
                [
                    items.if_else(
                        items.lt(items.var("loai_vat_pham"), 6),
                        [items.switch_costume("Luoi_cay_dong")],
                        [
                            items.if_else(
                                items.lt(items.var("loai_vat_pham"), 8),
                                [items.switch_costume("Riu_dong")],
                                [items.switch_costume("Da_lan")],
                            )
                        ],
                    )
                ],
            ),
            items.goto_xy(items.rand(-200, 200), 152),
            items.show(),
            items.repeat_until(
                items.op_not(items.eq(items.var("Màn chơi"), 2)),
                [
                    items.change_y(-5),
                    items.if_then(
                        items.touching("Nhân Vật Chính"),
                        [
                            items.if_else(
                                items.lt(items.var("loai_vat_pham"), 8),
                                [
                                    items.change_var("Lúa & Nông cụ", 1),
                                    items.if_else(
                                        items.lt(items.var("loai_vat_pham"), 4),
                                        [items.change_var("Điểm", 10)],
                                        [items.change_var("Điểm", 15)],
                                    ),
                                    items.broadcast("Đã hứng vật phẩm"),
                                ],
                                [
                                    items.if_then(
                                        items.gt(items.var("Điểm"), 4),
                                        [items.change_var("Điểm", -5)],
                                    ),
                                    items.broadcast("Trúng đá lăn"),
                                ],
                            ),
                            items.delete_clone(),
                        ],
                    ),
                    items.if_then(items.lt(items.y_pos(), -168), [items.delete_clone()]),
                ],
            ),
            items.delete_clone(),
        ],
        x=400,
        y=40,
    )

    for idx_i, ev in enumerate(["Qua Màn 2", "Màn hình chào", "Bắt đầu Màn 3"]):
        items.script(items.hat_broadcast(ev), [items.hide(), items.delete_clone()], x=820, y=40 + idx_i * 110)

    # -----------------------------------------------------------------------
    # Sprites 5-7: Level 3 Target Drop Zones (Vị Trí Nhà Sàn, Thuyền, Trống Đồng)
    # -----------------------------------------------------------------------
    zone_specs = [
        ("Vị Trí Nhà Sàn", "nha_san", "KHU ĐẤT CAO", "Tránh lũ & thú dữ", "Đặt đúng Nhà Sàn"),
        ("Vị Trí Thuyền", "thuyen", "BẾN SÔNG", "Đi lại đường thủy", "Đặt đúng Thuyền"),
        ("Vị Trí Trống Đồng", "trong_dong", "SÂN LỄ HỘI", "Tụ họp & lễ tết", "Đặt đúng Trống Đồng"),
    ]
    for z_name, key, z_title, z_sub, placed_bc in zone_specs:
        tx, ty = DROP_ZONES[key]["target"]
        zone = proj.add_sprite(z_name, x=tx, y=ty, visible=False)
        zone.add_svg_costume("Cho_dat", svg_drop_zone(z_title, z_sub, completed=False), 56, 34)
        zone.add_svg_costume("Da_dat", svg_drop_zone(z_title, "Đã đặt đúng!", completed=True), 56, 34)

        zone.script(zone.hat_flag(), [zone.hide()], x=40, y=40)
        zone.script(
            zone.hat_broadcast("Bắt đầu Màn 3"),
            [zone.switch_costume("Cho_dat"), zone.goto_xy(tx, ty), zone.show()],
            x=40,
            y=150,
        )
        zone.script(zone.hat_broadcast(placed_bc), [zone.switch_costume("Da_dat")], x=340, y=40)
        for idx_z, ev in enumerate(["Màn hình chào", "Qua Màn 3", "Bắt đầu Màn 4", "Chiến thắng"]):
            zone.script(zone.hat_broadcast(ev), [zone.hide()], x=340, y=150 + idx_z * 90)

    # -----------------------------------------------------------------------
    # Sprites 8-10: Level 3 Draggable Cultural Items (Nhà Sàn, Thuyền, Trống Đồng)
    # -----------------------------------------------------------------------
    drag_specs = [
        (
            "Nhà Sàn",
            "nha_san",
            svg_nha_san(),
            45,
            35,
            "Vị Trí Nhà Sàn",
            "Đặt đúng Nhà Sàn",
            "Đúng rồi! Cư dân Văn Lang dựng nhà sàn trên đất cao để tránh ẩm ướt, lũ lụt và thú dữ!",
        ),
        (
            "Thuyền",
            "thuyen",
            svg_thuyen(),
            46,
            28,
            "Vị Trí Thuyền",
            "Đặt đúng Thuyền",
            "Chính xác! Sống ven sông ngòi, cư dân Văn Lang đi lại chủ yếu bằng thuyền độc mộc!",
        ),
        (
            "Trống Đồng",
            "trong_dong",
            svg_trong_dong(),
            37,
            37,
            "Vị Trí Trống Đồng",
            "Đặt đúng Trống Đồng",
            "Tuyệt vời! Trống đồng Đông Sơn là biểu tượng văn hóa và lễ hội thiêng liêng của Văn Lang!",
        ),
    ]
    for d_name, key, svg_art, rcx, rcy, target_zone, placed_bc, fact in drag_specs:
        sx, sy = DROP_ZONES[key]["start"]
        tx, ty = DROP_ZONES[key]["target"]
        sp = proj.add_sprite(d_name, x=sx, y=sy, visible=False, draggable=False)
        sp.add_variable("da_dat", 0)
        sp.add_svg_costume("Chinh", svg_art, rcx, rcy)
        _add_sounds(sp, sounds, ["Chinh_xac", "Sai_roi"])

        sp.script(
            sp.hat_flag(),
            [sp.set_drag_mode("not draggable"), sp.say(""), sp.hide()],
            x=40,
            y=40,
        )
        sp.script(
            sp.hat_broadcast("Bắt đầu Màn 3"),
            [
                sp.set_drag_mode("not draggable"),
                sp.set_var("da_dat", 0),
                sp.say(""),
                sp.set_size(88),
                sp.goto_xy(sx, sy),
                sp.show(),
                sp.goto_layer("front"),
            ],
            x=40,
            y=180,
        )
        sp.script(
            sp.hat_clicked(),
            [
                sp.if_then(
                    sp.op_and(sp.eq(sp.var("Màn chơi"), 3), sp.eq(sp.var("da_dat"), 0)),
                    [
                        sp.goto_layer("front"),
                        sp.repeat_until(sp.op_not(sp.mouse_down()), [sp.goto_target("_mouse_")]),
                        sp.if_else(
                            sp.touching(target_zone),
                            [
                                sp.set_var("da_dat", 1),
                                sp.glide_xy(0.15, tx, ty),
                                sp.change_var("Vật phẩm đúng", 1),
                                sp.change_var("Điểm", 20),
                                sp.play_sound("Chinh_xac"),
                                sp.broadcast(placed_bc),
                                sp.say_for(fact, 2.5),
                                sp.if_then(
                                    sp.op_and(sp.eq(sp.var("Vật phẩm đúng"), 3), sp.eq(sp.var("Màn chơi"), 3)),
                                    [
                                        sp.set_var("Màn chơi", 3.5),
                                        sp.broadcast("Qua Màn 3"),
                                    ],
                                ),
                            ],
                            [
                                sp.play_sound("Sai_roi"),
                                sp.glide_xy(0.22, sx, sy),
                                sp.say_for("Chưa đúng vị trí rồi! Hãy đọc gợi ý trên bản đồ và kéo lại nhé!", 1.8),
                            ],
                        ),
                    ],
                )
            ],
            x=380,
            y=40,
        )
        for idx_d, ev in enumerate(["Màn hình chào", "Qua Màn 3", "Bắt đầu Màn 4", "Chiến thắng"]):
            sp.script(sp.hat_broadcast(ev), [sp.say(""), sp.hide()], x=820, y=40 + idx_d * 100)

    # -----------------------------------------------------------------------
    # Sprite 11: Bảng Câu Hỏi (Level 4 Quiz Question Card)
    # -----------------------------------------------------------------------
    q_card = proj.add_sprite("Bảng Câu Hỏi", x=0, y=96, visible=False)
    for idx, q in enumerate(QUIZ_QUESTIONS, start=1):
        q_card.add_svg_costume(f"Cau_{idx}", svg_quiz_question_card(idx, q["q"]), 200, 42)

    q_card.script(q_card.hat_flag(), [q_card.hide()], x=40, y=40)
    q_card.script(
        q_card.hat_broadcast("Hiện câu hỏi"),
        [
            q_card.goto_xy(0, 96),
            q_card.switch_costume(q_card.var("Câu hỏi")),
            q_card.show(),
            q_card.goto_layer("front"),
        ],
        x=40,
        y=160,
    )
    for idx_q, ev in enumerate(["Màn hình chào", "Bắt đầu Màn 1", "Chiến thắng"]):
        q_card.script(q_card.hat_broadcast(ev), [q_card.hide()], x=360, y=40 + idx_q * 95)

    # -----------------------------------------------------------------------
    # Sprites 12-14: Nút Đáp Án A, B, C (Level 4 Quiz Answer Buttons)
    # -----------------------------------------------------------------------
    opt_specs = [
        ("Nút Đáp Án A", "A", "a", 48, 18),
        ("Nút Đáp Án B", "B", "b", 48, -32),
        ("Nút Đáp Án C", "C", "c", 48, -82),
    ]
    for opt_name, letter, q_key, ox, oy in opt_specs:
        btn = proj.add_sprite(opt_name, x=ox, y=oy, visible=False)
        for idx, q in enumerate(QUIZ_QUESTIONS, start=1):
            btn.add_svg_costume(f"Cau_{idx}", svg_quiz_option_button(letter, q[q_key]), 165, 21)

        btn.script(btn.hat_flag(), [btn.hide()], x=40, y=40)
        btn.script(
            btn.hat_broadcast("Hiện câu hỏi"),
            [
                btn.goto_xy(ox, oy),
                btn.switch_costume(btn.var("Câu hỏi")),
                btn.show(),
                btn.goto_layer("front"),
            ],
            x=40,
            y=150,
        )
        btn.script(
            btn.hat_clicked(),
            [
                btn.if_then(
                    btn.op_and(btn.eq(btn.var("Màn chơi"), 4), btn.eq(btn.var("Đang khóa chọn"), 0)),
                    [
                        btn.set_var("Đáp án đã chọn", letter),
                        btn.broadcast("Kiểm tra đáp án"),
                    ],
                )
            ],
            x=360,
            y=40,
        )
        for idx_o, ev in enumerate(["Màn hình chào", "Bắt đầu Màn 1", "Chiến thắng"]):
            btn.script(btn.hat_broadcast(ev), [btn.hide()], x=360, y=220 + idx_o * 95)

    # -----------------------------------------------------------------------
    # Sprite 15: Phần Thưởng (Victory Medallion)
    # -----------------------------------------------------------------------
    award = proj.add_sprite("Phần Thưởng", x=65, y=10, visible=False)
    award.add_svg_costume("Huy_hieu_Vang", svg_award_medallion(gold=True), 120, 68)
    award.add_svg_costume("Huy_hieu_Lac_Hong", svg_award_medallion(gold=False), 120, 68)

    award.script(award.hat_flag(), [award.stop("other scripts in sprite"), award.hide()], x=40, y=40)
    award.script(
        award.hat_broadcast("Chiến thắng"),
        [
            award.stop("other scripts in sprite"),
            award.goto_xy(65, 10),
            award.if_else(
                award.gt(award.var("Điểm Quiz"), 4),
                [award.switch_costume("Huy_hieu_Vang")],
                [award.switch_costume("Huy_hieu_Lac_Hong")],
            ),
            award.show(),
            award.goto_layer("front"),
            award.repeat_until(
                award.op_not(award.eq(award.var("Màn chơi"), 5)),
                [
                    award.set_size(104),
                    award.wait(0.45),
                    award.set_size(98),
                    award.wait(0.45),
                ],
            ),
        ],
        x=40,
        y=160,
    )
    for idx_a, ev in enumerate(["Màn hình chào", "Bắt đầu Màn 1"]):
        award.script(award.hat_broadcast(ev), [award.stop("other scripts in sprite"), award.hide()], x=380, y=40 + idx_a * 110)

    # -----------------------------------------------------------------------
    # Sprite 16: Nút Bắt Đầu (Start & Replay Button)
    # -----------------------------------------------------------------------
    start_btn = proj.add_sprite("Nút Bắt Đầu", x=0, y=-88, visible=True)
    start_btn.add_svg_costume("Bat_dau", svg_button("BẮT ĐẦU HÀNH TRÌNH ▶", 230, 50, "#DC2626", "#FDE047"), 115, 25)
    start_btn.add_svg_costume("Choi_lai", svg_button("CHƠI LẠI TỪ ĐẦU ↻", 220, 48, "#15803D", "#FEF08A"), 110, 24)

    start_btn.script(
        start_btn.hat_flag(),
        [
            start_btn.switch_costume("Bat_dau"),
            start_btn.goto_xy(0, -88),
            start_btn.show(),
            start_btn.goto_layer("front"),
        ],
        x=40,
        y=40,
    )
    start_btn.script(
        start_btn.hat_broadcast("Chiến thắng"),
        [
            start_btn.switch_costume("Choi_lai"),
            start_btn.goto_xy(0, -134),
            start_btn.show(),
            start_btn.goto_layer("front"),
        ],
        x=40,
        y=220,
    )
    start_btn.script(
        start_btn.hat_clicked(),
        [
            start_btn.hide(),
            start_btn.broadcast("Bắt đầu Màn 1"),
        ],
        x=360,
        y=40,
    )
    start_btn.script(start_btn.hat_broadcast("Bắt đầu Màn 1"), [start_btn.hide()], x=360, y=180)

    # -----------------------------------------------------------------------
    # Sprite 17: Nút Tiếp Tục (Between-Level Transition Button)
    # -----------------------------------------------------------------------
    next_btn = proj.add_sprite("Nút Tiếp Tục", x=90, y=-60, visible=False)
    next_btn.add_svg_costume("Vao_Man_2", svg_button("VÀO MÀN 2: LÚA NƯỚC ▶", 236, 48, "#B45309", "#FEF08A"), 118, 24)
    next_btn.add_svg_costume("Vao_Man_3", svg_button("VÀO MÀN 3: DỰNG LÀNG ▶", 236, 48, "#0369A1", "#BAE6FD"), 118, 24)
    next_btn.add_svg_costume("Vao_Man_4", svg_button("VÀO MÀN 4: ĐỐ VUI ▶", 236, 48, "#B91C1C", "#FEF08A"), 118, 24)

    next_btn.script(next_btn.hat_flag(), [next_btn.hide()], x=40, y=40)
    next_btn.script(
        next_btn.hat_broadcast("Qua Màn 1"),
        [
            next_btn.wait(1.2),
            next_btn.switch_costume("Vao_Man_2"),
            next_btn.goto_xy(88, -65),
            next_btn.show(),
            next_btn.goto_layer("front"),
        ],
        x=40,
        y=150,
    )
    next_btn.script(
        next_btn.hat_broadcast("Qua Màn 2"),
        [
            next_btn.wait(1.2),
            next_btn.switch_costume("Vao_Man_3"),
            next_btn.goto_xy(88, -65),
            next_btn.show(),
            next_btn.goto_layer("front"),
        ],
        x=40,
        y=360,
    )
    next_btn.script(
        next_btn.hat_broadcast("Qua Màn 3"),
        [
            next_btn.wait(1.2),
            next_btn.switch_costume("Vao_Man_4"),
            next_btn.goto_xy(88, -65),
            next_btn.show(),
            next_btn.goto_layer("front"),
        ],
        x=380,
        y=40,
    )
    next_btn.script(
        next_btn.hat_clicked(),
        [
            next_btn.hide(),
            next_btn.if_else(
                next_btn.eq(next_btn.var("Màn chơi"), 1.5),
                [next_btn.broadcast("Bắt đầu Màn 2")],
                [
                    next_btn.if_else(
                        next_btn.eq(next_btn.var("Màn chơi"), 2.5),
                        [next_btn.broadcast("Bắt đầu Màn 3")],
                        [
                            next_btn.if_then(
                                next_btn.eq(next_btn.var("Màn chơi"), 3.5),
                                [next_btn.broadcast("Bắt đầu Màn 4")],
                            )
                        ],
                    )
                ],
            ),
        ],
        x=380,
        y=250,
    )
    for idx_n, ev in enumerate(["Màn hình chào", "Bắt đầu Màn 1", "Bắt đầu Màn 2", "Bắt đầu Màn 3", "Bắt đầu Màn 4", "Chiến thắng"]):
        next_btn.script(next_btn.hat_broadcast(ev), [next_btn.stop("other scripts in sprite"), next_btn.hide()], x=740, y=40 + idx_n * 90)

    # Save final .sb3 file!
    proj_dict = proj.save_sb3(output_path)
    print(f"[Build] Successfully generated: {output_path} ({os.path.getsize(output_path):,} bytes)")
    print(f"        Targets: {len(proj_dict['targets'])} (1 Stage + {len(proj_dict['targets']) - 1} Sprites)")
    print(f"        Assets:  {len(proj.assets)} files (SVGs + WAVs)")
    return proj_dict


if __name__ == "__main__":
    repo_root = os.path.dirname(CURRENT_DIR)
    out_file = os.path.join(repo_root, "hanh-trinh-van-lang.sb3")
    build_game(out_file)
