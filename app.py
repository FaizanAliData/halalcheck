import streamlit as st
from openai import OpenAI
import json

# ── Page config ──────────────────────────────────────────────
st.set_page_config(page_title="HalalCheck", page_icon="🌿", layout="centered")

# ── OpenAI client ─────────────────────────────────────────────
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

# ── Language strings ──────────────────────────────────────────
STRINGS = {
    "en": {
        "title": "🌿 HalalCheck",
        "subtitle": "Halal Compliance Screener for Korean Cosmetics SMEs",
        "description": "Screen your product's ingredient list for halal compliance issues before entering Indonesia, Malaysia, or GCC markets.",
        "select_market": "Select your target market:",
        "product_name": "Product name (optional):",
        "product_placeholder": "e.g. Brightening Serum",
        "ingredients_label": "Paste your ingredient list here:",
        "ingredients_placeholder": "e.g. Water, Glycerin, Cetyl Alcohol, Niacinamide...",
        "screen_button": "🔍 Screen Ingredients",
        "generate_report": "Generate AI Report",
        "download_report": "📥 Download Report",
        "total_ingredients": "Total Ingredients",
        "haram_count": "❌ Haram",
        "check_count": "⚠️ Needs Check",
        "clear_count": "✅ Clear",
        "why_flagged": "Why flagged:",
        "action_required": "Action required:",
        "confirmed_halal": "Confirmed halal:",
        "ai_report_title": "🤖 AI Compliance Report",
        "ai_report_desc": "Generate a professional compliance pre-assessment report you can share with your team or certification body.",
        "tab_screener": "🔍 Ingredient Screener",
        "tab_cert": "📋 Certification Guide",
        "tab_about": "ℹ️ About",
        "cert_title": "📋 Halal Certification Guide for Korean Cosmetics SMEs",
        "cert_body": "Certification Body:",
        "cert_process": "Process:",
        "cert_timeline": "Typical Timeline:",
        "cert_cost": "Cost:",
        "docs_required": "📄 Documents Typically Required",
        "docs_list": "- Full ingredient list with INCI names\n- Halal certificates for each ingredient from suppliers\n- Manufacturing facility audit (GMP certification helps)\n- Product formulation details\n- Packaging and label samples\n- Company registration documents",
        "rejection_reasons": "⚠️ Common Reasons Applications Are Rejected",
        "rejection_list": "- Missing supplier halal certificates for flagged ingredients\n- Presence of alcohol (ethanol) without justification\n- Insufficient ingredient traceability documentation\n- Facility not meeting GMP standards\n- Incomplete or incorrect labeling",
        "about_title": "About HalalCheck",
        "about_body": "**HalalCheck** is an AI-assisted halal compliance screening tool built to help Korean cosmetics SMEs navigate the regulatory requirements of Indonesia (BPJPH), Malaysia (JAKIM), and Gulf (GCC) markets.\n\n**Why this matters:**\n- Indonesia's mandatory halal cosmetics certification takes effect October 17, 2026\n- Global Muslim cosmetics spend is projected to reach $118B by 2028\n- UAE exports of Korean cosmetics grew 59% in 2025\n- As of 2023, only 4 Korean cosmetics firms were in the BPJPH certification process\n\n**Built by:** Halal Beauty Bridge | KSGC 2026 Applicant",
        "no_issues": "✅ No known halal issues detected. Always verify ingredient sources with suppliers before applying for certification.",
        "haram_found": "ingredient(s) flagged as Haram — must be removed or replaced before certification.",
        "check_found": "ingredient(s) require supplier verification.",
        "caption": "HalalCheck provides guidance only — always consult a certified halal body before submitting for official certification.",
        "generating": "Generating compliance report...",
        "toggle": "🇰🇷 한국어로 보기",
        "results_title": "📋 Screening Results",
        "market_note": "Market note:",
        "select_cert_market": "Select a market to learn about:",
        "next_steps": "📌 Next Steps",
        "error_empty": "Please paste your ingredient list above before screening.",
        "report_filename": "HalalCheck_Report",
    },
    "ko": {
        "title": "🌿 HalalCheck",
        "subtitle": "한국 화장품 중소기업을 위한 할랄 규정 준수 검사 도구",
        "description": "인도네시아, 말레이시아 또는 GCC 시장에 진출하기 전에 제품의 성분 목록을 할랄 규정 준수 여부에 대해 검사하세요.",
        "select_market": "목표 시장을 선택하세요:",
        "product_name": "제품명 (선택사항):",
        "product_placeholder": "예: 브라이트닝 세럼",
        "ingredients_label": "성분 목록을 여기에 붙여넣으세요:",
        "ingredients_placeholder": "예: 정제수, 글리세린, 세틸 알코올, 나이아신아마이드...",
        "screen_button": "🔍 성분 검사",
        "generate_report": "AI 보고서 생성",
        "download_report": "📥 보고서 다운로드",
        "total_ingredients": "전체 성분 수",
        "haram_count": "❌ 하람",
        "check_count": "⚠️ 확인 필요",
        "clear_count": "✅ 이상 없음",
        "why_flagged": "표시된 이유:",
        "action_required": "필요한 조치:",
        "confirmed_halal": "할랄 확인됨:",
        "ai_report_title": "🤖 AI 규정 준수 보고서",
        "ai_report_desc": "팀이나 인증 기관과 공유할 수 있는 전문적인 규정 준수 사전 평가 보고서를 생성하세요.",
        "tab_screener": "🔍 성분 검사기",
        "tab_cert": "📋 인증 가이드",
        "tab_about": "ℹ️ 소개",
        "cert_title": "📋 한국 화장품 중소기업을 위한 할랄 인증 가이드",
        "cert_body": "인증 기관:",
        "cert_process": "절차:",
        "cert_timeline": "일반적인 소요 기간:",
        "cert_cost": "비용:",
        "docs_required": "📄 일반적으로 필요한 서류",
        "docs_list": "- INCI 명칭이 포함된 전체 성분 목록\n- 공급업체로부터 받은 각 성분의 할랄 인증서\n- 제조 시설 감사 (GMP 인증 도움)\n- 제품 포뮬레이션 세부사항\n- 포장 및 라벨 샘플\n- 회사 등록 서류",
        "rejection_reasons": "⚠️ 신청이 거부되는 일반적인 이유",
        "rejection_list": "- 표시된 성분에 대한 공급업체 할랄 인증서 누락\n- 정당한 이유 없이 알코올(에탄올) 포함\n- 성분 추적성 문서 불충분\n- GMP 기준을 충족하지 못하는 시설\n- 불완전하거나 부정확한 라벨링",
        "about_title": "HalalCheck 소개",
        "about_body": "**HalalCheck**는 한국 화장품 중소기업이 인도네시아(BPJPH), 말레이시아(JAKIM), 걸프(GCC) 시장의 규정 요건을 쉽게 파악할 수 있도록 개발된 AI 기반 할랄 규정 준수 검사 도구입니다.\n\n**이것이 중요한 이유:**\n- 인도네시아의 수입 화장품 의무 할랄 인증이 2026년 10월 17일부터 시행\n- 전 세계 무슬림 화장품 소비는 2028년까지 1,180억 달러에 달할 것으로 예상\n- 2025년 한국의 UAE 화장품 수출이 59% 성장\n- 2023년 기준 BPJPH 인증 절차를 진행 중인 한국 화장품 기업은 단 4개\n\n**제작:** Halal Beauty Bridge | KSGC 2026 지원자",
        "no_issues": "✅ 알려진 할랄 문제가 감지되지 않았습니다. 인증 신청 전 항상 공급업체와 성분 출처를 확인하세요.",
        "haram_found": "개 성분이 하람으로 표시됨 — 인증 전 제거 또는 교체 필요.",
        "check_found": "개 성분에 대한 공급업체 검증이 필요합니다.",
        "caption": "HalalCheck는 가이드 목적으로만 제공됩니다 — 공식 인증 신청 전 반드시 공인된 할랄 기관과 상담하세요.",
        "generating": "규정 준수 보고서를 생성하는 중...",
        "toggle": "🇬🇧 View in English",
        "results_title": "📋 검사 결과",
        "market_note": "시장 참고사항:",
        "select_cert_market": "시장을 선택하세요:",
        "next_steps": "📌 다음 단계",
        "error_empty": "검사 전에 위에 성분 목록을 붙여넣어 주세요.",
        "report_filename": "HalalCheck_보고서",
    }
}

