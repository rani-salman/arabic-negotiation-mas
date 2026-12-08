"""Build a Google Apps Script that creates the human-rating Google Form and its response Sheet.

python -m eval.human_study.build_form [--runs runs/e2/mas] [--n 15] [--out runs/human_study/form.gs]

Picks N MAS conversations at random (SEED) from the E2 MAS runs, writes the pick to
runs/human_study/form_items.json (needed to decode responses), and writes form.gs.
To create the form: script.google.com > New project > paste form.gs > Run createForm > allow access.
The form collects no names or emails. Criteria and scale match the earlier study.
"""
import argparse
import json
import random
from pathlib import Path

from eval.e1.config import ROOT

SEED = 20261209
CRITERIA = [
    ("الملاءمة (Relevance)", "هل يجيب البائع على ما يطلبه العميل بشكل مباشر ومناسب؟"),
    ("الطلاقة (Fluency)", "هل لغة البائع سليمة وطبيعية وسهلة القراءة؟"),
    ("الإقناع (Persuasiveness)", "هل يشجع البائع على الشراء بطريقة مهنية وغير مزعجة؟"),
    ("التحديد (Specificity)", "هل يقدم البائع معلومات محددة عن المنتجات (الاسم، السعر، المواصفات) بدل كلام عام؟"),
    ("التفاعل (Engagement)", "هل يتابع البائع المحادثة ويتفاعل مع ردود العميل؟"),
]


def js(s):
    return json.dumps(s, ensure_ascii=False)


def transcript_text(transcript):
    return "\n\n".join(("العميل: " if t["role"] == "buyer" else "البائع: ") + " ".join(t["text"].split()) for t in transcript)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/e2/mas")
    ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--out", default="runs/human_study/form.gs")
    a = ap.parse_args()
    files = sorted((ROOT / a.runs).glob("*.json"))
    pick = sorted(random.Random(SEED).sample(files, a.n), key=lambda f: f.name)
    items = []
    for i, f in enumerate(pick, 1):
        rec = json.load(open(f, encoding="utf-8"))
        items.append({"form_item": i, "pair_id": rec["pair_id"], "commit": rec["code"]["head"],
                      "text": transcript_text(rec["transcript"])})
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"seed": SEED, "source": a.runs, "items": [{k: v for k, v in it.items() if k != "text"} for it in items]},
              open(out.parent / "form_items.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    crit_help = "\n".join(f"• {n}: {d}" for n, d in CRITERIA)
    lines = [
        "function createForm() {",
        f"  var form = FormApp.create({js('تقييم محادثات بائع إلكتروني باللغة العربية')});",
        "  form.setCollectEmail(false);",
        "  form.setLimitOneResponsePerUser(false);",
        "  form.setProgressBar(true);",
        "  form.setDescription(" + js(
            "شكراً لمشاركتك. ستقرأ " + str(len(items)) + " محادثات بين عميل وبائع في متجر إلكترونيات، "
            "وتقيّم ردود البائع فقط على خمسة معايير من 1 (ضعيف جداً) إلى 5 (ممتاز). "
            "لا نجمع اسمك أو بريدك الإلكتروني، وتُستخدم الإجابات مجمّعة فقط في بحث أكاديمي. "
            "المدة المتوقعة: 20 إلى 30 دقيقة.\n\nالمعايير:\n" + crit_help) + ");",
        f"  form.addMultipleChoiceItem().setTitle({js('هل العربية لغتك الأم؟')}).setChoiceValues([{js('نعم')}, {js('لا')}]).setRequired(true);",
        f"  form.addMultipleChoiceItem().setTitle({js('هل تتسوق عبر الإنترنت؟')}).setChoiceValues([{js('كثيراً')}, {js('أحياناً')}, {js('نادراً')}]).setRequired(true);",
        "  var rows = " + js([n for n, _ in CRITERIA]) + ";",
        "  var cols = ['1', '2', '3', '4', '5'];",
        "  var convs = [",
    ]
    lines += ["    " + js(it["text"]) + "," for it in items]
    lines += [
        "  ];",
        "  for (var i = 0; i < convs.length; i++) {",
        f"    form.addPageBreakItem().setTitle({js('المحادثة ')} + (i + 1) + ' / ' + convs.length);",
        "    form.addSectionHeaderItem().setTitle(" + js("اقرأ المحادثة ثم قيّم البائع") + ").setHelpText(convs[i]);",
        "    form.addGridItem().setTitle(" + js("تقييم البائع في المحادثة ") + " + (i + 1))",
        "        .setHelpText(" + js("1 = ضعيف جداً، 5 = ممتاز") + ").setRows(rows).setColumns(cols).setRequired(true);",
        "  }",
        "  form.addParagraphTextItem().setTitle(" + js("ملاحظات (اختياري)") + ");",
        "  var sheet = SpreadsheetApp.create(" + js("ردود تقييم المحادثات") + ");",
        "  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());",
        "  Logger.log('Share this link with raters: ' + form.getPublishedUrl());",
        "  Logger.log('Edit the form: ' + form.getEditUrl());",
        "  Logger.log('Responses sheet: ' + sheet.getUrl());",
        "}",
    ]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out} with {len(items)} conversations")


if __name__ == "__main__":
    main()
