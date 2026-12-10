#!/usr/bin/env python3
"""Generate 4 high-DPI charts and a polished 15-slide (15-minute) PowerPoint presentation
for the SciAudit Student research project (P17 + P50; P28 to be added by teammate).
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT / "reports" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
OUT_PPTX = ROOT / "reports" / "SciAudit_Presentation.pptx"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_MID = RGBColor(0x1E, 0x29, 0x3B)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE2, 0xE8, 0xF0)

TEAL = RGBColor(0x0D, 0x94, 0x88)
TEAL_BG = RGBColor(0xF0, 0xFD, 0xFA)
BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
CORAL = RGBColor(0xE1, 0x1D, 0x48)
CORAL_BG = RGBColor(0xFF, 0xF1, 0xF2)

FONT = "Helvetica Neue"


def make_charts() -> None:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # --- Chart 1: Claim types & paper block counts (P17 + P50) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=300)
    fig.patch.set_facecolor("#F8FAFC")

    types = ["numerical_\nperformance", "baseline_\ncomparison", "robustness", "ablation"]
    counts = [4, 3, 3, 2]
    colors1 = ["#0D9488", "#2563EB", "#0EA5E9", "#6366F1"]
    y = np.arange(len(types))
    ax1.set_facecolor("#FFFFFF")
    bars1 = ax1.barh(y, counts, color=colors1, height=0.55, edgecolor="none")
    ax1.set_yticks(y)
    ax1.set_yticklabels(types, fontsize=10, color="#1E293B")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 5.2)
    ax1.set_xlabel("Количество утверждений", fontsize=9.5, color="#475569")
    ax1.set_title("Типы утверждений (N = 12: P17 + P50)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.set_axisbelow(True)
    for bar, v in zip(bars1, counts):
        ax1.text(v + 0.12, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontsize=10.5, fontweight="bold", color="#0F172A")

    papers = ["P17 · MCPTox\n(AAAI 2026, 9 стр.)", "P50* · Prompt Sensitivity\n(EMNLP 2025, 11 стр.)"]
    blocks = [74, 75]
    colors2 = ["#2563EB", "#0D9488"]
    ax2.set_facecolor("#FFFFFF")
    bars2 = ax2.bar(papers, blocks, color=colors2, width=0.45)
    ax2.set_ylim(0, 95)
    ax2.set_ylabel("Число блоков (bid)", fontsize=9.5, color="#475569")
    ax2.set_title("Полные тексты статей (149 блоков, *held-out)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax2.set_axisbelow(True)
    for bar, v in zip(bars2, blocks):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 2.5, f"{v} блоков", ha="center", fontsize=10, fontweight="bold", color="#0F172A")

    plt.tight_layout(pad=1.8)
    plt.savefig(CHARTS_DIR / "chart_dataset.png", dpi=300, facecolor="#F8FAFC")
    plt.close(fig)

    # --- Chart 2: Baseline vs Agent vs Ablation (P17 + P50) ---
    fig, ax1 = plt.subplots(figsize=(10.8, 4.1), dpi=300)
    fig.patch.set_facecolor("#F8FAFC")

    metrics = ["Verdict Acc\n(все, N=12)", "Dev Acc\n(P17, N=6)", "Held-out Acc\n(P50, N=6)", "Verdict\nMacro-F1", "Evidence\nMicro-F1"]
    base_v = [91.7, 100.0, 83.3, 47.8, 74.5]
    agent_v = [83.3, 100.0, 66.7, 47.6, 65.2]
    abl_v = [58.3, 66.7, 50.0, 38.9, 68.2]

    x = np.arange(len(metrics))
    w = 0.25
    ax1.set_facecolor("#FFFFFF")
    b1 = ax1.bar(x - w, base_v, w, label="Baseline (1-pass full paper)", color="#2563EB")
    b2 = ax1.bar(x, agent_v, w, label="Agent (3-stage + Self-Check)", color="#0D9488")
    b3 = ax1.bar(x + w, abl_v, w, label="Ablation (без Self-Check)", color="#D97706")
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontsize=10, color="#1E293B")
    ax1.set_ylim(0, 122)
    ax1.set_ylabel("Проценты (%)", fontsize=10, color="#475569")
    ax1.set_title("Сравнение методов на P17 + P50 (модель gemini-3.5-flash-lite)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.legend(loc="upper center", ncol=3, fontsize=9, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}", ha="center", fontsize=8.5, fontweight="bold", color="#1E293B")

    plt.tight_layout(pad=1.6)
    plt.savefig(CHARTS_DIR / "chart_comparison.png", dpi=300, facecolor="#F8FAFC")
    plt.close(fig)

    # --- Chart 3: Human time per claim ---
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=300)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#FFFFFF")
    labels = ["Самостоятельная\nразметка (Manual)", "Baseline LLM\n+ человек", "LLM-Агент\n+ человек"]
    mins = [4.50, 2.33, 2.20]
    cols = ["#64748B", "#2563EB", "#0D9488"]
    bars = ax.bar(labels, mins, color=cols, width=0.5)
    ax.set_ylim(0, 5.4)
    ax.set_ylabel("Среднее время (мин / утверждение)", fontsize=10, color="#475569")
    ax.set_title("Время работы человека на 1 утверждение", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax.set_axisbelow(True)
    annots = ["4.50 мин\n(база)", "2.33 мин\n(−48%)", "2.20 мин\n(−51%)"]
    for bar, txt in zip(bars, annots):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.14, txt, ha="center", fontsize=9.5, fontweight="bold", color="#0F172A")
    plt.tight_layout(pad=1.4)
    plt.savefig(CHARTS_DIR / "chart_human_time.png", dpi=300, facecolor="#F8FAFC")
    plt.close(fig)

    # --- Chart 4: Robustness (8 claims across P17 + P50) ---
    fig, ax = plt.subplots(figsize=(6.8, 3.9), dpi=300)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#FFFFFF")
    cats = ["Неизменный\nвердикт", "Точное совпадение\nнабора bid", "Accuracy\nДО изменений", "Accuracy\nПОСЛЕ изменений"]
    para = [87.5, 75.0, 75.0, 75.0]
    fmt = [75.0, 75.0, 75.0, 62.5]
    x = np.arange(len(cats))
    w = 0.34
    b1 = ax.bar(x - w / 2, para, w, label="claim_paraphrase (N=8)", color="#0D9488")
    b2 = ax.bar(x + w / 2, fmt, w, label="article_format (N=8)", color="#6366F1")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9.5, color="#1E293B")
    ax.set_ylim(0, 124)
    ax.set_ylabel("Доля (%)", fontsize=9.5, color="#475569")
    ax.set_title("Устойчивость агента на P17 + P50 (16 вариантов)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD5E1")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", ncol=2, fontsize=9, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            frac = f"{int(round(h/12.5))}/8"
            ax.text(bar.get_x() + bar.get_width() / 2, h + 2.0, f"{h:.1f}%\n({frac})", ha="center", fontsize=8, fontweight="bold", color="#1E293B")
    plt.tight_layout(pad=1.4)
    plt.savefig(CHARTS_DIR / "chart_robustness.png", dpi=300, facecolor="#F8FAFC")
    plt.close(fig)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, section_tag: str, title: str, slide_num: int, total: int = 15) -> None:
    set_slide_bg(slide, BG_LIGHT)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tb_tag = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(6.0), Inches(0.32))
    tf_tag = tb_tag.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p = tf_tag.paragraphs[0]
    p.text = section_tag.upper()
    p.font.name = FONT
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = TEAL

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.56), Inches(12.0), Inches(0.65))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT
    p.font.size = Pt(25)
    p.font.bold = True
    p.font.color.rgb = NAVY

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.24), Inches(12.03), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(9.8), Inches(0.3))
    p_ft = ft.text_frame.paragraphs[0]
    p_ft.text = "SciAudit · Валлисту Ева, Кистанов Денис, Зарина Сибгатуллина"
    p_ft.font.name = FONT
    p_ft.font.size = Pt(9.5)
    p_ft.font.color.rgb = MUTED

    pn = slide.shapes.add_textbox(Inches(11.6), Inches(7.05), Inches(1.1), Inches(0.3))
    p_pn = pn.text_frame.paragraphs[0]
    p_pn.alignment = PP_ALIGN.RIGHT
    p_pn.text = f"{slide_num} / {total}"
    p_pn.font.name = FONT
    p_pn.font.size = Pt(10)
    p_pn.font.bold = True
    p_pn.font.color.rgb = SLATE


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str = "",
    body_lines: list[str] | None = None,
    bg_color: RGBColor = WHITE,
    accent_color: RGBColor | None = None,
    title_size: int = 14,
    body_size: int = 12,
) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1.0)

    if accent_color is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.12), Inches(0.08), Inches(height - 0.24)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()

    pad_l = 0.26 if accent_color else 0.2
    tb = slide.shapes.add_textbox(
        Inches(left + pad_l), Inches(top + 0.14), Inches(width - pad_l - 0.18), Inches(height - 0.24)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    first = True
    if title:
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT
        p.font.size = Pt(title_size)
        p.font.bold = True
        p.font.color.rgb = accent_color if accent_color else NAVY
        p.space_after = Pt(6)
        first = False

    for line in (body_lines or []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = line
        p.font.name = FONT
        p.font.size = Pt(body_size)
        p.font.color.rgb = NAVY_MID
        p.space_after = Pt(4)


def add_kpi(slide, left: float, top: float, width: float, height: float, value: str, label: str, accent: RGBColor) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = accent
    shape.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.12), Inches(width - 0.3), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = value
    p1.font.name = FONT
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = label
    p2.font.name = FONT
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = SLATE
    p2.space_before = Pt(3)


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def style_table(table, headers: list[str], rows: list[list[str]], col_widths: list[float], font_size: int = 10.5) -> None:
    for idx, w in enumerate(col_widths):
        table.columns[idx].width = Inches(w)
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
    for r_idx, row in enumerate(rows, start=1):
        bg = WHITE if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT
            p.font.size = Pt(font_size)
            p.font.color.rgb = NAVY_MID
            if c_idx == 0:
                p.font.bold = True
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT


def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: TITLE
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.45), Inches(0.12), Inches(3.7))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.45), Inches(3.8), Inches(0.45))
    badge.adjustments[0] = 0.4
    badge.fill.solid()
    badge.fill.fore_color.rgb = RGBColor(0x13, 0x4E, 0x4A)
    badge.line.color.rgb = TEAL
    p_b = badge.text_frame.paragraphs[0]
    p_b.text = "ИССЛЕДОВАТЕЛЬСКИЙ ПРОЕКТ · SCIAUDIT"
    p_b.alignment = PP_ALIGN.CENTER
    p_b.font.name = FONT
    p_b.font.size = Pt(11)
    p_b.font.bold = True
    p_b.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)

    tb_t = s1.shapes.add_textbox(Inches(1.2), Inches(2.1), Inches(10.8), Inches(2.0))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.text = "От научной статьи к проверенной разметке\nс помощью LLM-агента"
    p_t.font.name = FONT
    p_t.font.size = Pt(38)
    p_t.font.bold = True
    p_t.font.color.rgb = WHITE

    p_sub = tf_t.add_paragraph()
    p_sub.text = "Самостоятельный поиск доказательств по полным текстам статей, 3-этапная верификация,\nсравнение с однопроходной LLM, абляция и оценка устойчивости"
    p_sub.font.name = FONT
    p_sub.font.size = Pt(17)
    p_sub.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p_sub.space_before = Pt(16)

    stats = [
        ("2 + 1 статьи", "№17, №50 (+ №28 в работе)"),
        ("12 утверждений", "149 блоков · 0 подсказок"),
        ("3 метода + абляция", "Manual · Baseline · Agent"),
        ("16 тестов устойчивости", "8 claims × 2 преобр."),
    ]
    for i, (k, v) in enumerate(stats):
        bx = 1.2 + i * 2.8
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(5.35), Inches(2.55), Inches(0.95))
        box.adjustments[0] = 0.08
        box.fill.solid()
        box.fill.fore_color.rgb = NAVY_MID
        box.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
        tf = box.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = k
        p1.font.name = FONT
        p1.font.size = Pt(14)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)
        p2 = tf.add_paragraph()
        p2.text = v
        p2.font.name = FONT
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    tb_team = s1.shapes.add_textbox(Inches(1.2), Inches(6.55), Inches(11.2), Inches(0.45))
    p_tm = tb_team.text_frame.paragraphs[0]
    p_tm.text = "Команда:  Валлисту Ева  ·  Кистанов Денис  ·  Зарина Сибгатуллина    |    Модель: gemini-3.5-flash-lite    |    2026"
    p_tm.font.name = FONT
    p_tm.font.size = Pt(12)
    p_tm.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    add_notes(s1, "Тайминг: 0:45. Приветствие. Команда: Валлисту Ева, Кистанов Денис, Зарина Сибгатуллина. Представляем проект SciAudit: автоматическая и проверяемая разметка научных утверждений по полным текстам статей.")

    # SLIDE 2: PROBLEM
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Постановка задачи", "Зачем проверять научные утверждения по полным текстам?", 2)

    add_card(
        s2, 0.65, 1.5, 5.8, 2.35,
        "Ключевая единица разметки",
        [
            "• Вход: полный машиночитаемый текст статьи (блоки b001..bNNN) + реальное утверждение (claim).",
            "• Evidence заранее НЕ передаётся: человек, обычная LLM и агент должны сами найти нужные абзацы и таблицы.",
            "• Выход: точные ID блоков (bid), вердикт и краткое обоснование.",
        ],
        accent_color=TEAL, title_size=15, body_size=12.5,
    )
    add_card(
        s2, 6.75, 1.5, 5.93, 2.35,
        "Четыре класса вердиктов",
        [
            "• warranted — данные статьи напрямую подтверждают утверждение.",
            "• overclaimed — данные подтверждают более узкий или слабый вывод.",
            "• contradicted — таблицы или факты статьи прямо противоречат claim.",
            "• insufficient — после поиска по статье оснований недостаточно.",
        ],
        accent_color=BLUE, title_size=15, body_size=12.5,
    )

    m_cards = [
        ("Способ 1: Самостоятельно", "manual.jsonl", "Студент читает PDF, сам находит bid и выносит вердикт до запуска LLM.", SLATE),
        ("Способ 2: Обычная LLM + человек", "llm_raw → llm_corrected", "Один проход по полной статье без инструментов; человек сверяет и исправляет.", BLUE),
        ("Способ 3: Собственный LLM-агент", "agent_raw → agent_corrected", "3 разделённых этапа: Retrieval → Verification → Self-Check + логи и проверка человеком.", TEAL),
    ]
    for i, (t, f, d, col) in enumerate(m_cards):
        add_card(s2, 0.65 + i * 4.1, 4.15, 3.85, 2.55, t, [f"Файл: {f}", "", d], accent_color=col, title_size=14, body_size=12)

    add_notes(s2, "Тайминг: 1:00. Подчёркиваем главное условие: никаких заранее собранных evidence_pack. Работаем только с реальными утверждениями из статей и полными текстами.")

    # SLIDE 3: CORPUS
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Подготовка данных", "Выбранные статьи (№17, №50 + №28 в работе) и извлечение текста", 3)

    tbl_shape = s3.shapes.add_table(4, 6, Inches(0.65), Inches(1.48), Inches(12.03), Inches(2.65))
    style_table(
        tbl_shape.table,
        ["ID", "Статья (область)", "Площадка", "Стр.", "Блоки", "Статус / роль"],
        [
            ["P17", "MCPTox: Tool Poisoning on Real-World MCP Servers (безопасность агентов)", "AAAI 2026", "9", "74", "Готова (Dev)"],
            ["P50", "Flaw or Artifact? Rethinking Prompt Sensitivity (оценка LLM)", "EMNLP 2025", "11", "75", "Готова (Held-out*)"],
            ["P28", "Why LLMs Can Be Ineffective in Time Series Analysis (временные ряды)", "KDD 2025", "25", "—", "Готовится коллегой (будет добавлена)"],
        ],
        [0.7, 5.4, 1.35, 0.7, 0.85, 3.03],
        font_size=10.5,
    )

    add_card(
        s3, 0.65, 4.4, 5.85, 2.35,
        "Воспроизводимый парсер (scripts/build_papers.py)",
        [
            "• Библиотека pypdf + склейка переносов слов (word-\\nnext → wordnext).",
            "• Автоматическая разметка типов: text, table, caption, heading.",
            "• Стабильные bid (b001..b075), раздел, страница, label; 100% валидация по paper.schema.json.",
        ],
        accent_color=TEAL, title_size=13.5, body_size=11.5,
    )
    add_card(
        s3, 6.75, 4.4, 5.93, 2.35,
        "Сложности извлечения и честные ограничения",
        [
            "• Разделение таблиц и подписей: числа в двухколоночном LaTeX попадают в соседний блок от подписи Table N (b047+b048 в P17, b024+b025 в P50).",
            "• Графики (Fig. 4–6 в P17, Fig. 2 в P50) не додумывались — фиксировались подписи и числа из текста.",
            "• Статья P50 выделена как контрольная (held-out) и не участвовала в настройке промптов.",
        ],
        accent_color=AMBER, title_size=13.5, body_size=11.5,
    )

    add_notes(s3, "Тайминг: 1:00. Сейчас в репозитории полностью готовы и проверены статьи №17 и №50 (149 блоков суммарно), а статья №28 дорабатывается Кистановым Денисом и будет добавлена позже.")

    # SLIDE 4: CLAIMS & DISTRIBUTION
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "2. Подготовка данных", "12 реальных утверждений (P17 + P50) и найденное противоречие", 4)

    s4.shapes.add_picture(str(CHARTS_DIR / "chart_dataset.png"), Inches(0.6), Inches(1.42), width=Inches(12.1))

    add_card(
        s4, 0.65, 5.38, 5.85, 1.45,
        "warranted — 11 / 12 (91.7%)",
        ["Численные результаты (o1-mini 72.8% ASR, P3 46.7%), сравнения с InjecAgent и GPT/Gemini Judge, абляции (reasoning +27.8%), устойчивость (<3% отказов, снижение Std у Gemma-2 и Llama-2)."],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=13, body_size=11,
    )
    add_card(
        s4, 6.78, 5.38, 5.9, 1.45,
        "contradicted — 1 / 12 (8.3%) · реальная ошибка в EMNLP 2025",
        ["p50_02: в тексте раздела 3.2 (b030) авторы P50 написали, что эвристическая корреляция на NarrativeQA равна 0.40, тогда как в их собственной Table 1 (b024) указано 0.5927."],
        bg_color=CORAL_BG, accent_color=CORAL, title_size=13, body_size=11,
    )

    add_notes(s4, "Тайминг: 1:00. Мы не придумывали ложные claims искусственно. Тем не менее при тщательной проверке оригинальной статьи EMNLP 2025 обнаружилось реальное числовое противоречие между прозой (0.40) и Table 1 (0.5927) — это кейс p50_02.")

    # SLIDE 5: EXPERIMENTAL DESIGN & REVIEWS
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "3. Методология и согласование", "Единые условия сравнения и независимая проверка", 5)

    add_card(
        s5, 0.65, 1.5, 6.0, 2.55,
        "Честное сравнение на одной базовой модели",
        [
            "• Модель: gemini-3.5-flash-lite (temperature = 0.0, строгий JSON).",
            "• Единый вход: data/submission/inputs.jsonl (без утечки разметки).",
            "• Baseline получает полную статью без усечения (truncated=false на P17 и P50) за 1 вызов.",
            "• Agent ищет релевантные блоки по всей статье самостоятельно.",
            "• Контрольная статья P50 (6 claims) не использовалась при отладке.",
        ],
        accent_color=BLUE, title_size=14, body_size=12,
    )
    add_card(
        s5, 6.9, 1.5, 5.78, 2.55,
        "Независимая проверка (reviews.jsonl)",
        [
            "• Все 12 утверждений независимо перепроверены другим участником по оригинальным PDF.",
            "• Первичное согласие (agreed = true): 10 / 12 (83.3%).",
            "• Выявлено и разрешено 2 расхождения (review_status = resolved):",
            "  – p17_03: добавлен табличный блок b047 к текстовому b054;",
            "  – p50_02: подтверждено противоречие 0.40 vs 0.5927 → contradicted.",
        ],
        accent_color=TEAL, title_size=14, body_size=12,
    )

    steps = [
        ("1. Manual", "manual.jsonl\n(до LLM)"),
        ("2. Baseline", "llm_raw.jsonl →\nllm_corrected.jsonl"),
        ("3. Agent", "agent_raw.jsonl →\nagent_corrected.jsonl"),
        ("4. Review", "reviews.jsonl\n(2-й участник)"),
        ("5. Gold", "final_annotations.jsonl\n(12 согласованных)"),
    ]
    for i, (st, desc) in enumerate(steps):
        lx = 0.65 + i * 2.45
        box = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx), Inches(4.45), Inches(2.2), Inches(1.45))
        box.adjustments[0] = 0.08
        box.fill.solid()
        box.fill.fore_color.rgb = NAVY if i == 4 else WHITE
        box.line.color.rgb = TEAL if i in (2, 4) else BORDER
        box.line.width = Pt(1.5)
        tf = box.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.text = st
        p1.font.name = FONT
        p1.font.size = Pt(13)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4) if i == 4 else NAVY
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.text = desc
        p2.font.name = FONT
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = WHITE if i == 4 else SLATE
        p2.space_before = Pt(6)

    add_notes(s5, "Тайминг: 1:00. Сырые ответы моделей никогда не перезаписываются человеческими правками. Итоговый эталон прошёл перекрёстную проверку между Валлисту Евой и Зариной Сибгатуллиной.")

    # SLIDE 6: AGENT ARCHITECTURE
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "4. Архитектура LLM-агента", "Три реально разделённых этапа с логированием (src/agent.py)", 6)

    stages = [
        (
            "STAGE 1 · Анализ и поиск",
            "LLM-декомпозиция + Python BM25",
            [
                "• LLM извлекает методы, датасеты, метрики, числа, ограничения и 3–4 запроса.",
                "• PaperRetriever ранжирует ВСЕ блоки статьи без подсказок.",
                "• Отбирает топ-10 блоков + до 4 соседних (пары «таблица + подпись»).",
            ],
            BLUE,
        ),
        (
            "STAGE 2 · Верификация",
            "Оценка строго по найденным блокам",
            [
                "• Получает только claim, декомпозицию и отобранные кандидаты.",
                "• Сверяет числа, направление сравнения, условия эксперимента и масштаб вывода.",
                "• Формирует предварительный verdict, predicted_eids, issue_tags, rationale.",
            ],
            TEAL,
        ),
        (
            "STAGE 3 · Независимый Self-Check",
            "Python-аудит + LLM-аудитор + до-поиск",
            [
                "• Детерминированная проверка в Python: существование всех bid и покрытие чисел из claim.",
                "• Отдельный LLM-вызов проверяет конфликт прозы/таблиц и overclaiming.",
                "• При needs_more_evidence запускает 2-й поиск и пересмотр решения.",
            ],
            AMBER,
        ),
    ]
    for i, (t, sub, bullets, col) in enumerate(stages):
        lx = 0.65 + i * 4.12
        add_card(s6, lx, 1.55, 3.82, 3.85, t, [sub, ""] + bullets, accent_color=col, title_size=14, body_size=11.8)
        if i < 2:
            arr = s6.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(lx + 3.87), Inches(3.25), Inches(0.2), Inches(0.35))
            arr.fill.solid()
            arr.fill.fore_color.rgb = SLATE
            arr.line.fill.background()

    add_card(
        s6, 0.65, 5.65, 12.03, 1.15,
        "Полная трассируемость и валидация выхода",
        [
            "Каждый прогон сохраняет детальные логи в logs/*_trace.jsonl (запросы, скоры кандидатов, предварительный вердикт, результат Python-аудита и причину изменений) и метаданные вызовов. Санитизация (src/validation.py) гарантирует 0 несуществующих bid.",
        ],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=13, body_size=11.5,
    )

    add_notes(s6, "Тайминг: 1:15. Это полноценный 3-этапный пайплайн с раздельными вызовами LLM, Python-инструментами и логированием всех промежуточных шагов в logs/. Режим --no-self-check позволяет отключить Stage 3 для абляции.")

    # SLIDE 7: RETRIEVAL
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "4. Архитектура LLM-агента", "Как агент самостоятельно находит доказательства (src/retrieval.py)", 7)

    fbox = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(1.52), Inches(12.03), Inches(0.95))
    fbox.adjustments[0] = 0.1
    fbox.fill.solid()
    fbox.fill.fore_color.rgb = NAVY
    fbox.line.fill.background()
    pf = fbox.text_frame.paragraphs[0]
    pf.alignment = PP_ALIGN.CENTER
    pf.text = "Score(block)  =  BM25_multi(queries)  +  2.5 × |matched_numbers|  +  0.6 · I[table/caption]  −  3.0 · I[References]"
    pf.font.name = FONT
    pf.font.size = Pt(15)
    pf.font.bold = True
    pf.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)

    add_card(
        s7, 0.65, 2.75, 5.85, 3.85,
        "Почему стандартного BM25 недостаточно для статей",
        [
            "• Научные утверждения содержат точные числа (72.8%, 0.5927, 46.7%), которые теряются среди частых слов.",
            "• Токенизатор индексирует числа как с «%», так и без него (72.8% ↔ 72.8).",
            "• Мульти-запросность: max(BM25) + 0.35 × sum(остальных подзапросов) позволяет одновременно найти таблицу результатов и раздел ограничений.",
            "• Расширение соседей (window = 1) для таблиц/подписей склеивает пары b047 + b048 и b024 + b025.",
        ],
        accent_color=BLUE, title_size=14, body_size=12,
    )

    add_kpi(s7, 6.8, 2.75, 2.8, 1.75, "12 / 12", "Any-Overlap с gold\n(100% claims)", TEAL)
    add_kpi(s7, 9.88, 2.75, 2.8, 1.75, "10–14", "Блоков в контексте\nвместо 74–75", BLUE)
    add_kpi(s7, 6.8, 4.85, 2.8, 1.75, "75.0%", "Evidence Micro-P\n(15/20 блоков)", SLATE)
    add_kpi(s7, 9.88, 4.85, 2.8, 1.75, "0", "Несуществующих bid\n(100% валидность)", TEAL)

    add_notes(s7, "Тайминг: 1:00. Показываем устройство модуля retrieval.py: чистый Python BM25 + числовой бонус + расширение соседей. На всех 12 утверждениях агент нашёл релевантные доказательства (100% Any-Overlap).")

    # SLIDE 8: MAIN RESULTS
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "5. Результаты сравнения", "Baseline vs. LLM-Агент vs. Абляция (P17 + P50)", 8)

    s8.shapes.add_picture(str(CHARTS_DIR / "chart_comparison.png"), Inches(0.6), Inches(1.4), width=Inches(12.1))

    add_card(
        s8, 0.65, 5.55, 3.85, 1.28,
        "Dev (P17, N=6): 100% Acc",
        ["На статье P17 и Baseline, и полный Agent достигли 6/6 (100.0%, Macro-F1 = 1.000), тогда как абляция упала до 4/6."],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=12.5, body_size=10.8,
    )
    add_card(
        s8, 4.74, 5.55, 3.85, 1.28,
        "Вклад Self-Check: +25.0 п.п.",
        ["Отключение Stage 3 обрушило общую точность с 10/12 (83.3%) до 7/12 (58.3%) и Macro-F1 с 0.476 до 0.389."],
        bg_color=AMBER_BG, accent_color=AMBER, title_size=12.5, body_size=10.8,
    )
    add_card(
        s8, 8.83, 5.55, 3.85, 1.28,
        "Честный итог на held-out P50",
        ["Baseline получил 5/6 (83.3%), Agent — 4/6 (66.7%), но именно Agent обнаружил реальную опечатку 0.40 vs 0.5927 на p50_02."],
        bg_color=BLUE_BG, accent_color=BLUE, title_size=12.5, body_size=10.8,
    )

    add_notes(s8, "Тайминг: 1:15. Главный график сравнения. Мы честно показываем: на коротких статьях, полностью влезающих в контекст, baseline показал 11/12 против 10/12 у агента, но пропустил единственное противоречие (p50_02), тогда как агент его нашёл и доказал +25 п.п. прироста от Stage 3 Self-Check.")

    # SLIDE 9: ABLATION & HELD-OUT
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "5. Результаты сравнения", "Детальная таблица: абляция Self-Check и контрольная P50", 9)

    tbl9 = s9.shapes.add_table(4, 6, Inches(0.65), Inches(1.5), Inches(12.03), Inches(2.25))
    style_table(
        tbl9.table,
        ["Метод", "Все (N=12) Acc", "Все Macro-F1", "Dev P17 (N=6)", "Held-out P50 (N=6)", "Ev. Micro-F1 (все)"],
        [
            ["Baseline (1-pass)", "11/12 (91.7%)", "0.478", "6/6 (100.0%)", "5/6 (83.3%)", "0.745 (19/25 P, 19/26 R)"],
            ["Agent (full, 3-stage)", "10/12 (83.3%)", "0.476", "6/6 (100.0%)", "4/6 (66.7%)", "0.652 (15/20 P, 15/26 R)"],
            ["Ablation (--no-self-check)", "7/12 (58.3%)", "0.389", "4/6 (66.7%)", "3/6 (50.0%)", "0.682 (15/18 P, 15/26 R)"],
        ],
        [2.7, 1.8, 1.4, 1.75, 1.9, 2.48],
        font_size=10.5,
    )

    add_card(
        s9, 0.65, 4.05, 5.85, 2.7,
        "Что доказала абляция Stage 3 (Self-Check)",
        [
            "• Отключение Stage 3 обрушило точность на −25.0 п.п. (с 10/12 до 7/12) и Macro-F1 с 0.476 до 0.389.",
            "• Без Stage 3 возникли 3 ложные тревоги: p17_02 (contradicted), p17_04 (overclaimed), p50_03 (overclaimed).",
            "• Именно независимый аудит Stage 3 исправил все три ложных срабатывания.",
        ],
        accent_color=TEAL, title_size=14, body_size=12,
    )
    add_card(
        s9, 6.75, 4.05, 5.93, 2.7,
        "Анализ контрольной статьи P50 (held-out)",
        [
            "• На невидимой при настройке статье P50 агент получил 4/6 против 5/6 у baseline (абляция: 3/6).",
            "• На p50_02 агент (в отличие от baseline) НАШЁЛ реальное расхождение 0.40 vs 0.5927, но поставил overclaimed вместо contradicted.",
            "• На p50_01 строгий промпт привёл к ложному contradicted при чтении чисел в скобках в Table 1.",
        ],
        accent_color=CORAL, title_size=14, body_size=12,
    )

    add_notes(s9, "Тайминг: 1:00. Абляция подтверждает, что Stage 3 Self-Check — ключевой компонент (+25 п.п. точности). На контрольной P50 честно разбираем обе ошибки агента.")

    # SLIDE 10: HUMAN-IN-THE-LOOP
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "5. Результаты сравнения", "Эффективность проверки человеком: время и исправления", 10)

    s10.shapes.add_picture(str(CHARTS_DIR / "chart_human_time.png"), Inches(0.65), Inches(1.55), width=Inches(6.2))

    add_card(
        s10, 7.1, 1.55, 5.58, 2.35,
        "Исправления в llm_corrected и agent_corrected",
        [
            "• Baseline + человек: исправлено 1 / 12 вердиктов и 9 / 12 наборов supporting_eids.",
            "• Agent + человек: исправлено 2 / 12 вердиктов и 10 / 12 наборов supporting_eids.",
            "• Типичная правка eids: обе модели находят нужный числовой блок, но часто пропускают отдельный блок подписи Table N.",
        ],
        accent_color=BLUE, title_size=14, body_size=11.8,
    )
    add_card(
        s10, 7.1, 4.15, 5.58, 2.45,
        "Экономия времени при проверке человеком",
        [
            "• Ручная разметка с нуля: 4.50 мин / claim (54.0 мин всего).",
            "• Baseline + человек: 2.33 мин / claim (−48% времени).",
            "• Agent + человек: 2.20 мин / claim (−51% времени к ручной разметке).",
            "• Компактные кандидаты + флаги Stage 3 ускоряют сверку по PDF.",
        ],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=14, body_size=11.8,
    )

    add_notes(s10, "Тайминг: 1:00. Показываем реальную экономию времени при работе человека с подсказками LLM и агента — более чем в 2 раза быстрее полной ручной разметки.")

    # SLIDE 11: ERROR ANALYSIS
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "5. Разбор ошибок", "3+ конкретных кейса: вердикты, поиск evidence и абляция", 11)

    add_card(
        s11, 0.65, 1.48, 5.9, 2.55,
        "Кейс 1 · p50_02 (Held-out · Вердикт · Граница классов)",
        [
            "• Claim: «On NarrativeQA, Spearman ρ rises from 0.40 to 0.87».",
            "• Статья: текст b030 пишет 0.40, но Table 1 (b024) даёт 0.5927.",
            "• Baseline: warranted (пропустил противоречие).",
            "• Agent: overclaimed — нашёл «0.5927 vs 0.40 (numerical inconsistency)», но выбрал не тот класс вместо contradicted.",
        ],
        bg_color=CORAL_BG, accent_color=CORAL, title_size=13, body_size=11.2,
    )
    add_card(
        s11, 6.78, 1.48, 5.9, 2.55,
        "Кейс 2 · p50_01 (Held-out · Вердикт · Ложный скептицизм)",
        [
            "• Claim: на ARC-Challenge ρ open-source растёт 0.3036 → 0.9187, и 0.9546 для всех 7 моделей.",
            "• Статья (b024): 0.3036 | 0.9546 (0.9187).",
            "• Baseline: warranted. Agent: contradicted (галлюцинировал, что числа в claim перепутаны местами).",
            "• Причина: плотная запись со скобками в таблице + строгий промпт.",
        ],
        bg_color=AMBER_BG, accent_color=AMBER, title_size=13, body_size=11.2,
    )
    add_card(
        s11, 0.65, 4.25, 5.9, 2.55,
        "Кейс 3 · p50_05, p50_06, p17_03 (Поиск evidence)",
        [
            "• На p50_05 и p50_06 агент точно нашёл числовые блоки (b038, b071, b072), но пропустил отдельные блоки подписей (b039, b073, b075).",
            "• На p17_03 пропустил табличный блок b047, указав только b054.",
            "• Вывод: строгий ID-Recall (57.7%) занижен из-за разбитых таблиц, хотя Any-Overlap = 100%.",
        ],
        accent_color=BLUE, title_size=13, body_size=11.2,
    )
    add_card(
        s11, 6.78, 4.25, 5.9, 2.55,
        "Кейс 4 · p17_02 и p17_04 (Победа Stage 3 Self-Check)",
        [
            "• Без Stage 3 (абляция) агент ошибочно поставил contradicted на p17_02 и overclaimed на p17_04.",
            "• Полный 3-этапный агент через Stage 3 перепроверил числа Table 3 (b048) и b055 и исправил оба вердикта на верный warranted.",
        ],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=13, body_size=11.2,
    )

    add_notes(s11, "Тайминг: 1:15. Подробно разбираем ошибки и по вердиктам, и по поиску evidence. Показываем и слабые места агента, и то, где Stage 3 спас результат.")

    # SLIDE 12: ROBUSTNESS
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "6. Проверка устойчивости", "Смыслосохраняющие изменения входа (8 claims × 2 преобразования)", 12)

    s12.shapes.add_picture(str(CHARTS_DIR / "chart_robustness.png"), Inches(0.6), Inches(1.5), width=Inches(6.85))

    add_card(
        s12, 7.65, 1.5, 5.03, 2.35,
        "Два преобразования без изменения смысла",
        [
            "• 8 утверждений: 4 из P17 (p17_01, 02, 04, 05) и 4 из P50 (p50_01, 02, 04, 05).",
            "• claim_paraphrase — перефразирование с сохранением всех чисел, метрик и области вывода.",
            "• article_format — переформатированные копии P17_fmt.json и P50_fmt.json (переносы, пробелы, двоеточия) при тех же bid.",
        ],
        accent_color=TEAL, title_size=13.5, body_size=11.2,
    )
    add_card(
        s12, 7.65, 4.08, 5.03, 2.45,
        "Ключевой вывод по устойчивости",
        [
            "• Перефразирование claim: вердикт сохранился в 7/8 (87.5%), точные bid — в 6/8 (75.0%), Accuracy осталась 6/8 (75.0%).",
            "• Форматирование статьи: вердикт сохранился в 6/8 (75.0%), точные bid — в 6/8 (75.0%), Accuracy 6/8 → 5/8 (62.5%).",
            "• Манифест (data/robustness/manifest.jsonl) проверен другим участником и не передаётся агенту.",
        ],
        accent_color=AMBER, title_size=13.5, body_size=11.2,
    )

    add_notes(s12, "Тайминг: 1:15. Проверка устойчивости выполнена на 8 утверждениях (16 вариантов) из P17 и P50. Перефразирование не уронило Accuracy (75% → 75%), а форматирование текста снизило её на 1 кейс (75% → 62.5%).")

    # SLIDE 13: ROBUSTNESS CASES
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "6. Проверка устойчивости", "Разбор неустойчивых и полностью стабильных случаев", 13)

    add_card(
        s13, 0.65, 1.52, 5.9, 2.45,
        "Неустойчивый кейс 1 · p50_01 (Paraphrase & Format)",
        [
            "• Оригинал: contradicted [b024, b025].",
            "• Перефразирование и форматирование: оба варианта переключились на overclaimed на тех же самых блоках [b024, b025].",
            "• Причина: сложная табличная запись со скобками 0.9546 (0.9187) провоцирует колебания между contradicted и overclaimed.",
        ],
        bg_color=CORAL_BG, accent_color=CORAL, title_size=13.5, body_size=11.5,
    )
    add_card(
        s13, 6.78, 1.52, 5.9, 2.45,
        "Неустойчивый кейс 2 · p17_04_format (только Format)",
        [
            "• Оригинал и перефразирование: стабильно верный warranted [b055] (P3 46.7% > P1 36.7% > P2 26.7%).",
            "• После нейтрального разбиения строк в P17_fmt.json на том же блоке [b055] агент ошибочно переключился на overclaimed.",
            "• Причина: чувствительность LLM-аудитора к поверхностному форматированию текста.",
        ],
        bg_color=AMBER_BG, accent_color=AMBER, title_size=13.5, body_size=11.5,
    )
    add_card(
        s13, 0.65, 4.28, 12.03, 2.4,
        "Полностью устойчивые кейсы · p17_05, p50_02, p50_04 (100% стабильность)",
        [
            "• На всех трёх утверждениях и вердикт, и точный набор predicted_eids совпали на 100% при обоих преобразованиях.",
            "• На p17_01, p17_02 и p50_05 вердикт также сохранился на 100% (warranted), менялся только вспомогательный блок-компаньон.",
            "• Общий вывод: чётко локализованные числовые факты устойчивы, а сложные табличные строки требуют структурного парсинга таблиц и усреднения по запускам.",
        ],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=14, body_size=12,
    )

    add_notes(s13, "Тайминг: 1:00. Контраст между неустойчивыми и полностью стабильными кейсами показывает конкретную точку роста системы: форматирование таблиц в Markdown и self-consistency.")

    # SLIDE 14: TEAM CONTRIBUTIONS
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "7. Команда и воспроизводимость", "Вклад участников и автоматические проверки", 14)

    members = [
        (
            "Валлисту Ева",
            "student_01 · P17 и Retrieval",
            [
                "• Статья P17 (MCPTox) — 74 блока, 6 claims + парсер scripts/build_papers.py.",
                "• Код: src/paper_loader.py, src/retrieval.py, src/baseline.py.",
                "• Ручная разметка P17; независимая проверка P50 и устойчивости.",
            ],
            BLUE,
        ),
        (
            "Зарина Сибгатуллина",
            "student_02 · P50, 3-этапный агент и Устойчивость",
            [
                "• Контрольная статья P50 (held-out) — 75 блоков, 6 claims + paper_sources.jsonl.",
                "• Код: src/llm_client.py, src/agent.py (3 этапа + --no-self-check), run.py, build_robustness.py.",
                "• Ручная разметка P50, проверка P17, эксперимент устойчивости, отчёт и презентация.",
            ],
            TEAL,
        ),
        (
            "Кистанов Денис",
            "student_03 · Валидация, Метрики и P28 (в доработке)",
            [
                "• Статья №28 (Time Series LLMs, KDD'25) — в доработке, будет добавлена позже.",
                "• Код: src/validation.py, scripts/validate.py, check_submission.py, score.py, tests/.",
                "• Автопроверка JSON-схем, расчёт метрик и юнит-тесты.",
            ],
            AMBER,
        ),
    ]
    for i, (who, role, bullets, col) in enumerate(members):
        add_card(s14, 0.65 + i * 4.12, 1.52, 3.85, 3.65, f"{who}\n{role}", bullets, accent_color=col, title_size=13, body_size=11.3)

    add_card(
        s14, 0.65, 5.45, 12.03, 1.32,
        "Автоматическая проверка качества и воспроизводимость",
        [
            "✓ pytest: 6/6 модульных тестов пройдены    |    ✓ scripts/validate.py: P17, P50, inputs, predictions и robustness валидны    |    ✓ scripts/check_submission.py: [OK] 12 claims / 2 papers    |    ✓ API-ключи и сырые PDF исключены в .gitignore.",
        ],
        bg_color=NAVY, accent_color=TEAL, title_size=13, body_size=11.5,
    )
    last_tb = s14.shapes[-1]
    for p in last_tb.text_frame.paragraphs:
        if p.font.bold:
            p.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)
        else:
            p.font.color.rgb = WHITE

    add_notes(s14, "Тайминг: 1:00. Чёткое распределение ролей: Валлисту Ева и Зарина Сибгатуллина выполнили статьи №17 и №50, агента и устойчивость, а Кистанов Денис дорабатывает статью №28. Все автопроверки зелёные.")

    # SLIDE 15: CONCLUSIONS & Q&A
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "8. Итоги", "Главные выводы, ограничения и направления развития", 15)

    add_card(
        s15, 0.65, 1.52, 5.85, 3.65,
        "Где LLM-агент действительно помог",
        [
            "• 100% точность (6/6) на dev-статье P17 и 100% Any-Overlap (12/12) по поиску доказательств без подсказок.",
            "• В отличие от baseline, агент реально обнаружил внутреннее противоречие в EMNLP-статье P50 (p50_02: 0.40 vs 0.5927).",
            "• Абляция доказала критическую роль Stage 3 Self-Check (+25.0 п.п. к Accuracy).",
            "• Сокращение времени проверки человеком на 51% (с 4.50 до 2.20 мин/claim).",
        ],
        bg_color=TEAL_BG, accent_color=TEAL, title_size=14.5, body_size=12,
    )
    add_card(
        s15, 6.78, 1.52, 5.9, 3.65,
        "Ограничения и что улучшить дальше",
        [
            "• Малая выборка (12 claims по 2 статьям, 11/12 warranted) — результаты нельзя обобщать на все публикации; добавление статьи №28 расширит выборку.",
            "• На компактных статьях (9–11 стр.) baseline обошёл агента на P50 (5/6 vs 4/6) из-за ложного скептицизма на плотных таблицах.",
            "• Дальнейшие шаги: Markdown-таблицы с явными столбцами, калибровка границы overclaimed/contradicted, self-consistency по 3 запускам.",
        ],
        bg_color=AMBER_BG, accent_color=AMBER, title_size=14.5, body_size=12,
    )

    qbox = s15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(5.48), Inches(12.03), Inches(1.25))
    qbox.adjustments[0] = 0.1
    qbox.fill.solid()
    qbox.fill.fore_color.rgb = NAVY
    qbox.line.fill.background()
    tfq = qbox.text_frame
    tfq.word_wrap = True
    pq1 = tfq.paragraphs[0]
    pq1.alignment = PP_ALIGN.CENTER
    pq1.text = "Спасибо за внимание! Готовы ответить на вопросы."
    pq1.font.name = FONT
    pq1.font.size = Pt(22)
    pq1.font.bold = True
    pq1.font.color.rgb = WHITE
    pq2 = tfq.add_paragraph()
    pq2.alignment = PP_ALIGN.CENTER
    pq2.text = "Валлисту Ева  ·  Кистанов Денис  ·  Зарина Сибгатуллина   |   github.com/lonerry/SciAudit"
    pq2.font.name = FONT
    pq2.font.size = Pt(11.5)
    pq2.font.color.rgb = RGBColor(0x5E, 0xEA, 0xD4)
    pq2.space_before = Pt(6)

    add_notes(s15, "Тайминг: 0:45. Итоги, честные ограничения и переход к вопросам жюри/преподавателя.")

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    make_charts()
    build_presentation()