# ── Halal ingredient database ─────────────────────────────────
HALAL_DB = {
    "lard": ("❌ Haram", "Derived from pork fat", "Must be removed and replaced"),
    "pork": ("❌ Haram", "Pork-derived ingredient", "Must be removed and replaced"),
    "gelatin": ("❌ Haram", "Typically pork-derived unless certified halal", "Must be replaced with fish gelatin or plant-based alternative"),
    "carmine": ("❌ Haram", "Red dye derived from crushed cochineal insects", "Must be removed — not permissible under BPJPH/JAKIM"),
    "ci 75470": ("❌ Haram", "Carmine (insect-derived red dye)", "Must be removed"),
    "natural red 4": ("❌ Haram", "Carmine — insect-derived red dye", "Must be removed"),
    "cochineal": ("❌ Haram", "Insect-derived red dye", "Must be removed"),
    "carminic acid": ("❌ Haram", "Carmine derivative — insect-derived", "Must be removed"),
    "placenta": ("❌ Haram", "Human or animal placenta extract", "Must be removed — prohibited under BPJPH/JAKIM"),
    "phenoxyethanol": ("✅ Generally Halal", "Synthetic preservative — not alcohol-derived in the haram sense; accepted by BPJPH and JAKIM", "No action required — widely accepted in halal cosmetics"),
    "ethanol": ("❌ Haram", "Intoxicating alcohol — prohibited in cosmetics for Muslim markets", "Must be removed or replaced with plant-based alternative"),
    "alcohol denat": ("❌ Haram", "Denatured alcohol — prohibited", "Must be removed or replaced"),
    "sd alcohol": ("❌ Haram", "Alcohol-based ingredient — prohibited", "Must be removed or replaced"),
    "isopropyl alcohol": ("❌ Haram", "Alcohol-based ingredient — prohibited", "Must be removed or replaced"),
    "ethyl alcohol": ("❌ Haram", "Intoxicating alcohol", "Must be removed or replaced"),
    "methylated spirits": ("❌ Haram", "Alcohol-based — prohibited", "Must be removed"),
    "tallow": ("❌ Haram", "Animal fat — haram unless halal-slaughtered with certification", "Must be replaced or supplier must provide halal certification"),
    "glycerin": ("⚠️ Check Required", "May be animal, plant, or synthetic — source must be confirmed", "Contact supplier; confirm plant-based or synthetic origin"),
    "glycerol": ("⚠️ Check Required", "Same as glycerin — source must be confirmed", "Contact supplier to confirm plant-based or synthetic origin"),
    "collagen": ("⚠️ Check Required", "Typically bovine or porcine — source is critical", "Supplier must confirm halal-certified source. Porcine collagen is haram"),
    "elastin": ("⚠️ Check Required", "Often bovine-derived", "Supplier must confirm halal-certified source"),
    "keratin": ("⚠️ Check Required", "Typically derived from bovine or porcine hair/wool", "Supplier must confirm halal-certified source"),
    "stearic acid": ("⚠️ Check Required", "May be animal or plant-derived", "Supplier must confirm plant-based origin or halal-certified animal source"),
    "glycol distearate": ("⚠️ Check Required", "Contains stearic acid — source may be animal", "Confirm plant-based stearic acid source with supplier"),
    "glycol stearate": ("⚠️ Check Required", "Contains stearic acid — source may be animal", "Confirm plant-based stearic acid source with supplier"),
    "peg-100 stearate": ("⚠️ Check Required", "Contains stearic acid", "Confirm plant-based stearic acid source"),
    "glyceryl stearate": ("⚠️ Check Required", "Contains stearic acid and glycerin", "Confirm both ingredients are plant-based"),
    "sorbitan stearate": ("⚠️ Check Required", "Contains stearic acid", "Confirm plant-based stearic acid source"),
    "polysorbate 60": ("⚠️ Check Required", "Contains stearic acid", "Confirm plant-based stearic acid source"),
    "polysorbate 20": ("⚠️ Check Required", "Contains laurate — source may be animal", "Confirm plant-based source"),
    "cetyl alcohol": ("⚠️ Check Required", "Fatty alcohol — may be animal or plant derived", "Confirm plant-based origin with supplier"),
    "cetearyl alcohol": ("⚠️ Check Required", "Contains cetyl and stearic acid — source may be animal", "Confirm plant-based origin"),
    "myristyl alcohol": ("⚠️ Check Required", "Myristic fatty acid ester — source may be animal", "Confirm plant-based origin"),
    "hyaluronic acid": ("⚠️ Check Required", "Historically animal-sourced; modern versions often microbial fermentation", "Confirm microbial/fermentation source for halal compliance"),
    "sodium hyaluronate": ("⚠️ Check Required", "Salt form of hyaluronic acid — source must be confirmed", "Confirm microbial/fermentation source"),
    "squalane": ("⚠️ Check Required", "May be shark-derived or plant-based (olive/sugarcane)", "Confirm plant-derived source"),
    "squalene": ("⚠️ Check Required", "Often shark-derived", "Confirm plant-derived source"),
    "lanolin": ("⚠️ Check Required", "Wool wax from sheep — permissible under majority scholarly view", "Confirm source is from living sheep, not slaughtered animals"),
    "vitamin d3": ("⚠️ Check Required", "May be derived from lanolin (sheep wool grease)", "Confirm plant-based or UV-irradiated lichen source"),
    "retinyl palmitate": ("⚠️ Check Required", "Vitamin A combined with palmitic acid — source may be animal", "Confirm plant-based palmitic acid source"),
    "ascorbyl palmitate": ("⚠️ Check Required", "Contains palmitic acid — source may be animal", "Confirm plant-based palmitic acid source"),
    "l-cysteine": ("⚠️ Check Required", "Amino acid — may be sourced from human hair or animal feathers", "Confirm synthetic or plant-based source"),
    "proline": ("⚠️ Check Required", "Amino acid — source may be animal collagen", "Confirm synthetic or plant-based source"),
    "hydroxyproline": ("⚠️ Check Required", "Amino acid commonly from animal collagen", "Confirm synthetic or plant-based source"),
    "carnosine": ("⚠️ Check Required", "Amino acid — typically animal-derived", "Confirm synthetic source"),
    "taurate": ("⚠️ Check Required", "Amino acid derivative — source may be animal", "Confirm synthetic or plant-based source"),
    "casein": ("⚠️ Check Required", "Milk protein — dairy-derived", "Confirm source animal was halal-slaughtered"),
    "oleic acid": ("⚠️ Check Required", "Fatty acid — may be animal or plant-derived", "Confirm plant-based (olive oil) source"),
    "lauric acid": ("⚠️ Check Required", "Fatty acid — may be animal or plant (coconut) derived", "Confirm plant-based source"),
    "glucosamine": ("⚠️ Check Required", "May be derived from shellfish or animal bone", "Confirm plant-based or halal-certified source"),
    "fragrance": ("⚠️ Check Required", "May contain alcohol or animal-derived components", "Request full fragrance disclosure from supplier"),
    "parfum": ("⚠️ Check Required", "May contain alcohol or animal-derived components", "Request full fragrance disclosure"),
    "saccharomyces ferment": ("⚠️ Check Required", "Yeast fermentation product — scholars debate acceptability", "Seek guidance from halal certification body"),
    "ethylhexylglycerin": ("⚠️ Check Required", "Glycerin derivative — source must be confirmed", "Confirm plant-based glycerin source"),
    "ethyl hexanediol": ("⚠️ Check Required", "Glycol-based ingredient — source and processing should be confirmed", "Confirm synthetic origin with supplier"),
    "ethylhexanediol": ("⚠️ Check Required", "Glycol-based ingredient — source and processing should be confirmed", "Confirm synthetic origin with supplier"),
    "glycereth": ("⚠️ Check Required", "Glycerin derivative — source must be confirmed", "Confirm plant-based glycerin source"),
    "sodium pca": ("⚠️ Check Required", "Pyroglutamic acid derivative — source may be animal", "Confirm synthetic or plant-based source"),
    "beeswax": ("⚠️ Check Required", "Generally permissible under majority scholarly view", "Generally accepted as halal — confirm no cross-contamination"),
    "cera alba": ("⚠️ Check Required", "Beeswax — generally permissible", "Generally accepted as halal"),
    "hydrolysed collagen": ("⚠️ Check Required", "Broken-down collagen — source is critical", "Confirm halal-certified source; porcine collagen is haram"),
    "snail secretion": ("⚠️ Check Required", "Snail mucin — permissibility debated among scholars", "Seek guidance from BPJPH/JAKIM before use"),
    "snail mucin": ("⚠️ Check Required", "Snail secretion filtrate — permissibility debated", "Seek guidance from BPJPH/JAKIM before use"),
    "propylene glycol": ("⚠️ Check Required", "Usually synthetic but may be animal-derived", "Confirm synthetic source with supplier"),
    "retinol": ("⚠️ Check Required", "Vitamin A — may be animal-derived or synthetic", "Confirm synthetic source with supplier"),
    "niacinamide": ("✅ Generally Halal", "Synthetic vitamin B3 — no animal derivation concern", "No action required"),
}

