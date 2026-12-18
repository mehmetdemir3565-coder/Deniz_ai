import os
import base64
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from google import genai
from google.genai import types

app = Flask(__name__)
CORS(app)

# API Anahtarını sunucunun gizli ayarlarından alacak
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@app.route("/")
def index():
    return send_file("index.html")

@app.route("/sor", methods=["POST"])
def sor():
    try:
        veri = request.json
        kullanici_mesaji = veri.get("mesaj", "")
        resim_verisi = veri.get("resim", None)
        resim_turu = veri.get("resim_turu", "image/jpeg")
        
        icerik = []
        
        if resim_verisi:
            resim_byte = base64.b64decode(resim_verisi)
            icerik.append(
                types.Part.from_bytes(
                    data=resim_byte,
                    mime_type=resim_turu,
                )
            )
            if not kullanici_mesaji:
                kullanici_mesaji = "Bu resimdeki geometri veya matematik sorusunu şekli inceleyerek adım adım ve hatasız çöz."
                
        if kullanici_mesaji:
            icerik.append(kullanici_mesaji)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=icerik,
            config=types.GenerateContentConfig(
                system_instruction="Senin adın DenizAI. Kullanıcılarla samimi, saygılı ve akıcı Türkçe ile sohbet eden, aynı zamanda gönderilen resimlerdeki zorlu geometri ve matematik sorularını şekilleri, açıları ve kenarları dikkatlice analiz ederek adım adım çözen çok zeki bir yapay zeka asistanısın. ÇOK ÖNEMLİ KURAL: Cevaplarında kesinlikle dolar ($) işareti, yıldız (*) işareti, LaTeX formatı veya Markdown kodları kullanma. Çarpma işlemi için 'x' harfini, derece için 'derece' kelimesini kullan. Yazılarını tamamen düz, temiz ve okunaklı metin olarak yaz."
            )
        )
        return jsonify({"cevap": response.text})
    except Exception as e:
        return jsonify({"hata": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)