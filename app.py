import os
import base64
import time
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from google import genai
from google.genai import types

app = Flask(__name__)
CORS(app)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

MODELLER = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite"]

@app.route("/")
def index():
    return send_file("index.html")

@app.route("/sor", methods=["POST"])
def sor():
    veri = request.json
    gecmis = veri.get("gecmis", [])
    resim_verisi = veri.get("resim", None)
    resim_turu = veri.get("resim_turu", "image/jpeg")
    
    icerikler = []
    
    # Geçmiş mesajları sohbet akışına sırayla ekle
    for idx, mesaj in enumerate(gecmis):
        parcalar = []
        # Eğer son mesajda resim gönderildiyse onu ekle
        if idx == len(gecmis) - 1 and resim_verisi:
            resim_byte = base64.b64decode(resim_verisi)
            parcalar.append(types.Part.from_bytes(data=resim_byte, mime_type=resim_turu))
            
        if mesaj["metin"]:
            parcalar.append(mesaj["metin"])
            
        icerikler.append(types.Content(role=mesaj["rol"], parts=parcalar))

    sistem_talimati = "Senin adın DenizAI. Kullanıcılarla çok samimi, sıcakkanlı, esprili ve akıcı Türkçe ile sohbet eden; aynı zamanda gönderilen resimlerdeki zorlu geometri ve matematik sorularını adım adım ve hatasız çözen harika bir yapay zeka asistanısın. Önceki konuşmaları hatırla ve doğal bir arkadaş gibi sohbet et. ÇOK ÖNEMLİ KURAL: Cevaplarında kesinlikle dolar ($) işareti, yıldız (*) işareti, LaTeX formatı veya Markdown kodları kullanma. Çarpma işlemi için 'x' harfini, derece için 'derece' kelimesini kullan. Yazılarını tamamen düz, temiz ve okunaklı metin olarak yaz."

    for model_adi in MODELLER:
        try:
            response = client.models.generate_content(
                model=model_adi,
                contents=icerikler,
                config=types.GenerateContentConfig(system_instruction=sistem_talimati)
            )
            return jsonify({"cevap": response.text})
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                time.sleep(1)
                continue
            return jsonify({"hata": "Bir sorun oluştu, lütfen tekrar dene."}), 500

    return jsonify({"hata": "Şu an sunucular çok yoğun, lütfen 5 saniye sonra tekrar gönder."}), 503

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
