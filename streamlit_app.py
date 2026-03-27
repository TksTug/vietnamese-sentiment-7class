import joblib
from pathlib import Path

import streamlit as st

from preprocessing.emoji_handler import process_emojis
from preprocessing.text_processor import TextProcessor


BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models" / "sentiment-analysis"
RESOURCES_DIR = BASE_DIR / "resources"


@st.cache_resource
def load_processor():
    return TextProcessor(
        teencode_path=str(RESOURCES_DIR / "teencode.csv"),
        stopword_path=str(RESOURCES_DIR / "stopwords.txt"),
        phrase_mapping_path=str(RESOURCES_DIR / "phrase_mapping.csv"),
        mode="full",
    )


@st.cache_resource
def load_model(model_path: str):
    return joblib.load(model_path)


@st.cache_resource
def load_bert_bundle(model_dir: str):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    import torch

    tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=False)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    model.eval()
    return tokenizer, model, device


def list_models():
    if not MODELS_DIR.exists():
        return []
    return sorted([str(path) for path in MODELS_DIR.glob("*.pkl")])


def list_bert_models():
    candidates = {
        "PhoBERT fine-tuned": MODELS_DIR / "phobert-finetuned",
        "ViBERT fine-tuned": MODELS_DIR / "vibert-finetuned",
    }
    return {name: str(path) for name, path in candidates.items() if path.exists()}


def predict_bert(text: str, tokenizer, model, device: str):
    import torch

    text = process_emojis(text)
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=256,
    )
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=-1).squeeze()
        pred_id = int(torch.argmax(probs).item())
    label = model.config.id2label.get(pred_id, str(pred_id))
    return label, float(probs[pred_id])


st.set_page_config(page_title="Demo Phân Tích Cảm Xúc", layout="centered")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&family=Spectral:wght@600&display=swap');
    html, body, [class*="css"]  {
        font-family: "Be Vietnam Pro", sans-serif;
    }
    .stApp {
        background: radial-gradient(circle at 20% 20%, #f7f2ea 0%, #eef5ff 40%, #f9fafb 100%);
    }
    .hero {
        padding: 1rem 1.25rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #f8f5f0 0%, #f0f6ff 100%);
        border: 1px solid #e5e7eb;
        margin-bottom: 1rem;
    }
    .hero h1 {
        font-size: 1.6rem;
        margin-bottom: 0.25rem;
        font-family: "Spectral", serif;
    }
    .hero p {
        margin: 0;
        color: #4b5563;
    }
    .label-badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 999px;
        background: #e6f0ff;
        color: #1d4ed8;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>Demo phân tích cảm xúc</h1>
        <p>Chọn mô hình và nhập bình luận để dự đoán nhanh theo nhãn cảm xúc.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

model_type = st.radio(
    "Loại mô hình",
    ["Truyền thống (TF-IDF + ML)", "BERT (PhoBERT/ViBERT)"],
    horizontal=True,
)

pipeline = None
processor = None
bert_bundle = None
bert_label = None

if model_type.startswith("Truyền thống"):
    model_paths = list_models()
    if not model_paths:
        st.warning("Không tìm thấy model .pkl trong models/sentiment-analysis.")
        st.stop()
    model_display = {Path(p).stem.upper(): p for p in model_paths}
    selected = st.selectbox("Model truyền thống", list(model_display.keys()), index=0)
    model_path = model_display[selected]
    pipeline = load_model(model_path)
    processor = load_processor()
else:
    bert_models = list_bert_models()
    if not bert_models:
        st.warning("Không tìm thấy model BERT đã fine-tune trong models/sentiment-analysis.")
        st.stop()
    bert_label = st.selectbox("Model BERT", list(bert_models.keys()), index=0)
    try:
        bert_bundle = load_bert_bundle(bert_models[bert_label])
    except Exception as exc:
        st.error(f"Không thể tải model BERT. Hãy kiểm tra transformers/torch. ({exc})")
        st.stop()

if "input_text" not in st.session_state:
    st.session_state["input_text"] = ""
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None
if "last_processed" not in st.session_state:
    st.session_state["last_processed"] = None

text = st.text_area(
    "Nhập bình luận",
    key="input_text",
    height=160,
    placeholder="Ví dụ: Giao hàng nhanh nhưng sách bị trầy... ",
)

col1, col2 = st.columns([1, 1])
with col1:
    do_predict = st.button("Dự đoán")
with col2:
    def clear_input():
        st.session_state["input_text"] = ""
        st.session_state["last_result"] = None
        st.session_state["last_processed"] = None

    clear_text = st.button("Xóa", on_click=clear_input)

if do_predict:
    raw_text = (text or "").strip()
    if not raw_text:
        st.warning("Vui lòng nhập nội dung cần dự đoán.")
    else:
        if model_type.startswith("Truyền thống"):
            processed = processor.preprocess(raw_text).strip()
            if not processed:
                st.warning("Nội dung rỗng sau tiền xử lý. Thử nhập văn bản khác.")
                st.stop()
            pred = pipeline.predict([processed])[0]
            st.session_state["last_result"] = pred
            st.session_state["last_processed"] = processed
        else:
            label, score = predict_bert(raw_text, *bert_bundle)
            st.session_state["last_result"] = f"{label} ({score:.2f})"
            st.session_state["last_processed"] = process_emojis(raw_text)

if st.session_state["last_result"]:
    st.subheader("Kết quả")
    st.markdown(
        f"Nhãn dự đoán: <span class=\"label-badge\">{st.session_state['last_result']}</span>",
        unsafe_allow_html=True,
    )
    if st.session_state["last_processed"]:
        st.caption(f"Văn bản sau tiền xử lý: {st.session_state['last_processed']}")

st.divider()
st.caption("Gợi ý: Chạy bằng lệnh `streamlit run streamlit_app.py`.")