# ── Market notes ──────────────────────────────────────────────
MARKET_NOTES = {
    "en": {
        "Indonesia (BPJPH)": "Indonesia enforces mandatory halal certification for all imported cosmetics from October 17, 2026. Certification must be obtained through a BPJPH-recognized body. The process typically takes 1–3 months and requires full ingredient traceability.",
        "Malaysia (JAKIM)": "Malaysia's JAKIM halal certification is voluntary but highly recommended — it is the most trusted halal mark for Malaysian consumers and provides significant sales advantage.",
        "UAE / GCC": "The UAE and GCC countries do not yet have mandatory halal cosmetics certification, but halal-friendly products are strongly preferred. UAE exports of Korean cosmetics grew 59% in 2025.",
    },
    "ko": {
        "Indonesia (BPJPH)": "인도네시아는 2026년 10월 17일부터 모든 수입 화장품에 대해 할랄 인증을 의무화합니다. BPJPH 인정 기관을 통해 인증을 받아야 하며, 일반적으로 1~3개월이 소요됩니다.",
        "Malaysia (JAKIM)": "말레이시아의 JAKIM 할랄 인증은 자발적이지만 강력히 권장됩니다. 말레이시아 소비자에게 가장 신뢰받는 할랄 마크이며 상당한 판매 이점을 제공합니다.",
        "UAE / GCC": "UAE 및 GCC 국가들은 아직 화장품에 대한 의무 할랄 인증이 없지만 할랄 친화적 제품이 강력히 선호됩니다. 2025년 한국의 UAE 화장품 수출이 59% 성장했습니다.",
    }
}

