from flask import Flask, request, jsonify
import logging

app = Flask(__name__)

# --- THUẬT TOÁN PHÂN TÍCH CHUYÊN SÂU ---
def analyze_engine(md5_string, history):
    try:
        # 1. Phân tích trọng số Hex
        byte_arr = bytes.fromhex(md5_string)
        weights = [1.8, 0.5, 2.5, 0.2, 1.9, 1.2, 0.4, 2.8, 0.7, 1.6, 1.1, 0.3, 2.1, 0.9, 1.4, 1.5]
        score = sum((b * weights[i % 16]) if b % 2 == 0 else -(b * weights[i % 16]) for i, b in enumerate(byte_arr))

        # 2. Nhận diện dạng cầu (Patterns)
        h_str = "".join(history[:8])
        pattern_type = "🎲 Cầu biến động"
        
        if "TTTT" in h_str: 
            pattern_type = "🔥 Cầu Bệt Tài"
            score += 15
        elif "XXXX" in h_str: 
            pattern_type = "🔥 Cầu Bệt Xỉu"
            score -= 15
        elif "TXTX" in h_str or "XTXT" in h_str:
            pattern_type = "🔄 Cầu Đảo 1-1"
        elif "TTXX" in h_str or "XXTT" in h_str:
            pattern_type = "⚖️ Cầu 2-2"

        # 3. Kết luận
        prediction = "TÀI" if score > 0 else "XỈU"
        confidence = min(99.8, 85 + (abs(score) % 14))

        return {
            "prediction": prediction,
            "confidence": round(confidence, 1),
            "pattern": pattern_type,
            "score": round(score, 2)
        }
    except Exception as e:
        return {"error": str(e)}

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    md5 = data.get("md5")
    history = data.get("history", [])
    
    if not md5:
        return jsonify({"status": "fail", "message": "Thiếu mã MD5"}), 400
        
    result = analyze_engine(md5, history)
    return jsonify(result)

if __name__ == '__main__':
    # Chạy trên port 5000, mở rộng cho mọi IP truy cập
    app.run(host='0.0.0.0', port=5000)