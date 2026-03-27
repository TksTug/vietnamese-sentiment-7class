# Sentiment Analysis & Recommendation System

Hệ thống phân tích cảm xúc và đưa ra gợi ý cho người dùng dựa trên đánh giá và nhận xét sản phẩm.

## 🎯 Tính Năng Chính

- **Sentiment Analysis**: Phân loại cảm xúc trong các bình luận sản phẩm (tiếng Việt) thành các lớp: Positive, Negative, Neutral
- **Pre-trained Models**: Sử dụng các mô hình PhoBERT và ViERT được fine-tune trên dữ liệu tiếng Việt
- **Text Preprocessing**: Xử lý text tiếng Việt toàn diện:
  - Chuẩn hóa emoji, teenycode, từ lóng
  - Xử lý từ phủ định
  - Loại bỏ stopwords
  - Tokenization
- **Recommendation System**: Đưa ra gợi ý sản phẩm dựa trên phân tích cảm xúc người dùng
- **Web Interface**: Ứng dụng Streamlit để visualize kết quả

## 🛠️ Công Nghệ Sử Dụng

- **Models**: PhoBERT, ViERT (BERT models cho tiếng Việt)
- **Frameworks**: Hugging Face Transformers, PyTorch, Scikit-learn
- **Frontend**: Streamlit
- **Data**: Reviews từ Tiki, categories, và labeled datasets

## 📦 Cài Đặt

```bash
# Clone repository
git clone https://github.com/TanTai311/rcm-system.git
cd rcm-system

# Cài đặt dependencies
pip install -r requirements.txt
```

## 🚀 Sử Dụng

### Chạy Streamlit App
```bash
streamlit run streamlit_app.py
```

### Training Models
- Mở `train_sentiment_models.ipynb` để huấn luyện các mô hình sentiment analysis

### Evaluation
- `evaluate_phobert.ipynb` - Đánh giá hiệu suất PhoBERT model
- `evaluate_vibert.ipynb` - Đánh giá hiệu suất ViERT model

## 📊 Dữ Liệu

- `data/dataset/`: Dữ liệu gốc từ Tiki
- `data/labeled/`: Dữ liệu đã được gán nhãn cảm xúc
- `data/processed/`: Dữ liệu đã qua tiền xử lý

## 📈 Kết Quả

- Metrics được lưu trong `log/sentiment_metrics.csv`
- Reports về các mẫu bị phân loại sai trong `reports/`

## 📝 Cấu Trúc Dự Án

```
.
├── preprocessing/          # Xử lý text tiếng Việt
├── models/                # Các mô hình được train
├── data/                  # Dữ liệu
├── log/                   # Metrics và logs
├── reports/               # Báo cáo kết quả
├── resources/             # Tài nguyên (stopwords, teenycode mapping)
├── streamlit_app.py       # Web app
└── train_sentiment_models.ipynb  # Notebook training
```

## 👤 Tác Giả

TanTai311