CERT_BODIES = {
    "Indonesia (BPJPH)": {
        "body": "BPJPH (Badan Penyelenggara Jaminan Produk Halal)",
        "process": "Apply through a BPJPH-recognized Halal Inspection Body (LPH). Product must pass ingredient review, facility audit, and documentation check.",
        "timeline": "Typically 1–3 months with professional agency support",
        "cost": "Varies by product complexity; specialist agency support recommended for Korean SMEs",
    },
    "Malaysia (JAKIM)": {
        "body": "JAKIM (Jabatan Kemajuan Islam Malaysia)",
        "process": "Apply through JAKIM's online portal. Requires ingredient list, supplier halal certificates, and facility audit.",
        "timeline": "Typically 3–6 months",
        "cost": "Application fees vary by product category",
    },
    "UAE / GCC": {
        "body": "Emirates Authority for Standardization (ESMA) / local Islamic bodies",
        "process": "No mandatory certification yet, but ESMA halal mark is recognized. International certifications (JAKIM, IFANCA) are widely accepted.",
        "timeline": "Varies",
        "cost": "Varies",
    },
}

# ── Helper functions ──────────────────────────────────────────
def is_korean(text):
    return any('\uAC00' <= char <= '\uD7A3' or '\u1100' <= char <= '\u11FF' for char in text)

def translate_korean_ingredients(korean_text):
    prompt = f"""You are a cosmetics ingredient expert. The following is a list of cosmetic ingredient names written in Korean.
Translate each ingredient to its standard English INCI (International Nomenclature of Cosmetic Ingredients) name.

Return ONLY a JSON object in this exact format, nothing else:
{{
    "translated": "ingredient1, ingredient2, ingredient3",
    "pairs": [
        {{"korean": "korean name", "english": "english INCI name"}},
        {{"korean": "korean name", "english": "english INCI name"}}
    ]
}}

Korean ingredients:
{korean_text}"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
        temperature=0.1,
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)

def generate_ai_report(product_name, market, ingredients, haram, check, total, lang):
    haram_list = ", ".join([f["ingredient"] for f in haram]) if haram else "None"
    check_list = ", ".join([f["ingredient"] + " (" + f["reason"] + ")" for f in check]) if check else "None"
    language_instruction = "Write the report in Korean." if lang == "ko" else "Write the report in English."

    prompt = f"""You are a halal compliance expert specializing in cosmetics certification for Korean SMEs entering Muslim-majority markets.

A Korean cosmetics brand has submitted the following product for halal compliance screening:

Product: {product_name if product_name else "Unnamed product"}
Target market: {market}
Total ingredients: {total}
Haram ingredients detected: {haram_list}
Ingredients requiring verification: {check_list}

Write a professional halal compliance pre-assessment report. Include:
1. Executive summary (2-3 sentences on overall compliance status)
2. Critical issues (haram ingredients that must be addressed)
3. Verification required (ingredients needing supplier documentation)
4. Recommended next steps (specific, actionable, in order of priority)
5. Estimated timeline to certification readiness

Keep the tone professional but accessible to a Korean SME brand manager who may not be familiar with halal certification. Be specific and practical. Maximum 400 words. {language_instruction}"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=900,
        temperature=0.4,
    )
    return response.choices[0].message.content

# ── Session state init ────────────────────────────────────────
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "screened" not in st.session_state:
    st.session_state.screened = False
if "haram" not in st.session_state:
    st.session_state.haram = []
if "check" not in st.session_state:
    st.session_state.check = []
if "halal_confirmed" not in st.session_state:
    st.session_state.halal_confirmed = []
if "total" not in st.session_state:
    st.session_state.total = 0
if "ingredients" not in st.session_state:
    st.session_state.ingredients = []
if "ai_report" not in st.session_state:
    st.session_state.ai_report = ""
if "was_translated" not in st.session_state:
    st.session_state.was_translated = False
if "translation_pairs" not in st.session_state:
    st.session_state.translation_pairs = []

# ── Language shortcut ─────────────────────────────────────────
lang = st.session_state.lang
T = STRINGS[lang]

# ── Language toggle ───────────────────────────────────────────
col_title, col_toggle = st.columns([4, 1])
with col_title:
    st.title(T["title"])
with col_toggle:
    st.write("")
    if st.button(T["toggle"]):
        st.session_state.lang = "ko" if lang == "en" else "en"
        st.session_state.screened = False
        st.session_state.ai_report = ""
        st.rerun()

st.subheader(T["subtitle"])
st.markdown(T["description"])
st.divider()

# ── Tabs ──────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([T["tab_screener"], T["tab_cert"], T["tab_about"]])

# ── TAB 1: INGREDIENT SCREENER ────────────────────────────────
with tab1:
    market_options = ["Indonesia (BPJPH)", "Malaysia (JAKIM)", "UAE / GCC"]
    market = st.selectbox(T["select_market"], market_options)
    st.info(f"**{T['market_note']}** {MARKET_NOTES[lang][market]}")
    st.divider()

    product_name = st.text_input(T["product_name"], placeholder=T["product_placeholder"])
    ingredients_input = st.text_area(
        T["ingredients_label"],
        placeholder=T["ingredients_placeholder"],
        height=180
    )

    if st.button(T["screen_button"], type="primary"):
        if not ingredients_input.strip():
            st.warning(T["error_empty"])
        else:
            if is_korean(ingredients_input):
                with st.spinner("한국어 성분명을 영어 INCI 명칭으로 번역하는 중..." if lang == "ko" else "Translating Korean ingredient names to English INCI names..."):
                    try:
                        translation_result = translate_korean_ingredients(ingredients_input)
                        translated_text = translation_result["translated"]
                        pairs = translation_result["pairs"]
                        st.session_state.translation_pairs = pairs
                        st.session_state.was_translated = True
                        ingredient_text_to_screen = translated_text
                    except Exception as e:
                        st.error(f"Translation error: {str(e)}. Please try entering ingredients in English.")
                        st.session_state.was_translated = False
                        ingredient_text_to_screen = ingredients_input
            else:
                ingredient_text_to_screen = ingredients_input
                st.session_state.was_translated = False
                st.session_state.translation_pairs = []

            raw = ingredient_text_to_screen.replace("\n", ",")
            ingredients = [i.strip().lower() for i in raw.split(",") if i.strip()]
            flagged = []
            halal_confirmed = []
            for ingredient in ingredients:
                matched_key = None
                if ingredient in HALAL_DB:
                    matched_key = ingredient
                else:
                    for keyword in HALAL_DB:
                        if keyword in ingredient:
                            matched_key = keyword
                            break
                if matched_key:
                    status, reason, action = HALAL_DB[matched_key]
                    if "Generally Halal" in status:
                        halal_confirmed.append(ingredient.title())
                    else:
                        flagged.append({
                            "ingredient": ingredient.title(),
                            "status": status,
                            "reason": reason,
                            "action": action
                        })

            st.session_state.haram = [f for f in flagged if "Haram" in f["status"]]
            st.session_state.check = [f for f in flagged if "Check" in f["status"]]
            st.session_state.halal_confirmed = halal_confirmed
            st.session_state.total = len(ingredients)
            st.session_state.ingredients = ingredients
            st.session_state.screened = True
            st.session_state.ai_report = ""

    if st.session_state.screened:
        haram = st.session_state.haram
        check = st.session_state.check
        halal_confirmed = st.session_state.halal_confirmed
        total = st.session_state.total
        ingredients = st.session_state.ingredients

        results_label = f"📋 {product_name}" if product_name else T["results_title"]
        st.subheader(results_label)

        if st.session_state.get("was_translated") and st.session_state.get("translation_pairs"):
            with st.expander("🔤 번역된 성분명 확인 / Translation used for screening" if lang == "ko" else "🔤 Translation used for screening — click to verify"):
                st.markdown("**한국어 입력이 감지되었습니다. 다음 번역이 사용되었습니다:**" if lang == "ko" else "**Korean input was detected. The following translations were used:**")
                for pair in st.session_state.translation_pairs:
                    st.markdown(f"- **{pair['korean']}** → {pair['english']}")
                st.caption("번역이 잘못된 경우 해당 성분을 영어 INCI 형식으로 다시 입력하세요." if lang == "ko" else "If any translation looks incorrect, please re-enter those ingredients in English INCI format for accurate screening.")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric(T["total_ingredients"], total)
        col2.metric(T["haram_count"], len(haram))
        col3.metric(T["check_count"], len(check))
        col4.metric(T["clear_count"], total - len(haram) - len(check))

        st.divider()

        if not haram and not check:
            st.success(T["no_issues"])
        else:
            if haram:
                st.error(f"**{len(haram)} {T['haram_found']}**")
                for f in haram:
                    with st.expander(f"{f['status']}  {f['ingredient']}"):
                        st.write(f"**{T['why_flagged']}** {f['reason']}")
                        st.write(f"**{T['action_required']}** {f['action']}")

            if check:
                st.warning(f"**{len(check)} {T['check_found']}**")
                for f in check:
                    with st.expander(f"{f['status']}  {f['ingredient']}"):
                        st.write(f"**{T['why_flagged']}** {f['reason']}")
                        st.write(f"**{T['action_required']}** {f['action']}")

            if halal_confirmed:
                st.success(f"**{T['confirmed_halal']}** {', '.join(halal_confirmed)}")

        st.divider()
        st.markdown(f"### {T['ai_report_title']}")
        st.markdown(T["ai_report_desc"])

        if st.button(T["generate_report"], type="secondary"):
            with st.spinner(T["generating"]):
                try:
                    report = generate_ai_report(
                        product_name, market, ingredients, haram, check, total, lang
                    )
                    st.session_state.ai_report = report
                except Exception as e:
                    st.error(f"Error: {str(e)}")

        if st.session_state.ai_report:
            st.markdown("---")
            st.markdown(st.session_state.ai_report)
            st.download_button(
                label=T["download_report"],
                data=st.session_state.ai_report,
                file_name=f"{T['report_filename']}_{product_name or 'Product'}.txt",
                mime="text/plain"
            )

        st.caption(T["caption"])

# ── TAB 2: CERTIFICATION GUIDE ────────────────────────────────
with tab2:
    st.subheader(T["cert_title"])
    selected_market = st.selectbox(T["select_cert_market"], market_options, key="cert_market")
    info = CERT_BODIES[selected_market]
    st.markdown(f"**{T['cert_body']}** {info['body']}")
    st.markdown(f"**{T['cert_process']}** {info['process']}")
    st.markdown(f"**{T['cert_timeline']}** {info['timeline']}")
    st.markdown(f"**{T['cert_cost']}** {info['cost']}")
    st.divider()
    st.markdown(f"### {T['docs_required']}")
    st.markdown(T["docs_list"])
    st.divider()
    st.markdown(f"### {T['rejection_reasons']}")
    st.markdown(T["rejection_list"])

# ── TAB 3: ABOUT ──────────────────────────────────────────────
with tab3:
    st.subheader(T["about_title"])
    st.markdown(T["about_body"])